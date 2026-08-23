# SvaVāṇī (स्ववाणी)

**Own-voice Sanskrit chant TTS** — a public pipeline that builds on
[**Vāgdhenu**](https://github.com/prathoshap/vagdhenu) so you can fine-tune a metered
chant model on **your** recitation, with training audio pulled from **your** YouTube channel.

> Default channel config: [`UCUM6VLeuCe22Doink_9G27Q`](https://www.youtube.com/channel/UCUM6VLeuCe22Doink_9G27Q)
> (project author). Scripts refuse other channel IDs unless you pass `--i-own-this-channel`.

| | |
|--|--|
| **Upstream chant TTS** | [prathoshap/vagdhenu](https://github.com/prathoshap/vagdhenu) (Apache-2.0) — DiT/IndicF5 + BigVGAN |
| **This repo** | YouTube → vocals → śloka clips → labeled dataset → fine-tune hooks → render |
| **License** | Apache-2.0 (see `LICENSE`, `NOTICE`) |

SvaVāṇī does **not** re-implement Vāgdhenu’s model. It is the **data factory + orchestration**
layer for a **personal voice-steered** fine-tune of that stack (Mahābhārata-scale Devanagari
text, little line repetition — train for coverage, not memorization).

## Pipeline

```text
YouTube channel (you own it)
  → yt-dlp audio-only
  → Demucs vocals
  → silence / breath clips (2–15 s)
  → Devanagari labels (verse map or manual)
  → IndicF5-style dataset
  → Vāgdhenu finetune_indicf5.py
  → render shard JSON in *your* voice
```

Details: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · [`docs/DATASET.md`](docs/DATASET.md) · [`docs/TRAINING.md`](docs/TRAINING.md)

## Quick start (data only — no GPU yet)

```bash
git clone https://github.com/VedantMadane/svavani.git
cd svavani
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1) Fetch *your* channel audio (resumable)
python -m svavani.cli fetch -c configs/default.yaml
# debug: add --limit 3

# 2) Vocal stems (optional but recommended if music/tanpura present)
pip install demucs
python -m svavani.cli separate -c configs/default.yaml

# 3) Segment to clips + unlabeled CSV
python -m svavani.cli segment -c configs/default.yaml
# edit data/manifests/clips_unlabeled.csv → fill text_devanagari
# save as data/manifests/clips_labeled.csv

# 4) Build training directory
python -m svavani.cli dataset -c configs/default.yaml \
  --labeled-csv data/manifests/clips_labeled.csv
python -m svavani.cli references -c configs/default.yaml --meter anushtubh
```

Windows PowerShell: `scripts/01_fetch_channel.ps1`, `scripts/setup_vendor_vagdhenu.ps1`.

## Fine-tune + render (GPU)

```bash
# Vendor Vāgdhenu (blobless clone)
bash scripts/setup_vendor_vagdhenu.sh   # or ./scripts/setup_vendor_vagdhenu.ps1
export SVAVANI_VAGDHENU_ROOT=$PWD/vendor/vagdhenu
(cd "$SVAVANI_VAGDHENU_ROOT" && bash scripts/setup.sh)   # CUDA torch, weights

# Fine-tune (hours on a mid NVIDIA GPU — not training from scratch)
bash scripts/05_finetune.sh

# Render a sample shard (Devanagari padas)
bash scripts/06_render_sample.sh
```

Compute ballpark (single fine-tune path): **8–16 GB VRAM** comfortable; **100 GB+** disk for audio-only channel dumps; clean **1–3+ hours** labeled speech beats noisy volume.

## Config

[`configs/default.yaml`](configs/default.yaml) — channel id, paths, Demucs model, clip lengths, train hyperparams.

Ethics switches:

```yaml
ethics:
  own_voice_only: true
  refuse_foreign_channel_without_flag: true
```

## Relationship to Vāgdhenu

| Piece | Where it lives |
|-------|----------------|
| Meter-aware Sanskrit text frontend | Vāgdhenu `src/prep_text.py` |
| Reference-bank chant style | Vāgdhenu `src/reference_bank` → replace with **your** bank from `svavani references` |
| IndicF5 fine-tune | Vāgdhenu `training/finetune_indicf5.py` (wrapped by `svavani train`) |
| Batch render | Vāgdhenu `src/render.py` (wrapped by `svavani render`) |
| YouTube → clips → manifests | **This repo** |

Please cite and star upstream Vāgdhenu if you publish results. Weights and demo policies follow their model card / ethics note.

## Ethics

See [`CODE_OF_ETHICS.md`](CODE_OF_ETHICS.md). **Own voice only** for public models/demos.
Do not use this project to impersonate others or to scrape channels you do not own.

## Development

```bash
pip install -e ".[dev]"
pytest -q
python -m svavani.cli doctor -c configs/default.yaml
```

## License

Apache License 2.0 — `LICENSE`. Third-party notices — `NOTICE`.

## Acknowledgements

- [Vāgdhenu](https://github.com/prathoshap/vagdhenu) — Prof. Prathosh A.P. / contributors  
- [AI4Bharat IndicF5](https://github.com/ai4bharat/IndicF5), [F5-TTS](https://github.com/SWivid/F5-TTS), [NVIDIA BigVGAN](https://github.com/NVIDIA/BigVGAN)  
- [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Demucs](https://github.com/facebookresearch/demucs)
