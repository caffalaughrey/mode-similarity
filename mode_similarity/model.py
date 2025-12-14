from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, Sequence, Tuple


def step_pattern_to_scale_pcs(step_pattern: Sequence[int]) -> Tuple[int, ...]:
    pcs = [0]
    total = 0
    for step in step_pattern:
        total += int(step)
        pcs.append(total % 12)
    # final cumulative should wrap to tonic
    return tuple(pcs[:-1])


def scale_pcs_to_pcset(scale_pcs: Sequence[int]) -> FrozenSet[int]:
    return frozenset(int(p) % 12 for p in scale_pcs)


def ic_vector_from_pcset(pcset: FrozenSet[int]) -> Tuple[int, int, int, int, int, int]:
    pcs = sorted(pcset)
    counts = [0, 0, 0, 0, 0, 0]  # ic 1..6
    for i, a in enumerate(pcs):
        for b in pcs[i + 1 :]:
            d = (b - a) % 12
            ic = min(d, 12 - d)
            if 1 <= ic <= 6:
                counts[ic - 1] += 1
    return tuple(counts)  # type: ignore[return-value]


def transpositional_symmetry_order(pcset: FrozenSet[int]) -> int:
    order = 0
    for k in range(1, 12):
        shifted = frozenset((p + k) % 12 for p in pcset)
        if shifted == pcset:
            order += 1
    return order


@dataclass(frozen=True, slots=True)
class Mode:
    name: str
    step_pattern: Tuple[int, ...]
    aliases: Tuple[str, ...] = ()
    tags: Tuple[str, ...] = ()

    @property
    def scale_pcs(self) -> Tuple[int, ...]:
        return step_pattern_to_scale_pcs(self.step_pattern)

    @property
    def pcset(self) -> FrozenSet[int]:
        return scale_pcs_to_pcset(self.scale_pcs)

    @property
    def ic_vector(self) -> Tuple[int, int, int, int, int, int]:
        return ic_vector_from_pcset(self.pcset)

    @property
    def symmetry_order(self) -> int:
        return transpositional_symmetry_order(self.pcset)


def transpose_pcset(pcset: FrozenSet[int], interval: int) -> FrozenSet[int]:
    k = int(interval) % 12
    return frozenset((p + k) % 12 for p in pcset)


@dataclass(frozen=True, slots=True)
class KeyedMode:
    """
    A mode anchored to a tonic pitch-class (0..11).

    - Relative mode features (step pattern, chord qualities, cadence potential) remain tonic-relative.
    - Absolute pitch inventory for common-tone reasoning uses tonic transposition of the pcset.
    """

    mode: Mode
    tonic_pc: int

    @property
    def absolute_pcset(self) -> FrozenSet[int]:
        return transpose_pcset(self.mode.pcset, self.tonic_pc)


