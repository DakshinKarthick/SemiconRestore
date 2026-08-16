from __future__ import annotations

import argparse
from contextlib import nullcontext
from pathlib import Path
import time
import torch
from semicon_restore import SemiconRestoreNet
from semicon_restore.io import list_images, load_image, save_image


def parse_args():
    p = argparse.ArgumentParser(description="KLA PS01 folder-to-folder image restoration")
    p.add_argument("--input-dir", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--weights", default="weights/semiconrestore_x2.pt")
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    return p.parse_args()


def load_model(weights: str, device: torch.device):
    ckpt = torch.load(weights, map_location="cpu", weights_only=False)
    cfg = ckpt.get("config", {})
    model = SemiconRestoreNet(channels=cfg.get("channels", 32), blocks=cfg.get("blocks", 6))
    model.load_state_dict(ckpt["model"])
    return model.eval().to(device, memory_format=torch.channels_last)


def main():
    args = parse_args()
    device = torch.device(args.device)
    if device.type == "cuda":
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        torch.backends.cudnn.benchmark = True
    files = list_images(args.input_dir)
    output = Path(args.output_dir); output.mkdir(parents=True, exist_ok=True)
    model = load_model(args.weights, device)
    start = time.perf_counter()
    with torch.inference_mode():
        for offset in range(0, len(files), args.batch_size):
            group = files[offset:offset+args.batch_size]
            batch = torch.stack([load_image(p) for p in group]).to(device, memory_format=torch.channels_last)
            context = torch.autocast("cuda", dtype=torch.float16) if device.type == "cuda" and args.amp else nullcontext()
            with context: restored = model(batch)
            for image, source in zip(restored, group):
                save_image(image, output / source.name, source.suffix)
    if device.type == "cuda": torch.cuda.synchronize()
    elapsed = time.perf_counter()-start
    print(f"Restored {len(files)} images in {elapsed:.3f}s ({1000*elapsed/len(files):.2f} ms/image) -> {output.resolve()}")


if __name__ == "__main__": main()

