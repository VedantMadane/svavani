# Training

## Prerequisites

- NVIDIA GPU, CUDA 12.x recommended (same class as Vāgdhenu)
- Vendor clone: `bash scripts/setup_vendor_vagdhenu.sh`
- Inside Vāgdhenu: `bash scripts/setup.sh` (torch, IndicF5, BigVGAN, weights)

## Fine-tune

```bash
export SVAVANI_VAGDHENU_ROOT=$PWD/vendor/vagdhenu
svavani train -c configs/default.yaml --data-dir data/manifests/indicf5_train
```

This invokes Vāgdhenu `training/finetune_indicf5.py` with warm-start weights from
`CHAMP_ROOT` / `models/`.

Reduce `train.batch_size` in `configs/default.yaml` if you OOM (try 2400–4800 on 8–12 GB).

## Render

Prepare a shard JSON (see `examples/sample_shard.json`), then:

```bash
svavani render -c configs/default.yaml --shard examples/sample_shard.json
```

Copy your `data/references/bank` meter wavs into the Vāgdhenu reference bank layout
(or set paths per Vāgdhenu docs) so style matches your channel.

## Compute ballpark

See the project README. Fine-tunes are hours on a single mid GPU, not from-scratch training.
