# Exp 11: Human imperceptibility study (ConvNeXt-B) — text for the doc, write-up and slides

All numbers come from `final_report.md` (made by `analyze_final.py`). Figures: `fig_detection.png` (main chart),
`fig_examples.png` (example image + perturbation maps).

---

## 1. Methods paragraph (paste into the doc / write-up)

> **Human study.** To test whether the attacks are imperceptible to people, and not only by PSNR, we ran a
> two-alternative forced-choice (2AFC) study. Each screen showed the same ImageNet photo twice, the original and an
> adversarial version, in random left/right order; participants clicked the photo that "has something added" and rated
> their confidence (1 = guess, 3 = sure). Stimuli were 16 validation images that ConvNeXt-B classifies correctly, each
> attacked by five methods at ε = 8/255: CoCoGen-v2 (ours, k = 6000), CoCoGen as written in the paper (k = 4310), the
> authors' released loop (k = 4310), SAIF (k = 6000) and dense PGD. All 80 attacks fooled the model. After one
> unscored practice screen with feedback, each participant saw 12 scored screens (2 per method on different photos, plus
> 2 attention checks with heavy ±40/255 noise) in random order. Participants who missed an attention check were
> excluded. The study ran on a self-hosted web page on 16 Dec 2026; 61 people took part and **53 passed every attention
> check** (41 on a laptop/desktop, 12 on a phone), giving 106 trials per method. A detection rate of 50% means the
> perturbation cannot be seen. We report Wilson 95% confidence intervals, exact binomial tests against 50% with Holm
> correction over the five methods, participant-level bootstrap intervals, and exact sign tests for paired comparisons.

## 2. Results paragraph

> **Results.** Dense PGD was clearly visible: people picked the altered photo **74.5%** of the time (95% CI 65.5–81.9,
> p < 0.001). All four sparse attacks were much closer to chance: **CoCoGen-v2 60.4%** (50.9–69.2), CoCoGen (paper)
> 57.5% (48.0–66.5), the released loop 55.7% (46.2–64.8) and SAIF 56.6% (47.1–65.6). After Holm correction none of
> the four sparse attacks differs significantly from chance (v2: p = 0.020 uncorrected, 0.082 corrected), although pooled
> over all four they are spotted slightly more often than chance (57.5%, 95% CI 52.8–62.2), so they are *hard*, not
> strictly impossible, to see when shown next to the original. Within the same people, the paper's CoCoGen, the released
> loop and SAIF were each spotted 17–19 points less often than PGD (sign test p = 0.016–0.029); for v2 the gap was
> 14 points (p = 0.065). **v2 was no easier to spot than the other sparse attacks** (differences of +3 to +5 points,
> all p > 0.5), even though it changes about **5× fewer pixels** than the paper's CoCoGen (5,666 vs 27,054). PSNR
> predicted visibility across all five attacks (odds of spotting ×0.93 per +1 dB, z = −3.0), but not among the sparse
> attacks alone (z = −0.3): between 40 and 44 dB, differences in PSNR did not translate into differences people could
> see. The main gap people noticed was dense versus sparse. Results were unchanged in a strict subset that dropped the
> fastest responder, a project member and a possible repeat taker (v2 60.0%, PGD 74.0%, 50 people).

## 3. Main table (doc / slide)

| Method | k | PSNR (dB) | Pixels changed | Spotted (%) | 95% CI | p vs chance (Holm) |
|---|---|---|---|---|---|---|
| **CoCoGen-v2 (ours)** | 6000 | 41.7 | 5,666 | **60.4** | 50.9–69.2 | 0.082 |
| CoCoGen (paper) | 4310 | 40.5 | 27,054 | 57.5 | 48.0–66.5 | 0.217 |
| CoCoGen released loop | 4310 | 43.6 | 8,358 | 55.7 | 46.2–64.8 | 0.217 |
| SAIF | 6000 | 44.4 | 6,000 | 56.6 | 47.1–65.6 | 0.217 |
| PGD (dense) | all | 33.4 | 50,097 | **74.5** | 65.5–81.9 | < 0.001 |
| Attention check | – | 16.5 | all | 100.0 | 96.5–100 | – |

53 valid participants, 106 trials per method, 2AFC, 50% = invisible. ConvNeXt-B, ε = 8/255, 100% attack success.

## 4. Slides

**Slide A: "Can people see the attack?" (design)**
- 2AFC: original vs attacked, same photo, click the altered one; 50% = invisible
- 16 ImageNet images × 5 attacks on ConvNeXt-B (ε = 8/255, all fool the model) + attention checks
- 12 screens per person + practice; 61 people, **53 valid**, 106 trials per method
- Picture: `fig_examples.png`

**Slide B: Results** (picture: `fig_detection.png`)
- Dense PGD is visible: **75%** spotted (p < 0.001)
- Sparse attacks near chance: **v2 60%**, CoCoGen 58%, released loop 56%, SAIF 57%; none significant after correction
- v2 is as hard to see as CoCoGen and SAIF, while changing **5× fewer pixels** than the paper's CoCoGen
- PSNR between 40 and 44 dB does not predict what people see; dense vs sparse does

**Speaker notes for slide B**
"Seventy-five percent for PGD means people usually see dense noise when the original is right next to it. All the
sparse attacks sit between 55 and 60 percent, which is close to guessing; none is significantly different from chance
once we correct for testing five methods. Our v2 is in the same range as the paper's method and SAIF, so the cleaner
optimisation did not cost visibility, and it touches far fewer pixels. This side-by-side test is the hardest possible
setting for an attacker; with a single image and no reference, detection would very likely be lower still."

## 5. Limitations (write-up)

- Convenience sample of students reached through our contacts, not a random sample of the public.
- Uncontrolled viewing: participants' own laptops and phones, unknown brightness, distance and zoom. Phones show smaller
  images, and phone users failed attention checks more often (7 of 19 phone users excluded vs 1 of 42 on a laptop).
- Only 2 trials per method per person (short study to get more people), so conclusions rest on pooled trials.
- One model (ConvNeXt-B) and 16 images.
- Side-by-side comparison is the hardest test for an attack; one image alone would likely be harder to judge.
- With about 106 trials per method, differences smaller than about 15–20 percentage points between methods cannot be
  ruled out; "v2 is as imperceptible as CoCoGen/SAIF" means no detectable difference at this sample size.

## 6. One-line summary

On 53 people, dense PGD was spotted 75% of the time but every sparse attack stayed near chance (56–60%). CoCoGen-v2 is as
hard to see as the paper's CoCoGen and SAIF, while changing 5× fewer pixels than the paper's version.
