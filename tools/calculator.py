import operator
import ast
import math

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
MAX_FACTORIAL = 1000       # factorial(n) above this is refused (it gets very slow)
MAX_POWER_DIGITS = 10000   # integer powers whose result would have more digits than this are refused


def _sin_degrees(x):
    return math.sin(math.radians(x))


def _cos_degrees(x):
    return math.cos(math.radians(x))


def _tan_degrees(x):
    return math.tan(math.radians(x))


def _capped_factorial(n):
    if n > MAX_FACTORIAL:
        raise ValueError(f"factorial is limited to n <= {MAX_FACTORIAL}.")
    return math.factorial(n)


def _check_power(base, exponent):
    """Refuses integer powers whose result would be enormous (e.g. 9 ** 9 ** 9), so they can't freeze the server."""
    if isinstance(base, int) and isinstance(exponent, int) and abs(base) > 1:
        estimated_digits = abs(exponent) * math.log10(abs(base))
        if estimated_digits > MAX_POWER_DIGITS:
            raise ValueError(f"Result would have about {estimated_digits:.0f} digits; the limit is {MAX_POWER_DIGITS}.")


# Explicit whitelist: only these names can be called. Trig functions take degrees.
FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "floor": math.floor,
    "ceil": math.ceil,
    "min": min,
    "max": max,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "sin": _sin_degrees,
    "cos": _cos_degrees,
    "tan": _tan_degrees,
    "factorial": _capped_factorial,
}
CONSTANTS = {name: getattr(math, name) for name in dir(math) if isinstance(getattr(math, name), (int, float))}

UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):  # <number>
        return node.value
    elif isinstance(node, ast.BinOp):  # <left> <operator> <right>
        left = _eval(node.left)
        right = _eval(node.right)
        if isinstance(node.op, ast.Pow):
            _check_power(left, right)
        op_func = OPERATORS.get(type(node.op))
        if op_func is None:
            raise ValueError(f"Operator '{type(node.op).__name__}' is not supported. Supported: + - * / // % **")
        return op_func(left, right)
    elif isinstance(node, ast.UnaryOp):  # <operator> <operand> e.g., -1
        op_func = UNARY_OPERATORS.get(type(node.op))
        if op_func is None:
            raise ValueError(f"Unary operator '{type(node.op).__name__}' is not supported. Supported: unary + and -")
        return op_func(_eval(node.operand))
    elif isinstance(node, ast.Call):  # function call
        if not isinstance(node.func, ast.Name):

            raise ValueError("Only plain function calls like sqrt(16) are supported.")
        if node.keywords:
            raise ValueError("Keyword arguments are not supported; pass arguments by position.")
        func = FUNCTIONS.get(node.func.id)
        if func is None:
            raise ValueError(f"Function '{node.func.id}' is not supported.")
        args = [_eval(arg) for arg in node.args]
        return func(*args)
    elif isinstance(node, ast.Name):  # constant
        const = CONSTANTS.get(node.id)
        if const is None:
            raise ValueError(f"Constant '{node.id}' is not supported.")
        return const
    else:
        raise TypeError(f"Unsupported type: {type(node)}")

def calculate(expression: str) -> str:
        """
        Evaluates a mathematical expression and returns the result as a string.
        Supports basic arithmetic operations, mathematical functions, and constants.

        Args:
            expression: A string containing the mathematical expression to evaluate.
        """
        try:
            # Parse the expression into an AST and evaluate it.
            node = ast.parse(expression, mode='eval').body
            result = _eval(node)
            return f"{result:.10g}"
        except Exception as e:
            return f"Error: {e}"