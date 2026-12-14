"""PASS_D70_P6: recheck of P5-B-1 / P5-m-5 / P5-m-4 with NO Earth Engine install, login or network.

    python p6_gee_check.py <snapshot of 03_software (git archive)>

1. Independent fake `ee` (written for this pass, not Software's test_gee_ndvi.py fake) that models EE semantics that
   matter: band math returns a NEW image WITHOUT properties; copyProperties returns an Element (not an Image) unless
   cast; filterDate keeps only images whose system:time_start is in range. Runs the snapshot's real make_ndvi over a
   24-month collection, then filters per month the way main() does.
2. Oil-palm mask semantics for v1_2 coding (0 other, 1 industrial, 2 smallholder) and old v1 coding (3 other).
3. Code Editor JS: static checks (copyProperties inside the map, ee.Image cast, v1_2, gte(1).and(lte(2))).
4. Docs: DEPLOY_AZURE §5 says EE before make_package.sh; RUN_EARTH_ENGINE §5 says restart, not reload.
Then run p5_gee_static.py (schema, REAL DATA switch, zip) on the same snapshot separately.
"""
import importlib.util
import os
import re
import sys
import types
from datetime import datetime, timezone

sw = os.path.abspath(sys.argv[1])
rows = []


def chk(name, cond, ev):
    rows.append((name, "PASS" if cond else "**FAIL**", str(ev).replace("|", "/")))


class Element:                                   # what copyProperties really returns in EE
    def __init__(self, props, bands):
        self.props, self.bands = props, bands


class Image(Element):
    def __init__(self, x=None, props=None, bands=("B8", "B4", "cs")):
        if isinstance(x, Element):               # ee.Image(element) cast keeps the properties
            super().__init__(dict(x.props), list(x.bands))
        else:
            super().__init__(dict(props or {}), list(bands))

    def _new(self, bands=None, keep=True):
        return Image(props=self.props if keep else {}, bands=bands or self.bands)

    def normalizedDifference(self, b):
        return Image(props={}, bands=["nd"])      # EE: input image properties are NOT retained
    def select(self, b): return self._new([b] if isinstance(b, str) else b, keep=False)
    def gte(self, v): return self._new(keep=False)
    def lte(self, v): return self._new(keep=False)
    def And(self, o): return self._new(keep=False)
    def rename(self, n): return Image(props=self.props, bands=[n])     # rename keeps metadata
    def updateMask(self, m): return Image(props=self.props, bands=self.bands)

    def copyProperties(self, source, properties=None):
        keys = properties if properties is not None else list(source.props)
        return Element({**self.props, **{k: source.props[k] for k in keys if k in source.props}}, self.bands)


class Collection:
    def __init__(self, imgs): self.imgs = imgs
    def map(self, fn): return Collection([fn(i) for i in self.imgs])

    def filterDate(self, a, b):
        return Collection([i for i in self.imgs if "system:time_start" in i.props and a <= i.props["system:time_start"] < b])


def ms(y, m):
    return int(datetime(y, m, 15, tzinfo=timezone.utc).timestamp() * 1000)


fake = types.ModuleType("ee")
fake.Image = Image
sys.modules["ee"] = fake
spec = importlib.util.spec_from_file_location("ndvi_estate", os.path.join(sw, "gee", "ndvi_estate.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
chk("make_ndvi exists (mapper factored out)", hasattr(mod, "make_ndvi"), "gee/ndvi_estate.py")
imgs = [Image(props={"system:time_start": ms(2025 + (k // 12), k % 12 + 1)}) for k in range(24)]
out = Collection(imgs).map(mod.make_ndvi(0.6, Image()))
chk("mapped images are ee.Image (cast after copyProperties)", all(type(i) is Image for i in out.imgs),
    {type(i).__name__ for i in out.imgs})
chk("system:time_start survives normalizedDifference", all("system:time_start" in i.props for i in out.imgs),
    "24/24 images keep it" if all("system:time_start" in i.props for i in out.imgs) else "lost")
per_month = [len(out.filterDate(ms(2025 + (k // 12), k % 12 + 1) - 10 * 86400000,
                                ms(2025 + (k // 12), k % 12 + 1) + 10 * 86400000).imgs) for k in range(24)]
chk("per-month filterDate finds the image (every month non-empty)", all(n == 1 for n in per_month), per_month)
bad = Collection(imgs).map(lambda i: i.normalizedDifference(["B8", "B4"]).rename("ndvi"))   # P5 code, for contrast
chk("control: the P5 mapper loses every month under this fake", all(not bad.filterDate(0, 10 ** 15).imgs for _ in [0]),
    "0 images after filterDate (reproduces P5-B-1)")

code = open(os.path.join(sw, "gee", "ndvi_estate.py"), encoding="utf-8").read()
chk("main() uses make_ndvi in the map", re.search(r"linkCollection\(csp, \[\"cs\"\]\)\.map\(make_ndvi\(a\.cs, palm_mask\)\)",
                                                   code) is not None, "s2 = s2.linkCollection(...).map(make_ndvi(...))")
chk("py uses BIOPAMA/GlobalOilPalm/v1_2 only", "GlobalOilPalm/v1_2" in code and
    not re.search(r"GlobalOilPalm/v1[\"']", code), "no plain v1 left")
chk("py mask = classification in {1,2}", "palm.gte(1).And(palm.lte(2))" in code, "gte(1).And(lte(2))")
for cls, want in ((0, False), (1, True), (2, True), (3, False)):                        # semantics, both codings
    got = (cls >= 1) and (cls <= 2)
    chk(f"mask on class {cls} ({'v1_2 other' if cls == 0 else 'v1 other' if cls == 3 else 'oil palm'})", got == want, got)

js = open(os.path.join(sw, "gee", "ndvi_estate_codeeditor.js"), encoding="utf-8").read()
mp = re.search(r"\.map\(function \(img\) \{(.*?)\}\);", js, re.S)
body = mp.group(1) if mp else ""
chk("js: copyProperties(img, ['system:time_start']) inside the map + ee.Image cast",
    "copyProperties(img, ['system:time_start'])" in body and "ee.Image(" in body, body.strip()[:90])
chk("js: v1_2 + gte(1).and(lte(2))", "GlobalOilPalm/v1_2" in js and "palmClass.gte(1).and(palmClass.lte(2))" in js,
    "JS API uses .and (Python .And)")

dep = open(os.path.join(sw, "deploy", "DEPLOY_AZURE.md"), encoding="utf-8").read()
s5 = dep[dep.find("## 5. Build and deploy the code"):]
i_ee, i_pkg = s5.find("Earth Engine"), s5.find("make_package.sh")
chk("DEPLOY_AZURE §5: Earth Engine before make_package.sh, rebuild+redeploy after", 0 <= i_ee < i_pkg and
    "run both commands below again" in s5, s5[:140])
run = open(os.path.join(sw, "gee", "RUN_EARTH_ENGINE.md"), encoding="utf-8").read()
chk("RUN_EARTH_ENGINE §5: restart, reload not enough, Azure rebuild", "Restart the backend" in run and
    "not** enough" in run and "build and deploy again" in run and "just reload" not in run, "step 5")
attrib = [p for p in ("src/static/index.html", "gee/ndvi_estate.py", "gee/RUN_EARTH_ENGINE.md")
          if "Descals et al. 2021" in open(os.path.join(sw, p), encoding="utf-8").read().replace("(2021)", "2021")]
chk("attribution matches v1_2 citation (Descals et al. 2024, ESSD 16:5111)", not attrib,
    f"still 'Descals et al. 2021' in {attrib}")

print("| check | result | evidence |\n|---|---|---|")
for n_, v, e in rows:
    print(f"| {n_} | {v} | {e} |")
print(f"\n{sum(v == 'PASS' for _, v, _ in rows)}/{len(rows)} pass")
