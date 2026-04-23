from __future__ import annotations

import csv
import statistics
import time
from pathlib import Path
from typing import Dict, List

from src.data_generator import generate_rows
from src.engines import CompiledSafeEvalEngine, FormulaEngine, SafeAstInterpreterEngine, SympyLambdifyEngine

FORMULAS: Dict[str, str] = {
    "simple_add": "a + b",
    "multiply_by_const": "2 * c",
    "subtract": "a - b",
    "divide_const": "d / 4",
    "complex_parentheses": "8 * (a + b)",
    "sqrt_sum_squares": "sqrt(c^2 + d^2)",
    "log_plus_field": "log(b) + c",
    "absolute_diff": "abs(b - d)",
    "condition_a_gt_5": "if(a > 5, b * 2, b / 2)",
    "condition_b_lt_10": "if(b < 10, a + 1, d - 1)",
    "condition_a_eq_c": "if(a == c, 1, 0)",
}

ENGINES: List[FormulaEngine] = [
    SafeAstInterpreterEngine(),
    CompiledSafeEvalEngine(),
    SympyLambdifyEngine(),
]


def benchmark(row_count: int = 50_000, iterations: int = 3, output_path: str = "results/benchmark_results.csv") -> Path:
    rows = generate_rows(row_count)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    result_rows = []

    for formula_name, formula in FORMULAS.items():
        for engine in ENGINES:
            times_ms = []
            checksum = None
            status = "OK"
            error = ""

            for _ in range(iterations):
                try:
                    start = time.perf_counter()
                    checksum = engine.evaluate_many(formula, rows)
                    elapsed_ms = (time.perf_counter() - start) * 1000
                    times_ms.append(elapsed_ms)
                except Exception as ex:
                    status = "SKIPPED" if "skips if()" in str(ex) else "ERROR"
                    error = str(ex)
                    break

            result_rows.append({
                "formula_name": formula_name,
                "formula": formula,
                "engine": engine.name,
                "row_count": row_count,
                "iterations": iterations,
                "status": status,
                "avg_ms": round(statistics.mean(times_ms), 3) if times_ms else "",
                "min_ms": round(min(times_ms), 3) if times_ms else "",
                "max_ms": round(max(times_ms), 3) if times_ms else "",
                "checksum": round(float(checksum), 6) if checksum is not None else "",
                "error": error,
            })

    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(result_rows[0].keys()))
        writer.writeheader()
        writer.writerows(result_rows)

    return output
