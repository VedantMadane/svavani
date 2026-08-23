# Architecture

```
YouTube (your channel)
        │  yt-dlp audio-only
        ▼
   data/raw_audio/*.wav
        │  Demucs vocals
        ▼
   data/vocals/**/vocals.wav
        │  silence segment
        ▼
   data/clips/*.wav  + clips_unlabeled.csv
        │  label Devanagari (manual / verse map / ASR assist)
        ▼
   clips_labeled.csv
        │  svavani dataset
        ▼
   data/manifests/indicf5_train/{wavs,metadata.csv}
        │  Vāgdhenu training/finetune_indicf5.py
        ▼
   data/checkpoints/indicf5_ft
        │  Vāgdhenu src/render.py + your reference bank
        ▼
   data/renders/*.wav   (chant in *your* voice)
```

## Why Vāgdhenu

[Vāgdhenu](https://github.com/prathoshap/vagdhenu) already solved metered Sanskrit chant TTS
(DiT / IndicF5 + BigVGAN, Kannada-routed text frontend, meter-conditioned reference bank).
SvaVāṇī does not re-implement that stack. It adds the **owner-channel data factory** and a
thin orchestration layer so you can **voice-steer** the same architecture with your own
parāyaṇa.

## Mahābhārata-scale text

Epic text has little line repetition. Do **not** try to memorize every śloka in the dataset.
Aim for **phonetic + style coverage**: diverse clean ślokas in your voice with **accurate**
Devanagari labels. Hold out verses to test generalization.
