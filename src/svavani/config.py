from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    with path.open(encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError(f"Config must be a mapping: {path}")
    return cfg


def ensure_dirs(cfg: dict[str, Any]) -> None:
    paths = cfg.get("paths") or {}
    for key in (
        "root",
        "raw_audio",
        "vocals",
        "clips",
        "manifests",
        "references",
        "checkpoints",
        "renders",
    ):
        p = paths.get(key)
        if p:
            Path(p).mkdir(parents=True, exist_ok=True)


def channel_id(cfg: dict[str, Any]) -> str:
    return str((cfg.get("channel") or {}).get("id") or "").strip()


def assert_channel_allowed(cfg: dict[str, Any], requested_id: str, *, force: bool) -> None:
    ethics = cfg.get("ethics") or {}
    if not ethics.get("refuse_foreign_channel_without_flag", True):
        return
    expected = channel_id(cfg)
    if force:
        return
    if requested_id and expected and requested_id != expected:
        raise SystemExit(
            f"Refusing channel {requested_id!r}: config expects {expected!r}. "
            "Pass --i-own-this-channel if you own it and updated configs intentionally."
        )
