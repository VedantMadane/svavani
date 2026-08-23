#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python -m svavani.cli segment -c configs/default.yaml
echo "Edit data/manifests/clips_unlabeled.csv -> fill text_devanagari, save as clips_labeled.csv"
