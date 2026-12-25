
import ast
import re


class TaskPlanner:

    def is_math_expression(self, expression):
        """Check whether the input is a safe arithmetic expression."""

        if not expression or len(expression) > 100:
            return False

        allowed_nodes = (
            ast.Expression,
            ast.Constant,
            ast.BinOp,
            ast.UnaryOp,
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.FloorDiv,
            ast.Mod,
            ast.Pow,
            ast.UAdd,
            ast.USub
        )

        try:
            tree = ast.parse(expression, mode="eval")

            for node in ast.walk(tree):
                if not isinstance(node, allowed_nodes):
                    return False

                if isinstance(node, ast.Constant):
                    if type(node.value) not in (int, float):
                        return False

            return isinstance(
                tree.body,
                (ast.Constant, ast.BinOp, ast.UnaryOp)
            )

        except (SyntaxError, ValueError):
            return False

    def extract_math_expression(self, user_task):
        """Extract an arithmetic expression from natural language."""

        patterns = [
            r'\bcalculate\s+(.+?)\s*$',
            r'\bcompute\s+(.+?)\s*$',
            r'\bsolve\s+(.+?)\s*$'
        ]

        for pattern in patterns:
            match = re.search(
                pattern,
                user_task,
                flags=re.IGNORECASE
            )

            if match:
                candidate = match.group(1).strip().rstrip(" .?!")

                if self.is_math_expression(candidate):
                    return candidate

        return None

    def plan_all(self, user_task):
        """Return every tool action required by the task."""

        query = user_task.strip()
        # Handle direct mathematical expressions
        if self.is_math_expression(query):
            return [{
                "action": "math",
                "parameters": {
                    "expression": query
                },
                "reason": "A mathematical calculation is required."
            }]

        if not query:
            return []

        actions = []

        math_expression = self.extract_math_expression(query)

        # Identify whether academic research is required.
        research_required = bool(
            re.search(
                r'\b(papers?|research|literature|studies|articles?)\b',
                query,
                flags=re.IGNORECASE
            )
        )

        # Add research action.
        if research_required:
            research_query = re.sub(
                r'\s+and\s+(calculate|compute|solve)\s+.+$',
                '',
                query,
                flags=re.IGNORECASE
            ).strip()

            research_query = re.sub(
                r'^(find|search\s+for|search)\s+'
                r'(academic\s+)?papers?\s+(about|on)\s+',
                '',
                research_query,
                flags=re.IGNORECASE
            ).strip()

            if research_query:
                actions.append({
                    "action": "search_papers",
                    "parameters": {
                        "query": research_query,
                        "limit": 5
                    },
                    "reason": "Academic papers are required."
                })

        # Add math action independently.
        if math_expression:
            actions.append({
                "action": "math",
                "parameters": {
                    "expression": math_expression
                },
                "reason": "A mathematical calculation is required."
            })

        # Preserve normal single-topic search behavior.
        if not actions:
            actions.append({
                "action": "search_papers",
                "parameters": {
                    "query": query,
                    "limit": 5
                },
                "reason": "Academic papers are needed."
            })

        return actions

    def plan(self, user_task):
        """Maintain compatibility with existing single-action callers."""

        actions = self.plan_all(user_task)

        if not actions:
            return {
                "action": "finish",
                "parameters": {},
                "reason": "No task was provided."
            }

        return actions[0]
