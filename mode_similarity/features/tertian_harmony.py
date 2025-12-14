from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterable, List, Sequence, Tuple


TriadQuality = str
SeventhQuality = str


@dataclass(frozen=True, slots=True)
class HarmonyInventory:
    triads: Dict[TriadQuality, int]
    sevenths: Dict[SeventhQuality, int]


@dataclass(frozen=True, slots=True)
class TertianHarmonyDetails:
    triad_intersection: int
    triad_union: int
    seventh_intersection: int
    seventh_union: int


def _quality_from_intervals(intervals: FrozenSet[int]) -> str:
    # intervals relative to root with root=0 included
    if intervals == frozenset({0, 4, 7}):
        return "maj"
    if intervals == frozenset({0, 3, 7}):
        return "min"
    if intervals == frozenset({0, 3, 6}):
        return "dim"
    if intervals == frozenset({0, 4, 8}):
        return "aug"
    return "other"


def _seventh_quality_from_intervals(intervals: FrozenSet[int]) -> str:
    if intervals == frozenset({0, 4, 7, 11}):
        return "Maj7"
    if intervals == frozenset({0, 4, 7, 10}):
        return "dom7"
    if intervals == frozenset({0, 3, 7, 10}):
        return "min7"
    if intervals == frozenset({0, 3, 6, 10}):
        return "half-dim7"
    if intervals == frozenset({0, 3, 6, 9}):
        return "dim7"
    if intervals == frozenset({0, 3, 7, 11}):
        return "minMaj7"
    return "other"


def _stacked_thirds(scale_pcs: Sequence[int], degree: int, size: int) -> Tuple[int, ...]:
    n = len(scale_pcs)
    idxs = [(degree + 2 * k) % n for k in range(size)]
    return tuple(int(scale_pcs[i]) % 12 for i in idxs)


def _interval_set_from_root(chord_pcs: Sequence[int]) -> FrozenSet[int]:
    root = int(chord_pcs[0]) % 12
    return frozenset(((int(p) - root) % 12) for p in chord_pcs)


def harmony_inventory(scale_pcs: Sequence[int]) -> HarmonyInventory:
    triads: Dict[TriadQuality, int] = {}
    sevenths: Dict[SeventhQuality, int] = {}
    n = len(scale_pcs)
    for degree in range(n):
        tri = _stacked_thirds(scale_pcs, degree, 3)
        tri_q = _quality_from_intervals(_interval_set_from_root(tri))
        triads[tri_q] = triads.get(tri_q, 0) + 1

        sev = _stacked_thirds(scale_pcs, degree, 4)
        sev_q = _seventh_quality_from_intervals(_interval_set_from_root(sev))
        sevenths[sev_q] = sevenths.get(sev_q, 0) + 1
    return HarmonyInventory(triads=triads, sevenths=sevenths)


def _multiset_jaccard(a: Dict[str, int], b: Dict[str, int]) -> Tuple[float, int, int]:
    keys = set(a) | set(b)
    inter = sum(min(a.get(k, 0), b.get(k, 0)) for k in keys)
    union = sum(max(a.get(k, 0), b.get(k, 0)) for k in keys)
    return (inter / union if union else 1.0), inter, union


def tertian_harmony_similarity(scale_a: Sequence[int], scale_b: Sequence[int]) -> tuple[float, TertianHarmonyDetails]:
    inv_a = harmony_inventory(scale_a)
    inv_b = harmony_inventory(scale_b)

    tri_sim, tri_i, tri_u = _multiset_jaccard(inv_a.triads, inv_b.triads)
    sev_sim, sev_i, sev_u = _multiset_jaccard(inv_a.sevenths, inv_b.sevenths)

    # blend triads and sevenths equally for now
    sim = 0.5 * tri_sim + 0.5 * sev_sim
    return sim, TertianHarmonyDetails(
        triad_intersection=tri_i,
        triad_union=tri_u,
        seventh_intersection=sev_i,
        seventh_union=sev_u,
    )


