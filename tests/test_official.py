"""Optional locally generated authorized cases, never packaged as data."""

import json
import os
from pathlib import Path

import pytest


@pytest.mark.skipif(not os.getenv("SANSBARRIER_CASES"), reason="optional local JSONL")
def test_authorized_cases():
    import sansbarrier as sb

    assert hasattr(sb, "decode")
    for path in os.environ["SANSBARRIER_CASES"].split(os.pathsep):
        rows = Path(path).read_text(encoding="utf-8").splitlines()
        assert rows
        for line in rows:
            row = json.loads(line)
            assert sb.decode(row["html"]) == row["text"]
