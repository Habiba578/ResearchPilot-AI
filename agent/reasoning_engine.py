
class ReasoningEngine:
    """
    Creates a short, structured explanation of the agent's plan.
    This module does not execute tools or change the agent workflow.
    """

    def explain_plan(self, plan):

        if not isinstance(plan, dict):
            raise TypeError("plan must be a dictionary")

        action = plan.get("action", "unknown")
        reason = plan.get("reason", "No reason provided.")
        parameters = plan.get("parameters", {})

        if action == "math":
            next_step = "Execute the math tool."
        elif action == "search_papers":
            next_step = "Search academic papers using OpenAlex."
        elif action == "finish":
            next_step = "Stop because no task was provided."
        else:
            next_step = "No supported action is available."

        return {
            "action": action,
            "reason": reason,
            "parameters": parameters,
            "next_step": next_step,
            "steps": [
                "Understand the user's task.",
                f"Select action: {action}.",
                next_step
            ]
        }
