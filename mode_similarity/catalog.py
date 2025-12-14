from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from .model import Mode


class CatalogError(ValueError):
    pass


def _validate_step_pattern(step_pattern: Sequence[Any], *, ctx: str) -> Tuple[int, ...]:
    if not isinstance(step_pattern, (list, tuple)):
        raise CatalogError(f"{ctx}: step_pattern must be a list of ints")
    steps: List[int] = []
    for s in step_pattern:
        if not isinstance(s, int):
            raise CatalogError(f"{ctx}: step_pattern values must be ints")
        if s <= 0 or s > 12:
            raise CatalogError(f"{ctx}: invalid step {s}; expected 1..12")
        steps.append(int(s))
    if sum(steps) != 12:
        raise CatalogError(f"{ctx}: step_pattern must sum to 12; got {sum(steps)}")
    return tuple(steps)


def _validate_str_list(value: Any, *, ctx: str, field: str) -> Tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise CatalogError(f"{ctx}: {field} must be a list of strings")
    out: List[str] = []
    for v in value:
        if not isinstance(v, str) or not v.strip():
            raise CatalogError(f"{ctx}: {field} entries must be non-empty strings")
        out.append(v.strip())
    return tuple(out)


def mode_from_dict(d: Mapping[str, Any], *, ctx: str) -> Mode:
    name = d.get("name")
    if not isinstance(name, str) or not name.strip():
        raise CatalogError(f"{ctx}: name must be a non-empty string")
    step_pattern = _validate_step_pattern(d.get("step_pattern"), ctx=ctx)
    aliases = _validate_str_list(d.get("aliases"), ctx=ctx, field="aliases")
    tags = _validate_str_list(d.get("tags"), ctx=ctx, field="tags")
    return Mode(name=name.strip(), step_pattern=step_pattern, aliases=aliases, tags=tags)


@dataclass(frozen=True, slots=True)
class ModeCatalog:
    modes: Tuple[Mode, ...]

    def by_name(self) -> Dict[str, Mode]:
        out: Dict[str, Mode] = {}
        for m in self.modes:
            out[m.name.casefold()] = m
            for a in m.aliases:
                out[a.casefold()] = m
        return out


def load_catalog_json(path: Path) -> ModeCatalog:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # pragma: no cover
        raise CatalogError(f"Failed to read catalog {path}: {e}") from e

    if not isinstance(raw, dict):
        raise CatalogError(f"{path}: catalog must be an object")
    modes_raw = raw.get("modes")
    if not isinstance(modes_raw, list):
        raise CatalogError(f"{path}: catalog must contain 'modes' list")

    modes: List[Mode] = []
    seen: Dict[str, str] = {}
    for i, md in enumerate(modes_raw):
        if not isinstance(md, dict):
            raise CatalogError(f"{path}: modes[{i}] must be an object")
        mode = mode_from_dict(md, ctx=f"{path}:modes[{i}]")
        # uniqueness by casefold name (aliases may collide intentionally, but not names)
        key = mode.name.casefold()
        if key in seen:
            raise CatalogError(f"{path}: duplicate mode name {mode.name!r} (also {seen[key]})")
        seen[key] = f"modes[{i}]"
        modes.append(mode)

    return ModeCatalog(modes=tuple(modes))


def load_catalog(paths: Iterable[Path]) -> ModeCatalog:
    merged: List[Mode] = []
    seen_names: Dict[str, Mode] = {}
    for p in paths:
        cat = load_catalog_json(p)
        for m in cat.modes:
            key = m.name.casefold()
            if key in seen_names:
                raise CatalogError(f"Duplicate mode name across catalogs: {m.name!r}")
            seen_names[key] = m
            merged.append(m)
    return ModeCatalog(modes=tuple(merged))


def default_catalog_path() -> Path:
    """
    Best-effort default catalog resolution.

    - In editable/dev use: <repo>/data/modes_v1.json
    - In installed package use: packaged resource fallback (if present)
    """
    # Dev: repo-relative from current working directory (common when running in project root)
    cwd_guess = Path.cwd() / "data" / "modes_v1.json"
    if cwd_guess.exists():
        return cwd_guess

    # Dev-ish: repo-relative from module file when running from a checkout without install
    repo_guess = Path(__file__).resolve().parents[1] / "data" / "modes_v1.json"
    if repo_guess.exists():
        return repo_guess

    # Fallback: if we later ship catalog as a package resource
    try:
        with resources.as_file(resources.files("mode_similarity").joinpath("data/modes_v1.json")) as p:
            return Path(p)
    except Exception as e:  # pragma: no cover
        raise CatalogError("Default catalog not found; provide an explicit path") from e


def load_default_catalog() -> ModeCatalog:
    return load_catalog_json(default_catalog_path())


