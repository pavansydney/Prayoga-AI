"""Interpret bounded, numeric-only arithmetic. Never evaluate or compile model code."""

import ast
import re
from fractions import Fraction
from math import isqrt


def compute(expression: str, givens: list[float]) -> Fraction:
    if not 1 <= len(expression) <= 160 or not re.fullmatch(r"[0-9 +*/().a-z-]+", expression):
        raise ValueError("invalid arithmetic")
    try:
        root = ast.parse(expression.strip(), mode="eval")
    except (SyntaxError, RecursionError):
        raise ValueError("invalid arithmetic") from None
    if sum(1 for _ in ast.walk(root)) > 64:
        raise ValueError("expression too complex")

    used = set()
    inputs = {Fraction(str(value)) for value in givens}
    constants = {1, 2, 3, 4, 5, 6, 7, 10, 12, 24, 30, 60, 100, 360, 365, 1000, 3600}

    def visit(node):
        if isinstance(node, ast.Constant):
            token = ast.get_source_segment(expression.strip(), node)
            if not token or not re.fullmatch(r"\d{1,8}(?:\.\d{1,6})?", token):
                raise ValueError("invalid literal")
            value = Fraction(token)
            if value not in inputs and value not in constants:
                raise ValueError("unstated number: use only story numbers and write p% as p/100")
            used.add(value)
        elif isinstance(node, ast.BinOp):
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                value = a + b
            elif isinstance(node.op, ast.Sub):
                value = a - b
            elif isinstance(node.op, ast.Mult):
                value = a * b
            elif isinstance(node.op, ast.Div) and b:
                value = a / b
            else:
                raise ValueError("invalid operation or zero divisor")
        elif (
            isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords
        ):
            arg = visit(node.args[0])
            if node.func.id == "sqrt" and arg >= 0:
                value = Fraction(isqrt(arg.numerator), isqrt(arg.denominator))
                if value * value != arg:
                    raise ValueError("non-exact square root")
            elif node.func.id == "overs" and isinstance(node.args[0], ast.Constant):
                balls = (arg - int(arg)) * 10
                if balls.denominator != 1 or balls > 5:
                    raise ValueError("invalid cricket notation")
                value = int(arg) + balls / 6
            else:
                raise ValueError("unsupported operation")
        else:
            raise ValueError("unsupported expression")
        if abs(value) > 10**12 or value.denominator > 10**12:
            raise ValueError("arithmetic bounds exceeded")
        return value

    result = visit(root.body)
    if inputs - used or not Fraction(1, 200) <= result < 10**7:
        raise ValueError("unused input or answer outside positive domain")
    return result


def rounded(value: Fraction) -> Fraction:
    """Round once, half up, only after both exact expressions have agreed."""
    return Fraction(int(value * 100 + Fraction(1, 2)), 100)
