from __future__ import annotations

import argparse, json, random, time
from contextlib import nullcontext
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader
from semicon_restore import SemiconRestoreNet
from semicon_restore.data import PairedDataset
from semicon_restore.losses import RestorationLoss
from semicon_restore.metrics import metrics


def args():
    p=argparse.ArgumentParser()
    p.add_argument("--data-root", default="data/official/train")
    p.add_argument("--epochs", type=int, default=40); p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--patch-size", type=int, default=48); p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--channels", type=int, default=32); p.add_argument("--blocks", type=int, default=6)
    p.add_argument("--workers", type=int, default=4); p.add_argument("--seed", type=int, default=42)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    p.add_argument("--output", default="weights/semiconrestore_x2.pt")
    return p.parse_args()


def main():
    a=args(); random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(a.seed)
    device=torch.device(a.device); root=Path(a.data_root)
    names=sorted(p.name for p in (root/'NoisyLR').glob('*.npy') if (root/'GT'/p.name).exists())
    rng=random.Random(a.seed); rng.shuffle(names); cut=max(1,int(.9*len(names)))
    train_ds=PairedDataset(root,names[:cut],a.patch_size,True); val_ds=PairedDataset(root,names[cut:],0,False)
    common=dict(batch_size=a.batch_size,num_workers=a.workers,pin_memory=device.type=='cuda',persistent_workers=a.workers>0)
    train_dl=DataLoader(train_ds,shuffle=True,drop_last=True,**common); val_dl=DataLoader(val_ds,shuffle=False,**common)
    model=SemiconRestoreNet(a.channels,a.blocks).to(device, memory_format=torch.channels_last)
    criterion=RestorationLoss().to(device); opt=torch.optim.AdamW(model.parameters(),lr=a.lr,weight_decay=1e-4)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.epochs,eta_min=1e-6)
    scaler=torch.cuda.amp.GradScaler(enabled=device.type=='cuda' and a.amp); best=-1.; out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    for epoch in range(1,a.epochs+1):
        model.train(); losses=[]; started=time.perf_counter()
        for lr,gt in train_dl:
            lr=lr.to(device,non_blocking=True,memory_format=torch.channels_last); gt=gt.to(device,non_blocking=True,memory_format=torch.channels_last)
            opt.zero_grad(set_to_none=True)
            ctx=torch.autocast('cuda',dtype=torch.float16) if scaler.is_enabled() else nullcontext()
            with ctx: pred=model(lr); loss=criterion(pred,gt)
            scaler.scale(loss).backward(); scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
            scaler.step(opt); scaler.update(); losses.append(loss.item())
        sched.step(); model.eval(); totals={'psnr':0.,'ssim':0.,'mae':0.}; count=0
        with torch.inference_mode():
            for lr,gt in val_dl:
                lr=lr.to(device,memory_format=torch.channels_last); gt=gt.to(device,memory_format=torch.channels_last); m=metrics(model(lr),gt)
                for k in totals: totals[k]+=m[k]*len(lr)
                count+=len(lr)
        totals={k:v/count for k,v in totals.items()}; summary={'epoch':epoch,'loss':sum(losses)/len(losses),**totals,'seconds':time.perf_counter()-started}
        print(json.dumps(summary))
        if totals['ssim']>best:
            best=totals['ssim']; torch.save({'model':model.state_dict(),'config':{'channels':a.channels,'blocks':a.blocks,'scale':2},'metrics':totals,'epoch':epoch,'seed':a.seed},out)


if __name__=='__main__': main()

