"""Dataset builder unit test with tiny synthetic wav."""

import csv
import struct
import wave
from pathlib import Path

from svavani.dataset_build import build_vagdhenu_style_lists
from svavani.config import load_config


def _write_silent_wav(path: Path, seconds: float = 0.5, sr: int = 24000) -> None:
    n = int(seconds * sr)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"\x00\x00" * n)


def test_build_dataset(tmp_path: Path):
    cfg = load_config(Path("configs/default.yaml"))
    cfg = {
        **cfg,
        "paths": {**cfg["paths"], "manifests": str(tmp_path / "man")},
        "dataset": {**cfg["dataset"], "require_devanagari": True},
    }
    wav = tmp_path / "a.wav"
    _write_silent_wav(wav)
    csv_path = tmp_path / "lab.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["path", "text_devanagari", "speaker", "duration_s"],
        )
        w.writeheader()
        w.writerow(
            {
                "path": str(wav),
                "text_devanagari": "धर्मक्षेत्रे कुरुक्षेत्रे",
                "speaker": "t",
                "duration_s": "0.5",
            }
        )
    out = build_vagdhenu_style_lists(cfg, csv_path, out_dir=tmp_path / "train")
    assert (out / "metadata.csv").is_file()
    assert (out / "wavs" / "000000.wav").is_file()
    text = (out / "metadata.csv").read_text(encoding="utf-8")
    assert "धर्मक्षेत्रे" in text
