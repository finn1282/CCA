"""P5-B-1: the NDVI mapper in gee/ndvi_estate.py must keep system:time_start, otherwise the per-month filterDate
finds no images. Runs with a FAKE `ee` module (no Earth Engine install, login or network). The fake models the one
EE behaviour that matters here: band math (normalizedDifference) does not retain the input image's properties."""
from __future__ import annotations

import importlib.util
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest

GEE = Path(__file__).resolve().parents[2] / "gee" / "ndvi_estate.py"


def _ms(y, m, d=15):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)


class FakeImage:
    def __init__(self, props=None, bands=("B8", "B4", "cs")):
        self.props = dict(props or {})
        self.bands = list(bands)

    # band math / masking: EE returns a NEW image; normalizedDifference drops all properties (EE API docs)
    def normalizedDifference(self, bands):
        return FakeImage({}, ["nd"])

    def select(self, band):
        return FakeImage(self.props, [band])

    def gte(self, _v):
        return FakeImage(self.props, self.bands)

    def rename(self, name):
        return FakeImage(self.props, [name])

    def updateMask(self, _m):
        return FakeImage(self.props, self.bands)

    def copyProperties(self, source, properties=None):
        keys = properties if properties is not None else list(source.props)
        p = dict(self.props)
        p.update({k: source.props[k] for k in keys if k in source.props})
        return FakeImage(p, self.bands)  # EE returns ee.Element here; the code must cast with ee.Image(...)

    def get(self, key):
        return self.props.get(key)


class FakeCollection:
    def __init__(self, images):
        self.images = list(images)

    def map(self, fn):
        out = [fn(i) for i in self.images]
        assert all(isinstance(o, FakeImage) for o in out)
        return FakeCollection(out)

    def filterDate(self, start, end):
        return FakeCollection(i for i in self.images
                              if i.get("system:time_start") is not None and start <= i.get("system:time_start") < end)

    def size(self):
        return len(self.images)


@pytest.fixture()
def gee_mod(monkeypatch):
    fake = types.ModuleType("ee")
    fake.Image = lambda x: x if isinstance(x, FakeImage) else FakeImage()
    monkeypatch.setitem(sys.modules, "ee", fake)
    spec = importlib.util.spec_from_file_location("ndvi_estate_under_test", GEE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _s2():
    return FakeCollection(FakeImage({"system:time_start": _ms(2026, m), "SPACECRAFT_NAME": "S2B"}) for m in (9, 10, 11))


def test_fake_models_property_loss():
    """Control: the naive mapper (pre-fix code) loses time_start, so filterDate finds nothing."""
    naive = _s2().map(lambda img: img.normalizedDifference(["B8", "B4"]).rename("ndvi").updateMask(img.select("cs")))
    assert naive.filterDate(_ms(2026, 10, 1), _ms(2026, 11, 1)).size() == 0


def test_ndvi_map_keeps_time_start(gee_mod):
    mapped = _s2().map(gee_mod.make_ndvi(0.6, FakeImage()))
    assert [i.get("system:time_start") for i in mapped.images] == [_ms(2026, m) for m in (9, 10, 11)]
    assert all(i.bands == ["ndvi"] for i in mapped.images)
    assert mapped.filterDate(_ms(2026, 10, 1), _ms(2026, 11, 1)).size() == 1
    assert mapped.filterDate(_ms(2026, 9, 1), _ms(2026, 12, 1)).size() == 3


def test_codeeditor_js_keeps_time_start():
    js = (GEE.parent / "ndvi_estate_codeeditor.js").read_text(encoding="utf-8")
    body = js[js.index("normalizedDifference"):js.index("});", js.index("normalizedDifference"))]
    assert "copyProperties(img, ['system:time_start'])" in body
    assert "ee.Image(img.normalizedDifference" in js
