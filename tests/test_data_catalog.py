from pathlib import Path

from mode_similarity.catalog import load_catalog_json


def test_data_catalog_loads_and_is_reasonable_size():
    p = Path(__file__).resolve().parents[1] / "data" / "modes_v1.json"
    cat = load_catalog_json(p)
    assert len(cat.modes) >= 200


def test_data_catalog_step_sums_are_12():
    p = Path(__file__).resolve().parents[1] / "data" / "modes_v1.json"
    cat = load_catalog_json(p)
    assert all(sum(m.step_pattern) == 12 for m in cat.modes)


