# Experiment log

| Run | Data | Model | Objective | Status |
|---|---|---|---|---|
| baseline-00 | First 320 official paired samples | Bicubic path (zero residual) | PSNR 22.9112, SSIM 0.5703, MAE 0.05467 | Reproducible sanity baseline |

Test inference smoke run: 400 official `NoisyLR` files restored on local CPU in 276.330 seconds (690.82 ms/image). This CPU number is a functional check, not the organizer's H100 throughput score.

Add every run here with the commit, seed, hardware, wall time, PSNR, SSIM, MAE/LPIPS, and checkpoint path. Do not report test-set quality metrics because its ground truth is hidden.
