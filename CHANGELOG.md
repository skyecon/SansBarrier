# Changelog

## 0.1.3

- Explain how to extract readable text from Sans AI HTML and why copied text alone is insufficient. Update package search terms and documentation links. No decoder or dependency changes.

## 0.1.2

- Clarify when to use SansBarrier and why the original HTML matters. Add a tested search example. No changes to decoding or dependencies.

## 0.1.1

- Recover bounded reversed glyph groups containing literal extended Latin letters or backslashes. Remove exporter gaps next to literal parentheses when adjacent to encoded glyphs. Ordinary fields and invalid direction controls retain their previous behavior.
- No changes to the measurement table, dependencies or public API.

## 0.1.0

Initial alpha release. Direct offline recovery of supported inline Sans AI web fragments, bounded mappings, parser adapters and reproducible benchmark harness. Python 3.11+. Pre-1.0 APIs may change between minor versions; pin versions in applications.
