# Person B (Arunya): Kaggle results for ConvNeXt-Base and ViT-B/16

Run on Kaggle (Tesla T4). Dataset: ImageNet-mini val (`ifigotin/imagenetmini-1000`). Weights: torchvision `IMAGENET1K_V1`.
Notebook: [`../notebooks/personB_kaggle.ipynb`](../notebooks/personB_kaggle.ipynb), run four times:

| Run | Date | `PART` | What it ran |
|---|---|---|---|
| Part 1 | Dec 6-7 | `1` | Official scripts (`cocogen.py`, `ablation_cocogen.py`, transfer as released) |
| Part 2 | Dec 6-7 | `2` | Harness K1, K2 (both models), K3 (ConvNeXt-B) |
| Fill A | Dec 13-14 | `fillA` | Transfer with paper Table 7 sources, ViT-B/16 K3 ablations, ConvNeXt-B K3 `tau0` on fold 2 |
| Fill CW | Dec 13-14 | `fillCW` | C&W baseline (kappa 0/5/10/20) on both models |

Parts 1 and 2 were stopped by Kaggle's 12-hour limit. Fill A and Fill CW ran the missing pieces and both finished cleanly; the only "ERROR" lines in their logs are pip dependency warnings. The only part not run is DeepFool on ConvNeXt-B and ViT-B/16, which is too slow for a 12-hour session. K3 covers folds 1-2 (400 images) for both models.

| Folder | What it contains |
|---|---|
| `official_scripts/` | Outputs of the official scripts at commit `327b40d`: `B_cocogen.log`, `attack_results_comprehensive.csv`, plots, `ablation/`, `transfer_asreleased/`, `transfer_table7/`, plus `PATCHES.md` (the only lines changed) and `pip_freeze.txt`. The patched `B_*.py` scripts are not included, because they are copies of the official code. |
| `harness/K1` | Official loop on the official protocol (first 1,000 files, raw [0,1] inputs) |
| `harness/K2` | Corrected protocol: normalised inputs, 5 disjoint folds of 200 (fold 0 picks k; folds 1-4 reported) |
| `harness/K3` | Ablations at k = 4,310, ConvNeXt-B and ViT-B/16, folds 1-2 (400 images) |
| `baselines/` | C&W (torchattacks, l2, c = 1, 100 steps, lr 0.01), kappa 0/5/10/20, both models, folds 1-2 |
| `kaggle_logs/` | Full console logs of all four Kaggle runs |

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

## Transfer with paper Table 7 sources (`official_scripts/transfer_table7/`, 100 images)

`transferability_cocogen.py` with Table 7's sources (ResNet-50, ConvNeXt-B, EfficientNet-B0, ViT-B/16). Each cell is ours / paper.

| Source | k | White-box ASR % | ResNet-50 | MobileNet-v2 | ShuffleNet-v2 | DenseNet-121 | ViT-B/16 | SSIM | LPIPS |
|---|---|---|---|---|---|---|---|---|---|
| ResNet-50 | 100 | 33.3 / 33.3 | - | 52 / 52 | 59 / 59 | 25 / 25 | 13 / 13 | 0.9993 / 0.9980 | 0.0003 / 0.0004 |
| ResNet-50 | 1000 | 89.4 / 89.4 | - | 52 / 50 | 61 / 63 | 32 / 29 | 14 / 13 | 0.9934 / 0.9925 | 0.0042 / 0.0042 |
| ResNet-50 | 5000 | 100 / 100 | - | 56 / 57 | 71 / 69 | 35 / 37 | 15 / 16 | 0.9700 / 0.9702 | 0.0222 / 0.0218 |
| ConvNeXt-B | 100 | 9.6 / 10.6 | 33 / 35 | 51 / 49 | 60 / 59 | 23 / 23 | 13 / 13 | 0.9992 / 0.9980 | 0.0003 / 0.0004 |
| ConvNeXt-B | 1000 | 63.8 / 64.9 | 36 / 33 | 48 / 46 | 59 / 58 | 23 / 24 | 13 / 13 | 0.9931 / 0.9921 | 0.0036 / 0.0036 |
| ConvNeXt-B | 5000 | 100 / 100 | 42 / 38 | 49 / 48 | 60 / 61 | 26 / 26 | 16 / 17 | 0.9691 / 0.9688 | 0.0193 / 0.0198 |
| EfficientNet-B0 | 100 | 20.3 / 20.3 | 36 / 35 | 52 / 52 | 58 / 58 | 23 / 23 | 13 / 14 | 0.9995 / 0.9983 | 0.0002 / 0.0004 |
| EfficientNet-B0 | 1000 | 78.4 / 79.7 | 47 / 47 | 64 / 65 | 66 / 66 | 26 / 26 | 15 / 16 | 0.9954 / 0.9944 | 0.0027 / 0.0029 |
| EfficientNet-B0 | 5000 | 98.6 / 100 | 52 / 55 | 74 / 76 | 74 / 76 | 37 / 40 | 19 / 19 | 0.9777 / 0.9773 | 0.0150 / 0.0157 |
| ViT-B/16 | 100 | 10.3 / 14.9 | 34 / 34 | 51 / 49 | 59 / 59 | 21 / 21 | - | 0.9993 / 0.9980 | 0.0003 / 0.0004 |
| ViT-B/16 | 1000 | 46.0 / 55.2 | 35 / 36 | 49 / 49 | 59 / 61 | 24 / 25 | - | 0.9934 / 0.9925 | 0.0042 / 0.0046 |
| ViT-B/16 | 5000 | 96.6 / 98.9 | 36 / 36 | 48 / 49 | 58 / 56 | 26 / 29 | - | 0.9711 / 0.9708 | 0.0232 / 0.0254 |

Table 7 reproduces. The CNN sources are within about 1-3 points (many cells are exact). The only real gap is the ViT-B/16 white-box ASR at k = 100 and k = 1000 (10.3 / 46.0 vs 14.9 / 55.2). The script's extra "T sweep" (`table2_steps_effect.csv`) shows T barely matters beyond T = 10.

The black-box numbers on the CNN targets are high even at k = 100, where white-box ASR is only 10-33%. These targets misclassify many of the 100 images even before any attack, and the script counts that as success. Read them as an upper bound, not as pure transfer.

## Harness K3: ablations (k = 4,310, folds 1-2, 400 images)

Mean over the two folds. Pixels changed = pixels with any channel changed by at least 0.5/255 after 8-bit rounding.

| Variant | ConvNeXt-B ASR % | PSNR dB | SSIM | Pixels changed | ViT-B/16 ASR % | PSNR dB | SSIM | Pixels changed |
|---|---|---|---|---|---|---|---|---|
| Full (margin, Top-k, P_f tau = 25) | 100.0 | 40.60 | 0.967 | 25,247 | 98.5 | 39.32 | 0.955 | 41,844 |
| No P_f | 100.0 | 41.45 | 0.972 | 4,307 | 99.7 | 41.15 | 0.969 | 4,302 |
| tau = 0 (P_f passes everything) | 100.0 | 41.45 | 0.972 | 4,380 | 99.7 | 41.14 | 0.969 | 4,376 |
| tau = 55 | 98.5 | 39.30 | 0.958 | 37,076 | 83.5 | 38.76 | 0.948 | 43,072 |
| CE loss instead of margin | 99.1 | 40.62 | 0.967 | 25,024 | 96.0 | 39.36 | 0.955 | 41,726 |
| Dynamic target class | 100.0 | 40.61 | 0.967 | 25,250 | 98.5 | 39.33 | 0.955 | 41,825 |
| Entry mask (k x 3 entries) | 99.7 | 40.75 | 0.968 | 26,323 | 99.4 | 39.33 | 0.955 | 41,094 |
| Random mask (same k) | 88.7 | 41.04 | 0.974 | 38,666 | 67.2 | 40.48 | 0.969 | 41,702 |
| No mask (dense) | 100.0 | 30.91 | 0.803 | 50,001 | 100.0 | 31.08 | 0.807 | 49,952 |

- The gradient-ranked mask is the component that matters. A random mask of the same size loses 11 points of ASR on ConvNeXt-B and 31 points on ViT-B/16.
- **P_f does not help.** Removing it gives +0.9 dB (ConvNeXt-B) and +1.8 dB (ViT-B/16) and keeps the perturbation truly sparse (about 4,300 pixels instead of 25-42k). Paper Table 9 reports the opposite (-2.3 to -5.2 dB without P_f).
- **Margin vs CE makes almost no difference** in quality (within 0.05 dB). CE costs 1-2.5 points of ASR. Paper Table 10 reports -8.0 to -10.7 dB for CE.
- This is the same pattern as Person A's ResNet-50 and EfficientNet-B0 results.

## C&W baseline (`baselines/`, folds 1-2, 400 images)

| Model | kappa | ASR % | PSNR dB | SSIM | LPIPS | max l-inf x255 | Pixels changed |
|---|---|---|---|---|---|---|---|
| ConvNeXt-B | 0 | 100.0 | 53.99 | 0.998 | 0.001 | 6.4 | 21,325 |
| ConvNeXt-B | 5 | 100.0 | 52.14 | 0.997 | 0.002 | 8.1 | 24,864 |
| ConvNeXt-B | 10 | 100.0 | 49.55 | 0.995 | 0.003 | 8.2 | 34,790 |
| ConvNeXt-B | 20 | 100.0 | 48.30 | 0.995 | 0.003 | 3.2 | 42,787 |
| ViT-B/16 | 0 | 100.0 | 55.01 | 0.998 | 0.002 | 6.9 | 16,799 |
| ViT-B/16 | 5 | 100.0 | 52.20 | 0.997 | 0.003 | 9.0 | 22,370 |
| ViT-B/16 | 10 | 100.0 | 50.22 | 0.996 | 0.005 | 9.7 | 28,798 |
| ViT-B/16 | 20 | 100.0 | 48.75 | 0.995 | 0.006 | 8.6 | 35,626 |

Paper Table 3 reports C&W at 65.3-85.5% ASR. Our C&W reaches 100% ASR on both models with higher PSNR (48-55 dB) than CoCoGen (39-44 dB). Caveat: C&W is an l2 attack with no l-inf cap, so it is not in CoCoGen's threat model (its l-inf reaches 9.7/255), and it is not sparse. The ASR gap to the paper most likely comes from different C&W settings (c, steps, learning rate), which the paper does not report. DeepFool was not run on these two models (too slow for 12 h).
