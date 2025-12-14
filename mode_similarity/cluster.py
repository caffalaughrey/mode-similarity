from __future__ import annotations

import heapq
from dataclasses import dataclass
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

from .model import Mode
from .scoring import score


@dataclass(frozen=True, slots=True)
class ClusterResult:
    clusters: List[List[Mode]]
    # merges: (distance, left_cluster_size, right_cluster_size)
    merges: List[Tuple[float, int, int]]


def _pair_key(a: int, b: int) -> Tuple[int, int]:
    return (a, b) if a < b else (b, a)


def hierarchical_average_linkage(
    modes: Sequence[Mode],
    *,
    weights: Optional[Mapping[str, float]] = None,
    threshold: float = 0.25,
) -> ClusterResult:
    """
    Agglomerative clustering with average linkage on distance = 1 - similarity.

    threshold: stop merging when the best available merge has distance > threshold.
    """
    n = len(modes)
    if n == 0:
        return ClusterResult(clusters=[], merges=[])
    if n == 1:
        return ClusterResult(clusters=[[modes[0]]], merges=[])

    # initial clusters: each item is its own cluster id
    active: Dict[int, bool] = {i: True for i in range(n)}
    size: Dict[int, int] = {i: 1 for i in range(n)}
    members: Dict[int, List[int]] = {i: [i] for i in range(n)}

    # distances between active clusters
    dist: Dict[Tuple[int, int], float] = {}
    heap: List[Tuple[float, int, int]] = []

    for i in range(n):
        for j in range(i + 1, n):
            sim = score(modes[i], modes[j], weights=weights).total
            d = 1.0 - sim
            dist[(i, j)] = d
            heapq.heappush(heap, (d, i, j))

    merges: List[Tuple[float, int, int]] = []
    next_id = n

    while heap:
        d, a, b = heapq.heappop(heap)
        if not (active.get(a) and active.get(b)):
            continue
        if d > threshold:
            break

        # merge a and b into new cluster id
        active[a] = False
        active[b] = False
        active[next_id] = True
        sa, sb = size[a], size[b]
        size[next_id] = sa + sb
        members[next_id] = members[a] + members[b]
        merges.append((d, sa, sb))

        # update distances average-linkage:
        # d((a∪b), x) = (sa*d(a,x) + sb*d(b,x)) / (sa+sb)
        for x in list(active.keys()):
            if not active.get(x) or x == next_id:
                continue
            dax = dist.get(_pair_key(a, x))
            dbx = dist.get(_pair_key(b, x))
            if dax is None or dbx is None:
                continue
            dnx = (sa * dax + sb * dbx) / (sa + sb)
            dist[_pair_key(next_id, x)] = dnx
            heapq.heappush(heap, (dnx, min(next_id, x), max(next_id, x)))

        next_id += 1

    # materialize final clusters
    clusters: List[List[Mode]] = []
    for cid, is_active in active.items():
        if is_active:
            clusters.append([modes[i] for i in members[cid]])

    clusters.sort(key=lambda c: (-len(c), c[0].name.casefold()))
    return ClusterResult(clusters=clusters, merges=merges)


