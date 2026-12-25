
import json

from agent.tool_registry import ToolRegistry
from agent.task_planner import TaskPlanner
from agent.llm_client import OllamaClient

from reflection.reflection_engine import ReflectionEngine
from reflection.source_validator import SourceValidator
from reflection.error_recovery import ErrorRecovery


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_papers",
            "description": (
                "Search academic research papers using OpenAlex. "
                "Use this for research topics and literature searches."
            ),
            "parameters": {
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Academic research topic"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of papers to retrieve"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "math",
            "description": (
                "Perform a mathematical calculation. "
                "Use this for arithmetic expressions."
            ),
            "parameters": {
                "type": "object",
                "required": ["expression"],
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression"
                    }
                }
            }
        }
    }
]


class ResearchAgent:

    def __init__(self):

        self.registry = ToolRegistry()
        self.planner = TaskPlanner()
        self.llm = OllamaClient()

        self.reflection = ReflectionEngine()
        self.validator = SourceValidator()
        self.recovery = ErrorRecovery(max_attempts=2)

        self.max_iterations = 5
        self.max_tool_calls = 8

    def run(self, user_task):

        activity_log = []
        step = 1

        papers = []
        calculation = None
        tool_results = []
        reflections = []

        retries_used = 0
        tool_call_count = 0

        final_answer = ""

        # ==========================================
        # STEP 1: INITIAL INPUT CHECK
        # ==========================================

        if not user_task or not user_task.strip():

            return {
                "success": False,
                "activity": [],
                "result": None,
                "reflection": None,
                "validation": None,
                "retries": 0
            }

        # ==========================================
        # STEP 2: INITIAL PLANNING
        # ==========================================

        # Keep the single-action planner for compatibility.
        plan = self.planner.plan(user_task)

        parameters = plan.get("parameters", {})
        default_limit = parameters.get("limit", 5)

        # Identify all required actions only once.
        planned_actions = self.planner.plan_all(user_task)

        if not isinstance(planned_actions, list):
            planned_actions = []

        # Normalize the old "search" action.
        first_action = plan.get("action")

        if first_action == "search":
            first_action = "search_papers"

        # Preserve mocked/custom plan() results used by tests.
        if first_action in ("search_papers", "math"):

            first_parameters = plan.get("parameters", {})

            if not planned_actions:
                planned_actions.append({
                    "action": first_action,
                    "parameters": first_parameters,
                    "reason": plan.get("reason", "")
                })

            else:
                planned_actions[0] = {
                    "action": first_action,
                    "parameters": first_parameters,
                    "reason": plan.get("reason", "")
                }

        completed_tools = set()

        activity_log.append({
            "step": step,
            "type": "Decision",
            "message": (
                "Granite 3.3 2B will select the appropriate tools "
                "using the user's request."
            )
        })

        step += 1

        # ==========================================
        # STEP 3: CONVERSATION INITIALIZATION
        # ==========================================

        messages = [
            {
                "role": "system",
                "content": (
                    "You are ResearchPilot, an academic research assistant. "
                    "You can use the search_papers and math tools. "
                    "Choose tools based on the user's request. "
                    "Use search_papers for academic research. "
                    "Use math for calculations. "
                    "For tasks requiring both research and calculation, "
                    "use both tools. "
                    "Never invent tool results. "
                    "After receiving tool observations, analyze them "
                    "and provide a clear final answer. "
                    "If a tool fails, use the error feedback to recover. "
                    "Do not claim that a tool succeeded when it failed."
                )
            },
            {
                "role": "user",
                "content": user_task
            }
        ]

        # ==========================================
        # STEP 4: REACT LOOP
        # ==========================================

        for iteration in range(self.max_iterations):

            activity_log.append({
                "step": step,
                "type": "Thinking",
                "message": (
                    f"Granite is processing iteration "
                    f"{iteration + 1}."
                )
            })

            step += 1

            # Ask Granite to decide the next action.
            response = self.llm.chat(
                messages=messages,
                tools=TOOLS
            )

            assistant_message = response.get("message", {})
            tool_calls = assistant_message.get("tool_calls", [])

            if not isinstance(tool_calls, list):
                tool_calls = []

            # ======================================
            # STEP 5: PLANNED TOOL FALLBACK
            # ======================================

            # Inject planned actions only in the first iteration.
            # Later iterations are controlled by Granite's response.
            if iteration == 0:

                for planned_action in planned_actions:

                    action_name = planned_action.get("action")
                    action_arguments = planned_action.get(
                        "parameters", {}
                    )

                    if action_name not in (
                        "search_papers",
                        "math"
                    ):
                        continue

                    if action_name in completed_tools:
                        continue

                    existing_call = next(
                        (
                            call
                            for call in tool_calls
                            if call.get(
                                "function", {}
                            ).get("name") == action_name
                        ),
                        None
                    )

                    if existing_call:

                        existing_call["function"]["arguments"] = (
                            action_arguments
                        )

                    else:

                        tool_calls.append({
                            "function": {
                                "name": action_name,
                                "arguments": action_arguments
                            }
                        })

                        activity_log.append({
                            "step": step,
                            "type": "Decision",
                            "message": (
                                "TaskPlanner added required tool: "
                                f"{action_name}"
                            )
                        })

                        step += 1

            # Prevent already executed tools from running again.
            filtered_calls = []

            for call in tool_calls:

                name = call.get(
                    "function", {}
                ).get("name", "")

                if name in completed_tools:
                    continue

                filtered_calls.append(call)

            tool_calls = filtered_calls

            # ======================================
            # STEP 6: FINAL ANSWER
            # ======================================

            if not tool_calls:

                final_answer = assistant_message.get(
                    "content", ""
                )

                if final_answer:

                    messages.append({
                        "role": "assistant",
                        "content": final_answer
                    })

                    activity_log.append({
                        "step": step,
                        "type": "Final Answer",
                        "message": final_answer
                    })

                    step += 1

                break

            # Save assistant tool-call message.
            messages.append({
                "role": "assistant",
                "content": assistant_message.get("content", ""),
                "tool_calls": tool_calls
            })

            # ======================================
            # STEP 7: TOOL EXECUTION
            # ======================================

            for tool_call in tool_calls:

                if tool_call_count >= self.max_tool_calls:
                    break

                function_data = tool_call.get("function", {})

                tool_name = function_data.get("name", "")
                arguments = function_data.get("arguments", {})

                if isinstance(arguments, str):

                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                if not isinstance(arguments, dict):
                    arguments = {}

                if tool_name == "search_papers":
                    arguments.setdefault("limit", default_limit)

                activity_log.append({
                    "step": step,
                    "type": "Action",
                    "message": (
                        f"Executing tool: {tool_name} "
                        f"with arguments: {arguments}"
                    )
                })

                step += 1
                tool_call_count += 1

                observation = self.registry.execute(
                    tool_name,
                    **arguments
                )

                tool_success = observation.get("success", False)

                reflection_result = None
                recovery_message = None

                # ==================================
                # STEP 8: REFLECTION
                # ==================================

                if tool_name == "search_papers":

                    search_result = observation.get(
                        "result",
                        {"papers": []}
                    )

                    reflection_result = (
                        self.reflection.review_search_results(
                            search_result
                        )
                    )

                    if tool_success:
                        papers.extend(
                            search_result.get("papers", [])
                        )

                elif tool_name == "math":

                    math_result = observation.get(
                        "result",
                        {
                            "success": False,
                            "error": observation.get(
                                "error",
                                "Math execution failed."
                            )
                        }
                    )

                    reflection_result = (
                        self.reflection.review_math_result(
                            math_result
                        )
                    )

                    calculation = math_result

                else:

                    reflection_result = {
                        "passed": False,
                        "issues": [
                            f"Unknown or unsupported tool: {tool_name}"
                        ],
                        "message": (
                            f"Tool validation failed for: {tool_name}"
                        )
                    }

                # ==================================
                # STEP 9: SEARCH RECOVERY
                # ==================================

                if reflection_result and not (
                    tool_name == "search_papers"
                    and (
                        not tool_success
                        or not reflection_result.get("passed", False)
                    )
                ):
                    reflections.append(reflection_result)

                if (
                    tool_name == "search_papers"
                    and (
                        not tool_success
                        or (
                            reflection_result
                            and not reflection_result.get("passed", False)
                        )
                    )
                ):

                    recovery = self.recovery.recover_search(
                        original_query=arguments.get(
                            "query", user_task
                        ),
                        issues=(
                            reflection_result.get("issues", [])
                            if reflection_result
                            else [
                                observation.get(
                                    "error", "Search failed."
                                )
                            ]
                        ),
                        attempt=retries_used
                    )

                    recovery_message = recovery.get(
                        "message",
                        "Search recovery was attempted."
                    )

                    if (
                        recovery.get("retry", False)
                        and tool_call_count < self.max_tool_calls
                    ):

                        retries_used += 1

                        retry_query = recovery.get(
                            "query",
                            arguments.get("query", user_task)
                        )

                        activity_log.append({
                            "step": step,
                            "type": "Recovery",
                            "message": recovery_message
                        })

                        step += 1

                        activity_log.append({
                            "step": step,
                            "type": "Action",
                            "message": (
                                f"Retrying search with: {retry_query}"
                            )
                        })

                        step += 1

                        retry_observation = self.registry.execute(
                            "search_papers",
                            query=retry_query,
                            limit=arguments.get(
                                "limit", default_limit
                            )
                        )

                        tool_call_count += 1

                        retry_success = retry_observation.get(
                            "success", False
                        )

                        retry_result = retry_observation.get(
                            "result",
                            {"papers": []}
                        )

                        retry_reflection = (
                            self.reflection.review_search_results(
                                retry_result
                            )
                        )

                        if (
                            retry_success
                            and retry_reflection.get("passed", False)
                        ):

                            papers.extend(
                                retry_result.get("papers", [])
                            )

                        reflections.append(retry_reflection)

                        # Use retry as the final search observation.
                        observation = retry_observation
                        tool_success = retry_success
                        reflection_result = retry_reflection

                    else:

                        if reflection_result:
                            reflections.append(reflection_result)

                        activity_log.append({
                            "step": step,
                            "type": "Recovery",
                            "message": recovery_message
                        })

                        step += 1

                # Record this tool to prevent duplicate execution.
                completed_tools.add(tool_name)

                # ==================================
                # STEP 10: OBSERVATION
                # ==================================

                observation_payload = {
                    "tool_name": tool_name,
                    "success": tool_success,
                    "observation": observation,
                    "reflection": reflection_result,
                    "recovery": recovery_message
                }

                tool_results.append(observation_payload)

                activity_log.append({
                    "step": step,
                    "type": "Observation",
                    "message": json.dumps(
                        observation_payload,
                        ensure_ascii=False,
                        default=str
                    )
                })

                step += 1

                if reflection_result:

                    activity_log.append({
                        "step": step,
                        "type": "Reflection",
                        "message": reflection_result.get(
                            "message",
                            "Reflection completed."
                        )
                    })

                    step += 1

                # Feed the actual observation back to Granite.
                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(
                        observation_payload,
                        ensure_ascii=False,
                        default=str
                    )
                })

        # ==========================================
        # STEP 11: GROUNDED FINAL ANSWER FALLBACK
        # ==========================================

        if not final_answer:

            answer_parts = []

            if papers:
                answer_parts.append(
                    f"Research search retrieved {len(papers)} "
                    f"academic papers."
                )

            if calculation and calculation.get("success", False):
                answer_parts.append(
                    f"Calculation: {calculation.get('expression')} = "
                    f"{calculation.get('answer')}."
                )

            if answer_parts:
                final_answer = " ".join(answer_parts)

                activity_log.append({
                    "step": step,
                    "type": "Final Answer",
                    "message": final_answer
                })

                step += 1

        # ==========================================
        # STEP 12: SOURCE VALIDATION
        # ==========================================

        unique_papers = []
        seen_papers = set()

        for paper in papers:

            paper_key = (
                paper.get("openalex_id")
                or paper.get("title", "").strip().lower()
            )

            if paper_key and paper_key not in seen_papers:
                seen_papers.add(paper_key)
                unique_papers.append(paper)

        papers = unique_papers

        validation_result = None

        if papers:

            validation_result = self.validator.validate_sources(
                papers
            )

            activity_log.append({
                "step": step,
                "type": "Validation",
                "message": (
                    f"Valid sources: "
                    f"{validation_result['valid_count']}; "
                    f"Incomplete sources: "
                    f"{validation_result['invalid_count']}."
                )
            })

            step += 1

        # ==========================================
        # STEP 13: COMBINE REFLECTION RESULTS
        # ==========================================

        if reflections:

            all_issues = []

            for reflection in reflections:
                all_issues.extend(
                    reflection.get("issues", [])
                )

            all_passed = all(
                item.get("passed", False)
                for item in reflections
            )

            reflection_summary = {
                "passed": all_passed,
                "issues": all_issues,
                "message": (
                    "All tool results passed reflection checks."
                    if all_passed
                    else "One or more tool results need attention."
                )
            }

        else:

            reflection_summary = {
                "passed": False,
                "issues": [
                    "No tool was successfully reviewed."
                ],
                "message": "No tool reflection was completed."
            }

        # ==========================================
        # STEP 14: FINAL RESULT
        # ==========================================

        result = {
            "papers": papers,
            "calculation": calculation,
            "answer": final_answer,
            "tool_results": tool_results
        }

        successful_tool = any(
            item.get("success", False)
            for item in tool_results
        )

        final_success = bool(
            final_answer
            and successful_tool
            and reflection_summary["passed"]
        )

        if not final_answer:

            activity_log.append({
                "step": step,
                "type": "Stop",
                "message": (
                    "Agent stopped without a final answer. "
                    "Maximum iterations or tool-call limit may have "
                    "been reached."
                )
            })

        return {
            "success": final_success,
            "activity": activity_log,
            "result": result,
            "reflection": reflection_summary,
            "validation": validation_result,
            "retries": retries_used
        }
