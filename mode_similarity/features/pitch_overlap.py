from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, Optional


@dataclass(frozen=True, slots=True)
class PitchOverlapDetails:
    intersection: int
    union: int
    containment_a_in_b: float
    containment_b_in_a: float


def jaccard_similarity(a: FrozenSet[int], b: FrozenSet[int]) -> tuple[float, PitchOverlapDetails]:
    inter = len(a & b)
    union = len(a | b)
    score = inter / union if union else 1.0
    det = PitchOverlapDetails(
        intersection=inter,
        union=union,
        containment_a_in_b=(inter / len(a) if a else 1.0),
        containment_b_in_a=(inter / len(b) if b else 1.0),
    )
    return score, det


def pitch_overlap_similarity(a: FrozenSet[int], b: FrozenSet[int]) -> tuple[float, Optional[PitchOverlapDetails]]:
    return jaccard_similarity(a, b)


