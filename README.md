# SansBarrier

[![PyPI monthly downloads](https://img.shields.io/pypi/dm/sansbarrier)](https://pypistats.org/packages/sansbarrier)

The badge uses public PyPI statistics and may show “package not found” until the first release is indexed. SansBarrier itself collects no usage data.

**Because readable text should be readable by everyone.**

SansBarrier helps accessible reading tools recover ordinary Unicode from supported Sans AI web fragments. Use it for your own documents or content you have permission to process. It operates locally. No browser, cloud services, OCR, screenshots or AI model required.

## Install

Python 3.11 or newer. Version 0.1.0 is a review candidate. Before release, install the reviewed wheel from its directory:

```console
python -m pip install ./sansbarrier-0.1.0-py3-none-any.whl
```

After the project is published on PyPI, the installation command will be `pip install sansbarrier`. Verify the publisher and project before installing by name. From a source checkout, use `python -m pip install .` instead. The only runtime dependency is fontTools.

## Read a document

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

## Scope and design

Tested format: Sans AI 6.0.0 web output, regular, sans and italic, with matching `SansAI…` classes and inline `data:font/ttf;base64` faces. Not PDF, social lookalikes, external fonts, arbitrary stylesheet syntax, or scripts. No site requests or extraction of content behind access controls. This is not a replacement for publishing accessible HTML.

The engine reverses marked chunks and removes known inserted gaps only within identified runs. It compares contour counts, bounds and statistical moments, not raster images. A small index narrows the candidates. Only new codes in a font are classified. SHA-256 distinguishes font bytes even when styles reuse a name. A close tie or distant candidate is rejected. The default cache is memory-only; process isolation is recommended for untrusted inputs.

See the repository’s `docs/TESTING.md`, `docs/RELEASE.md`, `SECURITY.md`, `THIRD_PARTY.md`, and `examples/read_document.py`. Original code: MIT. Independent project, not affiliated with or endorsed by RMIT University or Public Letters.
