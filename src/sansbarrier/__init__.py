"""SansBarrier: local text recovery for authorized Sans AI web fragments."""

import base64
import hashlib
import re
from collections import OrderedDict
from html.parser import HTMLParser
from threading import RLock

__version__ = "0.1.2"
__all__ = [
    "DecodeError",
    "Decoder",
    "clear_cache",
    "decode",
    "decode_run",
    "extract_text",
]


class DecodeError(ValueError):
    """A marked field cannot be recovered reliably. Keep its original source."""


_PUA = re.compile("[\ue000-\uf8ff]")
_FAMILY = re.compile(r"SansAI[a-z0-9]{4,64}", re.IGNORECASE | re.ASCII)
_FACE = re.compile(
    r"""font-family\s*:\s*(['"]?)(SansAI[a-z0-9]{4,64})\1\s*;\s*"""
    r"""src\s*:\s*url\(\s*(['"]?)data:font/ttf;base64,([a-z0-9+/=]+)\3\s*\)"""
    r"""(?:\s*format\(\s*(['"])truetype\5\s*\))?"""
    r"(?:\s*;\s*font-weight\s*:\s*normal)?(?:\s*;\s*font-style\s*:\s*normal)?\s*;?",
    re.IGNORECASE | re.ASCII,
)


def _faces(css):
    # The supported exporter emits flat rules only. Never pick a face out of
    # a comment, quoted string, conditional rule, or competing source list.
    if "@font-face" not in css.lower() or not _FAMILY.search(css):
        return
    if "/*" in css:
        css = re.sub(r"/\*.*?(?:\*/|\Z)", " ", css, flags=re.DOTALL)
    if "\\" in css:
        raise DecodeError("Unsupported CSS escape")
    for rule in css.split("}"):
        if not rule.strip():
            continue
        selector, sep, body = rule.partition("{")
        if not sep or "{" in body or "@font-face" in body.lower():
            raise DecodeError("Unsupported nested or incomplete CSS")
        if selector.strip().lower() == "@font-face" and _FAMILY.search(body):
            m = _FACE.fullmatch(body.strip())
            if not m:
                raise DecodeError("Unsupported or ambiguous source")
            yield m[2].lower(), m[4]


_GAPS = "\u200c\u200d\u2060\u2063\u034f"
# Some exporters leave a literal Latin character or punctuation among glyphs.
_GLYPH = r"[\ue000-\uf8ff]"
_LITERAL = r"[\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f()\\]"
_TOKEN = f"(?:{_GLYPH}|{_LITERAL})"
_CHUNK = re.compile(
    rf"\u2066\u202e(?=[^\u202c]{{0,31}}{_GLYPH})((?:{_TOKEN}|[{_GAPS}]){{1,32}})\u202c\u2069"
)
_GAP_RUN = "[" + _GAPS + "]{1,3}"
_REMOVE = re.compile(
    f"(?<={_GLYPH}){_GAP_RUN}(?={_TOKEN})|(?<={_LITERAL}){_GAP_RUN}(?={_GLYPH})"
)
_VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
_SKIP = {"head", "script", "template", "title", "noscript", "style"}


def _order(text):
    text = _CHUNK.sub(lambda m: m[1][::-1], text)
    if any(c in text for c in "\u2066\u202e\u202c\u2069"):
        raise DecodeError("Incomplete or unsupported directional run")
    return _REMOVE.sub("", text)


class _Fragment(HTMLParser):
    """Read only text and inline font declarations; no CSS or JS execution."""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.parts = []
        self.styles = []
        self.active_style = False
        self.matches = 0

    def handle_starttag(self, tag, attrs):
        _, family, skip = self.stack[-1] if self.stack else ("", None, False)
        attr = dict(attrs)
        if tag == "style":
            self.active_style = (
                not any(item[0] in {"template", "noscript"} for item in self.stack)
                and (attr.get("type") or "text/css").lower() == "text/css"
                and (attr.get("media") or "all").lower() == "all"
                and "disabled" not in attr
            )
        if tag == "br" and not skip and "hidden" not in attr:
            self._append(None, "\n")
        if tag in _VOID:
            return
        if len(self.stack) >= 128:
            raise DecodeError("Nesting limit")
        names = [
            n.lower() for n in (attr.get("class") or "").split() if _FAMILY.fullmatch(n)
        ]

        self.stack.append(
            (
                tag,
                frozenset(names) if names else family,
                skip or tag in _SKIP or "hidden" in attr,
            )
        )

    def handle_endtag(self, tag):
        for j in range(len(self.stack) - 1, -1, -1):
            if self.stack[j][0] == tag:
                del self.stack[j:]
                break

    def _append(self, key, data):
        if len(self.parts) >= 100_000:
            raise DecodeError("Fragment limit")
        self.parts.append((key, data))

    def handle_data(self, data):
        tag, family, skip = self.stack[-1] if self.stack else ("", None, False)
        if tag == "style" and self.active_style:
            self.styles.append(data)
        elif not skip:
            if family and _PUA.search(data):
                if len(family) != 1:
                    raise DecodeError("Ambiguous font class")
                self.matches += 1
                self._append(next(iter(family)), _order(data))
            else:
                self._append(None, data)

    def available_fonts(self):
        fonts = {}
        for sheet in self.styles:
            for key, src in _faces(sheet):
                if len(src) > 1_333_336 or len(fonts) >= 32:
                    raise DecodeError("Font limit")
                if fonts.setdefault(key, src) != src:
                    raise DecodeError("Conflicting fonts")
        return fonts


class Decoder:
    """Bounded in-memory cache. Create one instance per trust boundary."""

    def __init__(self, max_fonts=16):
        if type(max_fonts) is not int or not 0 <= max_fonts <= 256:
            raise ValueError("max_fonts must be 0..256")
        self._limit = max_fonts
        self._cache = OrderedDict()
        self._lock = RLock()

    def clear_cache(self):
        """Forget all document mappings."""
        with self._lock:
            self._cache.clear()

    def _table(self, data, codes):
        if not isinstance(data, bytes):
            raise TypeError("Expected TrueType bytes")
        if len(data) > 1_000_000 or len(codes) > 512:
            raise DecodeError("Font or character limit")
        key = hashlib.sha256(data).digest()
        with self._lock:
            table = self._cache.get(key, {})
            missing = codes - table.keys()
            if missing:
                from ._shape import match

                try:
                    table = {**table, **match(data, missing)}
                except Exception as exc:
                    raise DecodeError("Unsupported, damaged or ambiguous font") from exc
            if self._limit:
                self._cache[key] = table
                self._cache.move_to_end(key)
                if len(self._cache) > self._limit:
                    self._cache.popitem(last=False)
            return table

    def decode_run(self, text, font):
        """Decode one explicitly identified text run using its embedded TTF bytes."""
        if not isinstance(text, str):
            raise TypeError("Expected str")
        if not _PUA.search(text):
            return text
        if len(text) > 4_000_000:
            raise DecodeError("Text limit")
        return _order(text).translate(
            self._table(font, {ord(c) for c in _PUA.findall(text)})
        )

    def _parse(self, source, extract):
        if not isinstance(source, str):
            raise TypeError("Expected str")
        if not extract and ("<" not in source or not _FAMILY.search(source)):
            return source
        if len(source) > 4_000_000:
            raise DecodeError("Fragment limit")
        parser = _Fragment()
        try:
            parser.feed(source)
            parser.close()
        except (ValueError, AssertionError) as exc:
            raise DecodeError("Invalid or unsupported markup") from exc
        if not parser.matches and not extract:
            return source
        groups = {}
        for key, t in parser.parts:
            if key:
                groups.setdefault(key, set()).update(map(ord, _PUA.findall(t)))
        fonts = parser.available_fonts() if groups else {}
        tables = {}
        for key, codes in groups.items():
            try:
                data = base64.b64decode(fonts[key], validate=True)
            except (KeyError, ValueError) as exc:
                raise DecodeError("Missing or invalid inline font") from exc
            tables[key] = self._table(data, codes)
        return "".join(
            t.translate(tables[key]) if key else t for key, t in parser.parts
        )

    def decode(self, source):
        """Return text for marked fragments, otherwise return the exact input."""
        return self._parse(source, False)

    def extract_text(self, source):
        """Extract text even for ordinary HTML. Treat the output as text, never HTML."""
        return self._parse(source, True)


_default = Decoder()
decode = _default.decode
extract_text = _default.extract_text
decode_run = _default.decode_run
clear_cache = _default.clear_cache
