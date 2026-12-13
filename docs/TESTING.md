# Testing, calibration and measurement

From the repository root, in a new Python 3.11+ environment:

```console
python -m pip install ".[test]"
python -I -m pytest -q
python -I tools/benchmark.py
```

The ordinary-input benchmark is always available. Public tests exercise genuine fontTools processing on a tiny geometric typeface generated at test time, plus all bundled classification rows, parser adapters, Unicode, concurrency, cache isolation and refusals. The optional integration test skips without local inputs. No third-party font is downloaded by the test suite.

## Repeating the direct test

Use your own licensed copy of Sans AI. With the 6.0.0 Chrome extension, select your own string and save its **web** result (inline style and element) without reformatting. Supply a UTF-8 JSON Lines file, each line a JSON object with keys `text` (original Unicode) and `html` (full encoded fragment). Create rows with `json.dumps` so tabs, quotes and newlines round-trip. Keep files outside this project. Expected text is used only for scoring.

```console
python -I tools/benchmark.py path/to/authorized.jsonl
```

For pytest set `SANSBARRIER_CASES` to the absolute filename or multiple filenames separated by the platform path separator (`;` on Windows, `:` on POSIX). The script prints input hashes, exact counts, median wall time and process CPU time per call. Cold clears mappings before every call, not the process or index; warm primes the same input before each timed call. Traced allocation peaks come from a separate pass over the corpus, excluding initial imports and the preloaded corpus. This is not RSS, a power measurement, or total application latency. Does not include file I/O. A mismatch or exception fails the benchmark.

### Development observation (Linux, Intel N100, Python 3.12.13, fontTools 4.69.1)

Three randomized batches from the official extension’s web generator, three styles per batch. The same six inputs were repeated: two pangrams or short sentences, a mock invoice, accented prose, an alphanumeric inventory and a space-separated list of the 319 supported characters. The first two batches informed development. The third used new random fonts, not unseen prose. The installed candidate returned 54/54 exact results (8,298 Unicode code points, counted once). Three timed repetitions produced 162/162 exact calls per mode. Observed medians: 20.21 ms cold and 2.70 ms warm. No accuracy or performance guarantee outside this corpus. The original files are not distributed; fresh encoding changes the hashes. To compare exactly, use the same local inputs on both runs.

To examine how reference statistics were computed, `python tools/measure.py DIRECTORY` prints the table to stdout from authorized local templates named `cipher-template.ttf`, `cipher-template-sans.ttf`, `cipher-template-italic.ttf`. This is a maintainer operation, never an installation step. Do not contribute font files. Revalidate the matching thresholds before any change to the table.
