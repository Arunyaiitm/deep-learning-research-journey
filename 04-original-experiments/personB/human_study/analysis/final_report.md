# Human imperceptibility study: final results (ConvNeXt-B, Person B)

Collected 16 Dec 2026, 11:30-18:05, through a self-hosted web page. **61 people took part; 53 passed every attention check and form the main analysis set**; 8 were excluded.

**Task (two-alternative forced choice).** Each screen shows the same photo twice: one is the original, the other has an adversarial perturbation. The participant clicks the photo that has something added and rates confidence (1 = guess, 3 = sure). Picking the altered photo 50% of the time means it cannot be seen; 100% means it is always seen.

**Stimuli.** 16 ImageNet validation images that ConvNeXt-B classifies correctly, each attacked by five methods at eps = 8/255 (Top-k mask with high-pass tau = 25 for the CoCoGen variants), every attack succeeding (100% ASR). Six heavy-noise attention checks (+-40/255, 16.5 dB). Pool: 80 attack pairs + 6 checks.

**Procedure.** One practice screen with feedback (not scored), then 12 scored screens per person: 2 per method on different photos plus 2 attention checks, in random order with random left/right placement. The first participant took an earlier 86-screen version (6 checks, one miss allowed).

**Exclusion.** Anyone who missed an attention check (with 6 checks: more than one) is excluded, because those checks are impossible to miss when paying attention.

Main set: 53 people (41 laptop/desktop, 12 phone), 530 attack trials (106 per method). Median time 1.7 min per person.

Excluded: 8 (7 phone, 1 laptop): P02 (4/6 checks), P06 (0/2 checks), P08 (0/2 checks), P11 (0/2 checks), P16 (1/2 checks), P18 (1/2 checks), P32 (1/2 checks), P58 (1/2 checks).

## 1. Main result: how often people spotted each attack

| Method | k | Mean PSNR (dB) | Mean pixels changed | Trials | Spotted % | 95% CI (Wilson) | 95% CI (by person) | p vs 50% | p (Holm) | Mean confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| CoCoGen-v2 (ours) | 6000 | 41.7 | 5,666 | 106 | **60.4** | 50.9-69.2 | 50-71 | 0.020 | 0.082 | 2.13 |
| CoCoGen (paper) | 4310 | 40.5 | 27,054 | 106 | **57.5** | 48.0-66.5 | 49-66 | 0.072 | 0.217 | 2.01 |
| CoCoGen released loop | 4310 | 43.6 | 8,358 | 106 | **55.7** | 46.2-64.8 | 45-66 | 0.143 | 0.217 | 1.95 |
| SAIF | 6000 | 44.4 | 6,000 | 106 | **56.6** | 47.1-65.6 | 46-66 | 0.103 | 0.217 | 1.94 |
| PGD (dense) | all | 33.4 | 50,097 | 106 | **74.5** | 65.5-81.9 | 66-83 | <0.001 | <0.001 | 2.29 |
| Attention check | - | 16.5 | all | 106 | **100.0** | 96.5-100.0 | - | <0.001 | - | 2.89 |

All four sparse attacks pooled: 244/424 = 57.5% (95% CI 52.8-62.2).

## 2. Paired comparisons (within the same people, exact sign test)

| Comparison | People | Mean difference (pp) | First higher / second higher / tie | p |
|---|---|---|---|---|
| CoCoGen-v2 (ours) vs PGD (dense) | 53 | -14.2 | 12 / 24 / 17 | 0.065 |
| CoCoGen-v2 (ours) vs SAIF | 53 | +3.8 | 20 / 17 / 16 | 0.743 |
| CoCoGen-v2 (ours) vs CoCoGen (paper) | 53 | +2.8 | 15 / 11 / 27 | 0.557 |
| CoCoGen-v2 (ours) vs CoCoGen released loop | 53 | +4.7 | 16 / 16 / 21 | 1.000 |
| CoCoGen (paper) vs PGD (dense) | 53 | -17.0 | 8 / 22 / 23 | 0.016 |
| SAIF vs PGD (dense) | 53 | -17.9 | 8 / 22 / 23 | 0.016 |
| CoCoGen released loop vs PGD (dense) | 53 | -18.9 | 9 / 22 / 22 | 0.029 |

Negative = the first method was spotted less often. Each person saw 2 trials per method, so per-person rates are 0, 50 or 100% and many pairs tie; the test is conservative.

## 3. Does lower image distortion (higher PSNR) mean harder to see?

Trial-level logistic regression of spotted (0/1) on the PSNR of the altered photo:

- all five attacks: odds of spotting change by x0.932 per +1 dB (slope -0.071, 95% CI -0.117 to -0.025, z = -3.03);
- sparse attacks only (PGD removed): slope -0.017 (95% CI -0.123 to +0.089, z = -0.31).

## 4. Robustness checks

Strict set = main set minus anyone flagged as a project member, a possible repeat taker, or very fast (median under 3 s per screen): 3 removed (P24 very fast, P36 project member, P39 possible repeat), 50 remain.

| Method | Main set | Strict set | Laptop/desktop | Phone | Confident answers only (3 = sure) |
|---|---|---|---|---|---|
| CoCoGen-v2 (ours) | 60.4 (n=106, p=0.020) | 60.0 (n=100, p=0.028) | 62.2 (n=82, p=0.018) | 54.2 (n=24, p=0.419) | 57.1 (n=42, p=0.220) |
| CoCoGen (paper) | 57.5 (n=106, p=0.072) | 57.0 (n=100, p=0.097) | 61.0 (n=82, p=0.030) | 45.8 (n=24, p=0.729) | 75.7 (n=37, p=0.001) |
| CoCoGen released loop | 55.7 (n=106, p=0.143) | 55.0 (n=100, p=0.184) | 54.9 (n=82, p=0.220) | 58.3 (n=24, p=0.271) | 46.7 (n=30, p=0.708) |
| SAIF | 56.6 (n=106, p=0.103) | 58.0 (n=100, p=0.067) | 58.5 (n=82, p=0.075) | 50.0 (n=24, p=0.581) | 51.5 (n=33, p=0.500) |
| PGD (dense) | 74.5 (n=106, p=<0.001) | 74.0 (n=100, p=<0.001) | 74.4 (n=82, p=<0.001) | 75.0 (n=24, p=0.011) | 84.9 (n=53, p=<0.001) |

Exclusions by device: phone 7 of 19 phone users excluded vs laptop 1 of 42.

## 5. Per image (spotted % per method, main set; about 6-7 trials per cell)

| Image | CoCoGen-v2 (ours) | CoCoGen (paper) | CoCoGen released loop | SAIF | PGD (dense) |
|---|---|---|---|---|---|
| 0 | 57 (7) | 75 (8) | 57 (7) | 75 (8) | 67 (3) |
| 1 | 36 (11) | 50 (6) | 60 (5) | 38 (8) | 70 (10) |
| 2 | 60 (5) | 25 (4) | 50 (4) | 67 (9) | 75 (8) |
| 3 | 57 (7) | 88 (8) | 71 (7) | 25 (8) | 40 (5) |
| 4 | 33 (6) | 50 (14) | 14 (7) | 60 (5) | 60 (5) |
| 5 | 50 (4) | 50 (6) | 67 (9) | 40 (5) | 71 (7) |
| 6 | 50 (8) | 33 (6) | 33 (6) | 100 (6) | 50 (6) |
| 7 | 33 (9) | 60 (5) | 40 (5) | 50 (4) | 50 (4) |
| 8 | 83 (6) | 50 (8) | 67 (6) | 57 (7) | 33 (3) |
| 9 | 86 (7) | 100 (2) | 100 (6) | 62 (8) | 92 (12) |
| 10 | 80 (5) | 50 (4) | 67 (9) | 45 (11) | 100 (5) |
| 11 | 88 (8) | 100 (6) | 75 (8) | 40 (5) | 100 (4) |
| 12 | 71 (7) | 100 (3) | 0 (5) | 60 (5) | 100 (8) |
| 13 | 100 (6) | 57 (7) | 100 (6) | 80 (5) | 100 (8) |
| 14 | 50 (2) | 46 (13) | 33 (6) | 67 (9) | 67 (9) |
| 15 | 50 (8) | 33 (6) | 40 (10) | 33 (3) | 67 (9) |

## 6. Participants (anonymised)

| ID | Device | Checks | Attacks spotted | Minutes | Median s/screen | Valid | Notes |
|---|---|---|---|---|---|---|---|
| P01 | laptop/desktop | 2/2 | 7/10 | 1.5 | 4.2 | yes |  |
| P02 | phone | 4/6 | 46/80 | 17.7 | 3.4 | no |  |
| P03 | laptop/desktop | 2/2 | 6/10 | 2.2 | 9.7 | yes |  |
| P04 | laptop/desktop | 2/2 | 5/10 | 1.3 | 5.2 | yes |  |
| P05 | laptop/desktop | 2/2 | 7/10 | 1.4 | 6.1 | yes |  |
| P06 | phone | 0/2 | 5/10 | 0.5 | 1.8 | no | very fast |
| P07 | phone | 2/2 | 6/10 | 0.8 | 3.6 | yes |  |
| P08 | laptop/desktop | 0/2 | 5/10 | 1.5 | 5.4 | no |  |
| P09 | laptop/desktop | 2/2 | 5/10 | 2.2 | 7.9 | yes |  |
| P10 | laptop/desktop | 2/2 | 6/10 | 1.3 | 6.2 | yes |  |
| P11 | phone | 0/2 | 4/10 | 2.8 | 10.0 | no |  |
| P12 | phone | 2/2 | 6/10 | 4.0 | 8.7 | yes |  |
| P13 | laptop/desktop | 2/2 | 2/10 | 1.5 | 8.3 | yes |  |
| P14 | phone | 2/2 | 8/10 | 1.2 | 6.1 | yes |  |
| P15 | laptop/desktop | 2/2 | 5/10 | 1.8 | 8.5 | yes |  |
| P16 | phone | 1/2 | 4/10 | 1.5 | 5.1 | no |  |
| P17 | laptop/desktop | 2/2 | 8/10 | 6.5 | 21.8 | yes |  |
| P18 | phone | 1/2 | 7/10 | 4.2 | 15.1 | no |  |
| P19 | phone | 2/2 | 5/10 | 0.7 | 3.4 | yes |  |
| P20 | phone | 2/2 | 6/10 | 2.2 | 6.3 | yes |  |
| P21 | laptop/desktop | 2/2 | 5/10 | 1.5 | 7.2 | yes |  |
| P22 | laptop/desktop | 2/2 | 4/10 | 0.8 | 3.4 | yes |  |
| P23 | laptop/desktop | 2/2 | 7/10 | 2.9 | 9.3 | yes |  |
| P24 | laptop/desktop | 2/2 | 4/10 | 0.4 | 2.2 | yes | very fast |
| P25 | laptop/desktop | 2/2 | 8/10 | 1.2 | 5.8 | yes |  |
| P26 | laptop/desktop | 2/2 | 7/10 | 3.5 | 9.1 | yes |  |
| P27 | phone | 2/2 | 5/10 | 2.1 | 7.4 | yes |  |
| P28 | laptop/desktop | 2/2 | 6/10 | 1.7 | 5.5 | yes |  |
| P29 | laptop/desktop | 2/2 | 8/10 | 2.8 | 6.9 | yes |  |
| P30 | laptop/desktop | 2/2 | 3/10 | 3.0 | 13.8 | yes |  |
| P31 | laptop/desktop | 2/2 | 9/10 | 5.6 | 18.9 | yes |  |
| P32 | phone | 1/2 | 6/10 | 1.3 | 5.2 | no |  |
| P33 | laptop/desktop | 2/2 | 8/10 | 0.9 | 4.6 | yes |  |
| P34 | laptop/desktop | 2/2 | 5/10 | 1.6 | 6.4 | yes |  |
| P35 | laptop/desktop | 2/2 | 6/10 | 2.1 | 6.0 | yes |  |
| P36 | laptop/desktop | 2/2 | 7/10 | 1.3 | 6.9 | yes | project member |
| P37 | laptop/desktop | 2/2 | 7/10 | 4.2 | 15.3 | yes |  |
| P38 | phone | 2/2 | 7/10 | 3.5 | 7.5 | yes |  |
| P39 | laptop/desktop | 2/2 | 8/10 | 2.4 | 7.7 | yes | possible repeat |
| P40 | phone | 2/2 | 6/10 | 1.4 | 4.1 | yes |  |
| P41 | laptop/desktop | 2/2 | 5/10 | 1.1 | 4.9 | yes |  |
| P42 | phone | 2/2 | 7/10 | 1.9 | 8.7 | yes |  |
| P43 | laptop/desktop | 2/2 | 6/10 | 1.4 | 6.3 | yes |  |
| P44 | laptop/desktop | 2/2 | 8/10 | 3.4 | 8.7 | yes |  |
| P45 | laptop/desktop | 2/2 | 3/10 | 2.2 | 7.7 | yes |  |
| P46 | laptop/desktop | 2/2 | 5/10 | 2.4 | 10.2 | yes |  |
| P47 | laptop/desktop | 2/2 | 6/10 | 0.9 | 3.8 | yes |  |
| P48 | laptop/desktop | 2/2 | 8/10 | 2.1 | 6.7 | yes |  |
| P49 | laptop/desktop | 2/2 | 7/10 | 1.4 | 5.5 | yes |  |
| P50 | phone | 2/2 | 2/10 | 4.1 | 18.7 | yes |  |
| P51 | laptop/desktop | 2/2 | 6/10 | 1.0 | 4.9 | yes |  |
| P52 | laptop/desktop | 2/2 | 6/10 | 1.6 | 6.5 | yes |  |
| P53 | laptop/desktop | 2/2 | 7/10 | 2.3 | 10.5 | yes |  |
| P54 | laptop/desktop | 2/2 | 7/10 | 1.2 | 5.6 | yes |  |
| P55 | laptop/desktop | 2/2 | 5/10 | 1.1 | 3.5 | yes |  |
| P56 | laptop/desktop | 2/2 | 7/10 | 2.1 | 7.4 | yes |  |
| P57 | phone | 2/2 | 7/10 | 3.1 | 7.1 | yes |  |
| P58 | phone | 1/2 | 4/10 | 1.0 | 2.0 | no | very fast |
| P59 | laptop/desktop | 2/2 | 9/10 | 2.1 | 7.7 | yes |  |
| P60 | laptop/desktop | 2/2 | 7/10 | 1.3 | 5.1 | yes |  |
| P61 | phone | 2/2 | 3/10 | 1.5 | 6.7 | yes |  |

## 7. Limitations

- Convenience sample of students reached through the authors' contacts, not a random sample of the public.
- Uncontrolled viewing: own screens (laptops and phones), unknown brightness, distance and zoom. Phones show the images smaller, and phone users failed attention checks more often.
- Only 2 trials per method per person, so per-person estimates are coarse; conclusions rest on the pooled trials.
- One model (ConvNeXt-B) and 16 images; perturbations were not re-tuned per image for visibility.
- Side-by-side comparison with the original is the hardest possible test for an attack. Seeing one image alone (as in a real deployment) would likely give lower detection.
- With about 106 trials per method, the study can detect differences of roughly 15-20 percentage points between methods; smaller differences cannot be ruled out.
