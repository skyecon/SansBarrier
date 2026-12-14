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


@pytest.mark.skipif(
    not os.getenv("SANSBARRIER_EXTRA"),
    reason="requires local authorized cases and pypdf",
)
def test_local_exports(readers):
    root = Path(os.environ["SANSBARRIER_EXTRA"])
    rows = json.loads((root / "extended.json").read_text(encoding="utf-8"))
    pdfs = json.loads((root / "pdf.json").read_text(encoding="utf-8"))
    assert rows and pdfs
    for row in rows:
        assert readers["social"](row["social"]) == row["text"]
        assert readers["fragment"](row["html"]) == row["text"]
    for key, text in pdfs.items():
        assert key.isalnum()
        assert readers["pdf"]((root / (key + ".pdf")).read_bytes()) == text
