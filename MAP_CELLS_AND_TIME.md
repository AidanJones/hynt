# Map cells and sparse dated claims

The [general spread model](GENERAL_SPREAD_MODEL.md) reuses these cells for sparse
day-offset arrivals from independently dated evidence across all seven packages.
Shared geometry is unchanged; no per-day world snapshots or recursive evidence
roots are introduced. These are labelled access scenarios, not observed adoption
dates or current agricultural/industrial activity.

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 755 · Shared cell sets: 386 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14975624 · Technology packages: 7 · Technology attestations: 118 · Polity entities: 1444 · Polity shapes: 13412

Implemented locally on 22 November 2026. This replaces the technology layer's fixed five-degree coverage ledger. Source polity and culture polygons remain preserved historical evidence; they are not replaced by a grid.

## Use the viewer

The default inferred view and separate trade-route history catalogue are documented in [TRADE_ROUTES_AND_REACH.md](TRADE_ROUTES_AND_REACH.md). The current ledger combines direct observations, regional and optional polity hypotheses, selected local-contact scenarios, a relocation corridor, a curated Silk Roads paper scenario and two real-catchment pilots. See [the follow-up implementation](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md) for the latest additions and scope.

Select **Explore technology spread**, choose a package and step through **Next evidence date**. Regional coverage now uses hierarchical S2 map cells. Direct evidence, uncertain dates and optional polity assumptions remain distinct. Cell details retain citations, seed evidence, original polity IDs and method versions.

Choose **Time detail → Exact day**, enter `YYYY-MM-DD BCE/CE`, and select **Proleptic Gregorian** or **Julian**. Previous/next and playback now advance days. Selecting a different calendar keeps the same instant and changes its spelling. The broad slider and year presets return to year overview. Year-only evidence keeps its dating window; annual polity and culture records remain annual reconstructions throughout the selected year. Nothing invents daily historical borders.

For example, `#date=1066-10-14%20CE&cal=julian&l=events` shows the sourced Julian date of Hastings; changing to Gregorian displays 20 October. Earlier dates do not show the battle. The legacy `y=1066&day=...` campaign control remains supported. Existing `y=117&t=writing` links keep annual semantics. Year overview evaluates technology evidence at the end of that Gregorian civil year, matching earlier cumulative year behaviour.

## Geographic index and resolution

The production grid is `s2-v1`, level 6: 24,576 possible global cells and **8,412 cells intersecting the pinned Natural Earth land mask**. IDs such as `s2:6:<token>` are strings, avoiding JavaScript's 64-bit integer precision limitation. A parent identifier is stored explicitly. The viewer can load a different future grid version without interpreting it as a five-degree ID. Old five-degree functions and an archived ledger remain migration fixtures; geographic search also recognises each new cell's representative legacy bin. Old numeric bins are not equivalent boundaries to S2 cells.

The [Wales resolution pilot](benchmarks/s2-cell-pilot.json) compares levels 6–9. Seven level-6 land cells intersect the selected Welsh window, compared with 16, 49 and 165 at levels 7, 8 and 9. Whole-cell coverage overstates that window by about 40,189 km² at level 6 and 3,653 km² at level 9. This quantifies why a coloured cell must never imply uniform historical use. Level 6 is the current overview choice; retained source points and polygons carry finer location information. Adaptive/finer display is not claimed as implemented.

Cell identity and hierarchy come from S2. Rendering/intersection geometry samples four segments along each geodesic edge and is clipped to present-day land. Display tiles additionally simplify at 0.01 degrees and round to four decimals. Claim generation uses the unsimplified generated cells, even when `pipeline.spread` is run independently. These are numerical approximations: the pilot detects about 1.9 km² of uncovered target slivers at level 6, reducing at finer levels. The layer is an overview reporting index, not an exact area survey or historical shoreline. Seam and polar cases have automated tests.

## Files and loading

- `atlas/data/technology-regions.json`: v2 manifest, grid contract, chronology and package directory.
- `atlas/data/map-cells.json`: reusable grid manifest.
- `atlas/data/map-cells/index.json.gz`: shared cell metadata and labels, **281,965 bytes**.
- `atlas/data/map-cells/*.json.gz`: **70** coarse spatial partitions, **288,305 bytes combined**. Only intersecting viewport partitions load; a wrapped world view may conservatively load all.
- `atlas/data/spread/*.json.gz`: seven lazy technology files, with **165 claims** (see current shard byte counts in the manifest).
- `atlas/data/spread/cell-sets.json.gz`: **130 shared cell sets**, reused across technology files.

Every compressed shard has a byte count and SHA-256 in its manifest. Failed requests and bad checksums are retryable. Request generations prevent delayed results from painting over a newer package, time or camera view. Downloaded shards are reused, and the cell result is reused between evidence/validity boundaries instead of rebuilding thousands of rows every day. Complete IDs and source references survive compaction; cells with no evidence remain unknown.

The complete static atlas remains below the existing 15 MB budget. The grid is larger and finer than the former 955 cells, but its geometry is shared across technologies and never duplicated for each day. No S2 library, database engine or new framework runs in the browser.

## Claim and time contracts

A claim has a stable ID, technology, basis, seed evidence, shared target cell-set ID, effective day, optional exclusive validity end, method version, source IDs, a recorded curation revision hash and an optional supersession reference. Polity assumptions additionally preserve the original polity record/entity/interval and source revision. A null validity end means retained evidence history or a persistent hypothesis, not demonstrated uninterrupted adoption. The schema supports bounded validity and supersession; there is no new editing interface for historical revisions.

Each observation has an independent occurrence envelope: `earliest`, `latest_exclusive`, precision, calendar and original date expression. Year and year-range envelopes are not intervals of continuous use. `date_parts` supports civil BCE dates and month precision; exact source `date` strings support positive ISO dates with an explicit calendar. Approximate dates retain their qualifier without invented margins. Existing calibrated-BP source fields remain preserved.

The arithmetic coordinate is signed integer days from 1 January 1 CE, proleptic Gregorian. Gregorian and Julian conversion are explicit and timezone-independent. The internal astronomical-year convention converts civil 1 BCE directly to 1 CE without displaying year zero. Unknown regnal or other calendar systems require a supported conversion before import; they are not silently treated as Gregorian. Normalized day values fit safely in JavaScript integers across the atlas's deep-time range; cell IDs stay strings.

Direct evidence becomes possible at its earliest bound and remains visibly uncertain until its latest possible day. A polity hypothesis starts on that latest day, uses only the polity containing the seed at the converted index year, and never propagates through inferred cells or later territorial expansion. Competing polity candidates remain separate. Connections still require cited transmission relations and supported chronology; cell adjacency does not create transfer arrows.

The dated 1066 events and campaign anchors retain their original Julian calendar spelling and now also have normalized occurrence coordinates. Undated year observations remain year-precision. Annual polities, religion proxies, culture snapshots and migration ranges continue using their existing source intervals rather than gaining fabricated dates.

## Rebuild and checks

Install pinned pipeline requirements, then run:

```powershell
python -m pipeline.technologies
python -m pipeline.events
python -m pipeline.technology_regions
python -m pipeline.cell_pilot
python -m pipeline.storage_study
```

The full build and identity reconciliation already invoke the migrated regional builder. `python -m pipeline.spread` rebuilds claims from the pinned land and current technology/polity sources without changing the grid's display files. The original v1 storage experiment now reads `benchmarks/technology-regions-v1.json.gz`; current v2 sizes are reported separately in its output.

Unit tests cover calendar boundaries, invalid dates, deep time, S2 poles/seams, sparse source retention, non-recursive inference, year/day navigation and compatibility. Playwright covers desktop/mobile date input, calendar conversion, Hastings before/after, BCE/CE stepping, source precision, actual S2 polygons, package exploration, links, shard retry and disabling/re-enabling coverage. Existing map and layer regression suites remain applicable. Measurements and current results are in [verification.md](verification.md). Physical-phone certification and expert historical border review remain open.

## Real catchment pilot and components

The global S2 level-6 grid remains primary. A bounded Philadelphia paper-supply experiment uses level-12 S2/catchment fragments, preserving partial memberships and real USGS WBD downstream topology. This is a separate derived hypothesis footprint, never promoted to whole global cells. Component IDs filter every claim basis without expanding seed capabilities; source, parameters and model revisions participate in hashes. See [the implementation](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md).

The follow-up now includes NRW WFD catchments and real river linework, with joined downstream IDs and OGL attribution. Source geometry is parsed once per build and indexed spatially for fragment intersections. Region-specific equal-area fractions and [72 sensitivity configurations](TERRAIN_SENSITIVITY.md) quantify modelling choices; fine cells are not a cure for uncertain historical geography. [Implementation](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md).

Catchment panels now offer **Inspect this contact area**: overview cells are hidden and a claim-specific shared link allows local zoom to 11. Exit restores the session view; ordinary links remain limited to zoom 7. Fine display does not improve source precision. [Behaviour and limits](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md#local-catchment-inspection-hynt-jrc).

The 9 December catalogue adds optional `objects` and `evidence_reviews` metadata. Shared-object membership links independently sourced package observations; it neither expands capabilities nor creates transmission edges. Reviews have explicit material/text date roles and `research-only` status, without map coordinates or an occurrence envelope. They do not enter spread claims or milestone navigation. Material ranges, including modelled phase boundaries, cannot silently become copying or invention dates. These additions leave the sparse ledger schema unchanged.

## Dated activity alongside retained history — 12 December 2026

Crop/animal and industrial histories now distinguish source occurrence from an optional `activity` interval. Activity uses half-open day bounds, preserves reporting-year precision and has an explicit sourced `end_reason: ceased` only for known cessation. Missing/expired statistical data do not establish permanent absence. The activity view excludes unsourced polity/contact persistence and retains grey crossed markers for named ceased processes. Source occurrence and historical reach stay available independently.

Annual positive country reports (1961-2024 crops/livestock; selected steel in 2025) are compacted into 321 phases and reuse country-to-S2 memberships. A checksummed 14,299-byte gzip sidecar holds phase metadata; country geometry and numerical values remain offline inputs. `read_published()` and the browser hydrator reconstruct the same evidence without changing dates or capabilities. [Full method and limits](CROPS_LIVESTOCK_AND_ACTIVITY.md).
