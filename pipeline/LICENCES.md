# Dataset and dependency licences

Application code: repository MIT licence. Data licences are separate.

## Distributed

- **Trade-route catalogue and exploratory reach:** original factual summaries, place anchors, schematic connectors and generated model footprints are CC0. Linked UNESCO, museum, government and scholarly publications retain their own rights; no source maps, images, article text or bulk route geometries are imported. Land clipping uses public-domain Natural Earth. Polity-derived hypotheses retain Cliopatria CC BY 4.0 attribution. HydroBASINS has not been imported; valley-aware inference needs a separate version-specific data review.

- **S2 map-cell index:** generated using `s2sphere` 0.2.5 (MIT, Python pipeline dependency) and its pinned `future` dependency. No S2 library is added to the browser bundle. Cell IDs are mathematical geographic identifiers; displayed land-clipped geometry derives from public-domain Natural Earth. Sparse polity coverage retains Cliopatria CC BY 4.0 attribution, seed sources and original polity IDs. The original culture dataset remains separate GPL data and is not used to construct this grid.

- **Selected historical-basemaps culture snapshots:** André Ourednik and contributors, revision `4b5039e50d8d2464b065bd76ad6086cd4597108d`, GPL-3.0-only under the repository's published terms. Full licence, corresponding selected original features and transformation notice are bundled in `atlas/data/cultures/`. See `culture-report.md` for selection, changes and the still-open upstream clarification issue. This dataset is separate from the MIT application code.

- **Events/campaigns/relations and religion observations:** original factual summaries and illustrative anchors are CC0. Linked institutional/scholarly publications retain their rights; no publication text, maps or bulk religion datasets are imported. Religion and ranking polygons derive from attributed Cliopatria CC BY 4.0. The cited Han identity crosswalk retains the original source QID and uses Wikidata CC0 facts.

- **Regional technology ledger:** original evidence summaries are CC0; geographic chunks use public-domain Natural Earth land. Assignments derived from Cliopatria preserve pinned revision and original polity identifiers and are attributed CC BY 4.0. Model output is explicitly an inference, not additional source evidence. See `technology-regions-report.md`.

- **Migration/site stories:** original summaries and schematic geometry are CC0. Linked scholarly publications retain their rights. No published migration maps, photographs or genome records are copied. `migrations-report.md` records the distinction between route models and dated site evidence.

- **Britain/Wales evidence compilation:** original factual summaries, references, date explanations and illustrative anchors are CC0-1.0. Cadw, museum, university and Coflein publications retain their own rights. No source images, maps, bulk exports or quoted descriptions are included. The compilation does not inherit a bulk dataset licence from the sources it links.

- **Technology evidence compilation:** original factual summaries, package definitions, illustrative coordinate anchors and schematic connections are dedicated under CC0-1.0. Institutional publications linked in `technologies.json` retain their own rights. No article text, museum images or bulk catalogue exports are included; citations and original paraphrases accompany the markers. Curation is not a claim that linked sites have an open redistribution licence.

- **Cliopatria / Seshat Global History Databank contributors:** CC BY 4.0. Revision `5f433377139a6eeaeacbdc894b70f8805b72c8b5`. [Original licence](https://github.com/Seshat-Global-History-Databank/cliopatria/blob/5f433377139a6eeaeacbdc894b70f8805b72c8b5/LICENSE.md). Attribution and changes accompany every feature through `sources.json`, the map footer and About dialog. Transformed geometry remains CC BY 4.0.
- **Natural Earth:** public domain. Low-resolution present-day land only, no modern political borders. [Terms](https://www.naturalearthdata.com/about/terms-of-use/). Input revision and hash recorded in `atlas/data/basemap-source.json`.
- **MapLibre GL JS 5.6.2:** BSD-3-Clause. Vendored distribution and licence in `atlas/vendor/`.

## Not yet cleared or imported

CShapes, AADR, DRH, ARDA, Glottolog and OpenHistoricalMap need source-version-specific redistribution and attribution review before fetching for distribution. Further historical-basemaps features need individual archaeological review; the selected import does not clear every candidate. Wikidata is CC0 but date precision, statement ranks, qualifiers and reference provenance still need handling. No licence is inferred from this document for a future import.
