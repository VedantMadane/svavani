from __future__ import annotations

import subprocess
import shutil
from pathlib import Path
from typing import Any


def separate_vocals(cfg: dict[str, Any], *, input_dir: Path | None = None) -> Path:
    """Run Demucs two-stem vocal separation on raw wavs."""
    from svavani.config import ensure_dirs

    ensure_dirs(cfg)
    paths = cfg.get("paths") or {}
    sep = cfg.get("separate") or {}
    src = Path(input_dir or paths.get("raw_audio") or "data/raw_audio")
    out = Path(paths.get("vocals") or "data/vocals")
    out.mkdir(parents=True, exist_ok=True)

    if not shutil.which("demucs") and not _has_module("demucs"):
        raise SystemExit(
            "demucs not installed. pip install 'svavani[separate]' or pip install demucs"
        )

    wavs = sorted(src.glob("*.wav"))
    if not wavs:
        raise SystemExit(f"No wav files in {src}")

    model = str(sep.get("model") or "htdemucs")
    # demucs -n htdemucs --two-stems=vocals -o out_dir inputs...
    cmd = [
        "python",
        "-m",
        "demucs",
        "-n",
        model,
        "--two-stems",
        str(sep.get("two_stems") or "vocals"),
        "-o",
        str(out),
    ] + [str(w) for w in wavs]
    print("Running:", " ".join(cmd[:12]), f"... ({len(wavs)} files)")
    subprocess.run(cmd, check=False)
    return out


def _has_module(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False
