# Changelog

## 0.1.1

- Recover bounded reversed glyph groups containing literal extended Latin letters or backslashes. Remove exporter gaps next to literal parentheses when adjacent to encoded glyphs. Ordinary fields and invalid direction controls retain their previous behavior.
- No changes to the measurement table, dependencies or public API.

## 0.1.0

Initial alpha release. Direct offline recovery of supported inline Sans AI web fragments, bounded mappings, parser adapters and reproducible benchmark harness. Python 3.11+. Pre-1.0 APIs may change between minor versions; pin versions in applications.
