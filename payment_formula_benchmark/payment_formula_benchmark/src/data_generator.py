from __future__ import annotations

import random
from typing import Dict, List

Row = Dict[str, float]


def generate_rows(count: int, seed: int = 42) -> List[Row]:
    """Generate demo rows like data_t with fields a,b,c,d."""
    random.seed(seed)
    rows: List[Row] = []
    for _ in range(count):
        rows.append({
            "a": random.uniform(1, 100),
            "b": random.uniform(1, 100),
            "c": random.uniform(1, 100),
            "d": random.uniform(1, 100),
        })
    return rows
