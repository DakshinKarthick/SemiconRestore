from __future__ import annotations
import math
import torch
from .losses import ssim


def metrics(pred: torch.Tensor, target: torch.Tensor) -> dict[str, float]:
    mse = torch.mean((pred-target).square()).item()
    return {"psnr": -10*math.log10(max(mse, 1e-12)), "ssim": ssim(pred, target).item(), "mae": torch.mean(torch.abs(pred-target)).item()}

