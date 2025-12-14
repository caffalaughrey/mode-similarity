from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SymmetryDetails:
    order_a: int
    order_b: int
    normalized_abs_diff: float


def symmetry_similarity(order_a: int, order_b: int) -> tuple[float, SymmetryDetails]:
    # order is in [0..11], normalize by 11
    diff = abs(int(order_a) - int(order_b))
    norm = diff / 11.0
    sim = 1.0 - norm
    return sim, SymmetryDetails(order_a=int(order_a), order_b=int(order_b), normalized_abs_diff=norm)


