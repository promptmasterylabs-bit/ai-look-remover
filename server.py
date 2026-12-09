"""AI Look Remover - local server for the grading page.
Serves the page, saves your presets, exports graded video/photos with ffmpeg.

usage: python server.py [--src video.mp4] [--port 8777]
then open http://127.0.0.1:8777/
"""
import argparse, json, os, subprocess, tempfile, time, re
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, unquote

HERE = Path(__file__).resolve().parent
PRESETS = HERE / "presets.json"
OUT = HERE / "exports"

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="", help="optional video to load on start")
ap.add_argument("--port", type=int, default=8777)
args = ap.parse_args()
SRC = Path(args.src).resolve() if args.src else HERE / "_no_video_.mp4"


def safe(name):
    name = re.sub(r"[^\w\-. ]+", "_", Path(name).stem).strip() or "video"
    return name[:80]


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE), **k)

    def log_message(self, fmt, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/src.mp4":
            return self.send_file(SRC, "video/mp4")
        if p == "/api/presets":
            return self.send_json(json.loads(PRESETS.read_text("utf-8")) if PRESETS.exists() else {})
        if p.startswith("/out/"):
            f = OUT / unquote(p[5:])
            if f.parent == OUT and f.exists():
                return self.send_file(f, "image/png" if f.suffix == ".png" else "video/mp4", download=True)
            return self.send_error(404)
        return super().do_GET()

    def send_file(self, f, ctype, download=False):
        if not f.exists():
            return self.send_error(404)
        size = f.stat().st_size
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            start = int(a or 0)
            end = int(b) if b else size - 1
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{f.name}"')
        self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = fh.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                    return
                left -= len(chunk)

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/presets":
            data = json.loads(self.body() or b"{}")
            PRESETS.write_text(json.dumps(data, indent=1), "utf-8")
            return self.send_json({"ok": True})
        if p == "/api/export":
            filt = unquote(self.headers.get("X-Filter", ""))
            name = unquote(self.headers.get("X-Name", "")) or SRC.name
            tag = safe(unquote(self.headers.get("X-Preset", "") or "graded"))
            if not filt:
                return self.send_json({"error": "no filter"}, 400)
            data = self.body()
            tmp = None
            if data:
                fd, tmp = tempfile.mkstemp(suffix=Path(name).suffix or ".mp4")
                with os.fdopen(fd, "wb") as fh:
                    fh.write(data)
                src = Path(tmp)
            else:
                src = SRC
            OUT.mkdir(parents=True, exist_ok=True)
            is_img = Path(name).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")
            out = OUT / f"{safe(name)}_{tag}_{time.strftime('%H%M%S')}{'.png' if is_img else '.mp4'}"
            if is_img:
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", filt, "-frames:v", "1", str(out)]
            else:
                # H.264 / yuv420p needs even width and height; re-encode audio so any source (PCM .mov, Opus .webm) fits in .mp4
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                       "-vf", filt + ",scale=trunc(iw/2)*2:trunc(ih/2)*2",
                       "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
            t = time.time()
            try:
                r = subprocess.run(cmd, capture_output=True, text=True)
            except FileNotFoundError:
                return self.send_json({"error": "ffmpeg was not found. Install ffmpeg and make sure it is on your PATH "
                                       "(see the README), then restart the app."}, 500)
            finally:
                if tmp and os.path.exists(tmp):
                    os.remove(tmp)
            if r.returncode:
                return self.send_json({"error": r.stderr[-800:]}, 500)
            return self.send_json({"file": out.name, "path": str(out), "url": "/out/" + out.name,
                                   "sec": round(time.time() - t, 1)})
        self.send_error(404)


print(f"AI Look Remover: http://127.0.0.1:{args.port}/" + (f"   (video: {SRC})" if args.src else "   (drop a video or photo into the page)"))
print(f"Exports -> {OUT}")
ThreadingHTTPServer(("127.0.0.1", args.port), H).serve_forever()
