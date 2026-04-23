from __future__ import annotations

import ast
import math
import re
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List

import sympy as sp

Row = Dict[str, float]

ALLOWED_FUNCTIONS: Dict[str, Callable[..., float]] = {
    "sqrt": math.sqrt,
    "log": math.log,
    "abs": abs,
    "min": min,
    "max": max,
    "round": round,
    # Formula language uses if(condition, trueValue, falseValue).
    # Python cannot call a function named if, so we rewrite it to iff.
    "iff": lambda condition, true_value, false_value: true_value if condition else false_value,
}

ALLOWED_NAMES = {"a", "b", "c", "d"}
ALLOWED_AST_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Constant, ast.Name, ast.Load,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd,
    ast.Call, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.BoolOp, ast.And, ast.Or,
)


def normalize_formula(formula: str) -> str:
    """Normalize business formula syntax to Python-compatible syntax."""
    normalized = formula.strip()
    normalized = normalized.replace("^", "**")
    normalized = re.sub(r"\bif\s*\(", "iff(", normalized)
    return normalized


def validate_ast(tree: ast.AST) -> None:
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_AST_NODES):
            raise ValueError(f"Unsupported expression element: {type(node).__name__}")

        if isinstance(node, ast.Name):
            if node.id not in ALLOWED_NAMES and node.id not in ALLOWED_FUNCTIONS:
                raise ValueError(f"Unsupported variable/function: {node.id}")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in ALLOWED_FUNCTIONS:
                raise ValueError("Only allowed math functions can be called")


class FormulaEngine(ABC):
    name: str

    @abstractmethod
    def prepare(self, formula: str) -> Any:
        pass

    @abstractmethod
    def evaluate_prepared(self, prepared: Any, row: Row) -> float:
        pass

    def evaluate_many(self, formula: str, rows: List[Row]) -> float:
        prepared = self.prepare(formula)
        total = 0.0
        for row in rows:
            total += float(self.evaluate_prepared(prepared, row))
        return total


class SafeAstInterpreterEngine(FormulaEngine):
    """Interprets a restricted Python AST manually. Safest, but usually slowest."""
    name = "01_safe_ast_interpreter"

    def prepare(self, formula: str) -> ast.AST:
        tree = ast.parse(normalize_formula(formula), mode="eval")
        validate_ast(tree)
        return tree.body

    def evaluate_prepared(self, prepared: ast.AST, row: Row) -> float:
        return self._eval(prepared, row)

    def _eval(self, node: ast.AST, row: Row):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Num):
            return node.n
        if isinstance(node, ast.Name):
            if node.id in row:
                return row[node.id]
            return ALLOWED_FUNCTIONS[node.id]
        if isinstance(node, ast.BinOp):
            left = self._eval(node.left, row)
            right = self._eval(node.right, row)
            if isinstance(node.op, ast.Add): return left + right
            if isinstance(node.op, ast.Sub): return left - right
            if isinstance(node.op, ast.Mult): return left * right
            if isinstance(node.op, ast.Div): return left / right
            if isinstance(node.op, ast.Pow): return left ** right
            if isinstance(node.op, ast.Mod): return left % right
        if isinstance(node, ast.UnaryOp):
            value = self._eval(node.operand, row)
            if isinstance(node.op, ast.USub): return -value
            if isinstance(node.op, ast.UAdd): return +value
        if isinstance(node, ast.Compare):
            left = self._eval(node.left, row)
            for op, comparator in zip(node.ops, node.comparators):
                right = self._eval(comparator, row)
                ok = (
                    isinstance(op, ast.Eq) and left == right or
                    isinstance(op, ast.NotEq) and left != right or
                    isinstance(op, ast.Lt) and left < right or
                    isinstance(op, ast.LtE) and left <= right or
                    isinstance(op, ast.Gt) and left > right or
                    isinstance(op, ast.GtE) and left >= right
                )
                if not ok:
                    return False
                left = right
            return True
        if isinstance(node, ast.BoolOp):
            values = [bool(self._eval(v, row)) for v in node.values]
            if isinstance(node.op, ast.And): return all(values)
            if isinstance(node.op, ast.Or): return any(values)
        if isinstance(node, ast.Call):
            fn = ALLOWED_FUNCTIONS[node.func.id]
            args = [self._eval(arg, row) for arg in node.args]
            return fn(*args)
        raise ValueError(f"Unsupported node: {type(node).__name__}")


class CompiledSafeEvalEngine(FormulaEngine):
    """Validates the AST once and runs compiled bytecode. Fast and flexible."""
    name = "02_compiled_safe_eval"

    def prepare(self, formula: str):
        tree = ast.parse(normalize_formula(formula), mode="eval")
        validate_ast(tree)
        return compile(tree, filename="<formula>", mode="eval")

    def evaluate_prepared(self, prepared: Any, row: Row) -> float:
        scope = dict(ALLOWED_FUNCTIONS)
        scope.update(row)
        return eval(prepared, {"__builtins__": {}}, scope)


class SympyLambdifyEngine(FormulaEngine):
    """Uses Sympy parsing and lambdify. Good for mathematical formulas."""
    name = "03_sympy_lambdify"

    def prepare(self, formula: str):
        # Sympy cannot parse Python keyword if, so this engine supports formulas without if().
        normalized = normalize_formula(formula)
        if "iff(" in normalized:
            raise ValueError("Sympy engine in this demo skips if() formulas")
        a, b, c, d = sp.symbols("a b c d")
        expr = sp.sympify(normalized, locals={"sqrt": sp.sqrt, "log": sp.log, "abs": sp.Abs})
        return sp.lambdify((a, b, c, d), expr, modules="math")

    def evaluate_prepared(self, prepared: Any, row: Row) -> float:
        return prepared(row["a"], row["b"], row["c"], row["d"])
