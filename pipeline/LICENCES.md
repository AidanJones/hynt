# Dataset and dependency licences

Application code: repository MIT licence. Data licences are separate.

The development-only H3 pilot uses `h3` 4.5.1 and the Apache-2.0 H3 library ([project documentation](https://h3geo.org/docs/)). Its generated experimental geometry stays outside `atlas/`; no H3 library is bundled in the viewer. The pilot retains the existing Natural Earth and curated-source provenance and imports no terrain or catchment dataset.

## Distributed

- **School-access observations (12 December):** original factual summaries, rounded place indices and schematic contact boxes are CC0. The historical parliamentary reports, DNZB biography and modern place references are cited with authors/locators; no scans, source prose, maps or bulk gazetteer data are imported. Modern locality facts credited to GeoNames/Wikipedia are not historical school coordinates. Colonial-source descriptions are evidence to assess, not endorsed judgments about a population.

- **10 December production/manuscript/crop additions:** original factual summaries and schematic vicinity shapes remain CC0. Cited metallurgy studies, SLUB guide and Piperno/Flannery article retain their own rights; no article text, figures, manuscript images or photographs are bundled. The Tieshenggou anchor uses rounded modern place/camera context credited to Windmemories (Commons); no image geometry is derived or redistributed. Akhsiket uses attributed Wikidata CC0 location facts. Guila Naquitz uses a rounded factual cave-location index. Specimen/lab IDs and numeric date determinations are factual references, not imported publication text or a new calibration.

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

## IntCal20 comparison input

The optional standalone IOSACal adapter `pipeline/radiocarbon_check.py` and its test module `tests/test_radiocarbon_check.py` are **GPL-3.0-or-later**, as marked in those files. The complete GPL version 3 text already accompanies [the separately licensed culture data](../atlas/data/cultures/LICENSE.txt). The external IOSACal 0.7.0 package is used through its public API, installed unmodified only for research; its code and calibration data are not vendored into this repository or bundled in the viewer. [IOSACal licence](https://c14.iosa.it/en/stable/license.html). The adapter is not imported by the normal data build or viewer. Optional dependencies have their own pinned requirements file. Computed comparison metrics and the original plot are research outputs; they do not replace the source curve's attribution or the application's existing licensing. [Independent check](../INDEPENDENT_CALIBRATION_CHECK.md).

The separate IntCal20 comparison caches the official curve only in ignored `pipeline/raw/intcal20.14c`, with author attribution, URL and SHA-256. No raw curve or curve figure is bundled in the repository or viewer. Original numerical comparison outputs and explanatory text are project work; the official input's terms are not replaced by the project's CC0 summary dedication. [Provenance and reproduction](../CALIBRATION_COMPARISON.md) records Reimer et al. (2020), DOI 10.1017/RDC.2020.41.

## Offline Neolithic validation dataset

`curated/validation/pinhasi-2005-sites.json` is a selected and normalized derivative of Pinhasi, Fort and Ammerman (2005), *Tracing the Origin and Spread of Agriculture in Europe*, PLoS Biology 3(12):e410, [Table S1](https://doi.org/10.1371/journal.pbio.0030410.st001). The [publication](https://doi.org/10.1371/journal.pbio.0030410) explicitly grants Creative Commons Attribution reuse with author/source credit; this derivative retains that attribution and is not covered by the original-summary CC0 dedication above. Changes: retain 765 SITE rows and selected columns with source-row provenance; preserve blanks as null, source labels and date summaries; omit hypothetical centres and published distances. No article text, workbook or images are copied into the viewer. `arrival-validation-results.json` contains independently computed predictions and evaluation metrics. [Import provenance and limits](../ARRIVAL_VALIDATION.md).

## Crop, livestock and production histories

`diffusion.py` and `curated/diffusion-rules.json` define original, explicitly
uncalibrated access scenarios; cited papers provide research context, not a
licence to treat the selected speeds as measured historical rates. Numerical
arrival offsets and scenario outputs are original derived model results.
The additional PRI, USDA ARS, Jamestown Rediscovery and AHA records are original
factual summaries with attribution and context/precision notes. No source article
prose, museum photographs or diagrams are redistributed.

The historical potato/chicken envelopes in `technology-coverage.json` are original
schematic atlas hypotheses informed by attributed factual histories (Nunn and
Qian, FAO, Peters and colleagues, Best and colleagues, Irish Potato Federation
and Canada's archived potato collection, with the 1746 review adding Earle,
Messer, Sobrado Correa, Zhang Jian and Zhu and colleagues). They do not reproduce published
distribution maps or article prose. Some envelopes intersect the existing
public-domain Natural Earth outlines to limit their geographic context; those
modern outlines do not establish historical borders. Source works retain their
own terms. Dates, source roles and geographic assumptions are explained in the
record details and [methods](../CROPS_LIVESTOCK_AND_ACTIVITY.md).

The selected annual numerical series in `curated/production-observations.json` derive from **Food and Agriculture Organization of the United Nations (2025), processed by Our World in Data**, with provider URLs and raw CSV/metadata SHA-256 pins. FAO statistical databases are distributed under [CC BY 4.0 and the FAO database terms](https://www.fao.org/contact-us/terms/db-terms-of-use/); Our World in Data credits its processing and supplies source citations on each linked data page. This derivative retains attribution and is not part of the original-summary CC0 dedication. Changes: retain selected species, 1961-2024 country values (including zeros), exact units and missing-year gaps; dictionary-encode series; derive positive-presence phases and generalised country indices. Source figures, images and page prose are not copied. Raw caches remain ignored.

Nine selected 2025 crude-steel observations are original factual annotations attributed to the World Steel Association's *World Steel in Figures 2026*, not a redistribution of its complete publication or charts. Historical crop/animal, object/text and industrial records in `technology-dispersal.json` are original factual summaries with source locators; linked source works retain their own terms. Museum images, manuscripts and newspaper scans are not bundled.

`production-country-scopes.json` is a public-domain Natural Earth v5.1.2 derivative, with pinned raw hash, `ISO_A3_EH` selection, geometry repair/rounding and the metropolitan-France clipping step recorded in the file. It is an approximate reporting-unit index, not a statistical-border certification or a map of fields/factories. Viewer About and record details retain source attribution. See [CROPS_LIVESTOCK_AND_ACTIVITY.md](../CROPS_LIVESTOCK_AND_ACTIVITY.md) for derivation, omissions, reproduction and historical-date roles.

The canonical normalized production-series file is exempt from Git text conversion, and its importer writes UTF-8/LF bytes, so the documented numerical-input reproduction hash survives platform and checkout changes.
