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

## Measurement provenance and scope of the MIT licence

Our position is that the table reports numerical observations of existing inputs, not a reproduction of the font programs or their expressive outlines. This is our assessment, not a ruling, endorsement or licence from the font authors. MIT applies to our original code and any rights we hold in the table's selection and arrangement. We do not claim exclusive rights in facts or grant rights in the inputs.

For release 0.1.0, `tools/measure.py` enumerated non-whitespace Unicode labels from the regular, sans and italic templates in that order, sorted by code point within each style. `src/sansbarrier/_shape.py` computes a contour count, four bounding coordinates, centroid, spread, scaled correlation, square root of absolute area and four aggregate per-contour statistics. The generator rounds to integers and emits compact JSON. With Python 3.12 and fontTools 4.69.1, regeneration reproduced 957 rows (319 labels, 840 distinct numerical vectors), SHA-256 `5ed2de5c0d92079813dad2fd212de0be3018978355d42faada124a7067cd2dbf` including the final newline. The classifier does not store ordered contours, drawing commands, hint programs or a usable typeface. Non-renderability alone is not a legal test.

We distinguish original expression and selection from measured properties. See Canada's [Copyright Act, s. 3](https://laws-lois.justice.gc.ca/eng/acts/C-42/section-3.html), [CCH Canadian, paras. 16–25](https://decisions.scc-csc.ca/scc-csc/scc-csc/en/item/2125/index.do) and [Cinar, paras. 26–36](https://decisions.scc-csc.ca/scc-csc/scc-csc/en/item/13390/index.do). We assessed the table as a whole, not simply the size of each row. [Section 30.61(2)](https://laws-lois.justice.gc.ca/eng/acts/C-42/section-30.61.html) preserves the conditional interoperability exception when a program incorporating necessary information is distributed; it does not independently authorize every use of a font. We do not rely on that exception alone. In the United States, [Feist, 499 U.S. 340, 344–51](https://tile.loc.gov/storage-services/service/ll/usrep/usrep499/usrep499340/usrep499340.pdf) distinguishes facts from original compilation choices; [37 CFR 202.1(e)](https://www.copyright.gov/title37/202/37cfr202-1.html) excludes typeface as typeface, not original software implementing it. Neither authority decides this specific table. Contract, access and other restrictions remain separate. Use only authorized inputs; this project grants no permission to obtain, extract or distribute third-party files.

Background: [RMIT project](https://www.rmit.edu.au/about/schools-colleges/media-and-communication/industry/sans-ai) and [Måns Grebäck’s investigation](https://mansgreback.com/journal/sans-ai-font-decoded). Our algorithm uses geometric statistics rather than the article’s raster comparison. No third-party decoder code was copied.
