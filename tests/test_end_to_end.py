from pathlib import Path

from mode_similarity.catalog import load_catalog_json
from mode_similarity.scoring import neighbors, score


def test_end_to_end_neighbors_returns_breakdowns():
    cat_path = Path(__file__).resolve().parents[1] / "data" / "modes_v1.json"
    cat = load_catalog_json(cat_path)
    by = cat.by_name()

    q = by["ionian"]
    nn = neighbors(q, cat.modes, k=5)
    assert len(nn) == 5
    assert all(0.0 <= b.total <= 1.0 for b in nn)
    assert all("pitch_overlap" in b.components for b in nn)


def test_end_to_end_score_is_symmetric_in_total():
    cat_path = Path(__file__).resolve().parents[1] / "data" / "modes_v1.json"
    cat = load_catalog_json(cat_path)
    by = cat.by_name()
    a = by["ionian"]
    b = by["dorian"]
    s1 = score(a, b).total
    s2 = score(b, a).total
    assert s1 == s2


