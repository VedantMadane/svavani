#!/usr/bin/env bash
set -euo pipefail
# Requires vendor Vāgdhenu + GPU + downloaded warm-start weights.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
: "${SVAVANI_VAGDHENU_ROOT:=$ROOT/vendor/vagdhenu}"
python -m svavani.cli train -c configs/default.yaml \
  --data-dir data/manifests/indicf5_train \
  --vagdhenu "$SVAVANI_VAGDHENU_ROOT"
