# AGENTS.md — SvaVāṇī

Guidance for human and AI contributors.

## Mission
Train / fine-tune a **metered Sanskrit chant TTS** voice that sounds like the **channel owner's**
recitation, using audio from **their** YouTube channel, while reusing Vāgdhenu's text frontend
and IndicF5/BigVGAN stack.

## Non-goals
- Cloning other people's voices
- Shipping copyrighted audio blobs in git
- Training a foundation model from scratch (we fine-tune / voice-steer)

## Stack order of authority
1. This repo's `configs/` and `src/svavani/`
2. Vendor Vāgdhenu (`prep_text`, `render*`, `training/finetune_indicf5.py`)
3. IndicF5 / F5-TTS / BigVGAN upstream docs

## Safety
- Default channel id in config is the owner's; scripts refuse other channels unless `--i-own-this-channel` is set.
- Never commit raw downloads under `data/`.

## Verification
```bash
pytest -q
python -m svavani.cli --help
```
