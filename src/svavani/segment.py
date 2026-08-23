from __future__ import annotations

import csv
import wave
from pathlib import Path
from typing import Any, Iterator


def _wav_duration_s(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate() or 1)


def iter_vocal_wavs(vocals_root: Path) -> Iterator[Path]:
    # demucs layout: out/htdemucs/<track>/vocals.wav
    yield from vocals_root.rglob("vocals.wav")
    yield from vocals_root.glob("*.wav")


def segment_by_silence(cfg: dict[str, Any], *, vocals_dir: Path | None = None) -> Path:
    """Split long vocal tracks into clip-sized wavs using pydub silence detection."""
    from svavani.config import ensure_dirs

    try:
        from pydub import AudioSegment, silence
    except ImportError as e:
        raise SystemExit("pydub required: pip install pydub") from e

    ensure_dirs(cfg)
    paths = cfg.get("paths") or {}
    seg = cfg.get("segment") or {}
    src = Path(vocals_dir or paths.get("vocals") or "data/vocals")
    clips = Path(paths.get("clips") or "data/clips")
    clips.mkdir(parents=True, exist_ok=True)
    manifests = Path(paths.get("manifests") or "data/manifests")
    manifests.mkdir(parents=True, exist_ok=True)

    min_ms = int(float(seg.get("min_s", 2.0)) * 1000)
    max_ms = int(float(seg.get("max_s", 15.0)) * 1000)
    thresh = int(seg.get("silence_thresh_db", -40))
    min_sil = int(seg.get("min_silence_ms", 400))
    sr = int((cfg.get("fetch") or {}).get("sample_rate") or 24000)

    rows: list[dict[str, Any]] = []
    for i, wav in enumerate(sorted(set(iter_vocal_wavs(src)))):
        audio = AudioSegment.from_file(wav)
        audio = audio.set_frame_rate(sr).set_channels(1)
        chunks = silence.split_on_silence(
            audio,
            min_silence_len=min_sil,
            silence_thresh=thresh,
            keep_silence=200,
        )
        if not chunks:
            chunks = [audio]

        # merge tiny chunks / split huge ones
        packed: list[AudioSegment] = []
        buf = AudioSegment.empty()
        for ch in chunks:
            if len(buf) + len(ch) <= max_ms:
                buf += ch
            else:
                if len(buf) >= min_ms:
                    packed.append(buf)
                if len(ch) > max_ms:
                    for start in range(0, len(ch), max_ms):
                        piece = ch[start : start + max_ms]
                        if len(piece) >= min_ms:
                            packed.append(piece)
                    buf = AudioSegment.empty()
                else:
                    buf = ch
        if len(buf) >= min_ms:
            packed.append(buf)

        stem = wav.parent.name if wav.name == "vocals.wav" else wav.stem
        for j, piece in enumerate(packed):
            out = clips / f"{stem}_{j:04d}.wav"
            piece.export(out, format="wav")
            rows.append(
                {
                    "path": str(out).replace("\\", "/"),
                    "text_devanagari": "",
                    "speaker": (cfg.get("dataset") or {}).get("speaker_id") or "owner_chanter",
                    "duration_s": f"{len(piece) / 1000.0:.3f}",
                    "source_track": stem,
                    "start_s": "",
                    "end_s": "",
                }
            )

    man = manifests / "clips_unlabeled.csv"
    with man.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "path",
                "text_devanagari",
                "speaker",
                "duration_s",
                "source_track",
                "start_s",
                "end_s",
            ],
        )
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} clips -> {clips}")
    print(f"Manifest (fill text_devanagari): {man}")
    return man
