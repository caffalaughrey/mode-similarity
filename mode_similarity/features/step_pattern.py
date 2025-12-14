from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple


@dataclass(frozen=True, slots=True)
class StepPatternDetails:
    best_rotation: int | None
    normalized_l1_distance: float
    histogram_similarity: float


def rotations(seq: Sequence[int]) -> Iterable[Tuple[int, ...]]:
    n = len(seq)
    t = tuple(int(x) for x in seq)
    for k in range(n):
        yield t[k:] + t[:k]


def histogram_similarity(a: Sequence[int], b: Sequence[int]) -> float:
    # multiset Jaccard over step sizes
    ca: dict[int, int] = {}
    cb: dict[int, int] = {}
    for x in a:
        ca[int(x)] = ca.get(int(x), 0) + 1
    for x in b:
        cb[int(x)] = cb.get(int(x), 0) + 1
    keys = set(ca) | set(cb)
    inter = sum(min(ca.get(k, 0), cb.get(k, 0)) for k in keys)
    union = sum(max(ca.get(k, 0), cb.get(k, 0)) for k in keys)
    return (inter / union) if union else 1.0


def rotation_invariant_l1_distance(a: Sequence[int], b: Sequence[int]) -> tuple[float, int]:
    if len(a) != len(b):
        raise ValueError("step patterns must have the same length for rotation comparison")
    aa = tuple(int(x) for x in a)
    bb = tuple(int(x) for x in b)

    best = float("inf")
    best_k = 0
    for k, rot in enumerate(rotations(bb)):
        d = sum(abs(x - y) for x, y in zip(aa, rot))
        if d < best:
            best = d
            best_k = k
    return best, best_k


def step_pattern_similarity(a: Sequence[int], b: Sequence[int]) -> tuple[float, StepPatternDetails]:
    hist_sim = histogram_similarity(a, b)
    if len(a) != len(b):
        # Different cardinalities: rotation-alignment doesn't apply.
        # We fall back to a step-size histogram match (composer-intuitive “step inventory”).
        return hist_sim, StepPatternDetails(best_rotation=None, normalized_l1_distance=1.0, histogram_similarity=hist_sim)

    # Primary: rotation-invariant L1 distance normalized to [0..1] similarity
    raw_l1, best_k = rotation_invariant_l1_distance(a, b)
    # worst-case per position: 11 (1 vs 12), but valid steps are positive and sum to 12
    max_l1 = 11 * len(a) if a else 1
    norm_dist = min(1.0, raw_l1 / max_l1)
    sim = 1.0 - norm_dist

    # blend: keep rotation match primary but let histogram soften near-misses
    sim = 0.75 * sim + 0.25 * hist_sim

    return sim, StepPatternDetails(best_rotation=best_k, normalized_l1_distance=norm_dist, histogram_similarity=hist_sim)


