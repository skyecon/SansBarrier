import base64

import pytest

import sansbarrier as sb
from sansbarrier import _shape

A, B = "\ue001", "\ue002"
RUN = "\u2066\u202e" + B + "\u2060\u034f" + A + "\u202c\u2069"


def snippet(run=RUN, data=b"one", key="SansAI1234"):
    encoded = base64.b64encode(data).decode()
    return f"<style>@font-face{{font-family:{key};src:url(data:font/ttf;base64,{encoded})}}</style><div class='{key}'>{run}</div>"


@pytest.fixture
def calls(monkeypatch):
    seen = []

    def stub(data, codes):
        seen.append((data, codes))
        return {
            n: dict(zip(map(ord, A + B), "AB" if data == b"one" else "CD"))[n]
            for n in codes
        }

    sb.clear_cache()
    monkeypatch.setattr(_shape, "match", stub)
    yield seen
    sb.clear_cache()


@pytest.mark.parametrize(
    "s",
    [
        "",
        "  x\n\t ",
        "École &amp; 👩‍💻",
        A + B,
        "\u202eRTL\u202c",
        "<p>untouched</p>",
        '<b class="SansAI1234">a\u200db</b>',
        "<!--SansAI1234-->" + A,
        "عربي\u200c中文",
    ],
)
def test_ordinary(s):
    assert sb.decode(s) is s


def test_extract():
    assert (
        sb.extract_text(
            "<head><title>t</title></head><div>a<br>b &amp; c</div><script>d</script><span hidden>e</span>"
        )
        == "a\nb & c"
    )


@pytest.mark.parametrize("g", ["\u200c", "\u200d", "\u2060", "\u2063", "\u034f"])
def test_marks(calls, g):
    assert sb.decode(snippet(RUN + g + A + " 👩‍💻")) == "ABA 👩‍💻"
    assert len(calls) == 1


def test_mixed(calls):
    assert (
        sb.decode(
            "<p>"
            + A
            + " &amp; </p>"
            + snippet()
            + snippet(data=b"two", key="SansAIabcd")
        )
        == A + " & ABCD"
    )
    assert len(calls) == 2


def test_cache(calls):
    d = sb.Decoder(1)
    assert d.decode(snippet(A * 1000)) == "A" * 1000
    assert d.decode_run(A + B, b"one") == "AB"
    assert d.decode(snippet()) == "AB"
    assert calls == [(b"one", {ord(A)}), (b"one", {ord(B)})]
    d.decode_run(A, b"two")
    d.decode_run(A, b"one")
    d.clear_cache()
    d.decode_run(A, b"one")
    assert len(calls) == 5


def test_concurrent(calls):
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(sb.decode, [snippet()] * 12)) == ["AB"] * 12
    assert len(calls) == 1


@pytest.mark.parametrize(
    "raw",
    [
        snippet(),
        snippet() + snippet(data=b"two"),
        snippet().replace("b25l", "!!!"),
        snippet().replace("data:font/ttf;base64,b25l", "https://example.invalid/x"),
        snippet()
        .replace("class=", "class=")
        .replace("'SansAI1234'", "'SansAI1234 SansAIabcd'"),
        '<span class="SansAI1234">' + A + "</span>",
        "<div>" * 130 + snippet(),
    ],
)
def test_errors(raw):
    with pytest.raises(sb.DecodeError):
        sb.decode(raw)


@pytest.mark.parametrize("limit", [-1, True, 257, 2.0])
def test_limits(limit):
    with pytest.raises(ValueError):
        sb.Decoder(limit)


def test_broken(calls):
    with pytest.raises(sb.DecodeError):
        sb.decode(snippet(RUN[:-1]))
    assert not calls


def test_no_external_io():
    assert sb.decode_run("plain", b"") == "plain"
    with pytest.raises(sb.DecodeError):
        sb.decode_run(A, b"x" * 1000001)
    with pytest.raises(TypeError):
        sb.decode(b"bad")


def test_metrics():
    rows = [(c, v) for bucket in _shape.index().values() for c, v in bucket]
    assert len(rows) == 957
    for c, v in rows:
        assert _shape.identify(v) == c
    with pytest.raises(ValueError):
        _shape.identify([0] * 15)


def test_adapters(calls):
    from bs4 import BeautifulSoup
    from lxml import html
    from scrapy.http import HtmlResponse

    from sansbarrier.adapters import from_lxml, from_scrapy, from_soup

    raw = snippet()
    soup = BeautifulSoup(raw, "html.parser")
    before = str(soup)
    assert (
        from_soup(soup)
        == from_lxml(html.document_fromstring(raw))
        == from_scrapy(
            HtmlResponse(
                url="https://example.invalid", body=raw.encode(), encoding="utf-8"
            )
        )
        == "AB"
    )
    assert before == str(soup)


def test_unused_markers():
    plain = '<p class="SansAI1234 SansAIabcd">Welcome</p>'
    assert sb.decode(plain) == plain
    assert sb.extract_text(plain) == "Welcome"
    assert sb.decode(snippet("ok") + snippet("ok", data=b"two")) == snippet(
        "ok"
    ) + snippet("ok", data=b"two")
    assert sb.extract_text("hi<br hidden>!<br>ok") == "hi!\nok"


def test_break_limit():
    with pytest.raises(sb.DecodeError):
        sb.extract_text("<br>" * 100001)


def test_inactive(calls):
    style, body = snippet().split("</style>")
    css = style[len("<style>") :]
    external = "@font-face{font-family:SansAI1234;src:url(https://example.invalid/x)}"
    for inactive in [
        "/*" + css + "*/",
        "@media print{" + css + "}",
        'x{content:"' + css + '"}',
        css,
    ]:
        with pytest.raises(sb.DecodeError):
            sb.decode("<style>" + inactive + external + "</style>" + body)
    assert not calls
    assert sb.decode("<style>/*" + external + "*/" + css + "</style>" + body) == "AB"
    with pytest.raises(sb.DecodeError):
        sb.decode(snippet().replace("<style>", '<style media="print">'))
    with pytest.raises(sb.DecodeError):
        sb.decode(
            snippet()
            .replace("<style>", "<template><style>")
            .replace("</style>", "</style></template>")
        )
    with pytest.raises(sb.DecodeError):
        sb.decode(
            snippet().replace(")</style>", ")</style>").replace(")}", ");src:url(x)}")
        )


@pytest.mark.parametrize("literal", ["ŋ", "\\", "ø"])
def test_mixed_directional_literal(calls, literal):
    run = (
        "\u2066\u202e"
        + B
        + "\u200c"
        + literal
        + "\u034f\u2060\u200d"
        + A
        + "\u202c\u2069"
    )
    assert sb.decode(snippet(run)) == "A" + literal + "B"


def test_literal_boundaries(calls):
    assert (
        sb.decode(snippet("(\u2063" + RUN + "\u200d)\u2060" + A + " 👩‍💻"))
        == "(AB)A 👩‍💻"
    )
    with pytest.raises(sb.DecodeError):
        sb.decode(snippet(RUN.replace(B, "\u202b")))
    with pytest.raises(sb.DecodeError):
        sb.decode(snippet(RUN.replace(B, "\n")))
