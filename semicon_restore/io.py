from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image
import torch

SUPPORTED = {".npy", ".png", ".tif", ".tiff", ".jpg", ".jpeg"}


def list_images(folder: str | Path) -> list[Path]:
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {root}")
    files = sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED)
    if not files:
        raise FileNotFoundError(f"No supported images found in: {root}")
    return files


def load_image(path: str | Path) -> torch.Tensor:
    path = Path(path)
    if path.suffix.lower() == ".npy":
        array = np.load(path, allow_pickle=False).astype(np.float32, copy=False)
    else:
        array = np.asarray(Image.open(path).convert("F"), dtype=np.float32)
        if array.max(initial=0.0) > 2.0:
            array /= 255.0
    array = np.squeeze(array)
    if array.ndim != 2:
        raise ValueError(f"Expected a single-channel 2D image, got {array.shape}: {path}")
    return torch.from_numpy(np.ascontiguousarray(array))[None]


def save_image(tensor: torch.Tensor, output: str | Path, source_suffix: str = ".npy") -> None:
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    array = tensor.detach().float().cpu().squeeze().clamp(0, 1).numpy().astype(np.float32)
    if source_suffix.lower() == ".npy" or output.suffix.lower() == ".npy":
        np.save(output.with_suffix(".npy"), array)
    else:
        Image.fromarray(np.round(array * 65535).astype(np.uint16), mode="I;16").save(output)

