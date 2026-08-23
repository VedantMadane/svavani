from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any


def _yt_dlp() -> str:
    exe = shutil.which("yt-dlp")
    if not exe:
        raise SystemExit("yt-dlp not found on PATH. pip install yt-dlp")
    return exe


def channel_videos_url(channel_id: str) -> str:
    return f"https://www.youtube.com/channel/{channel_id}/videos"


def fetch_channel_audio(
    cfg: dict[str, Any],
    *,
    channel_id: str | None = None,
    limit: int | None = None,
    force_foreign: bool = False,
) -> Path:
    """Download *audio only* for all public uploads on a channel you own."""
    from svavani.config import assert_channel_allowed, ensure_dirs

    ch = cfg.get("channel") or {}
    cid = (channel_id or ch.get("id") or "").strip()
    if not cid:
        raise SystemExit("channel.id missing in config")
    assert_channel_allowed(cfg, cid, force=force_foreign)
    ensure_dirs(cfg)

    fetch = cfg.get("fetch") or {}
    paths = cfg.get("paths") or {}
    out_dir = Path(paths.get("raw_audio") or "data/raw_audio")
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = Path(fetch.get("archive_file") or "data/manifests/yt_archive.txt")
    archive.parent.mkdir(parents=True, exist_ok=True)
    sr = int(fetch.get("sample_rate") or 24000)

    url = ch.get("url") or channel_videos_url(cid)
    cmd = [
        _yt_dlp(),
        "-f",
        str(fetch.get("audio_format") or "bestaudio/best"),
        "-x",
        "--audio-format",
        "wav",
        "--audio-quality",
        "0",
        "--postprocessor-args",
        f"ffmpeg:-ar {sr} -ac 1",
        "-o",
        str(out_dir / "%(upload_date)s_%(id)s_%(title).80B.%(ext)s"),
        "--download-archive",
        str(archive),
        "--no-overwrites",
        "--ignore-errors",
        "--sleep-interval",
        str(fetch.get("sleep_interval_s") or 1.0),
        "--max-sleep-interval",
        "5",
    ]
    if limit is not None:
        cmd.extend(["--playlist-end", str(limit)])
    cmd.append(url)

    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=False)
    return out_dir
