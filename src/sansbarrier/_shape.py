"""Non-rendering glyph identification: scalar shape statistics only."""

import io
import json
import math
import struct
from collections import defaultdict
from copy import copy
from functools import lru_cache
from importlib.resources import files

from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.ttLib import TTFont


def features(g, table):
    """Measure a simple glyph without depending on its contour order."""
    if not 1 <= g.numberOfContours <= 32 or len(g.coordinates) > 2048:
        raise ValueError("unsupported glyph")
    if any(abs(x) > 2048 or abs(y) > 2048 for x, y in g.coordinates):
        raise ValueError("out of range")
    p = StatisticsPen()
    g.draw(p, table)
    extra = [0.0, 0.0, 0.0, 0.0]
    if g.numberOfContours > 1:
        start = 0
        for last in g.endPtsOfContours:
            component = copy(g)
            component.coordinates = g.coordinates[start : last + 1]
            component.flags = g.flags[start : last + 1]
            component.endPtsOfContours = [last - start]
            component.numberOfContours = 1
            start = last + 1
            q = StatisticsPen()
            component.draw(q, table)
            extra[0] += q.correlation * 85
            extra[1] += q.stddevY
            extra[2] += q.stddevX
            extra[3] += math.sqrt(abs(q.area))
    return (
        g.numberOfContours,
        g.xMin,
        g.yMin,
        g.xMax,
        g.yMax,
        p.meanX,
        p.meanY,
        p.stddevX,
        p.stddevY,
        p.correlation * 140,
        math.sqrt(abs(p.area)),
        *extra,
    )


@lru_cache(maxsize=1)
def index():
    rows = json.loads(
        files("sansbarrier").joinpath("metrics.json").read_text(encoding="utf-8")
    )
    buckets = defaultdict(list)
    for char, *v in rows:
        buckets[v[0], v[1] // 32].append((char, v))
    return dict(buckets)


def identify(v):
    # Small nearly flat contours can flip correlation under outline jitter.
    # Bound their contribution; retain total moments and accent statistics.
    scores = {}
    bucket = v[1] // 32
    for i in (bucket - 1, bucket, bucket + 1):
        for letter, w in index().get((v[0], i), ()):
            if any(abs(v[j] - w[j]) > 12 for j in range(1, 5)):
                continue
            distance = math.hypot(
                math.dist(v[:11], w[:11]),
                min(abs(v[11] - w[11]), 10),
                math.dist(v[12:], w[12:]),
            )
            scores[letter] = min(scores.get(letter, math.inf), distance)
    best = sorted((score, letter) for letter, score in scores.items())
    if not best or best[0][0] > 16 or (len(best) > 1 and best[1][0] - best[0][0] < 2):
        raise ValueError("unrecognized or ambiguous glyph")
    return best[0][1]


def match(data, codes):
    if (
        not data.startswith(b"\x00\x01\x00\x00")
        or not 1 <= int.from_bytes(data[4:6], "big") <= 32
    ):
        raise ValueError("not a supported TrueType font")
    with TTFont(io.BytesIO(data), lazy=True) as face:
        if (
            struct.unpack_from(">H", face.getTableData("head"), 18)[0] != 1000
            or not 1 <= face["maxp"].numGlyphs <= 1024
            or face["name"].getDebugName(1) != "Sans AI"
        ):
            raise ValueError("unsupported font")
        # Bound range expansion before allowing fontTools to interpret the cmap.
        raw = face.getTableData("cmap")
        if "fvar" in face or raw[:4] != b"\x00\x00\x00\x02":
            raise ValueError("unsupported tables")
        for off, fmt in ((8, 4), (16, 12)):
            pos = struct.unpack_from(">I", raw, off)[0]
            if struct.unpack_from(">H", raw, pos)[0] != fmt:
                raise ValueError("bad cmap")
            if fmt == 4:
                count = struct.unpack_from(">H", raw, pos + 6)[0] // 2
                if count > 1024:
                    raise ValueError("too many segments")
                ranges = (
                    (
                        struct.unpack_from(">H", raw, pos + 16 + 2 * count + 2 * i)[0],
                        struct.unpack_from(">H", raw, pos + 14 + 2 * i)[0],
                    )
                    for i in range(count)
                )
            else:
                count = struct.unpack_from(">I", raw, pos + 12)[0]
                if count > 1024:
                    raise ValueError("too many groups")
                ranges = (
                    struct.unpack_from(">II", raw, pos + 16 + 12 * i)
                    for i in range(count)
                )
            last = -1
            total = 0
            for start, end in ranges:
                total += end - start + 1
                if not last < start <= end <= 65535 or total > 1024:
                    raise ValueError("invalid range")
                last = end
        cmap = face.getBestCmap()
        if (
            not cmap
            or len(face["cmap"].tables) != 2
            or any(table.cmap != cmap for table in face["cmap"].tables)
        ):
            raise ValueError("conflicting maps")
        glyf = face["glyf"]
        return {n: identify(features(glyf[cmap[n]], glyf)) for n in codes}
