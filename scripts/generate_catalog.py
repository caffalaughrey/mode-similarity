from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


def rotations(seq: Sequence[int]) -> List[Tuple[int, ...]]:
    t = tuple(int(x) for x in seq)
    n = len(t)
    return [t[k:] + t[:k] for k in range(n)]


def canonical_rotation(seq: Sequence[int]) -> Tuple[int, ...]:
    return min(rotations(seq))


@dataclass(frozen=True)
class SeedScale:
    name: str
    step_pattern: Tuple[int, ...]
    tags: Tuple[str, ...] = ()
    aliases: Tuple[str, ...] = ()
    mode_names: Tuple[str, ...] | None = None  # if provided and len matches degree count


def make_catalog(seeds: Iterable[SeedScale]) -> Dict[str, object]:
    # Keep every generated named mode (even if step patterns duplicate across families).
    # We only enforce unique names (casefold) at the catalog level.
    modes: List[Dict[str, object]] = []
    seen_names: Dict[str, int] = {}

    for seed in seeds:
        rots = rotations(seed.step_pattern)
        # keep only distinct rotations for highly symmetric patterns
        seen_rots: Dict[Tuple[int, ...], int] = {}
        uniq_rots: List[Tuple[int, ...]] = []
        for sp in rots:
            if sp not in seen_rots:
                seen_rots[sp] = 1
                uniq_rots.append(sp)

        for i, sp in enumerate(uniq_rots):
            mode_name = None
            if seed.mode_names and i < len(seed.mode_names):
                mode_name = seed.mode_names[i]
            else:
                # generic but deterministic
                mode_name = f"{seed.name}_mode_{i+1}"

            name = str(mode_name).strip()
            if not name:
                continue
            cf = name.casefold()
            if cf in seen_names:
                # disambiguate deterministically
                seen_names[cf] += 1
                name = f"{name}__{seen_names[cf]}"
                cf = name.casefold()
            else:
                seen_names[cf] = 1

            aliases = [a for a in seed.aliases if isinstance(a, str) and a.strip()]
            tags = sorted(set(seed.tags + (seed.name, f"mode_{i+1}")))

            modes.append(
                {
                    "name": name,
                    "step_pattern": list(sp),
                    "aliases": sorted(set(aliases), key=lambda s: s.casefold()),
                    "tags": tags,
                }
            )

    modes.sort(key=lambda m: str(m["name"]).casefold())
    return {"modes": modes, "meta": {"generated_by": "scripts/generate_catalog.py"}}


def main() -> None:
    # Heptatonic (7-note) “families” where mode names are commonly standardized
    seeds: List[SeedScale] = []

    seeds.append(
        SeedScale(
            name="DiatonicMajor",
            step_pattern=(2, 2, 1, 2, 2, 2, 1),
            tags=("heptatonic", "diatonic"),
            mode_names=("Ionian", "Dorian", "Phrygian", "Lydian", "Mixolydian", "Aeolian", "Locrian"),
            aliases=("Major",),
        )
    )

    seeds.append(
        SeedScale(
            name="MelodicMinor",
            step_pattern=(2, 1, 2, 2, 2, 2, 1),
            tags=("heptatonic", "minor_family", "jazz"),
            mode_names=(
                "MelodicMinor",
                "Dorian_b2",
                "LydianAugmented",
                "LydianDominant",
                "Mixolydian_b6",
                "Locrian_#2",
                "Altered",
            ),
            aliases=("JazzMinor",),
        )
    )

    seeds.append(
        SeedScale(
            name="HarmonicMinor",
            step_pattern=(2, 1, 2, 2, 1, 3, 1),
            tags=("heptatonic", "minor_family"),
            mode_names=(
                "HarmonicMinor",
                "Locrian_#6",
                "Ionian_#5",
                "Dorian_#4",
                "PhrygianDominant",
                "Lydian_#2",
                "UltraLocrian",
            ),
            aliases=("Aeolian_#7",),
        )
    )

    seeds.append(
        SeedScale(
            name="HarmonicMajor",
            step_pattern=(2, 2, 1, 2, 1, 3, 1),
            tags=("heptatonic", "major_family"),
        )
    )

    seeds.append(
        SeedScale(
            name="DoubleHarmonicMajor",
            step_pattern=(1, 3, 1, 2, 1, 3, 1),
            tags=("heptatonic", "world"),
            aliases=("Byzantine", "Arabic", "GypsyMajor"),
        )
    )

    seeds.append(
        SeedScale(
            name="NeapolitanMajor",
            step_pattern=(1, 2, 2, 2, 2, 2, 1),
            tags=("heptatonic", "major_family"),
        )
    )

    seeds.append(
        SeedScale(
            name="NeapolitanMinor",
            step_pattern=(1, 2, 2, 2, 1, 3, 1),
            tags=("heptatonic", "minor_family"),
        )
    )

    seeds.append(
        SeedScale(
            name="HungarianMinor",
            step_pattern=(2, 1, 3, 1, 1, 3, 1),
            tags=("heptatonic", "world"),
            aliases=("GypsyMinor",),
        )
    )

    seeds.append(
        SeedScale(
            name="UkrainianDorian",
            step_pattern=(2, 1, 3, 1, 2, 1, 2),
            tags=("heptatonic", "world"),
        )
    )

    seeds.append(
        SeedScale(
            name="Persian",
            step_pattern=(1, 3, 1, 1, 2, 3, 1),
            tags=("heptatonic", "world"),
        )
    )

    seeds.append(
        SeedScale(
            name="Enigmatic",
            step_pattern=(1, 3, 2, 2, 2, 1, 1),
            tags=("heptatonic", "synthetic"),
        )
    )

    # Pentatonic families
    seeds.append(
        SeedScale(
            name="MajorPentatonic",
            step_pattern=(2, 2, 3, 2, 3),
            tags=("pentatonic",),
            aliases=("PentatonicMajor",),
        )
    )
    seeds.append(
        SeedScale(
            name="Hirajoshi",
            step_pattern=(2, 1, 4, 1, 4),
            tags=("pentatonic", "world", "japanese"),
        )
    )
    seeds.append(
        SeedScale(
            name="Kumoi",
            step_pattern=(2, 1, 4, 2, 3),
            tags=("pentatonic", "world", "japanese"),
        )
    )
    seeds.append(
        SeedScale(
            name="InSen",
            step_pattern=(1, 4, 2, 3, 2),
            tags=("pentatonic", "world", "japanese"),
        )
    )
    seeds.append(
        SeedScale(
            name="Iwato",
            step_pattern=(1, 4, 1, 4, 2),
            tags=("pentatonic", "world", "japanese"),
        )
    )

    # Hexatonic
    seeds.append(
        SeedScale(
            name="WholeTone",
            step_pattern=(2, 2, 2, 2, 2, 2),
            tags=("hexatonic", "symmetric"),
        )
    )
    seeds.append(
        SeedScale(
            name="BluesHexatonic",
            step_pattern=(3, 2, 1, 1, 3, 2),
            tags=("hexatonic", "blues"),
            aliases=("Blues",),
        )
    )

    # Octatonic / symmetric
    seeds.append(
        SeedScale(
            name="Octatonic_WholeHalf",
            step_pattern=(2, 1, 2, 1, 2, 1, 2, 1),
            tags=("octatonic", "symmetric"),
            aliases=("DiminishedScale",),
        )
    )

    # Chromatic (12-tone)
    seeds.append(
        SeedScale(
            name="Chromatic",
            step_pattern=(1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1),
            tags=("chromatic",),
        )
    )

    # Bebop scales (8-note)
    seeds.append(
        SeedScale(
            name="BebopDominant",
            step_pattern=(2, 2, 1, 2, 2, 1, 1, 1),
            tags=("octatonic", "jazz", "bebop"),
        )
    )

    # Synthetic expansion (clearly tagged) to reach a broad exploratory catalog.
    # This is intentionally deterministic and can be replaced/augmented with authoritative packs later.
    def gen_synthetic_heptatonic(limit: int = 30) -> None:
        count = 0
        # generate step patterns of length 7 with steps in 1..4 summing to 12
        for a in range(1, 5):
            for b in range(1, 5):
                for c in range(1, 5):
                    for d in range(1, 5):
                        for e in range(1, 5):
                            for f in range(1, 5):
                                g = 12 - (a + b + c + d + e + f)
                                if g < 1 or g > 4:
                                    continue
                                sp = (a, b, c, d, e, f, g)
                                # avoid trivially duplicating existing canonical shapes too much
                                can = canonical_rotation(sp)
                                # simple filter: keep only those with at least 2 different step sizes
                                if len(set(sp)) < 2:
                                    continue
                                seeds.append(
                                    SeedScale(
                                        name=f"SyntheticHeptatonic_{count+1:03d}",
                                        step_pattern=sp,
                                        tags=("heptatonic", "synthetic"),
                                    )
                                )
                                count += 1
                                if count >= limit:
                                    return

    gen_synthetic_heptatonic(limit=40)

    catalog = make_catalog(seeds)
    repo_root = Path(__file__).resolve().parents[1]
    out_paths = [
        repo_root / "data" / "modes_v1.json",
        repo_root / "mode_similarity" / "data" / "modes_v1.json",
    ]
    payload = json.dumps(catalog, indent=2, sort_keys=True) + "\n"
    for out_path in out_paths:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
    print(f"Wrote {out_paths[0]} and {out_paths[1]} ({len(catalog['modes'])} modes)")


if __name__ == "__main__":
    main()


