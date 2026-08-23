from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich import print

from svavani import __version__
from svavani.config import ensure_dirs, load_config
from svavani.dataset_build import build_vagdhenu_style_lists, merge_verse_map
from svavani.reference_bank import build_reference_bank
from svavani.segment import segment_by_silence
from svavani.train import resolve_vagdhenu_root, run_indicf5_finetune, run_render_shard
from svavani.vocals_separate import separate_vocals
from svavani.youtube_fetch import fetch_channel_audio

app = typer.Typer(
    name="svavani",
    help="SvaVāṇī — own-voice Sanskrit chant TTS pipeline (Vāgdhenu + your YouTube channel).",
    add_completion=False,
)
CONFIG_OPT = typer.Option("configs/default.yaml", "--config", "-c", help="YAML config path")


@app.callback()
def _main() -> None:
    """SvaVāṇī CLI."""


@app.command("version")
def version_cmd() -> None:
    print(f"svavani {__version__}")


@app.command("fetch")
def fetch_cmd(
    config: Path = CONFIG_OPT,
    limit: Optional[int] = typer.Option(None, help="Only first N videos (debug)"),
    i_own_this_channel: bool = typer.Option(
        False,
        "--i-own-this-channel",
        help="Required if channel.id differs from configs/default.yaml",
    ),
) -> None:
    """Download audio-only for the configured YouTube channel (owner only)."""
    cfg = load_config(config)
    ensure_dirs(cfg)
    out = fetch_channel_audio(cfg, limit=limit, force_foreign=i_own_this_channel)
    print(f"[green]Raw audio directory:[/green] {out}")


@app.command("separate")
def separate_cmd(config: Path = CONFIG_OPT) -> None:
    """Separate vocals with Demucs."""
    cfg = load_config(config)
    out = separate_vocals(cfg)
    print(f"[green]Vocals root:[/green] {out}")


@app.command("segment")
def segment_cmd(config: Path = CONFIG_OPT) -> None:
    """Split vocals into clip-sized wavs + unlabeled CSV manifest."""
    cfg = load_config(config)
    man = segment_by_silence(cfg)
    print(f"[yellow]Label text_devanagari in[/yellow] {man}")


@app.command("dataset")
def dataset_cmd(
    config: Path = CONFIG_OPT,
    labeled_csv: Path = typer.Option(..., exists=True, help="CSV with path + text_devanagari"),
) -> None:
    """Build IndicF5-style training directory from labeled clips."""
    cfg = load_config(config)
    out = build_vagdhenu_style_lists(cfg, labeled_csv)
    print(f"[green]Dataset:[/green] {out}")


@app.command("merge-verses")
def merge_verses_cmd(
    clips_csv: Path = typer.Option(..., exists=True),
    verse_map: Path = typer.Option(..., exists=True),
    out: Path = typer.Option("data/manifests/clips_labeled.csv"),
) -> None:
    """Attach Devanagari verse text by verse_id."""
    merge_verse_map(clips_csv, verse_map, out)


@app.command("references")
def references_cmd(
    config: Path = CONFIG_OPT,
    clips: Path = typer.Option("data/clips", exists=True, file_okay=False),
    meter: str = typer.Option("anushtubh"),
) -> None:
    """Build a per-meter reference bank from your clips."""
    cfg = load_config(config)
    build_reference_bank(cfg, clips, meter=meter)


@app.command("train")
def train_cmd(
    config: Path = CONFIG_OPT,
    data_dir: Path = typer.Option(..., exists=True, file_okay=False, help="IndicF5 train dir"),
    vagdhenu: Optional[Path] = typer.Option(None, help="Path to vagdhenu clone"),
) -> None:
    """Fine-tune IndicF5 via vendor Vāgdhenu script (GPU required)."""
    cfg = load_config(config)
    root = resolve_vagdhenu_root(str(vagdhenu) if vagdhenu else None)
    run_indicf5_finetune(cfg, data_dir, vagdhenu_root=root)


@app.command("render")
def render_cmd(
    config: Path = CONFIG_OPT,
    shard: Path = typer.Option(..., exists=True, help="Vāgdhenu shard JSON"),
    vagdhenu: Optional[Path] = typer.Option(None),
) -> None:
    """Render a shard JSON using vendor Vāgdhenu renderer."""
    cfg = load_config(config)
    root = resolve_vagdhenu_root(str(vagdhenu) if vagdhenu else None)
    run_render_shard(cfg, shard, vagdhenu_root=root)


@app.command("doctor")
def doctor_cmd(config: Path = CONFIG_OPT) -> None:
    """Print environment / path diagnostics."""
    cfg = load_config(config)
    print(f"config channel.id = {(cfg.get('channel') or {}).get('id')}")
    try:
        print(f"vagdhenu = {resolve_vagdhenu_root()}")
    except SystemExit as e:
        print(f"[red]vagdhenu[/red]: {e}")
    for k, v in (cfg.get("paths") or {}).items():
        p = Path(str(v))
        print(f"path.{k}: {p}  exists={p.exists()}")


if __name__ == "__main__":
    app()
