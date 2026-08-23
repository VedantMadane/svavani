#!/usr/bin/env bash
set -euo pipefail
# Clone Vāgdhenu next to this project (Apache-2.0). Does not download model weights.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${SVAVANI_VAGDHENU_ROOT:-$ROOT/vendor/vagdhenu}"
if [[ -d "$DEST/.git" ]]; then
  echo "Vāgdhenu already present at $DEST"
  git -C "$DEST" pull --ff-only || true
else
  mkdir -p "$(dirname "$DEST")"
  git clone --filter=blob:none --depth 1 https://github.com/prathoshap/vagdhenu.git "$DEST"
fi
echo "export SVAVANI_VAGDHENU_ROOT=\"$DEST\""
echo "Next: (cd \"\$SVAVANI_VAGDHENU_ROOT\" && bash scripts/setup.sh)  # needs CUDA GPU"
