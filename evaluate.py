from __future__ import annotations
import argparse
from pathlib import Path
import torch
from infer import load_model
from semicon_restore.io import list_images, load_image
from semicon_restore.metrics import metrics


def main():
    p=argparse.ArgumentParser(); p.add_argument('--input-dir',required=True); p.add_argument('--gt-dir',required=True)
    p.add_argument('--weights',default='weights/semiconrestore_x2.pt'); p.add_argument('--limit',type=int,default=0)
    p.add_argument('--batch-size',type=int,default=32)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu'); a=p.parse_args()
    files=list_images(a.input_dir); files=files[:a.limit] if a.limit else files; device=torch.device(a.device); model=load_model(a.weights,device)
    total={'psnr':0.,'ssim':0.,'mae':0.}; used=0
    pairs=[(f,Path(a.gt_dir)/f.name) for f in files if (Path(a.gt_dir)/f.name).exists()]
    with torch.inference_mode():
        for start in range(0,len(pairs),a.batch_size):
            group=pairs[start:start+a.batch_size]
            lr=torch.stack([load_image(x) for x,_ in group]).to(device)
            gt=torch.stack([load_image(y) for _,y in group]).to(device)
            pred=model(lr)
            for index in range(len(group)):
                m=metrics(pred[index:index+1],gt[index:index+1])
                for k in total: total[k]+=m[k]
            used+=len(group)
    if not used: raise RuntimeError('No input/ground-truth filename pairs found')
    print(' '.join(f'{k.upper()}={v/used:.6f}' for k,v in total.items()),f'N={used}')


if __name__=='__main__': main()
