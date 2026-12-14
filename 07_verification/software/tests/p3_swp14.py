"""SW-P14: D2 FFBtest photos through the real serving path (POST /infer/ripeness, shipped M1), dupes excluded."""
import sys, os, collections, io
from PIL import Image
src, d2 = sys.argv[1], sys.argv[2]; sys.path.insert(0, src); os.chdir(src)
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)
DUP = {"TestOverripe(11)", "TestRipe(9)", "TestRipe(15)", "TestRipe(16)", "TestRipe(18)", "TestRipe(39)", "TestUnripe(8)", "TestUnripe(15)"}
H = {"X-Device-Id": "cam-01", "X-Device-Key": "demo-cam-key", "Content-Type": "image/jpeg"}
cm = collections.Counter(); n = ok = 0; ver = None; conf_r = []
for cls in ("TestUnripe", "TestRipe", "TestOverripe"):
    true = cls[4:].lower()
    for f in sorted(os.listdir(os.path.join(d2, cls))):
        if os.path.splitext(f)[0] in DUP: continue
        im = Image.open(os.path.join(d2, cls, f)).convert("RGB"); im.thumbnail((800, 600))   # camera-like SVGA JPEG
        b = io.BytesIO(); im.save(b, "JPEG", quality=85)
        r = c.post("/api/v1/infer/ripeness", content=b.getvalue(), headers=H)
        j = r.json(); assert r.status_code == 200, j
        ver = j["model_version"]; cm[(true, j["label"])] += 1; n += 1; ok += j["label"] == true
        if true == "ripe": conf_r.append((f, j["label"], j["confidence"]))
print("model", ver, "| n", n, "| accuracy %.3f" % (ok / n))
labs = ["unripe", "underripe", "ripe", "overripe"]
print("true \\ pred | " + " | ".join(labs))
for t in ("unripe", "ripe", "overripe"):
    print(f"{t} | " + " | ".join(str(cm[(t, p)]) for p in labs), "| recall %.2f" % (cm[(t, t)] / max(1, sum(cm[(t, p)] for p in labs))))
print("ripe photos, first 8:", conf_r[:8])
