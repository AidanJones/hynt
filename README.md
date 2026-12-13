# Hynt — Human History Atlas

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 755 · Shared cell sets: 386 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14975624 · Technology packages: 7 · Technology attestations: 118 · Polity entities: 1444 · Polity shapes: 13412

Updated 13 December 2026: the atlas uses hierarchical S2 map cells, sparse dated claims, global day navigation and evolving source-rooted inference across technologies, crops and animals. Dated activity remains separate from historical availability. See [the implementation guide](MAP_CELLS_AND_TIME.md) and [general spread model](GENERAL_SPREAD_MODEL.md). Publishing runs through the GitHub Pages verification workflow; dated reports describe the local validation performed before release.

[Open the live atlas](https://aidanjones.github.io/hynt/).

Hynt (Welsh: the course, the way taken) maps changing claimed or controlled territory, with sources attached to every shape.

The viewer includes Cliopatria polities, regional technology evidence, Britain/Wales evidence, migration/site stories, selected archaeological culture snapshots, dated events/campaigns, separately typed religion proxies, synchronized comparison, territorial rankings and geographic/entity filters. The original build spec remains the product brief; [SPEC_REVIEW.md](SPEC_REVIEW.md) records corrections and implementation decisions. Remaining source-review/device work is tracked in Beads.

Fresh views now default to inferred writing coverage, with map clicks leading to the underlying evidence and assumptions. **Explore trade-route history** opens a sourced global starting catalogue of 14 network phases, with date/history/type filters and source details. See [TRADE_ROUTES_AND_REACH.md](TRADE_ROUTES_AND_REACH.md) for the current models, catalogue coverage and the planned valley/catchment extension.

Follow an individual crop or animal under **Farming & herding → Show a component**, or use the **Potatoes**, **Rice**, **Chickens** and **Cattle** example buttons. **Steel production** has its own example. **Recorded by this year** shows historical reach; **Documented activity at this date** uses source-bounded reports and operating periods. Grey crossed markers keep explicitly ceased processes inspectable. **Latest documented activity** jumps to the available year: 2024 for the selected crop/livestock reports, 2025 for selected steel producers. Blank or expired reports mean unknown activity, not permanent inability. [Sources, coverage, storage and limits](CROPS_LIVESTOCK_AND_ACTIVITY.md).

## Run locally

[Technology map review (23 November)](TECHNOLOGY_MAP_REVIEW.md) identifies the missing regional/modern coverage, compares the model with Diamond's diffusion framing and records ordered Beads follow-ups. The current technology maps remain selected evidence and explicit scenarios, rather than complete adoption histories.

The [first regional coverage increment](REGIONAL_TECHNOLOGY_COVERAGE.md) is implemented locally: maths and writing have a **Modern coverage · 2026** button, with blue availability assumptions and clickable sources. These begin at a chosen 2021 benchmark; intervening historical spread still needs regional evidence.

Maths now also has ten historical regional hypotheses, from the Nile valley through Chinese, Indian, Maya, Arabic and European traditions. **Next regional date** navigates these areas separately from the evidence markers. The modern global benchmark remains a modelling boundary, not an arrival date.

The American follow-up adds New England and Atlantic North American mathematical coverage before 1771, plus Andean accounting, bringing historical maths regions to thirteen. Sources include Harvard, the Library of Congress and the Smithsonian. Click the selected regions for the underlying evidence and boundary assumptions.

On Windows, double-click **Start Atlas.cmd** in the project folder. It starts the loopback web server and opens the browser. Keep the launcher window running; Ctrl+C stops it. Running it again reopens the existing server for this workspace. Alternatively run `python serve_atlas.py`; it needs only Python's standard library.

Use the `http://127.0.0.1:8765/` address printed by the launcher, rather than opening `atlas/index.html` as a `file://` URL. Direct file opens show a help screen because browsers block the modules and data requests in that mode. If the default port is occupied, the launcher chooses another and opens the correct address.

No viewer build, package install, CDN, API key or backend is required. From the repository root:

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory atlas
```

Open http://127.0.0.1:8000 in a browser with WebGL 2 and the standard gzip `DecompressionStream` API (current major browsers). Serve over HTTP; opening `index.html` as a file does not support modules and data fetching.

The viewer supports 300,000 BP–2026 CE with a piecewise slider: 1,000-year prehistoric steps to 12,000 BP, then 50-year steps to 3400 BCE, then annual slider steps. **Time detail → Exact day** adds daily input, previous/next and playback using Gregorian or Julian calendars. Source precision is retained; year-only records remain year-level reconstructions. There is no civil year zero. `BP` means before 1950 CE; `ya` means before the atlas's fixed 2026 endpoint. Precise BCE/CE and BP input, playback, sourced details, search, regions and shareable state are supported. Polity coverage remains 3400 BCE–2024 CE and is not extrapolated.

Choose **Explore technology spread** to begin writing at 3200 BCE, then use **Next evidence date** and **Previous evidence date** above the timeline. To follow farming/herding, ironworking, mathematics, algebra, printing or paper, open the technology explorer, choose a package and select **Start at first selected evidence**. On phones, **Show controls** reopens the package selector. **Explore dated milestones** lists individual sources. Each marker lists locally evidenced components and citations. Hollow markers show a dating window; dashed connections are schematic and individually sourced. Past markers represent recorded evidence, not continuous use or universal adoption. Regional coverage defaults to inferred reach; an evidence-only view is available. Modelled areas link to their seed records and assumptions. See [technology-report.md](technology-report.md), [behaviour scenarios](tests/BEHAVIOURS.md), [usability QA](technology-usability-report.md) and [PRE_ROMAN_BRITAIN.md](PRE_ROMAN_BRITAIN.md).

Enable **Britain & Wales evidence**, expand its explorer, and choose **Explore Wales · 700 BCE**. Browse archaeological sites, metalwork, communities and named rulers, or search for Caratacus, Tasciovanus or Llyn Fawr. **Recorded by this year** keeps earlier evidence; **Dating overlaps this year** uses the actual cited interval. Points are approximate evidence anchors, not kingdoms or tribal boundaries. Example: `http://127.0.0.1:8000/#y=51&l=britain&bk=ruler&bm=window&c=-3,52,5`.

## Rebuild data

Enable **Migrations & early presence** and use **Begin at 100,000 BP** to explore two schematic dispersal models and three dated-presence stories. Source caveats distinguish routes, site evidence, calibrated dates and approximate age estimates. See [migrations-report.md](migrations-report.md). [audit-report.md](audit-report.md) documents regional coverage, identity/overlap flags and date decisions.

Python 3.12+:

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r pipeline/requirements-dev.txt
./.venv/Scripts/python.exe -m pipeline.build
```

The requirements are split: `pipeline/requirements.txt` holds the runtime dependencies and `pipeline/requirements-dev.txt` adds pytest and Playwright for the checks.

The first build fetches a pinned archive to ignored `pipeline/raw/`. Use `--offline` for subsequent rebuilds from cache. Its SHA-256 is checked before use. Run from the repository root. With Make, `make -f pipeline/Makefile data` is equivalent. Viewer files and era data are included, so rebuilding is optional for browsing. `python -m pipeline.fetch_assets` refreshes the pinned MapLibre and Natural Earth assets separately.

Outputs include packed era files, a manifest, citations, an entity index, [build-report.md](build-report.md) and [pipeline/quarantine.json](pipeline/quarantine.json). Invalid source dates are quarantined without guessing; other validation failures stop the build. Geography is simplified for overview use, not precise boundary analysis. Packaging then deduplicates exact geometry, delta-encodes coordinates with exact exceptions and gzips the result. Every chunk must reproduce all validated coordinates and properties exactly. The viewer reconstructs standard GeoJSON before passing it to MapLibre. See [performance-report.md](performance-report.md).

Technology data is edited in `pipeline/curated/technologies.json`, `technology-expansion.json`, `technology-regional.json`, `technology-americas.json`, `technology-expansion-2026.json`, `technology-research-2026.json` and `technology-dispersal.json`; regional areas are in `technology-coverage.json`. [Crops, livestock and activity](CROPS_LIVESTOCK_AND_ACTIVITY.md) adds reviewed annual statistical histories: `python -m pipeline.production` rebuilds `production-snapshot.json` from retained observations; the technology build publishes it as a checksum-verified compressed sidecar. Country geometry stays in the offline build inputs. Explicit component assignments are in `technology-capabilities.json`, selected contact rules in `technology-mechanisms.json`, and the pinned catchment subsets in `basin-pilot.json` / `basin-pilot.geojson` and `wales-basins.json` / `wales-basins.geojson`; Welsh river linework is in `wales-rivers.geojson`. Rebuild with `python -m pipeline.technologies`; validation requires dates, citations, coordinates, BP epoch consistency and chronological connections. There are seven packages, 118 attestations and 448 regional records, including writing, paper and mathematics. Then run `python -m pipeline.technology_regions` to refresh 8,412 S2 land cells and seven lazy sparse-claim files, with optional dated-polity coverage assumptions. The full pipeline includes both steps. The default journey includes regional milestones; **Show a component** separates, for example, iron objects from smelting. `cap` and `journey=evidence` links preserve those choices. See [the implementation and follow-ups](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md), [the coverage audit](TECHNOLOGY_COVERAGE_AUDIT.md) and [technology-regions-report.md](technology-regions-report.md) for methods and research limits.

British evidence is edited in `pipeline/curated/britain.json`; rebuild with `python -m pipeline.britain`. The full pipeline includes both curated layers. `python -m pipeline.package` converts a legacy manifest/GeoJSON export to the packed format; on the current packed tree it reports that the manifest is already current, so it is only part of the full build for a legacy input. To inspect a packed chunk in Python, use `pipeline.package.read_collection(path)`.

## Checks

Enable **Events & campaigns** for the 1066 dated tour and the cited 476 transition. Enable **Religion evidence & proxies** for the synchronized 750 CE comparison or the distinct India 2011 census observation. **Territorial extent ranking** opens the global leaderboard; selecting an entity shows its recorded history. **Geographic & evidence filters** supports drawing or entering a box. See [milestones-report.md](milestones-report.md) for coverage and methods, and [source-review-report.md](source-review-report.md) for the searchable review queue and remaining source work.

Individual rebuilds: `python -m pipeline.events`, `python -m pipeline.religion`, `python -m pipeline.ranking`. The full build includes these. `python -m pipeline.culture_review` audits candidate prehistoric snapshots; `python -m pipeline.cultures` builds the six separately licensed, explicitly partial Jōmon, Ubaid and Narva snapshots. See [culture-report.md](culture-report.md) and [the latest identity review](review-pass-2026-11-16.md).

For physical-phone performance evidence, open [the device check](https://aidanjones.github.io/hynt/device-check.html), keep its tab visible and share its exported JSON. [DEVICE_TESTING.md](DEVICE_TESTING.md) describes the procedure and desktop-test limits.

Reviewed exact identity decisions live in `pipeline/curated/entity-crosswalk.json`. `python -m pipeline.reconcile` refreshes those decisions in existing packed geometry, then regenerates entity indices, audits, rankings and regional assumptions. Original QIDs remain attached to corrected records. Removing a decision restores the source grouping on refresh.

`python -m pipeline.migrations` validates and packages migration/site stories. `python -m pipeline.audit` regenerates the coverage/overlap report and viewer interpretation notes from current packed data. Both are part of the full rebuild. Six source records with inclusive zero endpoints are now represented without changing membership over valid civil years; original values and the explicit conversion rule are in `pipeline/date-decisions.json`.

```powershell
node --test tests/*.test.js
./.venv/Scripts/python.exe -m pytest tests -q
./.venv/Scripts/python.exe -m playwright install chromium
# Start the HTTP server above in another terminal, then:
./.venv/Scripts/python.exe tests/run_browser_suite.py http://127.0.0.1:8000
```

Two linters run in CI and can be run by hand. `ruff check .` reads the rule set in `ruff.toml`; `npx eslint .` reads the flat config in `eslint.config.js`. Both are configured for mistakes rather than taste — an undefined name, an unused binding, a duplicate key — so neither rewrites the hand-written viewer or the mixed-style pipeline. The linters are development-only: the published atlas still has no runtime dependency, no build step and nothing to install.

The stylesheets are committed in readable form, one declaration per line, so a change to them can be reviewed. `npm run format:css` formats them and CI checks that they stay formatted. The published atlas serves the readable files; GitHub Pages compresses them on the way out, and `npm run minify:css` writes compressed copies into `dist/` for a host that does not.

Every report quotes the size of the published atlas, so a change to the viewer makes those figures stale. Run `python -m pipeline.report_figures --write` to refresh the banners; the reports say so at the top.

The suite runner executes every browser script in turn and prints one line per script. It is the same command the GitHub Pages workflow runs, so the README and CI cannot drift apart. The scripts share one harness module for the browser, the viewport and the error capture, and each one fails on an uncaught page error or a `console.error`. Screenshots and measurements go to ignored `test-results/`. [verification.md](verification.md) records the latest run and its limits.

Two further benchmarks are run by hand and are not part of the CI check: `browser_performance.py` measures byte payloads and scrub frame times, and `network_performance.py` records throttled-desktop first-render observations. Neither certifies a physical phone.

## Help and map key

Use **Help** in the header, or press **?** outside a text field or menu, for a three-step introduction, date conventions, evidence/inference guidance and keyboard controls. **Map key** explains technology cells, regional/polity assumptions, contact and relocation scenarios, trade-network reach, markers, routes and blank land using visual samples and text labels. Both popups pause playback; Escape closes them and returns focus. Help includes a quick start that opens the technology controls. The header works on small phones without hiding Help, Map key or About & sources.

The potato/chicken availability model now includes 41 additional dated regional
availability scenarios before the annual statistics begin in 1961. At 1746,
potato scenarios include Spanish and Chinese cultivation/exchange networks,
European gardens and Andean cultivated regions, before later staple adoption.
Chicken scenarios show earlier reach beyond individual Iron Age finds. Click the shading for the
source, approximate extent and model-date explanation. Use the default inferred
coverage and cumulative history to see these; documented activity remains a
separate, stricter view. [Source roles and remaining regional gaps](CROPS_LIVESTOCK_AND_ACTIVITY.md#earlier-potato-and-chicken-availability--12-december-2026).

## Task tracking

The [general spread model](GENERAL_SPREAD_MODEL.md) adds time-dependent,
source-rooted access estimates across all seven packages, crops and animals.
Hatched areas evolve through connected land; click for source evidence, model
timing and explicit scenario assumptions. Evidence-only and documented activity
remain separate. Beads: `hynt-rvu` with implementation, viewer and research checks
in `hynt-rvu.1`, `hynt-rvu.2` and `hynt-rvu.3`. Empirical calibration remains open
in `hynt-of5` / `hynt-q7n`.

Further model follow-ups: `hynt-mqs` replaces coarse crop/introduction guards
with sourced geographic constraints; `hynt-8n4` researches missing capability
roots and coastal/island contexts flagged by the model report.

```powershell
bd ready
bd list
bd show hynt-osz
```

The initial roadmap and subsequent technology passes are implemented within their [documented scope](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md). Recent additions include local catchment inspection (`hynt-jrc`), New Zealand/Mexican timelines (`hynt-dn6`), process/specimen links (`hynt-svz`), regional dating research (`hynt-rdp`) and earlier school/learner evidence (`hynt-2c5`). The latest passes add Coalbrookdale production and Jikji object links (`hynt-8q9`), plus a reproducible [held-out Neolithic baseline](ARRIVAL_VALIDATION.md) (`hynt-o5l`). Open research: `hynt-dpa` (historical Welsh waterways/passes and more regions), `hynt-q7n` (empirical terrain calibration), `hynt-of5` (terrain/contact comparison against held-out dates), `hynt-re3` (remaining dating/provenance gaps), and `hynt-osz` (school access: new dated Maori writer/teacher/inspection records; French implementation and registers remain open). Newly completed: `hynt-bsp` (preindustrial production and Dresden Codex object links). `hynt-re3` now includes direct crop measurements and an explicit dating-provenance display; `hynt-ao0` adds an exploratory [IntCal20 comparison and disjoint ranges](CALIBRATION_COMPARISON.md), preserving published map dates; `hynt-8hh` completes the [independent software check](INDEPENDENT_CALIBRATION_CHECK.md); `hynt-v4j` tracks primary lab metadata and regional curve choice. Follow-up `hynt-oqy` tracks wrapped-view partition requests. Crop/activity implementation is tracked by `hynt-b5b`, `hynt-ywy`, `hynt-jbn` and `hynt-urt`; further evidence and finer scopes are `hynt-2ed`, `hynt-1yl` and `hynt-72p`. Existing work: `hynt-border-review` (historical borders/identity, in progress) and `hynt-device-performance` (physical-device measurements, blocked). `.beads/issues.jsonl` is an interchange snapshot; the local Dolt database holds live state. Refresh it with `bd export -o .beads/issues.jsonl`. In a fresh clone, initialize Beads and import the snapshot; JSONL is not a full database history backup.

## Storage design research

The completed H3 connectivity pilot (`hynt-m2u`) compares derived hexagonal cells with S2 at similar physical scales. Run `python -m pipeline.h3_pilot` after installing the development requirements. Its generated geometry stays under ignored `test-results/h3-pilot/`, and its measurements are in `benchmarks/h3-connectivity-pilot.json`. The browser suite includes `h3_pilot_smoke.py`, which generates missing fixtures and measures local decoding/rendering and source clicks at desktop and phone-sized viewports. The measured recommendation is to retain S2. Two finer weighted real-catchment pilots now cover Philadelphia paper supply and Welsh iron-object contact; [terrain sensitivity](TERRAIN_SENSITIVITY.md) quantifies model-parameter dependence.  H3 has mixed graph-storage trade-offs and no consistent rendering win here. No H3 runtime library or fine global grid is shipped. [Findings](H3_PILOT_RESULTS.md), [original assessment](H3_ASSESSMENT.md).

[SPREAD_STORAGE_DESIGN.md](SPREAD_STORAGE_DESIGN.md) records the original design comparison. [MAP_CELLS_AND_TIME.md](MAP_CELLS_AND_TIME.md) documents the implemented S2 grid and sparse day-capable claims. Run `python -m pipeline.storage_study` to reproduce [the storage measurements](benchmarks/storage-study-2026-11-22.json). The script is offline and does not modify viewer data. S2 and day navigation are implemented; no database or daily snapshot archive is required. Run `python -m pipeline.cell_pilot` for the resolution comparison. Follow-ups are tracked in Beads and [TODO.md](TODO.md).

## Evidence and licences

Application code is MIT. Cliopatria data is **CC BY 4.0**, attributed to its contributors and the Seshat Global History Databank. The six selected historical-basemaps culture snapshots are separately **GPL-3.0-only**, with licence, source and transformation notice bundled. Original curated factual summaries are CC0. Derived FAO/Our World in Data annual series retain CC BY 4.0 attribution and source terms. Natural Earth land is public domain; MapLibre is BSD-3-Clause. See [pipeline/LICENCES.md](pipeline/LICENCES.md) and the viewer's About dialog for attribution and transformations.

Blank land means missing data. Confidence is shown as not assessed, because the source does not provide individual ratings. A polity shape does not represent a homogeneous people or religion. Present-day coastlines provide context. The atlas is published through the verified GitHub Pages workflow.

Local map views can cross the date line, so New Zealand and other nearby evidence stays centred when selected. Shared views normalise longitude and reload at the same location; the wide desktop overview remains a single world.
