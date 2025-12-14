from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple

from .model import KeyedMode, Mode
from .tonic import format_tonic
from .features.cadence import cadence_similarity, cadence_vector
from .features.functional_profile import functional_profile_similarity
from .features.ic_vector import ic_vector_similarity
from .features.pitch_overlap import pitch_overlap_similarity
from .features.step_pattern import step_pattern_similarity
from .features.symmetry import symmetry_similarity
from .features.tertian_harmony import tertian_harmony_similarity


ComponentName = str


@dataclass(frozen=True, slots=True)
class ComponentScore:
    score: float
    weight: float
    details: Any


@dataclass(frozen=True, slots=True)
class ScoreBreakdown:
    mode_a: str
    mode_b: str
    total: float
    components: Dict[ComponentName, ComponentScore]


DEFAULT_WEIGHTS: Dict[ComponentName, float] = {
    "pitch_overlap": 1.0,
    "step_pattern": 1.0,
    "ic_vector": 1.0,
    "tertian_harmony": 1.0,
    "cadence": 1.0,
    "symmetry": 0.5,  # often better as a weaker “tone hierarchy” knob
    "functional_profile": 1.0,
}


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def score(mode_a: Mode, mode_b: Mode, *, weights: Optional[Mapping[str, float]] = None) -> ScoreBreakdown:
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        for k, v in weights.items():
            w[str(k)] = float(v)

    comps: Dict[str, ComponentScore] = {}

    po, po_det = pitch_overlap_similarity(mode_a.pcset, mode_b.pcset)
    comps["pitch_overlap"] = ComponentScore(score=_clamp01(po), weight=w["pitch_overlap"], details=po_det)

    sp, sp_det = step_pattern_similarity(mode_a.step_pattern, mode_b.step_pattern)
    comps["step_pattern"] = ComponentScore(score=_clamp01(sp), weight=w["step_pattern"], details=sp_det)

    ic, ic_det = ic_vector_similarity(mode_a.ic_vector, mode_b.ic_vector)
    comps["ic_vector"] = ComponentScore(score=_clamp01(ic), weight=w["ic_vector"], details=ic_det)

    th, th_det = tertian_harmony_similarity(mode_a.scale_pcs, mode_b.scale_pcs)
    comps["tertian_harmony"] = ComponentScore(score=_clamp01(th), weight=w["tertian_harmony"], details=th_det)

    ca = cadence_vector(mode_a.pcset, mode_a.ic_vector)
    cb = cadence_vector(mode_b.pcset, mode_b.ic_vector)
    cad, cad_det = cadence_similarity(ca, cb)
    comps["cadence"] = ComponentScore(score=_clamp01(cad), weight=w["cadence"], details=cad_det)

    sym, sym_det = symmetry_similarity(mode_a.symmetry_order, mode_b.symmetry_order)
    comps["symmetry"] = ComponentScore(score=_clamp01(sym), weight=w["symmetry"], details=sym_det)

    fp, fp_det = functional_profile_similarity(mode_a.pcset, mode_b.pcset)
    comps["functional_profile"] = ComponentScore(score=_clamp01(fp), weight=w["functional_profile"], details=fp_det)

    denom = sum(c.weight for c in comps.values())
    total = sum(c.score * c.weight for c in comps.values()) / (denom if denom else 1.0)

    return ScoreBreakdown(mode_a=mode_a.name, mode_b=mode_b.name, total=_clamp01(total), components=comps)


def score_keyed(
    a: KeyedMode,
    b: KeyedMode,
    *,
    weights: Optional[Mapping[str, float]] = None,
) -> ScoreBreakdown:
    """
    Keyed scoring: treat pitch overlap as absolute pitch inventory overlap, while keeping
    other components tonic-relative (shape/grammar/cadential potential of each mode).
    """
    base = score(a.mode, b.mode, weights=weights)
    comps = dict(base.components)

    # Override pitch overlap with absolute pcsets so C Ionian can match A Aeolian (same notes).
    po, po_det = pitch_overlap_similarity(a.absolute_pcset, b.absolute_pcset)
    comps["pitch_overlap"] = ComponentScore(score=_clamp01(po), weight=comps["pitch_overlap"].weight, details=po_det)

    denom = sum(c.weight for c in comps.values())
    total = sum(c.score * c.weight for c in comps.values()) / (denom if denom else 1.0)
    return ScoreBreakdown(
        mode_a=f"{format_tonic(a.tonic_pc)} {a.mode.name}",
        mode_b=f"{format_tonic(b.tonic_pc)} {b.mode.name}",
        total=_clamp01(total),
        components=comps,
    )


def neighbors_keyed(
    query: KeyedMode,
    candidates: Sequence[KeyedMode],
    *,
    k: int = 10,
    weights: Optional[Mapping[str, float]] = None,
) -> list[ScoreBreakdown]:
    scored = [score_keyed(query, m, weights=weights) for m in candidates if not (m.mode.name == query.mode.name and m.tonic_pc == query.tonic_pc)]
    scored.sort(key=lambda s: (-s.total, s.mode_b.casefold()))
    return scored[: int(k)]


def neighbors(
    query: Mode,
    candidates: Sequence[Mode],
    *,
    k: int = 10,
    weights: Optional[Mapping[str, float]] = None,
) -> list[ScoreBreakdown]:
    scored = [score(query, m, weights=weights) for m in candidates if m.name != query.name]
    scored.sort(key=lambda s: (-s.total, s.mode_b.casefold()))
    return scored[: int(k)]


