from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any


def resolve_vagdhenu_root(explicit: str | None = None) -> Path:
    env = explicit or os.environ.get("SVAVANI_VAGDHENU_ROOT")
    candidates = []
    if env:
        candidates.append(Path(env))
    candidates.extend(
        [
            Path("vendor/vagdhenu"),
            Path("../vagdhenu"),
            Path.home() / "vagdhenu",
        ]
    )
    for c in candidates:
        if (c / "training" / "finetune_indicf5.py").is_file():
            return c.resolve()
    raise SystemExit(
        "Vāgdhenu root not found. Run scripts/setup_vendor_vagdhenu.sh "
        "or set SVAVANI_VAGDHENU_ROOT to a clone of https://github.com/prathoshap/vagdhenu"
    )


def run_indicf5_finetune(cfg: dict[str, Any], data_dir: Path, *, vagdhenu_root: Path | None = None) -> None:
    """Shell out to Vāgdhenu training/finetune_indicf5.py (requires GPU + full deps)."""
    root = vagdhenu_root or resolve_vagdhenu_root()
    train = cfg.get("train") or {}
    paths = cfg.get("paths") or {}
    script = root / (train.get("finetune_script") or "training/finetune_indicf5.py")
    if not script.is_file():
        raise SystemExit(f"Missing finetune script: {script}")

    save_dir = Path(paths.get("checkpoints") or "data/checkpoints") / "indicf5_ft"
    save_dir.mkdir(parents=True, exist_ok=True)

    warm = train.get("warm_checkpoint") or "models/model_last.pt"
    vocab = train.get("vocab") or "models/vocab.txt"
    warm_p = Path(warm)
    vocab_p = Path(vocab)
    if not warm_p.is_file():
        warm_p = root / warm
    if not vocab_p.is_file():
        vocab_p = root / vocab

    cmd = [
        sys.executable,
        str(script),
        "--vocab",
        str(vocab_p),
        "--warm",
        str(warm_p),
        "--data_dir",
        str(Path(data_dir).resolve()),
        "--save_dir",
        str(save_dir.resolve()),
        "--wandb_name",
        str(train.get("wandb_name") or "svavani-ft"),
        "--epochs",
        str(int(train.get("epochs") or 100)),
        "--lr",
        str(train.get("lr") or 1e-5),
        "--bs",
        str(int(train.get("batch_size") or 4800)),
    ]
    print("CWD", root)
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=str(root), check=False)


def run_render_shard(
    cfg: dict[str, Any],
    shard_json: Path,
    *,
    vagdhenu_root: Path | None = None,
    outdir: Path | None = None,
) -> None:
    root = vagdhenu_root or resolve_vagdhenu_root()
    render = root / "src" / "render.py"
    if not render.is_file():
        raise SystemExit(f"Missing render.py at {render}")
    paths = cfg.get("paths") or {}
    out = Path(outdir or paths.get("renders") or "data/renders")
    out.mkdir(parents=True, exist_ok=True)
    results = out / "results.json"
    cmd = [
        sys.executable,
        str(render),
        "--shard",
        str(shard_json.resolve()),
        "--results",
        str(results.resolve()),
        "--outdir",
        str(out.resolve()),
    ]
    print("Running:", " ".join(cmd))
    env = os.environ.copy()
    # Prefer local checkpoints if present
    ckpt_root = Path(paths.get("checkpoints") or "data/checkpoints")
    if ckpt_root.is_dir():
        env.setdefault("CHAMP_ROOT", str(ckpt_root.resolve()))
    subprocess.run(cmd, cwd=str(root), env=env, check=False)
