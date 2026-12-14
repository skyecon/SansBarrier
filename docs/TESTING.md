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

## Additional format experiments

[SKYECON research](https://skyecon.ca/research/) · [Original 54 cases](https://skyecon.ca/research/sansbarrier/)

We compared Unicode strings exactly, without normalization or whitespace fixes. Our reference was the known input, never the output of a competing reader. These are controlled fixture counts, not estimates of success in the wild.

**Released decoder.** The PyPI 0.1.3 wheel reproduced the original 54 HTML cases and 36 new standard web exports: 12 strings in regular, sans and italic (3,777 additional characters). The web encoder was `combineWithTemplate` from the Sans AI 6.0.0 extension with its matching templates. Our extension archive SHA-256 was `8f0ab04b525792971e08bfa638089a31b97ee0773a066837bcc9a6d87631c005`. We used local copies, fresh random mappings and no online posts. Our first six strings and these twelve are not a language benchmark.

**Boundary cases.** Five further strings required the exporter’s unsupported-character option. The original `decode` refused nine Greek, Russian and mixed-script fragments. Six Japanese and Arabic fragments had no private-use characters: `decode` preserved the HTML as designed and `extract_text` returned the original text. This is not glyph recognition for Japanese or Arabic.

**Separate examples, not part of the installed API.** Run `examples/extra_formats.py` from the repository against trusted, authorized local exports only. Python 3.11+; the PDF example uses private 0.1.3 internals and the optional `pypdf` library. Never process untrusted PDFs with this example. File size checks do not bound decompression or parser resource use.

```console
python -m pip install sansbarrier==0.1.3 pypdf==7.4.0
python -I examples/extra_formats.py fragment sample.html
python -I examples/extra_formats.py social sample.txt
python -I examples/extra_formats.py pdf sample.pdf
```

- `fragment`: exact on all 51 single snippets, including nine partially encoded cases and six unchanged controls. This is a second reading of the same inputs, not 51 additional standard cases.
- `social`: 45 changed strings exactly restored; six unchanged controls preserved. Three random trials per input using the extension’s `perturb` with homoglyphs disabled. Not a live platform round trip. Never apply automatically to ordinary Unicode: intentional invisible characters may be indistinguishable from inserted ones. Plain web clipboard text without the matching font remains unsupported.
- `pdf`: 11 exact text comparisons using the extension’s `protectPdf` on known page items with its regular template. Ordinary pypdf text extraction matched none. This tests export and recovery, not import from an arbitrary source PDF. Fixed-pitch horizontal lines only. Spaces are inferred. Empty lines, columns, indentation, rotation, scans and arbitrary PDFs are outside scope. Unsupported layouts can return incorrect text without raising an error. Always compare with the rendered document.

**Repeat the fixtures.** The strings below are JSON literals. Add `repeat`: `("Check A. " * 100).strip()`. Use the first nine, `multi`, `markup` and `repeat` for standard web exports. Enable unsupported characters for the other five: three partially encoded texts (`el`, `ru`, `mixed`) and two unchanged controls (`ja`, `ar`). Save `extended.json` as 51 objects in a JSON array, one per ID and style. Each needs `id`, `style` (empty string, `-sans` or `-italic`), `mode` (`standard` or `pass-through`), `text`, `html` and `social` strings. For PDF, use the first nine, `markup` and `multi`. Set one text item per line, 612×792 page, x=50, y=720 minus 20 per line, size 12, width 0 (natural advance). Append a second page `Page two.` to `multi`, separated in the expected string by a form feed. Save `pdf.json` as an object from case ID to expected text and each PDF as `ID.pdf`. Set `SANSBARRIER_EXTRA` to the containing directory for pytest. To validate both batches together, set `SANSBARRIER_CASES` as well: three distinct files of 18 exports, each with `i` (0–5) and `style` (as above) in addition to `text` and `html`. Leave `SANSBARRIER_EXTRA` unset for arbitrary personal web fixtures. Do not commit generated fonts or documents.

- `en`: "River lights at 7:30. Meet at Gate B!"
- `fr`: "À Montréal, la lumière éclaire le café."
- `es`: "¡Qué día! El niño llevó café y piña."
- `de`: "Grüße aus Köln. Die Straße ist schön."
- `pt`: "Amanhã há café, pão e açúcar em São Paulo."
- `it`: "È già tardi. Vorrei un caffè, grazie."
- `nl`: "Eén fiets staat bij de brug."
- `sv`: "En blå båt går över sjön."
- `pl`: "Zażółć gęślą jaźń."
- `el`: "Καλημέρα κόσμε."
- `ru`: "Добрый день, мир!"
- `ja`: "朝の光が窓に届く。"
- `ar`: "صباح الخير بالعالم"
- `mixed`: "A café in 東京. Hello κόσμε! 👩‍💻"
- `multi`: "First line.\nNext line: $9.50."
- `markup`: "Fish & chips <3 (two) [four] 99%"

**Reading pipeline.** With the decoded text assigned to a paragraph via `textContent` and whitespace preserved, Chromium 158’s accessibility tree matched all 36 new standard strings. For the 12 variants of `en`, `multi`, `markup` and `repeat`, Liblouis 3.36 (English UEB grade 2) and eSpeak NG 1.52 (silent US-English phoneme output) each matched the original input’s output. The encoded strings did not. This does not test a physical display, a screen reader, pronunciation quality or end-user navigation.

**Network scope.** On Linux, `strace -f -qq -e trace=network` reported zero network calls in a local test of the installed decoder and examples. A separate socket control was detected. This excludes installation, browsers, extension behaviour and third-party services. It is not a privacy audit.
