"""Opt-in examples must not change the default decoder or its dependencies."""

import json
import os
import runpy
from pathlib import Path

import pytest

import sansbarrier


@pytest.fixture(scope="module")
def readers():
    return runpy.run_path(
        str(Path(__file__).parents[1] / "examples" / "extra_formats.py")
    )


def test_explicit_only(readers):
    social = "\u2066\u202eB\u200dA\u202c\u2069"
    assert readers["social"](social) == "AB"
    assert sansbarrier.decode(social) == social
    for plain in ["👩‍💻", "नमस्ते", "東京", "نیم‌فاصله", "A & B"]:
        assert readers["social"](plain) == plain


@pytest.mark.parametrize(
    "mode,value",
    [
        ("social", "\ue000"),
        ("social", "\u2066\u202ex"),
        ("fragment", "<div>Plain</div>"),
        ("pdf", b"not pdf"),
    ],
)
def test_reject(readers, mode, value):
    with pytest.raises(ValueError):
        readers[mode](value)


STANDARD = {
    "en",
    "fr",
    "es",
    "de",
    "pt",
    "it",
    "nl",
    "sv",
    "pl",
    "multi",
    "markup",
    "repeat",
}
PARTIAL = {"el", "ru", "mixed"}
UNCHANGED = {"ar", "ja"}
STYLES = {"", "-sans", "-italic"}
PDFS = STANDARD - {"repeat"}


def check_inventory(rows, pdfs):
    expected = {(k, style) for k in STANDARD | PARTIAL | UNCHANGED for style in STYLES}
    assert len(rows) == len(expected) == 51
    assert {(r["id"], r["style"]) for r in rows} == expected
    assert isinstance(pdfs, dict) and len(pdfs) == 11 and set(pdfs) == PDFS


def test_incomplete_inventory():
    rows = [
        {"id": k, "style": s} for k in STANDARD | PARTIAL | UNCHANGED for s in STYLES
    ]
    pdfs = dict.fromkeys(PDFS)
    check_inventory(rows, pdfs)
    for bad, missing in [
        (rows[:-1], pdfs),
        (rows[:-1] + rows[:1], pdfs),
        (rows, dict.fromkeys(PDFS - {"multi"})),
        (rows, dict.fromkeys((PDFS - {"multi"}) | {"other"})),
    ]:
        with pytest.raises(AssertionError):
            check_inventory(bad, missing)


@pytest.mark.skipif(
    not os.getenv("SANSBARRIER_EXTRA"),
    reason="requires local authorized cases and pypdf",
)
def test_local_exports(readers):
    root = Path(os.environ["SANSBARRIER_EXTRA"])
    rows = json.loads((root / "extended.json").read_text(encoding="utf-8"))
    pdfs = json.loads((root / "pdf.json").read_text(encoding="utf-8"))
    check_inventory(rows, pdfs)
    if os.getenv("SANSBARRIER_CASES"):
        paths = os.environ["SANSBARRIER_CASES"].split(os.pathsep)
        assert len(paths) == 3
        originals = set()
        for path in paths:
            batch = [
                json.loads(line)
                for line in Path(path).read_text(encoding="utf-8").splitlines()
            ]
            assert len(batch) == 18
            assert {(r["i"], r["style"]) for r in batch} == {
                (i, s) for i in range(6) for s in STYLES
            }
            originals.update(r["html"] for r in batch)
        assert len(originals) == 54
    assert len({r["html"] for r in rows}) == 51
    assert len({r["text"] for r in rows}) == 17
    for row in rows:
        key = row["id"]
        assert row["text"] and (row["social"] == row["text"]) == (key in UNCHANGED)
        if key in STANDARD:
            assert row["mode"] == "standard"
            assert sansbarrier.decode(row["html"]) == row["text"]
        elif key in PARTIAL:
            assert row["mode"] == "pass-through"
            with pytest.raises(sansbarrier.DecodeError):
                sansbarrier.decode(row["html"])
        else:
            assert row["mode"] == "pass-through"
            assert sansbarrier.decode(row["html"]) == row["html"]
            assert sansbarrier.extract_text(row["html"]) == row["text"]
        assert readers["social"](row["social"]) == row["text"]
        assert readers["fragment"](row["html"]) == row["text"]
    for key, text in pdfs.items():
        assert key.isalnum()
        assert readers["pdf"]((root / (key + ".pdf")).read_bytes()) == text
