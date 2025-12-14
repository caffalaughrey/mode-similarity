from pathlib import Path

import pytest

from mode_similarity.catalog import CatalogError, load_catalog_json


def test_catalog_rejects_invalid_steps(tmp_path: Path):
    p = tmp_path / "bad.json"
    p.write_text('{"modes":[{"name":"Bad","step_pattern":[2,2,2]}]}', encoding="utf-8")
    with pytest.raises(CatalogError):
        load_catalog_json(p)


def test_catalog_rejects_duplicate_names(tmp_path: Path):
    p = tmp_path / "dupe.json"
    p.write_text(
        '{"modes":[{"name":"Major","step_pattern":[2,2,1,2,2,2,1]},{"name":"major","step_pattern":[2,2,1,2,2,2,1]}]}',
        encoding="utf-8",
    )
    with pytest.raises(CatalogError):
        load_catalog_json(p)


