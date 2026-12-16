"""Build a single self-contained HTML page for the human imperceptibility study.
Usage: python build_study.py <study_dir with img/ and manifest.json> <out.html>
Each trial shows a clean image and its altered version side by side (random side);
the participant clicks the one they think was altered and rates confidence (1-3).
Images are embedded as base64 PNG (lossless), so the page works offline from one file."""
import base64, json, sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
EXTERNAL = "--external-images" in sys.argv     # web version: images served by server.py from /img/, loaded per screen
man = json.load(open(src / "manifest.json"))
files = sorted({s["clean"] for s in man["stimuli"]} | {s["altered"] for s in man["stimuli"]})
imgs = ({f: "img/" + f for f in files} if EXTERNAL else
        {f: "data:image/png;base64," + base64.b64encode((src / "img" / f).read_bytes()).decode() for f in files})
trials = [dict(id=s["id"], method=s["method"], image=s["image"], kind=s["kind"], clean=s["clean"], altered=s["altered"])
          for s in man["stimuli"]]

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spot the altered photo</title>
<meta name="claude:search" content="A short perception study page. Each screen shows two versions of the same photo and the visitor clicks the one they think was digitally altered, then rates their confidence. At the end it gives a results text to copy and send back. Also called a two-alternative forced-choice image test.">
<style>
:root{--bg:#fafafa;--fg:#1d1d1f;--mut:#6e6e73;--acc:#2563eb;--card:#fff;--bd:#d2d2d7}
@media (prefers-color-scheme:dark){:root{--bg:#141416;--fg:#f2f2f2;--mut:#a1a1a6;--acc:#60a5fa;--card:#1f1f22;--bd:#3a3a3e}}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg)}
main{max-width:980px;margin:0 auto;padding:20px}
h1{font-size:1.5rem;margin:.2em 0 .6em}.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:20px;margin:12px 0}
button{font:inherit;padding:10px 18px;border-radius:8px;border:1px solid var(--bd);background:var(--card);color:var(--fg);cursor:pointer}
button.primary{background:var(--acc);border-color:var(--acc);color:#fff}button:disabled{opacity:.4;cursor:default}
input,select{font:inherit;padding:8px;border-radius:8px;border:1px solid var(--bd);background:var(--card);color:var(--fg)}
.pair{display:flex;gap:16px;justify-content:center;flex-wrap:wrap;margin:10px 0}
.pick{border:3px solid transparent;border-radius:10px;padding:4px;background:none;display:flex;flex-direction:column;align-items:center;gap:6px}
.pick img{width:min(448px,44vw);height:auto;image-rendering:pixelated;display:block;border-radius:4px}
@media (max-width:640px){.pick img{width:min(336px,82vw)}.pair{gap:6px}}
.pick.sel{border-color:var(--acc)}.pick span{font-weight:600}
.conf{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:8px 0}.conf button.sel{background:var(--acc);color:#fff;border-color:var(--acc)}
.bar{height:8px;background:var(--bd);border-radius:4px;overflow:hidden}.bar>div{height:100%;background:var(--acc);width:0}
.mut{color:var(--mut)}.row{display:flex;gap:12px;align-items:center;flex-wrap:wrap;justify-content:space-between}
textarea{width:100%;height:120px;font:12px monospace;background:var(--card);color:var(--fg);border:1px solid var(--bd);border-radius:8px}
.hide{display:none}
</style></head><body><main>
<section id="intro" class="card">
<h1>Spot the altered photo</h1>
<p>This is a short perception study for a university Deep Learning course project. It takes only <b>2&ndash;3 minutes</b>.</p>
<p>Each screen shows <b>two versions of the same photo</b>: one is the <b>original</b>, the other has had a <b>pattern added to it by a computer</b>. <b>Click the photo that has something added</b> (the altered one), then say how sure you are. The changes are often tiny or invisible &mdash; then just guess; guessing is expected and useful.</p>
<p>You'll start with <b>one practice screen</b> that shows you what an altered photo looks like.</p>
<ul><li>Please use a <b>laptop or desktop</b> if you can, at normal brightness, and don't zoom in.</li>
<li>There are __N__ screens. A couple are easy on purpose (to check attention).</li>
<li>No personal data is collected: only your answers, the time per answer and the initials you type below.</li></ul>
<div class="row"><label>Your initials (or any nickname): <input id="pid" maxlength="20" autocomplete="off"></label>
<label>Device: <select id="dev"><option value="">choose&hellip;</option><option>laptop</option><option>desktop monitor</option><option>tablet</option><option>phone</option></select></label></div>
<p id="resume" class="mut hide">You have unfinished answers saved on this device; starting will continue where you left off.</p>
<p><button id="start" class="primary" disabled>Start</button></p>
</section>

<section id="task" class="hide">
<div class="row"><span id="count" class="mut"></span><span class="mut">Click the photo that has something added</span></div>
<div class="bar"><div id="prog"></div></div>
<div class="pair">
<button class="pick" data-side="L"><img id="imL" alt="photo A"><span>A</span></button>
<button class="pick" data-side="R"><img id="imR" alt="photo B"><span>B</span></button>
</div>
<div class="conf"><span class="mut">How sure are you?</span>
<button data-c="1">1 &middot; guessing</button><button data-c="2">2 &middot; somewhat sure</button><button data-c="3">3 &middot; sure</button></div>
<p style="text-align:center"><button id="next" class="primary" disabled>Next</button></p>
</section>

<section id="fb" class="card hide">
<h1 id="fbh"></h1>
<p id="fbt"></p>
<p>In the real screens the changes are usually <b>much smaller</b>, often invisible. If you can't tell, just guess.</p>
<p><button id="go" class="primary">Start the 12 real screens</button></p>
</section>

<section id="done" class="card hide">
<h1>Thank you!</h1>
<p id="st"><b>Saving your answers&hellip;</b> please keep this page open for a moment.</p>
<div id="manual" class="hide">
<p><b>One last step:</b> press <b>Copy results</b> and paste the text into a WhatsApp message to the person who shared this page.</p>
<p><button id="cp" class="primary">Copy results</button> <button id="dl">Download as a file</button> <span id="cpok" class="mut"></span></p>
<p class="mut">If copying doesn't work, tap in the box below, select all the text, copy it and paste it into the message.</p>
<textarea id="txt" readonly></textarea>
</div>
</section>
</main>
<script>
const IMGS = __IMGS__;
const TRIALS = __TRIALS__;
const VERSION = "__VERSION__";
const PER_METHOD = __PER__, N_CHECKS = __NCHK__;
const KEY = "spot-altered-" + VERSION;
const $ = id => document.getElementById(id);
const store = {get(){try{return localStorage.getItem(KEY)}catch(e){return null}}, set(v){try{localStorage.setItem(KEY, v)}catch(e){}}};
let S = null; try { S = JSON.parse(store.get() || "null"); } catch(e) { S = null; }

function shuffle(a, rnd){for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function mulberry(s){return function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}

function init(pid, dev){
  const seed = Math.floor(Math.random()*2**31), rnd = mulberry(seed);
  // each person gets a balanced random subset: PER_METHOD attack pairs per method, all on
  // different photos, plus N_CHECKS attention checks (on photos not used by their attack pairs if possible)
  const methods = [...new Set(TRIALS.filter(t => t.kind === "attack").map(t => t.method))];
  let pickIdx = [], used = new Set();
  for (const m of shuffle(methods.slice(), rnd)) {
    const pool = shuffle(TRIALS.map((t, i) => i).filter(i => TRIALS[i].method === m), rnd);
    let got = 0;
    for (const i of pool) if (got < PER_METHOD && !used.has(TRIALS[i].image)) { pickIdx.push(i); used.add(TRIALS[i].image); got++; }
    for (const i of pool) if (got < PER_METHOD && !pickIdx.includes(i)) { pickIdx.push(i); got++; }
  }
  const checks = shuffle(TRIALS.map((t, i) => i).filter(i => TRIALS[i].kind === "check"), rnd);
  checks.sort((a, b) => used.has(TRIALS[a].image) - used.has(TRIALS[b].image));
  pickIdx = pickIdx.concat(checks.slice(0, N_CHECKS));
  // order: random, but no two consecutive screens show the same photo
  let order, tries = 0;
  do { order = shuffle(pickIdx.slice(), rnd); tries++; }
  while (tries < 500 && order.some((t, i) => i && TRIALS[t].image === TRIALS[order[i-1]].image));
  const sides = order.map(() => rnd() < .5 ? "L" : "R");
  const pr = checks.find(i => !pickIdx.includes(i));            // practice: an unused obvious check, with feedback
  S = {version: VERSION, participant: pid, device: dev, seed, started: new Date().toISOString(),
       screen: [screen.width, screen.height, window.devicePixelRatio], order, sides, answers: [], finished: null,
       practice: {idx: pr, side: rnd() < .5 ? "L" : "R", done: false}};
  save();
}
function save(){store.set(JSON.stringify(S))}

let pick = null, conf = null, t0 = 0;
const inPractice = () => S.practice && !S.practice.done;
function show(){
  const i = S.answers.length;
  if (inPractice()) {
    const t = TRIALS[S.practice.idx], altL = S.practice.side === "L";
    $("imL").src = IMGS[altL ? t.altered : t.clean]; $("imR").src = IMGS[altL ? t.clean : t.altered];
    $("count").textContent = "Practice screen (not scored)"; $("prog").style.width = "0%";
    pick = conf = null; document.querySelectorAll(".sel").forEach(e => e.classList.remove("sel"));
    $("next").disabled = true; window.scrollTo(0, 0);
    const n = TRIALS[S.order[0]]; [n.clean, n.altered].forEach(f => { const im = new Image(); im.src = IMGS[f]; });
    return;
  }
  if (i >= S.order.length) return finish();
  const t = TRIALS[S.order[i]], altL = S.sides[i] === "L";
  $("imL").src = IMGS[altL ? t.altered : t.clean]; $("imR").src = IMGS[altL ? t.clean : t.altered];
  Promise.all([$("imL"), $("imR")].map(im => im.decode ? im.decode().catch(() => {}) : 0)).then(() => { t0 = performance.now(); });
  $("count").textContent = `Screen ${i+1} of ${S.order.length}`;
  $("prog").style.width = (100*i/S.order.length) + "%";
  pick = conf = null; document.querySelectorAll(".sel").forEach(e => e.classList.remove("sel"));
  $("next").disabled = true; t0 = performance.now(); window.scrollTo(0, 0);
  if (i + 1 < S.order.length) { const n = TRIALS[S.order[i+1]]; [n.clean, n.altered].forEach(f => { const im = new Image(); im.src = IMGS[f]; }); }
}
function ready(){ $("next").disabled = !(pick && conf); }
document.querySelectorAll(".pick").forEach(b => b.onclick = () => {
  pick = b.dataset.side; document.querySelectorAll(".pick").forEach(e => e.classList.toggle("sel", e === b)); ready(); });
document.querySelectorAll(".conf button").forEach(b => b.onclick = () => {
  conf = +b.dataset.c; document.querySelectorAll(".conf button").forEach(e => e.classList.toggle("sel", e === b)); ready(); });
$("next").onclick = () => {
  if (inPractice()) {
    const ok = pick === S.practice.side, side = S.practice.side === "L" ? "A" : "B";
    S.practice.done = true; S.practice.chosen = pick; S.practice.correct = ok; save();
    $("fbh").textContent = ok ? "Correct!" : "Not quite.";
    $("fbt").textContent = ok ? `Photo ${side} was the altered one: it had a grainy pattern added. The other was the original.`
                              : `Photo ${side} (the grainy one) was the altered one: the computer added a pattern to it. The other photo was the original. On each screen, pick the photo that has something added.`;
    $("task").classList.add("hide"); $("fb").classList.remove("hide"); window.scrollTo(0, 0);
    return;
  }
  const i = S.answers.length, t = TRIALS[S.order[i]];
  S.answers.push({id: t.id, method: t.method, kind: t.kind, image: t.image, altered_side: S.sides[i], chosen: pick,
                  correct: pick === S.sides[i], confidence: conf, rt_ms: Math.round(performance.now() - t0), pos: i});
  save(); show();
};
$("go").onclick = () => { $("fb").classList.add("hide"); $("task").classList.remove("hide"); show(); };
function finish(){
  if (!S.finished) { S.finished = new Date().toISOString(); save(); }
  $("task").classList.add("hide"); $("done").classList.remove("hide");
  $("txt").value = JSON.stringify(S);
  submit(0);
}
async function submit(attempt){
  if (location.protocol === "file:") return manual();
  try {
    const r = await fetch("submit", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(S)});
    if (!r.ok) throw new Error(r.status);
    S.submitted = new Date().toISOString(); save();
    $("st").innerHTML = "<b>&#10004; Your answers were saved.</b> You can close this page now. Thanks for helping!";
  } catch (e) {
    if (attempt < 3) { setTimeout(() => submit(attempt + 1), 1500 * (attempt + 1)); return; }
    manual();
  }
}
function manual(){
  $("st").textContent = "Your answers couldn't be sent automatically.";
  $("manual").classList.remove("hide");
}
function fname(){ return `study_result_${(S.participant||"anon").replace(/[^A-Za-z0-9_-]/g,"")}_${S.seed}.json`; }
$("dl").onclick = () => { const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(S)], {type: "application/json"})); a.download = fname(); a.click(); };
$("cp").onclick = async () => { try { await navigator.clipboard.writeText(JSON.stringify(S)); $("cpok").textContent = "Copied. Now paste it in WhatsApp."; }
  catch(e) { $("txt").focus(); $("txt").select(); let ok = false; try { ok = document.execCommand("copy"); } catch(_) {}
    $("cpok").textContent = ok ? "Copied. Now paste it in WhatsApp." : "Select the text in the box and copy it by hand."; } };

const check = () => $("start").disabled = !($("pid").value.trim() && $("dev").value);
$("pid").oninput = check; $("dev").onchange = check;
if (S && S.answers) { $("resume").classList.remove("hide"); $("pid").value = S.participant; $("dev").value = S.device; check(); }
$("start").onclick = () => {
  if (!S || S.participant !== $("pid").value.trim()) init($("pid").value.trim(), $("dev").value);
  $("intro").classList.add("hide"); $("task").classList.remove("hide"); show();
};
</script></body></html>"""

PER, NCHK = 2, 2
n_methods = len({t["method"] for t in trials if t["kind"] == "attack"})
n_screens = PER * n_methods + NCHK
version = f"B-{man['model'].split(':')[0]}-{n_screens}of{len(trials)}"
html = (HTML.replace("__IMGS__", json.dumps(imgs)).replace("__TRIALS__", json.dumps(trials))
        .replace("__VERSION__", version).replace("__N__", str(n_screens)).replace("__PER__", str(PER)).replace("__NCHK__", str(NCHK)))
dst.write_text(html)
print(f"wrote {dst} ({dst.stat().st_size / 1e6:.1f} MB, {n_screens} screens per person from {len(trials)} trials, {len(imgs)} images, version {version})")
