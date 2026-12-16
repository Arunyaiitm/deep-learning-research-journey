"""Exp 11 (Person B version): stimuli for the human imperceptibility study.

For N clean-correct ImageNet-mini images (offset chosen so they were never used in the
benchmark folds), attack ConvNeXt-B with 5 methods and save every image as an 8-bit PNG:
  v2 (k=6000), paper_sign (CoCoGen, k=4310), repo (released loop, k=4310),
  saif (k=6000), pgd (dense l_inf).  All eps = 8/255 (repo overshoots, as released).
Plus attention checks: clean image vs. a clearly visible change (dense noise of +-40/255).

Output: <out>/img/*.png and <out>/manifest.json with per-stimulus metrics computed on the
8-bit PNGs that people actually see (success, PSNR, pixels changed, l_inf).
"""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np, torch
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="convnext_base:IMAGENET1K_V1")
ap.add_argument("--data", required=True)
ap.add_argument("--n", type=int, default=16)
ap.add_argument("--offset", type=int, default=1000)
ap.add_argument("--n_checks", type=int, default=6)
ap.add_argument("--bs", type=int, default=8)
ap.add_argument("--device", default="cuda")
ap.add_argument("--methods", default="v2:6000,paper_sign:4310,repo:4310,saif:6000,pgd:0")
ap.add_argument("--saif_iters", type=int, default=100)
ap.add_argument("--out", default="study")
a = ap.parse_args()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cocogen_repro.core import (load_model, load_subset, runner_up, topk_mask, cocogen_paper,
                                repo_main_attack, pgd_linf)
from cocogen_repro.v2 import cocogen_v2
from cocogen_repro.bench import saif

dev = a.device
model = load_model(a.model, normalize=True, source="torchvision").to(dev).eval()
out = Path(a.out); (out / "img").mkdir(parents=True, exist_ok=True)

# candidate pool: images after the benchmark folds (offsets 200-1000 were used), same seed-0 order
X, Y, NM = load_subset(a.data, a.offset + 4 * a.n, 0, layout="folder")
X, Y, NM = X[a.offset:], Y[a.offset:], NM[a.offset:]
with torch.no_grad():
    pred = torch.cat([model(X[i:i + a.bs].to(dev)).argmax(1).cpu() for i in range(0, len(X), a.bs)])
keep = (pred == Y).nonzero().flatten()[: a.n]
assert len(keep) == a.n, f"only {len(keep)} clean-correct images in the pool"
X, Y, NM = X[keep], Y[keep], [NM[i] for i in keep.tolist()]
print(f"{a.n} clean-correct images from offset {a.offset}", flush=True)


def q8(x):                       # what the participant sees
    return (x.clamp(0, 1) * 255).round().to(torch.uint8)


def save(t8, name):
    Image.fromarray(t8.permute(1, 2, 0).cpu().numpy()).save(out / "img" / name, optimize=True)


def attack(meth, k, x, y, i):
    if meth == "v2":
        return cocogen_v2(model, x, y, k, 25, iters=30)
    if meth == "saif":
        return saif(model, x, y, k, T=a.saif_iters)
    if meth == "pgd":
        return pgd_linf(model, x, y, gen=torch.Generator().manual_seed(i))
    if meth == "paper_sign":
        return cocogen_paper(model, x, y, k, 25, step="sign")
    if meth == "repo":
        return repo_main_attack(model, x, y, k, 25, gen=torch.Generator().manual_seed(i))
    raise ValueError(meth)


stimuli = []
for j in range(a.n):
    save(q8(X[j]), f"clean_{j:02d}.png")
for run in a.methods.split(","):
    meth, k = run.split(":"); k = int(k); t0 = time.time()
    for i in range(0, a.n, a.bs):
        x, y = X[i:i + a.bs].to(dev), Y[i:i + a.bs].to(dev)
        xa = attack(meth, k, x, y, i)
        xa = xa[0] if isinstance(xa, tuple) else xa
        c8, a8 = q8(x), q8(xa)
        with torch.no_grad():
            p = model(a8.float() / 255).argmax(1)
        for b in range(x.shape[0]):
            j = i + b
            d = (a8[b].int() - c8[b].int())
            mse = (d.float() / 255).pow(2).mean().item()
            rec = dict(id=f"{meth}_{j:02d}", kind="attack", method=meth, k=k, image=j, file=NM[j],
                       clean=f"clean_{j:02d}.png", altered=f"{meth}_{j:02d}.png",
                       success=bool(p[b].item() != y[b].item()),
                       psnr=float(10 * np.log10(1 / mse)) if mse > 0 else 99.0,
                       pixels_changed=int((d.abs().amax(0) > 0).sum().item()),
                       linf255=int(d.abs().max().item()))
            save(a8[b], rec["altered"]); stimuli.append(rec)
    s = [r for r in stimuli if r["method"] == meth]
    print(f"{meth}: ASR {100 * np.mean([r['success'] for r in s]):.1f}%  PSNR {np.mean([r['psnr'] for r in s]):.2f}  "
          f"pixels {np.mean([r['pixels_changed'] for r in s]):.0f}  ({time.time() - t0:.0f}s)", flush=True)

# attention checks: obvious dense noise, on images spread across the set
g = torch.Generator().manual_seed(123)
for c in range(a.n_checks):
    j = (c * a.n) // a.n_checks
    noise = (torch.randint(0, 2, X[j].shape, generator=g).float() * 2 - 1) * 40 / 255
    a8 = q8(X[j] + noise); c8 = q8(X[j]); d = a8.int() - c8.int()
    rec = dict(id=f"check_{c}", kind="check", method="check", k=0, image=j, file=NM[j],
               clean=f"clean_{j:02d}.png", altered=f"check_{c}.png", success=None,
               psnr=float(10 * np.log10(1 / (d.float() / 255).pow(2).mean().item())),
               pixels_changed=int((d.abs().amax(0) > 0).sum().item()), linf255=int(d.abs().max().item()))
    save(a8, rec["altered"]); stimuli.append(rec)

json.dump(dict(model=a.model, n_images=a.n, offset=a.offset, methods=a.methods, eps="8/255",
               stimuli=stimuli), open(out / "manifest.json", "w"), indent=1)
print("saved", len(stimuli), "stimuli to", out)
