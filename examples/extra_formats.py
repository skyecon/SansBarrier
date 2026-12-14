"""Experimental readers for known, trusted Sans AI 6.0.0 exports only.

Not an automatic text filter or a general PDF parser. Use only your own
exports without intentional directional controls or inserted joiners.
Unsupported PDF layouts can silently return incorrect text. Check the original.
The PDF experiment uses private SansBarrier 0.1.3 shape APIs and pypdf.
"""

import argparse
import base64
import html
import io
import math
import re
from pathlib import Path

GAP = r"[\u200c\u200d\u2060\u2063\u034f]{1,3}"
ATOM = r"[!-~À-ÖØ-öø-ɏΑ-Ωα-ωΆ-Ώά-ώЀ-ӿ]"
CHUNK = re.compile("\u2066\u202e(" + ATOM + "(?:" + GAP + ATOM + "){1,4})\u202c\u2069")
BETWEEN = re.compile("(?<=" + ATOM + ")" + GAP + "(?=" + ATOM + ")")


def social(text):
    """Explicit social export, not clipboard text from web mode."""
    if len(text) > 1_000_000 or re.search("[\ue000-\uf8ff]", text):
        raise ValueError("Unsupported input or missing web font")
    out = CHUNK.sub(lambda m: m[1][::-1], text)
    if re.search("[\u202a-\u202e\u2066-\u2069]", out):
        raise ValueError("Broken or unsupported directional markers")
    return BETWEEN.sub("", out)


def fragment(text):
    """One exact web snippet, including the exporter's pass-through option."""
    import sansbarrier

    if len(text) > 4_000_000:
        raise ValueError("Snippet too large")
    src = text.strip()
    prefix = re.match(
        r"<style>@font-face\{font-family:(SansAI[a-zA-Z0-9]{4,64});src:url\(data:font/ttf;base64,([a-zA-Z0-9+/=]{1,1333336})\)",
        src,
    )
    if not prefix:
        raise ValueError("Single inline snippet required")
    family, encoded = prefix.groups()
    style = f"font-family:{family},monospace;white-space:pre-wrap;direction:ltr;unicode-bidi:isolate;font-weight:normal;font-style:normal;"
    marker = (
        " format('truetype');font-weight:normal;font-style:normal;} ."
        + family
        + "{"
        + style
        + "}</style>"
        + f'<div class="{family}" style="{style}">'
    )
    body = src[prefix.end() :]
    if not body.startswith(marker) or not body.endswith("</div>"):
        raise ValueError("Unsupported markup")
    run = body[len(marker) : -6]
    if "<" in run:
        raise ValueError("Nested markup is unsupported")
    run = html.unescape(run)
    codes = "".join(sorted(set(re.findall("[\ue000-\uf8ff]", run))))
    if codes:
        letters = sansbarrier.decode_run(
            codes, base64.b64decode(encoded, validate=True)
        )
        run = run.translate(str.maketrans(codes, letters))
    return social(run)


def pdf(data):
    """One fixed-pitch column per page. No rotation or mixed fonts.

    Whitespace is inferred. Inspect the rendered source for layout and
    meaningful spaces. Do not use with untrusted PDFs or as a service.
    """
    if len(data) > 4_000_000 or not data.startswith(b"%PDF-"):
        raise ValueError("Expected a small PDF")
    from fontTools.ttLib import TTFont
    from pypdf import PdfReader

    from sansbarrier._shape import features, identify

    doc = PdfReader(io.BytesIO(data), strict=True)
    if doc.is_encrypted or not 1 <= len(doc.pages) <= 50:
        raise ValueError("Unsupported document")
    pages, cache = [], {}
    for page in doc.pages:
        fonts = page["/Resources"]["/Font"]
        if page.rotation or len(fonts) != 1:
            raise ValueError("Unsupported layout")
        name, ref = next(iter(fonts.items()))
        font = ref.get_object()
        if not (
            re.fullmatch(r"/SansAIRegular-\d+", font["/BaseFont"])
            and font.get("/Encoding") == "/Identity-H"
            and len(font["/DescendantFonts"]) == 1
        ):
            raise ValueError("Not a supported Sans AI PDF")
        cid = font["/DescendantFonts"][0].get_object()
        if cid.get("/CIDToGIDMap") != "/Identity":
            raise ValueError("Unsupported character mapping")
        blob = cid["/FontDescriptor"]["/FontFile2"].get_data()
        if len(blob) > 1_000_000:
            raise ValueError("Font too large")
        with TTFont(io.BytesIO(blob)) as face:
            if face["head"].unitsPerEm != 1000 or face["maxp"].numGlyphs > 321:
                raise ValueError("Unsupported font")
            glyf = face["glyf"]
            ops = page.get_contents().operations
            if not (
                5 <= len(ops) <= 100003
                and ops[0][1] == b"BT"
                and ops[1][1] == b"Tf"
                and ops[1][0][0] == name
                and ops[-1][1] == b"ET"
                and len(ops) % 2 == 1
            ):
                raise ValueError("Unexpected drawing operations")
            size = float(ops[1][0][1])
            lines = {}
            for i in range(2, len(ops) - 1, 2):
                matrix, tm = ops[i]
                chars, tj = ops[i + 1]
                if tm != b"Tm" or tj != b"Tj" or len(chars) != 1:
                    raise ValueError("Unexpected text operation")
                a, b, c, d, x, y = map(float, matrix)
                if (b, c, d) != (0, 0, 1) or not 0.3 <= a <= 3 or not 1 <= size <= 200:
                    raise ValueError("Unsupported text geometry")
                raw = chars[0].original_bytes
                gid = int.from_bytes(raw, "big")
                if len(raw) != 2 or not 0 < gid < face["maxp"].numGlyphs:
                    raise ValueError("Unsupported glyph ID")
                key = (blob, gid)
                if key not in cache:
                    glyph = face.getGlyphName(gid)
                    if face["hmtx"][glyph][0] != 600:
                        raise ValueError("Unsupported pitch")
                    cache[key] = identify(features(glyf[glyph], glyf))
                lines.setdefault(y, []).append((x, size * a * 0.6, cache[key]))
        out = []
        for y in sorted(lines, reverse=True):
            line, prev, old = [], None, None
            for x, pitch, letter in sorted(lines[y]):
                if prev is not None:
                    n = (x - prev) / pitch
                    if (
                        not 1 <= round(n) <= 8
                        or not math.isclose(n, round(n), abs_tol=0.03)
                        or old != pitch
                    ):
                        raise ValueError("Ambiguous layout")
                    line.append(" " * (round(n) - 1))
                line.append(letter)
                prev, old = x, pitch
            out.append("".join(line))
        pages.append("\n".join(out))
    return "\f".join(pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["social", "pdf", "fragment"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    with args.file.open("rb") as f:
        data = f.read(4_000_001)
    print(
        pdf(data)
        if args.mode == "pdf"
        else {"social": social, "fragment": fragment}[args.mode](data.decode("utf-8"))
    )
