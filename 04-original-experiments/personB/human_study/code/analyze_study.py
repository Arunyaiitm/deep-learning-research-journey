"""Analyse the human imperceptibility study.
Usage: python analyze_study.py <folder with study_result_*.json (or .txt pasted from WhatsApp)> <manifest.json>
Writes study_report.md and study_trials.csv next to the results.

Detection rate = fraction of trials where the participant picked the altered photo.
50% = chance (not visible); 100% = always seen. Participants who miss an attention check are excluded
(with 6 or more checks, one miss is allowed). Works for the 12-screen version, where each person
sees a random balanced subset (2 pairs per method + 2 checks), and for the full 86-screen version."""
import json, math, sys, csv, glob, os
from collections import defaultdict

folder, man_path = sys.argv[1], sys.argv[2]
man = {s["id"]: s for s in json.load(open(man_path))["stimuli"]}
METHODS = ["v2", "paper_sign", "repo", "saif", "pgd"]
NAMES = {"v2": "CoCoGen-v2 (ours, k=6000)", "paper_sign": "CoCoGen (paper, k=4310)", "repo": "released loop (k=4310)",
         "saif": "SAIF (k=6000)", "pgd": "PGD (dense)"}


def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def binom_greater(k, n, p=0.5):          # exact one-sided P(X >= k)
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def sign_test(diffs):                    # exact two-sided sign test on paired differences
    pos = sum(d > 0 for d in diffs); neg = sum(d < 0 for d in diffs); n = pos + neg
    if n == 0: return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(pos, neg) + 1)) / 2 ** n)


subs, seen = [], set()
for f in sorted(glob.glob(os.path.join(folder, "*.json")) + glob.glob(os.path.join(folder, "*.txt"))):
    txt = open(f, encoding="utf-8").read(); txt = txt[txt.find("{"): txt.rfind("}") + 1]
    try: s = json.loads(txt)
    except Exception as e: print("skip (not a results file):", f, e); continue
    if not s.get("answers"): print("skip (no answers):", f); continue
    if s["seed"] in seen: print("skip (duplicate):", f); continue
    seen.add(s["seed"]); s["_file"] = os.path.basename(f); subs.append(s)

rows, kept, dropped = [], [], []
for s in subs:
    chk = [a for a in s["answers"] if a["kind"] == "check"]
    ok = sum(a["correct"] for a in chk)
    complete = len(s["answers"]) == len(s["order"])
    need = len(chk) if len(chk) <= 3 else len(chk) - 1          # 2-3 checks: all must be right; more: allow one miss
    (kept if chk and ok >= need else dropped).append((s, ok, len(chk), complete))
for s, ok, nchk, complete in kept:
    for a in s["answers"]:
        m = man.get(a["id"], {})
        rows.append(dict(participant=s["participant"], device=s["device"], seed=s["seed"], **a,
                         psnr=m.get("psnr"), pixels_changed=m.get("pixels_changed"), attack_success=m.get("success")))

out = []
out.append(f"# Human imperceptibility study: results\n")
out.append(f"Results files: {len(subs)}; kept {len(kept)}; excluded {len(dropped)} (missed an attention check; with 6 checks one miss is allowed).")
for s, ok, nchk, complete in dropped: out.append(f"- excluded: {s['participant']} ({ok}/{nchk} checks)")
inc = [s['participant'] for s, ok, n, c in kept if not c]
if inc: out.append(f"- incomplete but kept: {', '.join(inc)}")
devs = defaultdict(int)
for s, *_ in kept: devs[s["device"]] += 1
out.append(f"Devices: {dict(devs)}\n")

out.append("## Detection rate per method (50% = chance, i.e. not visible)\n")
out.append("| Method | Trials | Detected % | 95% CI | p (> chance) | Mean confidence (1-3) | Mean PSNR of stimuli | Mean pixels changed |")
out.append("|---|---|---|---|---|---|---|---|")
for m in METHODS + ["check"]:
    r = [x for x in rows if x["method"] == m]
    if not r: continue
    k, n = sum(x["correct"] for x in r), len(r); lo, hi = wilson(k, n)
    ps = [x["psnr"] for x in r if x["psnr"] is not None]; px = [x["pixels_changed"] for x in r if x["pixels_changed"] is not None]
    out.append(f"| {NAMES.get(m, 'attention check')} | {n} | {100 * k / n:.1f} | {100 * lo:.1f}-{100 * hi:.1f} | "
               f"{binom_greater(k, n):.3g} | {sum(x['confidence'] for x in r) / n:.2f} | "
               f"{sum(ps) / len(ps):.2f} | {sum(px) / len(px):.0f} |")

out.append("\n## Paired comparisons (per participant detection rates, exact sign test)\n")
out.append("| Comparison | Participants | Mean difference (pp) | Higher for first / second / tie | p |")
out.append("|---|---|---|---|---|")
per = defaultdict(lambda: defaultdict(list))
for x in rows: per[x["seed"]][x["method"]].append(x["correct"])
for a_, b_ in [("v2", "paper_sign"), ("v2", "repo"), ("v2", "saif"), ("v2", "pgd"), ("paper_sign", "saif")]:
    d = [100 * (sum(v[a_]) / len(v[a_]) - sum(v[b_]) / len(v[b_])) for v in per.values() if v[a_] and v[b_]]
    if not d: continue
    out.append(f"| {NAMES[a_]} vs {NAMES[b_]} | {len(d)} | {sum(d) / len(d):+.1f} | "
               f"{sum(x > 0 for x in d)} / {sum(x < 0 for x in d)} / {sum(x == 0 for x in d)} | {sign_test(d):.3g} |")
out.append("\nA negative difference means the first method was detected less often (harder to see).")

out.append("\n## Per image (detection % per method)\n")
imgs = sorted({x["image"] for x in rows if x["kind"] == "attack"})
out.append("| Image | " + " | ".join(METHODS) + " |"); out.append("|---" * (len(METHODS) + 1) + "|")
for i in imgs:
    cells = []
    for m in METHODS:
        r = [x["correct"] for x in rows if x["image"] == i and x["method"] == m]
        cells.append(f"{100 * sum(r) / len(r):.0f}" if r else "-")
    out.append(f"| {i} | " + " | ".join(cells) + " |")

rep = "\n".join(out) + "\n"
open(os.path.join(folder, "study_report.md"), "w").write(rep)
if rows:
    with open(os.path.join(folder, "study_trials.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(rep)
