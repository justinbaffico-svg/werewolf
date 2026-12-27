"""Assemble dist/ from web/ and the compiled game."""
import hashlib, os, shutil
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = f"{R}/dist"
shutil.rmtree(D, ignore_errors=True)
shutil.copytree(f"{R}/web", D, ignore=shutil.ignore_patterns(".*"))
shutil.copy(f"{R}/build/game.wasm", D)
ic = Image.open(f"{R}/art/out/icon512.png").convert("RGB")
ic.save(f"{D}/icon-512.png", optimize=True)
ic.resize((192, 192), Image.LANCZOS).save(f"{D}/icon-192.png", optimize=True)
if os.path.exists(f"{R}/docs/social.jpg"):
    shutil.copy(f"{R}/docs/social.jpg", D)
h = hashlib.sha256()
for f in sorted(os.listdir(D)):
    h.update(open(f"{D}/{f}", "rb").read())
v = h.hexdigest()[:12]
for f in os.listdir(D):
    if f.endswith((".html", ".js", ".css", ".webmanifest")) or f == "_headers":
        t = open(f"{D}/{f}", encoding="utf-8").read()
        open(f"{D}/{f}", "w", encoding="utf-8").write(t.replace("__VERSION__", v))
print(f"dist {v}: " + ", ".join(f"{f} {os.path.getsize(f'{D}/{f}') // 1024}K" for f in sorted(os.listdir(D))))
