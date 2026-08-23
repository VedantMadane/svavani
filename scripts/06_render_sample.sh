#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
: "${SVAVANI_VAGDHENU_ROOT:=$ROOT/vendor/vagdhenu}"
python -m svavani.cli render -c configs/default.yaml \
  --shard examples/sample_shard.json \
  --vagdhenu "$SVAVANI_VAGDHENU_ROOT"
