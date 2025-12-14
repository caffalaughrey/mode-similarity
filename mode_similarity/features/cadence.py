from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, Tuple


@dataclass(frozen=True, slots=True)
class CadenceVector:
    leading_tone: float
    semitone_to_tonic_count: float
    dominant_dyad: float
    dominant_triad: float
    tritone_pairs: float
    v7_like: float


def cadence_vector(pcset: FrozenSet[int], ic_vector: Tuple[int, int, int, int, int, int]) -> CadenceVector:
    pcs = pcset
    leading_tone = 1.0 if 11 in pcs else 0.0
    semitone_to_tonic_count = float(int(1 in pcs) + int(11 in pcs))

    dominant_dyad = 1.0 if (7 in pcs and 2 in pcs) else 0.0
    dominant_triad = 1.0 if (7 in pcs and 11 in pcs and 2 in pcs) else 0.0

    tritone_pairs = float(ic_vector[5])  # IC6 count

    v7_like = 1.0 if (7 in pcs and 11 in pcs and 2 in pcs and 5 in pcs) else 0.0

    return CadenceVector(
        leading_tone=leading_tone,
        semitone_to_tonic_count=semitone_to_tonic_count,
        dominant_dyad=dominant_dyad,
        dominant_triad=dominant_triad,
        tritone_pairs=tritone_pairs,
        v7_like=v7_like,
    )


@dataclass(frozen=True, slots=True)
class CadenceDetails:
    vec_a: CadenceVector
    vec_b: CadenceVector
    normalized_l1_distance: float


def _as_tuple(v: CadenceVector) -> Tuple[float, ...]:
    return (
        v.leading_tone,
        v.semitone_to_tonic_count,
        v.dominant_dyad,
        v.dominant_triad,
        v.tritone_pairs,
        v.v7_like,
    )


def cadence_similarity(a: CadenceVector, b: CadenceVector) -> tuple[float, CadenceDetails]:
    ta = _as_tuple(a)
    tb = _as_tuple(b)

    # Normalize each component:
    # - booleans: max diff 1
    # - semitone_to_tonic_count: max diff 2
    # - tritone_pairs: depends on set size; cap at 12 for stability
    scales = (1.0, 2.0, 1.0, 1.0, 12.0, 1.0)
    l1 = sum(abs(x - y) / s for (x, y, s) in zip(ta, tb, scales))
    norm = l1 / len(scales)
    sim = 1.0 - min(1.0, norm)
    return sim, CadenceDetails(vec_a=a, vec_b=b, normalized_l1_distance=norm)


