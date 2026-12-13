"""Regenerate rounded classification statistics from authorized local templates."""

import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

from sansbarrier._shape import features


def measure(directory):
    rows = []
    for suffix in ("", "-sans", "-italic"):
        with TTFont(directory / f"cipher-template{suffix}.ttf") as font:
            table = font["glyf"]
            for cp, key in sorted(font.getBestCmap().items()):
                if not chr(cp).isspace():
                    rows.append([chr(cp), *map(round, features(table[key], table))])
    return json.dumps(rows, separators=(",", ":"))


if __name__ == "__main__":
    print(measure(Path(sys.argv[1])))
