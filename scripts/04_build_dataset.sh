#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LABELED="${1:-data/manifests/clips_labeled.csv}"
python -m svavani.cli dataset -c configs/default.yaml --labeled-csv "$LABELED"
python -m svavani.cli references -c configs/default.yaml --clips data/clips --meter anushtubh
