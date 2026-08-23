# Dataset guide

## Source

Default config points at YouTube channel `UCUM6VLeuCe22Doink_9G27Q` (project author).
Only run `svavani fetch` on channels you own.

## Labels (Devanagari)

`data/manifests/clips_unlabeled.csv` is produced by `svavani segment`.

Fill `text_devanagari` with the exact words chanted in each clip.

Recommended workflow for fixed editions (e.g. a Mahābhārata recension):

1. Keep a verse index CSV: `verse_id,text_devanagari`
2. Add `verse_id` on each clip row while listening
3. `svavani merge-verses --clips-csv ... --verse-map ...`

Avoid blind ASR as ground truth for sandhi-heavy Sanskrit; use ASR only as a cut helper.

## Quality filters

- Prefer dry solo voice (Demucs helps when tanpura/hall is present)
- Drop clipped, multi-speaker, or heavily FX'd segments
- Keep clips roughly 2–15 s for fine-tunes
- Rebuild `data/references/bank` from your best meter examples

## Target sizes (rule of thumb)

| Goal | Clean labeled audio |
|------|---------------------|
| Smoke voice match | 15–40 min |
| Usable chant clone | 1–3 h |
| Stronger generalization | 5–15 h diverse ślokas |
