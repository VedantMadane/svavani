from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path
from typing import Any


def build_vagdhenu_style_lists(
    cfg: dict[str, Any],
    labeled_csv: Path,
    *,
    out_dir: Path | None = None,
) -> Path:
    """Convert labeled clips CSV -> directory layout expected by IndicF5 CustomDatasetPath.

    Expected by many F5 custom loaders:
      data_dir/
        wavs/*.wav
        metadata.csv   with lines: filename|text   (or path|text|speaker)

    We emit both a simple metadata.csv and a richer jsonl for debugging.
    """
    paths = cfg.get("paths") or {}
    ds = cfg.get("dataset") or {}
    out = Path(out_dir or Path(paths.get("manifests") or "data/manifests") / "indicf5_train")
    wavs = out / "wavs"
    wavs.mkdir(parents=True, exist_ok=True)

    require_deva = bool(ds.get("require_devanagari", True))
    rows_out: list[str] = []
    rich: list[dict[str, Any]] = []
    skipped = 0

    with labeled_csv.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            text = (row.get("text_devanagari") or row.get("text") or "").strip()
            src = Path(row.get("path") or "")
            if require_deva and not text:
                skipped += 1
                continue
            if not src.is_file():
                skipped += 1
                continue
            name = f"{i:06d}.wav"
            dest = wavs / name
            if not dest.exists():
                shutil.copy2(src, dest)
            # F5-style: filename without parent | transcript
            rows_out.append(f"{name}|{text}")
            rich.append(
                {
                    "audio": str(dest).replace("\\", "/"),
                    "text": text,
                    "speaker": row.get("speaker") or ds.get("speaker_id"),
                    "duration_s": row.get("duration_s"),
                    "source_track": row.get("source_track"),
                    "verse_id": row.get("verse_id") or row.get("shloka_id") or "",
                }
            )

    meta = out / "metadata.csv"
    meta.write_text("\n".join(rows_out) + ("\n" if rows_out else ""), encoding="utf-8")
    (out / "metadata.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rich) + ("\n" if rich else ""),
        encoding="utf-8",
    )
    print(f"Train dir: {out}  clips={len(rows_out)}  skipped={skipped}")
    print("Next: fill any missing labels, then svavani train")
    return out


def merge_verse_map(clips_csv: Path, verse_map_csv: Path, out_csv: Path) -> Path:
    """Join clips to Devanagari verse text by verse_id / source_track+index.

    verse_map columns: verse_id,text_devanagari
    clips columns must include verse_id OR you edit clips manually.
    """
    verses: dict[str, str] = {}
    with verse_map_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vid = (row.get("verse_id") or "").strip()
            text = (row.get("text_devanagari") or row.get("text") or "").strip()
            if vid and text:
                verses[vid] = text

    rows: list[dict[str, str]] = []
    with clips_csv.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        for row in reader:
            vid = (row.get("verse_id") or "").strip()
            if vid and vid in verses:
                row["text_devanagari"] = verses[vid]
            rows.append(row)

    if "text_devanagari" not in fieldnames:
        fieldnames.append("text_devanagari")
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out_csv}")
    return out_csv
