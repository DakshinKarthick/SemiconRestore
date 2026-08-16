from __future__ import annotations

import random
from pathlib import Path
import torch
from torch.utils.data import Dataset
from .io import load_image


class PairedDataset(Dataset):
    def __init__(self, root: str | Path, names: list[str] | None = None, patch_size: int = 48, augment: bool = True):
        root = Path(root)
        self.lr_dir, self.gt_dir = root / "NoisyLR", root / "GT"
        available = sorted(p.name for p in self.lr_dir.glob("*.npy") if (self.gt_dir / p.name).exists())
        self.names = names if names is not None else available
        if not self.names:
            raise FileNotFoundError(f"No paired .npy files under {root}")
        self.patch_size, self.augment = patch_size, augment

    def __len__(self):
        return len(self.names)

    def __getitem__(self, index):
        name = self.names[index]
        lr, gt = load_image(self.lr_dir / name), load_image(self.gt_dir / name)
        if self.patch_size and self.patch_size < lr.shape[-1]:
            top = random.randint(0, lr.shape[-2] - self.patch_size)
            left = random.randint(0, lr.shape[-1] - self.patch_size)
            lr = lr[:, top:top+self.patch_size, left:left+self.patch_size]
            gt = gt[:, 2*top:2*(top+self.patch_size), 2*left:2*(left+self.patch_size)]
        if self.augment:
            if random.random() < 0.5: lr, gt = lr.flip(-1), gt.flip(-1)
            if random.random() < 0.5: lr, gt = lr.flip(-2), gt.flip(-2)
            k = random.randrange(4)
            if k: lr, gt = torch.rot90(lr, k, (-2, -1)), torch.rot90(gt, k, (-2, -1))
        return lr, gt

