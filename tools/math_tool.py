
import ast
import math
import operator


# Only these mathematical operations are allowed
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_math(expression):
    """Safely evaluate a basic mathematical expression."""

    if not isinstance(expression, str) or len(expression) > 100:
        return {"success": False, "error": "Invalid expression."}

    try:
        tree = ast.parse(expression, mode="eval")

        def calculate(node):
            if isinstance(node, ast.Expression):
                return calculate(node.body)

            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            if isinstance(node, ast.BinOp):
                operation = OPERATORS.get(type(node.op))
                if operation is None:
                    raise ValueError("Unsupported operation.")

                left = calculate(node.left)
                right = calculate(node.right)

                if isinstance(node.op, ast.Pow) and abs(right) > 10:
                    raise ValueError("Exponent is too large.")

                result = operation(left, right)

                if isinstance(result, (int, float)):
                    if abs(result) > 1e100:
                        raise ValueError("Result is too large.")
                    if isinstance(result, float) and not math.isfinite(result):
                        raise ValueError("Result is not finite.")

                return result

            if isinstance(node, ast.UnaryOp):
                operation = OPERATORS.get(type(node.op))
                if operation is None:
                    raise ValueError("Unsupported operation.")
                return operation(calculate(node.operand))

            raise ValueError("Invalid mathematical expression.")

        answer = calculate(tree)

        return {
            "success": True,
            "expression": expression,
            "answer": answer
        }

    except (ValueError, TypeError, ZeroDivisionError, OverflowError, SyntaxError) as error:
        return {
            "success": False,
            "error": str(error)
        }
