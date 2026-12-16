"""Tiny study server: serves the study page and saves each participant's answers on THIS computer.

  python3 server.py            # http://127.0.0.1:8000 , results saved to ./results/
Routes: GET /  -> the study page;  POST /submit -> save one results file.  Nothing else:
there is no way to list or read results over the web, so only you (on this Mac) can see them.
Put a public address in front of it with:  cloudflared tunnel --url http://127.0.0.1:8000
"""
import json, re, sys, time, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = (HERE / "study_web.html").read_bytes()          # web build: images fetched from /img/
IMAGES = {p.name: p.read_bytes() for p in (HERE / "stimuli" / "img").glob("*.png")}
RESULTS = HERE / "results"; RESULTS.mkdir(exist_ok=True)
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
MAX_BYTES = 400_000
lock = threading.Lock()


class H(BaseHTTPRequestHandler):
    server_version = "study"; sys_version = ""

    def _send(self, code, body, ctype="application/json", cache="no-store"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html") or self.path.startswith("/?"):
            return self._send(200, PAGE, "text/html; charset=utf-8")
        m = re.fullmatch(r"/img/([a-z0-9_]+\.png)", self.path)          # only the study's own PNGs
        if m and m.group(1) in IMAGES:
            return self._send(200, IMAGES[m.group(1)], "image/png", "public, max-age=86400")
        self._send(404, b'{"ok":false}')

    do_HEAD = do_GET

    def do_POST(self):
        if self.path != "/submit":
            return self._send(404, b'{"ok":false}')
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 < n <= MAX_BYTES:
            return self._send(413, b'{"ok":false,"error":"size"}')
        try:
            r = json.loads(self.rfile.read(n))
            assert isinstance(r, dict) and isinstance(r.get("answers"), list) and len(r["answers"]) <= 200
            seed = int(r["seed"])
        except Exception:
            return self._send(400, b'{"ok":false,"error":"bad results"}')
        who = re.sub(r"[^A-Za-z0-9_-]", "", str(r.get("participant", "anon")))[:20] or "anon"
        fn = RESULTS / f"study_result_{who}_{seed}.json"          # same person resubmitting -> same file
        r["_received"] = time.strftime("%Y-%m-%d %H:%M:%S")
        with lock:
            fn.write_text(json.dumps(r))
        done = len(r["answers"]); total = len(r.get("order", []))
        print(f"[{r['_received']}] saved {fn.name}  ({done}/{total} answers)  "
              f"total files: {len(list(RESULTS.glob('study_result_*.json')))}", flush=True)
        self._send(200, b'{"ok":true}')

    def log_message(self, *a):
        pass                                                     # quiet: no IPs or paths printed


print(f"Study page on http://127.0.0.1:{PORT}  |  results -> {RESULTS}", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
