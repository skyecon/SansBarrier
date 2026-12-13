"""Original geometric test symbols. No third-party fonts or documents."""

import base64
import io

import pytest
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from sansbarrier import DecodeError, Decoder, _shape


def make_font():
    f = FontBuilder(1000, isTTF=True)
    names = [".notdef", "first", "second"]
    f.setupGlyphOrder(names)
    chars = {0xE000: "first", 0xE001: "second"}
    f.setupCharacterMap(chars)
    tables = []
    for fmt, enc in ((4, 1), (12, 10)):
        t = CmapSubtable.newSubtable(fmt)
        t.platformID = 3
        t.platEncID = enc
        t.language = 0
        t.cmap = chars.copy()
        tables.append(t)
    f.font["cmap"].tables = tables
    glyphs = {}
    for n, name in enumerate(names):
        p = TTGlyphPen(None)
        for dx in range(n):
            x = dx * 200 + 10
            p.moveTo((x, 30))
            p.lineTo((x, 300))
            p.lineTo((x + 110, 40))
            p.closePath()
        glyphs[name] = p.glyph()
    f.setupGlyf(glyphs)
    f.setupHorizontalMetrics(dict.fromkeys(names, (600, 10)))
    f.setupHorizontalHeader(ascent=800, descent=-200)
    f.setupNameTable({"familyName": "Sans AI", "styleName": "Fixture"})
    f.setupOS2()
    f.setupPost()
    out = io.BytesIO()
    f.save(out)
    return out.getvalue()


def test_independent_font(monkeypatch):
    data = make_font()
    d = Decoder()
    run = "\u2066\u202e\ue001\u200d\ue000\u202c\u2069"
    with pytest.raises(DecodeError):
        d.decode_run(run, data)
    with TTFont(io.BytesIO(data)) as font:
        glyf = font["glyf"]
        refs = {}
        for cp, letter in [(0xE000, "A"), (0xE001, "B")]:
            v = _shape.features(glyf[font.getBestCmap()[cp]], glyf)
            refs[v[0], v[1] // 32] = [(letter, v)]
    monkeypatch.setattr(_shape, "index", lambda: refs)
    src = base64.b64encode(data).decode()
    assert (
        d.decode(
            f'<style>@font-face{{font-family:SansAIabcd;src:url(data:font/ttf;base64,{src})}}</style><p class="SansAIabcd">{run}</p>'
        )
        == "AB"
    )
    assert d.decode_run(run, data) == "AB"
    with pytest.raises(DecodeError):
        d.decode_run("\ue123", data)
    refs[1, 0].append(("X", refs[1, 0][0][1]))
    d.clear_cache()
    with pytest.raises(DecodeError):
        d.decode_run(run, data)


def test_first_preferred_but_inconsistent(monkeypatch):
    with TTFont(io.BytesIO(make_font())) as f:
        first, second = f["cmap"].tables
        first.platformID, first.platEncID = 0, 4
        second.platformID, second.platEncID = 3, 1
        second.cmap[0xE000] = "second"
        buf = io.BytesIO()
        f.save(buf)
    monkeypatch.setattr(_shape, "identify", lambda v: "A")
    with pytest.raises(ValueError, match="conflicting maps"):
        _shape.match(buf.getvalue(), {0xE000})
