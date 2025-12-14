from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Sequence

from .catalog import default_catalog_path, load_catalog_json
from .cluster import hierarchical_average_linkage
from .model import KeyedMode, Mode
from .scoring import DEFAULT_WEIGHTS, ScoreBreakdown, neighbors, neighbors_keyed, score, score_keyed
from .tonic import format_tonic, parse_tonic


def _load_weights(path: Optional[Path]) -> Optional[Mapping[str, float]]:
    if not path:
        return None
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit("weights file must be a JSON object")
    return {str(k): float(v) for k, v in raw.items()}


def _fmt_float(x: float, *, digits: int = 3) -> str:
    return f"{x:.{digits}f}"


def _format_table(rows: Sequence[Sequence[str]], headers: Sequence[str]) -> str:
    cols = list(headers)
    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))
    sep = "  "
    header_line = sep.join(h.ljust(widths[i]) for i, h in enumerate(headers))
    rule_line = sep.join(("-" * widths[i]) for i in range(len(headers)))
    lines = [header_line, rule_line]
    for r in rows:
        lines.append(sep.join(str(r[i]).ljust(widths[i]) for i in range(len(headers))))
    return "\n".join(lines)


def _mode_to_jsonable(o: Any) -> Any:
    # dataclasses -> dict; sets/tuples -> list
    try:
        if hasattr(o, "__dataclass_fields__"):
            return asdict(o)
    except Exception:
        pass
    if isinstance(o, dict):
        return {k: _mode_to_jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_mode_to_jsonable(v) for v in o]
    return o


def _breakdown_to_json(b: ScoreBreakdown) -> Dict[str, Any]:
    out = {
        "mode_a": b.mode_a,
        "mode_b": b.mode_b,
        "total": b.total,
        "components": {
            k: {"score": v.score, "weight": v.weight, "details": _mode_to_jsonable(v.details)}
            for k, v in b.components.items()
        },
    }
    return out


def _print_breakdown_json(b: ScoreBreakdown) -> None:
    print(json.dumps(_breakdown_to_json(b), indent=2, sort_keys=True))


def _print_breakdown_text(b: ScoreBreakdown) -> None:
    print(f"{b.mode_a}  →  {b.mode_b}")
    print(f"total: {_fmt_float(b.total)}")
    rows = []
    # sort by weighted contribution (score*weight) desc
    comps = sorted(
        b.components.items(),
        key=lambda kv: (-(kv[1].score * kv[1].weight), kv[0]),
    )
    for name, c in comps:
        rows.append([name, _fmt_float(c.score), _fmt_float(c.weight), _fmt_float(c.score * c.weight)])
    print()
    print(_format_table(rows, headers=["component", "score", "weight", "weighted"]))


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="mode-similarity")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_score = sub.add_parser("score", help="Score similarity between two named modes in a catalog")
    p_score.add_argument("--catalog", type=Path, default=None)
    p_score.add_argument("--a", required=True, help="Mode A name/alias")
    p_score.add_argument("--b", required=True, help="Mode B name/alias")
    p_score.add_argument("--a-tonic", help="Anchor Mode A to a tonic (e.g. C, F#, Bb, or 0..11)")
    p_score.add_argument("--b-tonic", help="Anchor Mode B to a tonic (e.g. C, F#, Bb, or 0..11)")
    p_score.add_argument("--weights", type=Path, help="JSON weights override")
    p_score.add_argument("--json", action="store_true", help="Output raw JSON breakdown")

    p_neighbors = sub.add_parser("neighbors", help="Find nearest neighbors for a named mode")
    p_neighbors.add_argument("--catalog", type=Path, default=None)
    p_neighbors.add_argument("--mode", required=True, help="Query mode name/alias")
    p_neighbors.add_argument("--tonic", help="Anchor the query mode to a tonic (e.g. C, F#, Bb, or 0..11)")
    p_neighbors.add_argument(
        "--same-tonic",
        action="store_true",
        help="When --tonic is provided, only compare against modes with the same tonic (modal interchange).",
    )
    p_neighbors.add_argument("-k", type=int, default=10)
    p_neighbors.add_argument("--weights", type=Path, help="JSON weights override")
    p_neighbors.add_argument("--json", action="store_true", help="Output raw JSON breakdowns (one per result)")
    p_neighbors.add_argument(
        "--explain",
        action="store_true",
        help="Print full per-component breakdown per neighbor (text mode).",
    )

    p_cluster = sub.add_parser("cluster", help="Cluster catalog modes using average-linkage")
    p_cluster.add_argument("--catalog", type=Path, default=None)
    p_cluster.add_argument("--threshold", type=float, default=0.25, help="Stop merging when distance exceeds this")
    p_cluster.add_argument("--weights", type=Path, help="JSON weights override")
    p_cluster.add_argument("--json", action="store_true", help="Output raw JSON")

    p_weights = sub.add_parser("weights", help="Print default component weights")

    args = p.parse_args(argv)

    if args.cmd == "weights":
        print(json.dumps(DEFAULT_WEIGHTS, indent=2, sort_keys=True))
        return 0

    weights = _load_weights(getattr(args, "weights", None))
    catalog_path = args.catalog if args.catalog is not None else default_catalog_path()
    cat = load_catalog_json(catalog_path)
    by = cat.by_name()

    if args.cmd == "score":
        ma = by.get(args.a.casefold())
        mb = by.get(args.b.casefold())
        if not ma or not mb:
            raise SystemExit("Mode name/alias not found")
        if args.a_tonic or args.b_tonic:
            if not (args.a_tonic and args.b_tonic):
                raise SystemExit("For keyed scoring, provide both --a-tonic and --b-tonic.")
            ka = KeyedMode(mode=ma, tonic_pc=parse_tonic(args.a_tonic))
            kb = KeyedMode(mode=mb, tonic_pc=parse_tonic(args.b_tonic))
            b = score_keyed(ka, kb, weights=weights)
        else:
            b = score(ma, mb, weights=weights)
        if args.json:
            _print_breakdown_json(b)
        else:
            _print_breakdown_text(b)
        return 0

    if args.cmd == "neighbors":
        mq = by.get(args.mode.casefold())
        if not mq:
            raise SystemExit("Mode name/alias not found")
        if args.tonic:
            tonic_pc = parse_tonic(args.tonic)
            q = KeyedMode(mode=mq, tonic_pc=tonic_pc)
            if args.same_tonic:
                candidates = [KeyedMode(mode=m, tonic_pc=tonic_pc) for m in cat.modes]
            else:
                candidates = [KeyedMode(mode=m, tonic_pc=t) for m in cat.modes for t in range(12)]
            results = neighbors_keyed(q, candidates, k=args.k, weights=weights)
        else:
            results = neighbors(mq, cat.modes, k=args.k, weights=weights)
        if args.json:
            for b in results:
                _print_breakdown_json(b)
            return 0

        # text mode: compact table by default
        if not args.explain:
            comp_cols = ["step_pattern", "pitch_overlap", "ic_vector", "tertian_harmony", "cadence", "symmetry", "functional_profile"]
            rows = []
            for i, b in enumerate(results, start=1):
                row = [str(i), b.mode_b, _fmt_float(b.total)]
                for c in comp_cols:
                    row.append(_fmt_float(b.components[c].score))
                rows.append(row)
            if args.tonic:
                print(f"query: {format_tonic(parse_tonic(args.tonic))} {mq.name}")
            else:
                print(f"query: {mq.name}")
            print(_format_table(rows, headers=["#", "mode", "total", *comp_cols]))
            return 0

        # text explain mode: full breakdown per neighbor
        for b in results:
            _print_breakdown_text(b)
            print("\n" + ("=" * 60) + "\n")
        return 0

    if args.cmd == "cluster":
        res = hierarchical_average_linkage(cat.modes, weights=weights, threshold=float(args.threshold))
        if args.json:
            out = {
                "threshold": float(args.threshold),
                "cluster_count": len(res.clusters),
                "clusters": [[m.name for m in cluster] for cluster in res.clusters],
            }
            print(json.dumps(out, indent=2, sort_keys=True))
            return 0

        print(f"threshold: {_fmt_float(float(args.threshold))}")
        print(f"clusters: {len(res.clusters)}")
        print()
        for i, cluster in enumerate(res.clusters, start=1):
            names = ", ".join(m.name for m in cluster)
            print(f"{i:>3}. ({len(cluster):>3}) {names}")
        return 0

    raise SystemExit("Unknown command")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())


