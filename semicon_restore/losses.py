from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


def ssim(x: torch.Tensor, y: torch.Tensor, window: int = 7) -> torch.Tensor:
    pad = window // 2
    mu_x = F.avg_pool2d(x, window, 1, pad)
    mu_y = F.avg_pool2d(y, window, 1, pad)
    var_x = F.avg_pool2d(x*x, window, 1, pad) - mu_x*mu_x
    var_y = F.avg_pool2d(y*y, window, 1, pad) - mu_y*mu_y
    cov = F.avg_pool2d(x*y, window, 1, pad) - mu_x*mu_y
    c1, c2 = 0.01**2, 0.03**2
    return (((2*mu_x*mu_y+c1)*(2*cov+c2))/((mu_x.square()+mu_y.square()+c1)*(var_x+var_y+c2))).mean()


class RestorationLoss(nn.Module):
    def __init__(self):
        super().__init__()
        sx = torch.tensor([[-1.,0.,1.],[-2.,0.,2.],[-1.,0.,1.]])[None,None]
        self.register_buffer("sx", sx)

    def forward(self, pred, target):
        charbonnier = torch.sqrt((pred-target).square() + 1e-6).mean()
        gx_p = F.conv2d(pred, self.sx, padding=1)
        gx_t = F.conv2d(target, self.sx, padding=1)
        gy_p = F.conv2d(pred, self.sx.transpose(-1,-2), padding=1)
        gy_t = F.conv2d(target, self.sx.transpose(-1,-2), padding=1)
        edge = F.l1_loss(gx_p, gx_t) + F.l1_loss(gy_p, gy_t)
        return charbonnier + 0.15*(1-ssim(pred, target)) + 0.05*edge

