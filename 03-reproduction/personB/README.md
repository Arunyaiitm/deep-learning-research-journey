# Person B (Arunya): Kaggle results for ConvNeXt-Base and ViT-B/16

Run on Dec 6-7, 2026 on Kaggle (Tesla T4). Dataset: ImageNet-mini val (`ifigotin/imagenetmini-1000`). Weights: torchvision `IMAGENET1K_V1`.
Notebook: [`../notebooks/personB_kaggle.ipynb`](../notebooks/personB_kaggle.ipynb), run twice, with `PART = 1` and with `PART = 2`.

Both runs were stopped by Kaggle's 12-hour limit. Everything they wrote before the cutoff is here. Missing:

- the `transferability_cocogen.py` rerun with paper Table 7 sources (EfficientNet-B0 source)
- ViT-B/16 ablations in K3
- ConvNeXt-B K3 on folds 3-4 (only folds 1-2 were run)

The later runs `2conv`, `2vit`, `transfer7`, `baselines` and `cw_only` cover these gaps. They are added separately.

| Folder | What it contains |
|---|---|
| `official_scripts/` | Outputs of the official scripts at commit `327b40d` (50 images, as released): `B_cocogen.log`, `attack_results_comprehensive.csv`, plots, `ablation/`, `transfer_asreleased/`, plus `PATCHES.md` (the only lines changed) and `pip_freeze.txt`. The patched `B_*.py` scripts are not included, because they are copies of the official code. |
| `harness/K1` | Official loop on the official protocol (first 1,000 files, raw [0,1] inputs) |
| `harness/K2` | Corrected protocol: normalised inputs, 5 disjoint folds of 200 (fold 0 picks k; folds 1-4 reported) |
| `harness/K3` | Ablations at k = 4,310, ConvNeXt-B only, folds 1-2 (400 images) |
| `kaggle_logs/` | Full console logs of both Kaggle runs |

Summarise with:

```bash
python src/cocogen_repro/summarize.py 03-reproduction/personB/harness/K2 --skip-fold0
```

## Official scripts (50 images, as released)

| Script | Model | First k with 100% ASR | PSNR dB | SSIM | FID | l-inf x255 | Paper k* |
|---|---|---|---|---|---|---|---|
| `cocogen.py` | ConvNeXt-B | 3,960 | 44.12 | 0.985 | 3.90 | 9.3 | 7,580 |
| `cocogen.py` | ViT-B/16 | 14,450 (SSIM 0.948 < 0.95, so it fails the Eq. 19 gate) | 38.32 | 0.948 | 17.63 | 10.3 | 5,630 |
| `ablation_cocogen.py` (repeat search) | ConvNeXt-B | 3,530 | 44.56 | 0.986 | 3.55 | - | 7,580 |
| `ablation_cocogen.py` (repeat search) | ViT-B/16 | 12,670 | 38.82 | 0.954 | 14.08 | - | 5,630 |

- On ConvNeXt-B the released script finds a **smaller** k than reported.
- On ViT-B/16 it needs **about 2.2-2.6x** the reported k.
- l-inf exceeds 8/255 on both models.

**Transfer, as released (`transfer_asreleased/`):** the ResNet-50 source row reproduces Table 7 exactly (white-box 33.33 / 89.39 / 100%). The ConvNeXt-B source row is close (10.64 / 63.83 / 100% vs the paper's 10.6 / 64.9 / 100%).

The log shows the Vision Mamba source failed to load from timm. The script silently replaced it with **ViT-Small** ("Using ViT-Small as proxy"), so that row is not Vision Mamba.

## Harness K2: corrected protocol (held-out folds 1-4, mean ± SD)

| Model | Method | ASR % | PSNR dB | SSIM | LPIPS | l-inf x255 | Pixels changed ≥ 0.5/255 |
|---|---|---|---|---|---|---|---|
| ConvNeXt-B | PGD | 100.0 ± 0.0 | 33.50 ± 0.01 | 0.875 | 0.077 | 8.00 | 50,109 |
| ConvNeXt-B | MIM | 100.0 ± 0.0 | 30.53 ± 0.02 | 0.792 | 0.143 | 8.00 | 50,044 |
| ConvNeXt-B | CoCoGen, Eq. 14-17 as written, k = 4,310 | 5.0 ± 2.3 | 84.19 | 1.000 | 0.000 | 0.49 | 3 |
| ConvNeXt-B | CoCoGen + sign, k = 2,040 | 95.1 ± 0.6 | 44.07 ± 0.04 | 0.984 | 0.006 | 8.00 | 13,056 |
| ConvNeXt-B | CoCoGen + sign, k = 4,310 | 99.9 ± 0.3 | 40.64 ± 0.04 | 0.968 | 0.015 | 8.00 | 25,325 |
| ConvNeXt-B | CoCoGen + sign, k = 9,700 | 100.0 ± 0.0 | 36.93 ± 0.03 | 0.932 | 0.036 | 8.00 | 42,242 |
| ConvNeXt-B | Released loop, k = 4,310 | 99.3 ± 0.6 | 43.80 ± 0.04 | 0.983 | 0.007 | **9.39** | 7,544 |
| ViT-B/16 | PGD | 100.0 ± 0.0 | 33.14 ± 0.02 | 0.873 | 0.122 | 8.00 | 50,118 |
| ViT-B/16 | MIM | 100.0 ± 0.0 | 30.45 ± 0.02 | 0.796 | 0.205 | 8.00 | 50,042 |
| ViT-B/16 | CoCoGen, Eq. 14-17 as written, k = 4,310 | 3.0 ± 1.9 | 84.73 | 1.000 | 0.000 | 0.42 | 2 |
| ViT-B/16 | CoCoGen + sign, k = 2,040 | 87.7 ± 2.5 | 42.63 ± 0.02 | 0.976 | 0.016 | 8.00 | 27,867 |
| ViT-B/16 | CoCoGen + sign, k = 4,310 | 98.5 ± 0.4 | 39.34 ± 0.02 | 0.954 | 0.030 | 8.00 | 41,953 |
| ViT-B/16 | CoCoGen + sign, k = 9,700 | 100.0 ± 0.0 | 35.90 ± 0.03 | 0.912 | 0.059 | 8.00 | 48,473 |
| ViT-B/16 | Released loop, k = 4,310 | 88.9 ± 2.0 | 43.43 ± 0.06 | 0.980 | 0.014 | **10.20** | 11,132 |

Paper Table 2: ConvNeXt-B 100% / 44.16 dB, ViT-B 100% / 41.98 dB, SSIM 0.99, LPIPS 0.01.

## Harness K1: official loop on the first 1,000 files (raw inputs)

- **ConvNeXt-B:** 99.8% ASR at k = 4,310 and 100% from k = 6,000 (42.29 dB, SSIM 0.980).
- **ViT-B/16:** 87.8% at k = 4,310, 95.3% at k = 6,000 and 98.3% at k = 9,700. It never reaches 100%.
- **Eq. 14-17 as written** (no sign): 4.4% (ConvNeXt-B) and 2.5% (ViT-B/16).

## Harness K3: ablations (ConvNeXt-B, k = 4,310, folds 1-2, 400 images)

| Variant | ASR % | PSNR dB | SSIM | Pixels changed ≥ 0.5/255 |
|---|---|---|---|---|
| Full (margin, Top-k, P_f tau = 25) | 100.0 | 40.60 | 0.967 | about 25,200 |
| No P_f | 100.0 | 41.45 | 0.972 | about 4,300 |
| CE loss instead of margin | 99.1 | 40.62 | 0.967 | - |
| Random mask (same k) | 88.7 | 41.04 | 0.974 | - |
| No mask (dense) | 100.0 | 30.91 | 0.803 | - |
| tau = 55 | 98.5 | 39.30 | 0.958 | - |

The gradient-ranked mask is the component that matters. Removing P_f slightly improves quality and keeps the perturbation truly sparse. This is the same pattern as Person A's ResNet-50 and EfficientNet-B0 results.
