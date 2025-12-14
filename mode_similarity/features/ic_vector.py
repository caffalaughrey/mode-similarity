from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import Sequence


@dataclass(frozen=True, slots=True)
class ICVectorDetails:
    dot: float
    norm_a: float
    norm_b: float


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> tuple[float, ICVectorDetails]:
    if len(a) != len(b):
        raise ValueError("Vectors must have same length")
    dot = float(sum(float(x) * float(y) for x, y in zip(a, b)))
    na = sqrt(float(sum(float(x) * float(x) for x in a)))
    nb = sqrt(float(sum(float(y) * float(y) for y in b)))
    if na == 0.0 and nb == 0.0:
        return 1.0, ICVectorDetails(dot=0.0, norm_a=0.0, norm_b=0.0)
    if na == 0.0 or nb == 0.0:
        return 0.0, ICVectorDetails(dot=dot, norm_a=na, norm_b=nb)
    return dot / (na * nb), ICVectorDetails(dot=dot, norm_a=na, norm_b=nb)


def ic_vector_similarity(ic_a: Sequence[int], ic_b: Sequence[int]) -> tuple[float, ICVectorDetails]:
    return cosine_similarity([float(x) for x in ic_a], [float(x) for x in ic_b])


