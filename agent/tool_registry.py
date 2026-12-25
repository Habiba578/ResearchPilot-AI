
from tools.paper_search import search_papers
from tools.math_tool import safe_math


class ToolRegistry:

    def __init__(self):

        self.tools = {
            "search_papers": search_papers,
            "math": safe_math
        }

    def execute(self, tool_name, **kwargs):

        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found."
            }

        try:

            result = self.tools[tool_name](**kwargs)

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "error": "Tool returned an invalid response."
                }

            if not result.get("success", False):
                return {
                    "success": False,
                    "error": result.get(
                        "error",
                        "Tool execution failed."
                    ),
                    "result": result
                }

            return {
                "success": True,
                "result": result
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def list_tools(self):
        return list(self.tools.keys())
