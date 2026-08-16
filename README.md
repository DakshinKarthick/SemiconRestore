# SemiconRestore — KLA PS01

Efficient 2× grayscale restoration for the SEMICON India Hackathon 2026. The model jointly suppresses speckle/Gaussian noise and reconstructs spatial detail. It is built for the official data contract: a `128×128` degraded `float32` NumPy array becomes a `256×256` restored array.

## Quick inference

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python infer.py --input-dir data/official/NoisyLR --output-dir outputs/test
```

The evaluator receives two positional concerns as explicit flags: an input directory and an output directory. Every `.npy`, `.png`, `.tif`, `.tiff`, `.jpg`, or `.jpeg` file is restored, and its base filename is preserved. NumPy inputs produce NumPy outputs. No source edit is required.

Linux / H100 example:

```bash
python infer.py --input-dir /data/Test_NoisyLR --output-dir /results --device cuda --batch-size 64 --amp
```

## Official data

Download the public KLA dataset from the [hackathon dataset folder](https://drive.google.com/drive/folders/1VKiFW-kDk9-q5XRPu3nrl08OM94EwzV6), then extract to:

```text
data/official/
├── train/
│   ├── GT/          # 3200 × 256×256 float32 .npy
│   └── NoisyLR/     # 3200 × 128×128 float32 .npy
└── NoisyLR/         # 400 test inputs
```

Do not clip degraded inputs while loading: values outside `[0,1]` carry information about the noise process. Output is constrained to `[0,1]` only after restoration.

## Train and validate

```bash
python train.py --data-root data/official/train --epochs 40 --batch-size 16 --patch-size 48 --amp
python evaluate.py --input-dir data/official/train/NoisyLR --gt-dir data/official/train/GT --weights weights/semiconrestore_x2.pt --limit 200
```

Training uses a seeded 90/10 split, paired geometric augmentation, random LR patches, AdamW, cosine decay, gradient clipping, AMP, and checkpointed optimizer/scheduler state. The objective combines Charbonnier reconstruction, SSIM structure, and Sobel edge losses. The checkpoint stores its configuration and validation metrics.

## Design

`SemiconRestoreNet` has two paths:

- a fixed bicubic 2× path for stable low-frequency reconstruction;
- a lightweight residual CNN with six residual channel-attention blocks and PixelShuffle for learned denoising/detail recovery.

The final residual layer is zero-initialized, so an untrained checkpoint is a safe bicubic baseline. The submitted checkpoint can be replaced by a trained checkpoint without changing the evaluator command.

## Repository layout

```text
infer.py                    standalone folder-to-folder evaluator
train.py                    reproducible training entry point
evaluate.py                 PSNR / SSIM / MAE validation
semicon_restore/            model, data, losses, and I/O
weights/                    loadable checkpoint
outputs/                    restored test outputs (generated locally)
tests/                      smoke tests
docs/EXPERIMENT_LOG.md      auditable experiment record
```

## Verification

```bash
pytest -q
python infer.py --help
python train.py --help
```

## Reproducibility notes

- Python 3.10+ and PyTorch 2.4.1 are supported.
- `--seed 42` controls Python, NumPy, split, and PyTorch randomness.
- CUDA uses TF32 and channels-last tensors; `--amp` uses FP16 autocast.
- Results in the presentation must be treated as baseline/sanity-check values unless they were produced by the final trained checkpoint on a held-out official split.

## License and attribution

Code in this repository is provided for the SEMICON India Hackathon 2026. Dataset ownership and usage remain subject to the organizers' terms. Research references are listed in `docs/REFERENCES.md`.

