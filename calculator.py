import ast
import operator as op
import re

from langchain_core.tools import tool

BINARY_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
}


def evaluate_node(node):
    if isinstance(node, ast.Expression):
        return evaluate_node(node.body)
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        return float(node.value)
    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Only +, -, *, /, and ** operations are supported.")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 12:
            raise ValueError("Exponent is too large.")

        if isinstance(node.op, ast.Div) and right == 0:
            raise ValueError("Division by zero is not allowed.")

        return operation(left, right)

    raise ValueError("Invalid expression.")


def normalize_expression(expression: str) -> str:
    """
    Normalize the expression by removing whitespace, currency symbols,
    thousand separators, and turning 'X%' into '(X/100)'.
    """
    cleaned = expression.replace("₹", "").replace(",", "")
    cleaned = re.sub(r"\s+", "", cleaned)
    cleaned = cleaned.replace("percent", "%").strip().lower()

    percentage_pattern = r"(\d+(?:\.\d+)?)%"
    cleaned = re.sub(percentage_pattern, r"(\1/100)", cleaned)

    cleaned = cleaned.replace("^", "**")

    return cleaned


@tool
def calculator(expression: str) -> str:
    """Calculates the result of a mathematical expression. Supports +, -, *, /, and ** operations."""
    try:
        normalized_expression = normalize_expression(expression)
        parsed_expression = ast.parse(normalized_expression, mode="eval")
        result = evaluate_node(parsed_expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation Error: {str(e)}"
