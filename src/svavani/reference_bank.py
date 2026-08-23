from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any


def build_reference_bank(
    cfg: dict[str, Any],
    clips_dir: Path,
    *,
    meter: str = "anushtubh",
    max_clips: int = 8,
) -> Path:
    """Copy short clean clips into a Vāgdhenu-style reference bank folder.

    Vāgdhenu selects references by meter key. After fine-tune, point render at
    *your* bank so swara/pace match your channel.
    """
    paths = cfg.get("paths") or {}
    bank = Path(paths.get("references") or "data/references") / "bank"
    bank.mkdir(parents=True, exist_ok=True)

    wavs = sorted(clips_dir.glob("*.wav"))[:max_clips]
    if not wavs:
        raise SystemExit(f"No clips in {clips_dir}")

    entries = []
    for i, w in enumerate(wavs):
        dest_name = f"{meter}_{i:02d}.wav" if i else f"{meter}.wav"
        dest = bank / dest_name
        shutil.copy2(w, dest)
        entries.append({"meter": meter, "path": dest_name, "source": w.name})

    meta = {
        "speaker": (cfg.get("dataset") or {}).get("speaker_id"),
        "channel_id": (cfg.get("channel") or {}).get("id"),
        "entries": entries,
        "note": "Replace/extend with your best dry solo chant clips per meter.",
    }
    (bank / "bank.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Reference bank -> {bank} ({len(entries)} clips for meter={meter})")
    return bank
