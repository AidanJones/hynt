# Dataset and dependency licences

Application code: repository MIT licence. Data licences are separate.

The development-only H3 pilot uses `h3` 4.5.1 and the Apache-2.0 H3 library ([project documentation](https://h3geo.org/docs/)). Its generated experimental geometry stays outside `atlas/`; no H3 library is bundled in the viewer. The pilot retains the existing Natural Earth and curated-source provenance and imports no terrain or catchment dataset.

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

## USGS WBD catchment pilot

`curated/basin-pilot.geojson` preserves nine selected government-authored WBD HUC12 records (USGS / USDA-NRCS, served by USDA Forest Service). Original names, ToHUC, load dates, identifiers and geometry remain. U.S. public-domain data: https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits. Credit: USGS, USDA-NRCS, EPA and contributing agencies. Dataset metadata: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_Watersheds_01/MapServer/5. The manifest pins response/subset hashes, query and retrieval date. Original source coordinates are transformed to WGS84 by the service. Derived graph/contact annotations are original atlas work, not USGS historical claims or endorsement. HydroBASINS was evaluated but its geometry is not shipped.

## NRW Welsh catchments and rivers

`curated/wales-basins.geojson` and `curated/wales-rivers.geojson` derive from NRW WFD Cycle 2 via DataMapWales WFS, retrieved 8 December 2026. OGL v3.0: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/. Required attribution: Contains Natural Resources Wales information © Natural Resources Wales and Database Right. All rights Reserved. Contains Ordnance Survey Data. Ordnance Survey Licence number AC0000849444. Crown Copyright and Database Right. Metadata, queries and hashes are in `wales-basins.json`. Generalised/simplified display and original modelling annotations are atlas derivatives, not NRW historical claims. River IDs are joined by `wb_id`/`ds_wbid`; current channels do not establish ancient navigation. Map and details link the attribution metadata.

## Modern institutional scope geometry

Natural Earth v5.1.2 country/subunit outlines are public domain: https://www.naturalearthdata.com/about/terms-of-use/. Raw source hashes and selection fields (including England separately from Wales) are in `curated/modern-regions-provenance.json`. Policy summaries are original factual annotations with government/NCERT/DBE links; no source text or PDFs are redistributed. The Fort (2015) model comparison is attributed to the author and linked to its CC BY 4.0 article, with no copied figures or site dataset.

The New Zealand principal-island policy index uses the same pinned country source, clipped to its documented bounding box. Curriculum, commencement and Mexican workshop records are original factual paraphrases linked to NZ History, New Zealand Legislation, Mexico's cultural heritage register and INAH. No source prose, imagery or PDFs are bundled. NZ History's website prose is CC BY-NC 3.0 NZ; the atlas does not reproduce it. The facility-vicinity envelopes are original modelling assumptions, not institutional boundary data.

The 9 December process/specimen and regional additions use original factual summaries with links to their archaeological, archaeobotanical and catalogue references. The Bakhshālī comparison records attributed numerical findings and date roles; Oxford's 2024 report is CC BY 4.0. No paper, figure, catalogue image or source prose is redistributed. The Merv vicinity envelope is an original hypothesis, not a published workshop survey.

The French 1882 policy index is a clipped derivative of the pinned, already distributed Cliopatria geometry, CC BY 4.0, with original feature identifiers and transformations in `curated/historical-institutional-regions.json`. The French policy and early Māori learning records are original factual annotations linked to the law, scholarship, Te Ara and the Department of Conservation. Te Ara text is CC BY-NC 4.0; no source prose or copy-book image is redistributed. The Rangihoua place anchor and contact envelope are approximate atlas annotations, not a surveyed school boundary or an attendance map.

The three pinned terrain GeoJSON files are exempt from Git text conversion in `.gitattributes`, preserving the reviewed byte checksums on Windows and other checkouts.

Published `atlas/` assets also bypass Git text conversion so documented payload sizes and manifest checksums describe the bytes actually committed and deployed, independent of checkout platform.
