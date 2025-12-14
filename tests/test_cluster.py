from mode_similarity.cluster import hierarchical_average_linkage
from mode_similarity.model import Mode


def test_clustering_groups_identical_modes():
    # trivial sanity: duplicates should merge at distance 0
    a = Mode("A", (2, 2, 1, 2, 2, 2, 1))
    b = Mode("B", (2, 2, 1, 2, 2, 2, 1))
    c = Mode("C", (2, 1, 2, 2, 1, 2, 2))  # minor
    res = hierarchical_average_linkage([a, b, c], threshold=0.0)
    # with threshold 0.0, only perfectly identical should merge
    assert any(sorted([m.name for m in cl]) == ["A", "B"] for cl in res.clusters)


