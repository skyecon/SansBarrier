"""Read one local HTML fragment as UTF-8; no network access."""

import argparse
from pathlib import Path

from sansbarrier import DecodeError, extract_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        print(extract_text(args.file.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, DecodeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
