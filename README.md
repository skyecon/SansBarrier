# SansBarrier — Sans AI HTML decoder for Python

A page using the Sans AI font can look right in a browser while your HTML parser returns scrambled characters. SansBarrier is a Python library that matches glyphs in supported Sans AI HTML to recover readable text locally, without OCR, an AI model or a network request.

[SKYECON](https://skyecon.ca/) · [Explore the 54 original samples](https://skyecon.ca/research/sansbarrier/) · [Methods and additional tests](https://github.com/skyecon/SansBarrier/blob/main/docs/TESTING.md) · [PyPI](https://pypi.org/project/sansbarrier/)

**Keep the original HTML.** The decoder needs the inline font definition and the class names that connect it to the text.

In one of our Sans AI 6.0.0 test documents, searching the raw text for `Room 204` found nothing. After `extract_text`, the same search found `Room 204 costs $37.95.`

Use only documents you own or have permission to process. Recovery can be incomplete; check important details against the rendered page.

## Install

Install [SansBarrier from PyPI](https://pypi.org/project/sansbarrier/) with Python 3.11 or newer:

```console
pip install sansbarrier
```

The only runtime dependency is fontTools. No extension, font download or first-run setup is required. Verify the project and publisher before installing. To install a local checkout instead, use `python -m pip install .`.

[![PyPI monthly downloads](https://img.shields.io/pypi/dm/sansbarrier)](https://pypistats.org/packages/sansbarrier)

The badge uses public PyPI statistics. SansBarrier collects no usage data.

## How to extract text from Sans AI HTML in Python

```python
from pathlib import Path
from sansbarrier import DecodeError, extract_text

source = Path("article.html").read_text(encoding="utf-8")
try:
    text = extract_text(source)
except DecodeError:
    print("Request an accessible copy; keep the original document.")
else:
    print(text)
```

Pass the complete fragment, including its inline `<style>` and class names. Calling `.get_text()` or `.xpath("//text()")` first loses the font. Give the returned **plain text** to a reading tool, never directly to `innerHTML`. Do not treat a successful match as proof of the original wording; verify critical names, measurements and amounts.

### Why does copied text look scrambled?

The browser uses an embedded font to display familiar letters in place of other Unicode characters. Copying plain text preserves the character codes but loses the font that tells you what they look like. SansBarrier cannot decode that clipboard text alone. Save the original HTML before stripping styles or extracting text with a parser.

### API

- `decode(source: str) -> str`: plain text passes through unchanged. Ordinary HTML also passes through unchanged if no matching field is detected. For a supported fragment the result is **extracted text, not HTML**. Use `extract_text` if the input is always HTML.
- `extract_text(source: str) -> str`: extract text nodes in document order, treating `<br>` as a newline. Drops script, style, template, head, title, noscript and hidden subtrees. Does not emulate CSS, JavaScript, accessible names or browser layout; supply one logical field at a time. No block separators are invented.
- `decode_run(text: str, font: bytes) -> str`: explicitly pair one encoded run with its own TrueType bytes. Do not use this for arbitrary private-use characters.
- `Decoder(max_fonts=16)`: the same three operations with a separate bounded, thread-safe document mapping cache. Use `0` to disable caching. Call `clear_cache()` on the instance, or at module level for the shared cache. No document is saved to disk.
- `DecodeError` (a `ValueError`): a recognized field is damaged, unsupported, ambiguous or exceeds a limit. Keep the input and offer a separate accessible source. Unknown formats may pass through undetected. Do not assume an absence of exceptions means every character was decoded.

### Existing parsers

Use the full document or a self-contained fragment. Install just the framework you need, for example `python -m pip install ".[soup]"` from the checkout. The other extras are `lxml` and `scrapy`.

```python
from sansbarrier.adapters import from_soup, from_lxml, from_scrapy
from bs4 import BeautifulSoup
from lxml import html

assert from_soup(BeautifulSoup("<p>Welcome</p>", "html.parser")) == "Welcome"
assert from_lxml(html.document_fromstring("<p>Bienvenue</p>")) == "Bienvenue"

# In an authorized Scrapy spider's parse method:
# yield {"text": from_scrapy(response)}
```

The soup and lxml adapters serialize without modifying your tree; the Scrapy adapter reads `response.text`. Each returns text, including on ordinary HTML. For the least overhead, supply the original Unicode source directly.

## Beyond standard HTML

The installed 0.1.3 library handles supported HTML. Separate [research examples](https://github.com/skyecon/SansBarrier/blob/main/examples/extra_formats.py) explore limited PDF, social-mode and mixed-script exports. They are not installed commands or general file readers. Use only trusted local exports and check the [test scope](https://github.com/skyecon/SansBarrier/blob/main/docs/TESTING.md#additional-format-experiments) before running them.

## Scope and design

Tested format: Sans AI 6.0.0 web output, regular, sans and italic, with matching `SansAI…` classes and inline `data:font/ttf;base64` faces. Not PDF, social lookalikes, external fonts, arbitrary stylesheet syntax, or scripts. No site requests or extraction of content behind access controls. This is not a replacement for publishing accessible HTML.

The engine reverses marked chunks and removes known inserted gaps only within identified runs. It compares contour counts, bounds and statistical moments, not raster images. A small index narrows the candidates. Only new codes in a font are classified. SHA-256 distinguishes font bytes even when styles reuse a name. A close tie or distant candidate is rejected. The default cache is memory-only; process isolation is recommended for untrusted inputs.

See the repository’s `docs/TESTING.md`, `docs/RELEASE.md`, `SECURITY.md`, `THIRD_PARTY.md`, and `examples/read_document.py`. Original code: MIT. Independent project, not affiliated with or endorsed by RMIT University or Public Letters.
