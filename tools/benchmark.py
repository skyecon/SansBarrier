"""Repeatable offline measurements; source texts and fonts are never printed."""

import hashlib
import json
import platform
import statistics
import sys
import time
import tracemalloc
from importlib.metadata import version
from pathlib import Path

from sansbarrier import Decoder


def run(label, rows, repeat):
    d = Decoder()
    wall = []
    cpu = []
    count = 0
    size = 0
    for _ in range(repeat):
        for raw, expected in rows:
            if label == "cold":
                d.clear_cache()
            elif label == "warm":
                d.decode(raw)
            start = time.perf_counter_ns()
            proc = time.process_time_ns()
            got = d.decode(raw)
            cpu.append((time.process_time_ns() - proc) / 1e6)
            wall.append((time.perf_counter_ns() - start) / 1e6)
            count += got == expected
            size += len(expected)
    d.clear_cache()
    tracemalloc.start()
    for raw, _ in rows:
        d.decode(raw)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(
        json.dumps(
            {
                "mode": label,
                "operations": len(wall),
                "exact": count,
                "characters": size,
                "median_ms": statistics.median(wall),
                "median_cpu_ms": statistics.median(cpu),
                "peak_traced_bytes": peak,
            }
        )
    )
    if count != len(wall):
        raise SystemExit("Mismatch")


if __name__ == "__main__":
    print(
        platform.system(),
        platform.python_version(),
        version("sansbarrier"),
        version("fonttools"),
    )
    run("plain", [("Accessible text. " * 50,) * 2], 1000)
    rows = []
    for filename in sys.argv[1:]:
        path = Path(filename)
        print("SHA-256:", hashlib.sha256(path.read_bytes()).hexdigest())
        for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()):
            rows.append((r["html"], r["text"]))
    if rows:
        run("cold", rows, 3)
        run("warm", rows, 3)
