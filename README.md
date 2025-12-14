# mode-similarity
Musical mode similarity scoring

## Setup (local)

```bash
cd /Users/amacgafraidh/Desktop/mode-similarity
python3 -m venv .venv
./.venv/bin/python -m pip install -U pip
./.venv/bin/python -m pip install '.[dev]'
./.venv/bin/python -m pytest
```

## Catalog

The built-in catalog is generated at `data/modes_v1.json` by:

```bash
./.venv/bin/python scripts/generate_catalog.py
```

It includes a mix of **named families** (diatonic, harmonic/melodic minor families, etc.) and a clearly tagged **synthetic** expansion so you have a broad search space immediately. You can replace/augment the catalog with your own JSON packs later.

## CLI

Print default weights:

```bash
mode-similarity weights
```

Score two modes:

```bash
mode-similarity score --a Ionian --b Dorian
```

Get nearest neighbors with explainable breakdowns:

```bash
mode-similarity neighbors --mode Ionian -k 10
```

Keyed neighbors (allowing tonic changes; this will surface relationships like C Ionian vs A Aeolian):

```bash
mode-similarity neighbors --mode Ionian --tonic C -k 10
```

Keyed neighbors constrained to the same tonic (modal interchange around a center):

```bash
mode-similarity neighbors --mode Ionian --tonic C --same-tonic -k 10
```

Raw JSON output (for piping):

```bash
mode-similarity neighbors --mode Ionian -k 10 --json
```

Full per-neighbor component breakdowns (text):

```bash
mode-similarity neighbors --mode Ionian -k 5 --explain
```

Cluster the catalog (average-linkage, distance = 1 - similarity):

```bash
mode-similarity cluster --threshold 0.25
```
