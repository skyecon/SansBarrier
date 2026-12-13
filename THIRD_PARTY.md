# Third-party materials and attribution

The MIT licence covers our original implementation. It grants no rights in third-party fonts, source documents, names or trademarks. Dependencies are resolved separately by pip; no third-party package is vendored.

| Component | Metadata examined | Licence | Use |
|---|---|---|---|
| [fontTools](https://pypi.org/project/fonttools/4.69.1/) | 4.69.1 | MIT | runtime |
| [Beautiful Soup](https://pypi.org/project/beautifulsoup4/4.15.0/) | 4.15.0 | MIT | optional |
| [lxml](https://pypi.org/project/lxml/6.2.1/) | 6.2.1 | BSD-3-Clause | optional |
| [Scrapy](https://pypi.org/project/Scrapy/2.20.0/) | 2.20.0 | BSD-3-Clause | optional |
| [Hatchling](https://pypi.org/project/hatchling/1.33.0/) | 1.33.0 | MIT | build only |

Optional frameworks and their transitive packages retain their own terms. This is not a licence audit of every future resolution.

[Public Letters](https://www.publicletters.co/index.php?page=sans-ai) credits Eino Korkala, Daniel Coull and RMIT. We found no affirmative redistribution grant for the three reference templates in the [Chrome extension](https://chromewebstore.google.com/detail/sans-ai/deppnpihfgjhhfenghjjnjojemlhlnaj) 6.0.0 or their font licence fields. Other bundled licences concerning Foxit and Liberation are not permission for these templates. We distribute **no font files, paths, curve points, rasterized letters, extension code or encoded sample documents**. The classification table records character labels and 15 rounded scalar measurements per glyph; it contains no renderable glyphs. The project does not claim rights in the underlying designs. `tools/measure.py` documents this calculation for users with lawfully available local inputs. No font download occurs at install or runtime.

Background: [RMIT project](https://www.rmit.edu.au/about/schools-colleges/media-and-communication/industry/sans-ai) and [Måns Grebäck’s investigation](https://mansgreback.com/journal/sans-ai-font-decoded). Our algorithm uses geometric statistics rather than the article’s raster comparison. No third-party decoder code was copied.
