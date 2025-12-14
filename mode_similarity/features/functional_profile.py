from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import FrozenSet, Sequence, Tuple


@dataclass(frozen=True, slots=True)
class FunctionalProfileDetails:
    dot: float
    norm_a: float
    norm_b: float


def functional_profile_vector(pcset: FrozenSet[int]) -> Tuple[float, ...]:
    """
    Deterministic, style-agnostic heuristic profile over pcs 0..11.

    This is intentionally transparent and editable later. For now we encode:
    - stability (tonic triad membership)
    - consonance to tonic (simple interval classes)
    - tendency toward tonic (semitone adjacency)
    - dominant support (V / V7 membership)

    Returned vector is length 12, values in [0..1].
    """
    tonic_triad = {0, 4, 7}
    dominant_set = {7, 11, 2, 5}  # V7 pcs relative to tonic
    consonant_ics = {0, 3, 4, 5, 7, 8, 9}  # incl. octave(0) and 3rds/4ths/5ths/6ths

    v = [0.0] * 12
    for pc in range(12):
        if pc not in pcset:
            v[pc] = 0.0
            continue

        ic_to_tonic = min(pc, 12 - pc)

        stability = 1.0 if pc in tonic_triad else (0.6 if ic_to_tonic in consonant_ics else 0.3)
        tendency = 1.0 if pc in (1, 11) else (0.5 if pc in (6, 7) else 0.0)
        dom_support = 1.0 if pc in dominant_set else 0.0

        # collapse to single per-pc value (transparent weights)
        val = 0.55 * stability + 0.30 * tendency + 0.15 * dom_support
        v[pc] = max(0.0, min(1.0, val))
    return tuple(v)


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> tuple[float, FunctionalProfileDetails]:
    if len(a) != len(b):
        raise ValueError("Vectors must have same length")
    dot = float(sum(float(x) * float(y) for x, y in zip(a, b)))
    na = sqrt(float(sum(float(x) * float(x) for x in a)))
    nb = sqrt(float(sum(float(y) * float(y) * 1.0 for y in b)))
    if na == 0.0 and nb == 0.0:
        return 1.0, FunctionalProfileDetails(dot=0.0, norm_a=0.0, norm_b=0.0)
    if na == 0.0 or nb == 0.0:
        return 0.0, FunctionalProfileDetails(dot=dot, norm_a=na, norm_b=nb)
    return dot / (na * nb), FunctionalProfileDetails(dot=dot, norm_a=na, norm_b=nb)


def functional_profile_similarity(a_pcset: FrozenSet[int], b_pcset: FrozenSet[int]) -> tuple[float, FunctionalProfileDetails]:
    va = functional_profile_vector(a_pcset)
    vb = functional_profile_vector(b_pcset)
    return cosine_similarity(va, vb)


