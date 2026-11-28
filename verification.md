# First-increment verification

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 114 · Shared cell sets: 74 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14349116 · Technology packages: 7 · Technology attestations: 35 · Polity entities: 1444 · Polity shapes: 13412

## American mathematics before 1771 — 23 November 2026

Added Harvard teaching, Washington's copy books and a provenance-linked Inka accounting object, plus three regional hypotheses for New England (1650 display milestone), selected Atlantic colonial connections (1750), and Andean accounting (1500). Independent Maya coverage is retained. Sources support mathematical practices; footprint boundaries and persistence remain explicit assumptions. The dataset now has 35 observations, 114 sparse claims and 74 shared cell sets.

**96 Python and 42 Node tests passed (138 total).** New behaviour checks require coverage for Boston, New York, Philadelphia, Virginia and Cusco at 1771, reject premature New England coverage, exclude California from the Atlantic footprint and avoid an invented Eurasia-to-Inka transmission. The expanded desktop/mobile Playwright journey checks the actual 1771 rendered map, a New York-area click and the historical sources/assumption panel. Screenshots were inspected. Scope remains partial; this does not certify mathematics in every American locality or universal education.

## Historical regional maths correction — 23 November 2026

Added ten independently sourced regional hypotheses before the modern benchmark, separate regional-date navigation, region fitting and mobile control dismissal. Full checks passed: **96 Python and 41 Node tests (137 total)**. The regional tests require growth across the ten milestones, no premature activation, finite expiry and evidence-only exclusion. The desktop/mobile modern coverage journey now also follows 262 → 263 CE through the actual regional-date button and confirms regional coverage before 2021 while unknown areas remain. Screenshots were inspected; only local checks are claimed. Global 2021 shading remains a labelled benchmark, not a historical diffusion event. [Scope and caveats](REGIONAL_TECHNOLOGY_COVERAGE.md).

## Regional coverage foundation — 23 November 2026

Added independent regional coverage records, sparse shared S2 memberships and finite validity intervals. Maths and writing now have explicit modern availability assumptions from the chosen 2021 benchmark through 2026, separate from point evidence. A modern button exposes them; blue areas open sources, meaning and limits. Evidence-only and polity-only modes exclude the assumptions. See [scope and remaining historical work](REGIONAL_TECHNOLOGY_COVERAGE.md).

**96 Python and 40 Node tests passed (136 total).** Validation covers invalid dates/sources/scope, geometry-based membership, shared global targets, no point-seed fabrication, exact daily boundaries, pre-benchmark exclusion and finite expiry. Playwright's new modern-coverage journey passed on desktop and mobile, including real map clicks, source links, mathematics/writing switching and evidence-only exclusion. Existing technology chronology/share/keyboard/network-recovery and inferred-reach/source-drill-down journeys also passed. Desktop/mobile screenshots were inspected. The new journey is included in the verification workflow. These are local checks, not a remote CI or physical-phone result. Changes remain unpublished.

## Default inferred reach and trade-route history — 22 November 2026

Fresh views now select inferred writing coverage and show trade networks for the selected date. Hypothesis areas open their supporting observations and model parameters; evidence-only links remain explicit and persistent. The catalogue contains 14 sourced network phases, with type/search/history filters, actual line clicks, dated canal opening/closure behaviour and independent map state. It is a selected catalogue, not exhaustive global route coverage. [TRADE_ROUTES_AND_REACH.md](TRADE_ROUTES_AND_REACH.md) records scope and sources.

The current 99 model/evidence claims include 35 local-distance scenarios, one hypothetical relocation corridor and one source-specific Silk Roads paper scenario. Geometry uses an illustrative 100 km width; it is neither a calibrated likelihood surface nor a valley-aware reconstruction. Intellectual endpoints do not generate a relocation corridor. Data, grid, route curation and model-code revisions are included in model provenance. The complete static atlas measured about 14.3 MB at that run, below 15 MB.

**90 Python and 39 Node tests passed (129 total).** New desktop/mobile Playwright tests passed default areas, map-to-source drill-down, source links, scenario timing, history/search/type filters, actual route clicks, precise Panama opening, the coarse Suez closure mask and the paper-to-route link. Existing technology, daily chronology, main-map, campaign/event, religion, ranking/filter, source-review, culture and device-harness regressions passed. Screenshots/traces are in ignored `test-results/`. These are local checks; physical-phone certification, terrain-aware valleys and historical border adjudication remain open. Changes are not published.

## Implemented S2 cells and sparse daily claims — 22 November 2026

**86 Python and 37 Node tests passed (123 total).** The documentation-link check and `git diff --check` also passed. Browser results below are local runs; a new remote CI/deployment run is not claimed.

The local viewer and pipeline now use 8,412 S2 land cells and 54 sparse claims, with geometry, metadata and cell sets stored once and loaded independently. The seven technology claim files are 8,286 bytes combined, plus 4,451 bytes for shared memberships. Grid display geometry is 288,305 bytes and metadata 281,965 bytes. The complete atlas measured about 14.2 MB at that run, within the 15 MB budget. [MAP_CELLS_AND_TIME.md](MAP_CELLS_AND_TIME.md) records schemas, source precision, resolution tradeoffs and rebuild commands; [the Wales pilot](benchmarks/s2-cell-pilot.json) quantifies approximation and overcoverage.

The suite includes calendar/day arithmetic, month/BCE envelopes, source precision, old annual links, S2 seams/poles, non-recursive inference, every shard's checksum/count/geometry, package reproducibility and all prior unit checks. Playwright daily and technology journeys passed on desktop/mobile: Gregorian/Julian conversion, Hastings before/after, BCE/CE stepping, actual S2 polygons, source details, sharing, retry, package switching and coverage off/on. The new corruption scenario preserves file length while breaking its checksum, then verifies recovery. Browser traces and screenshots are in ignored `test-results/`.

Existing main-map, deep-time, source-audit, cross-era race/corrupt-download, campaigns/events, religion comparison, rankings/filtering, source-review and culture suites passed after migration. The device-check harness also passed its desktop regression. The daily playback experiment exercised 120 real UI day steps with S2 geometry loaded; measurements are saved to `test-results/subyear-playback.json`. These laboratory checks do not certify physical iOS/Android performance or historical boundary accuracy. Changes remain local and unpublished.

## Storage design research — 22 November 2026

The standard-library storage study reproduces current ledger counts and byte sizes, verifies a lossless index/geometry round trip, and compares 32-bit year endpoints with 64-bit day endpoints for the same 32 direct records. Two new tests cover BCE/CE continuity, modern Gregorian agreement, deep-time range and preservation of competing source claims. Measurements and assumptions are in [SPREAD_STORAGE_DESIGN.md](SPREAD_STORAGE_DESIGN.md) and [the JSON result](benchmarks/storage-study-2026-11-22.json). No distributed data, viewer, calendar parser or grid was changed by the study. The 19 November browser results below remain the latest UI verification.

**77 Python and 34 Node tests passed** on 22 November. Local links in the updated documentation and `git diff --check` also passed. Grid-library, database-codec and physical-device benchmarks are future work, rather than results of this storage experiment.

## Technology exploration behaviours — 19 November 2026

**75 Python and 34 Node tests passed.** Added behavioural scenarios and Playwright desktop/phone-size journeys for discovering technology spread, stepping through writing evidence, source inspection, share-link round trips, switching to iron/mathematics/algebra, keyboard and touch navigation, network retry and reversible polity assumptions. Existing main-map, regional technology, source-review, culture and religion browser checks passed. See [technology-usability-report.md](technology-usability-report.md) for improvements, artifacts and the distinction between selected evidence and complete diffusion or physical-device validation.

## Selected cultures and identity review — 16 November 2026

**75 Python and 31 Node tests passed.** The culture and review-page browser checks pass on desktop and phone-size layouts, with screenshots inspected. They exercise rendered culture polygons, references and licence links, half-open date windows, share state, corrected identity details, review filters, keyboard stepping and mobile controls. The physical-device harness also passed its desktop regression and deployed CI; that is not a physical-phone result.

The identity refresh preserves all 13,412 polity geometries and source/viewer intervals byte-for-byte after canonical serialization against commit `5440b55`; the checked digest is in `pipeline/reviews/geometry-preservation.json`. Thirty-four further exact identity corrections affect 315 source records. Reference checks and temporal geometry classes are reproducible diagnostics, not exhaustive scholarly border adjudication. See [the review report](review-pass-2026-11-16.md) and [culture provenance](culture-report.md). Physical-phone evidence remains pending.

Existing polity/Britain/technology, deep-time, audit, cross-era race/corrupt-download recovery, regional technology, campaign/event, religion-comparison and ranking/filter browser suites also passed sequentially after the changes. The static viewer measured 14.01 MB at that run, within its 15 MB budget; optional culture data remains lazy-loaded.

## Expanded atlas milestones and source review — 15 November 2026

**62 Python and 29 Node tests passed.** New browser suites passed regional technology coverage, independently dated 1066 campaigns/events, the 476 Italy relation, synchronized religion comparison, the observation-year-only 2011 majority record, territorial rankings, lifespan charts, geographic/confidence filters, source-review search, corrected identities, keyboard stepping and mobile control visibility. Desktop/mobile screenshots were inspected. Existing polity/Britain/technology, deep-time, audit and cross-era retry suites also passed after these additions.

The complete offline source rebuild passed for all 13,412 shapes, all 17 lossless era packages and every derived layer. The subsequent geometry-preserving identity refresh yields 1,415 entities, 137 alias sets and 1,545 same-entity interval-overlap pairs. Four exact source name/QID/article combinations have cited corrections with original IDs retained. Linux CI exposed and then passed the gzip-header portability fix; the verified build was deployed to GitHub Pages. The candidate prehistoric import remains withheld pending its documented source/licence review. Physical iOS/Android testing and broader historical border adjudication remain open; these are not certified by browser tests.

The expanded default map measured 59.96 FPS on verified Intel UHD/D3D11. On-demand optional data reduced the initial resource bodies to 1,571,192 bytes. First rendered polity geometry measured 2.868 s at configured 10 Mbps/40 ms latency; the slower 1.6 Mbps/150 ms phone-size viewport took 10.543 s. These are desktop laboratory results, not physical-phone or field-network certification. Details and reproducible results are in [performance-report.md](performance-report.md), [milestones-report.md](milestones-report.md) and [source-review-report.md](source-review-report.md).

## Regional technology coverage — 15 November 2026

48 Python and 23 Node tests passed; the regional Playwright desktop/mobile suite passed and screenshots were inspected. The feature adds 955 stable land chunks, nine cited records and an optional dated-polity inference model. Unknown regions remain explicit. See [technology-regions-report.md](technology-regions-report.md) for methods, sources and limits.

## Technology, deep time, audit and performance — 15 November 2026

**45 Python and 20 Node tests passed.** The sequential Playwright polity/Britain/technology, deep-time and audit suites passed, with desktop/mobile layouts inspected. A separate hardware-browser check passed delayed cross-era responses and recovery from a corrupt gzip download. These results supersede older counts and open-work statements below.

Technology coverage now contains six packages and 23 attestations, including writing, paper, ironworking and algebra. The timeline reaches 300,000 BP, explicitly using the 1950 epoch. Five migration stories distinguish two illustrative routes from three site attestations; they do not invent dated paths between sites. Prehistoric cultural-region polygons remain a separate Beads follow-up.

The source audit covers 13,412 shapes and 1,411 entities, with alias, temporal-overlap and sampled spatial-overlap reports. Six BCE records formerly quarantined for an end year of zero were restored through a conversion proven equivalent for every valid civil-year query; their original dates and explanations are retained. Historical interpretation notes are visible in the atlas. Flags require scholarly review and are not automatic border corrections. See [audit-report.md](audit-report.md).

Hardware profiling verified Intel UHD Graphics through Direct3D11 and approximately 60 FPS in the measured 117 CE, 1920 CE and phone-size viewport cases. Era decoding now runs in a worker; redundant map-property updates are skipped. The 117 CE benchmark reduced filter calls from 360 to 24 over 120 updates. Hardware already reached approximately 60 FPS before these changes, so this is not a claim of a code-only improvement from the older software-renderer result. The static atlas remains below 15 MB. Physical iOS/Android devices, other GPUs and constrained networks still need measurement. See [performance-report.md](performance-report.md) and the retained benchmark JSON.

The complete offline source rebuild and lossless packaging succeeded. Verification was performed locally; the atlas has not been published.

## Britain/Wales and lossless packaging — 15 November 2026

**35 Python and 11 Node tests passed.** The new checks cover British record dates, evidence filters, old/new URL state, provenance validation, valid related-record references, lossless coordinate exceptions, geometry deduplication, deterministic chunk repacking, browser gzip decoding and actual byte budgets.

A full offline rebuild from the pinned cached archive also completed: 13,406 validated polity shapes, both curated layers, all 17 exact-round-trip packed chunks and the generated build report. Packed sizes remained identical to the migration run.

The extended Playwright suite passed on its own with no uncaught page errors: Caratacus is searchable and opens the Coflein citation and disputed-location explanation; Wales in 700 BCE has archaeological evidence without a future Caratacus marker; type/date filters survive reload; the episode-only ruler marker disappears in 52 CE; Llyn Fawr details work at mobile size. Desktop/mobile screenshots were inspected. All earlier polity and technology checks, plus failed-download retry, still pass with the packed files. Local first view was observed at 2.67 seconds including network-idle waiting.

The whole static atlas measured about 12.24 MB at that run, with packed era files of 10.91 MB. Details and limits are in [performance-report.md](performance-report.md). The isolated Windows Chromium software-renderer benchmark measured about 9.65 FPS, so the 60 FPS target remains outstanding in `hynt-frame-rate`. An initial simultaneous benchmark/smoke run timed out under contention and was replaced by separate successful verification runs.

Historical source and interpretation details are in [PRE_ROMAN_BRITAIN.md](PRE_ROMAN_BRITAIN.md). These records add point evidence, not reconstructed state borders. The older measurements below are retained as a record of earlier increments and are superseded by this section where they differ.

## Technology-layer follow-up — 15 November 2026

**23 Python and 6 Node tests passed** after adding the technology layer. Validation rejects missing sources, invalid chronology, year zero, out-of-bounds coordinates and duplicate evidence IDs. Temporal tests cover cumulative records, uncertainty windows, transmission dates, deep-time and legacy URL state.

The extended Playwright suite passed the original polity checks and technology checks: algebra has one hollow marker in 825 and two markers plus a cited connection in 1145; a dated trail button opens the translation citation; package/layer state survives reload; the window-only view shows no algebra markers in 2026; farming has one marker and zero polity polygons in 9000 BCE. Fit-to-evidence and desktop/mobile layouts were exercised. Updated screenshots were visually inspected. No uncaught page errors occurred. The latest local first-view observation was 2.14 seconds, not a network/device performance certification. Screenshots: `test-results/technology-desktop.png` and `test-results/technology-mobile.png`.

Coverage and interpretation limits are in [technology-report.md](technology-report.md). The following section preserves the original polity-increment measurements.

## Original polity increment

Verified locally on 15 November 2026, using Python 3.12.10, Node 24.22.1, Shapely 2.2.0 and Playwright Chromium 159 on Windows. Software WebGL rendering was enabled for the headless browser.

- **16 Python tests passed:** inclusive date conversion, BCE/CE successor, invalid dates, required citations, continuous era coverage, real source examples for Rome (117), Mongol (1280) and British (1920), and no extrapolation into 2026.
- **3 Node tests passed:** every annual slider value round-trips, no civil year zero, year parsing and URL state validation/round-trip.
- **Browser smoke passed:** visible map fragments at 3400 BCE (1), 117 (37), 1280 (142) and 1920 (117); zero polity fragments in unsupported 2026. These counts are rendered tile fragments, not polity totals.
- Browser checks also passed for search, source/Wikipedia links, an actual Roman polygon click, BCE/CE buttons, layer visibility persisted through reload, playback, About dialog, a 390×844 mobile viewport without horizontal overflow, and a simulated HTTP 503 followed by retry. No uncaught page errors occurred.
- Desktop (1440×1000) and mobile screenshots were visually inspected. Artifacts are in ignored `test-results/` and are regenerated by `tests/browser_smoke.py`.
- First view in the local browser test took **2.95 s**, including the test's network-idle wait. This is a loopback/software-renderer observation, not a broadband/device benchmark or a 3-second performance certification.
- All 13,406 exported shapes passed provenance, civil-year interval, finite-coordinate, coordinate-bound and polygon validity checks during the build. Six source records with year-zero endpoints were quarantined. 385 upstream RELATION records were excluded from the polity layer.

## Known limits and next work

The 17 era files total **68.49 MB uncompressed** and **10.93 MB packed**, which is under the spec's 15 MB target for the shipped atlas; the largest single chunk is **2.4 MB** (1800–1900). The next era chunk is now prefetched once the year is within one chunk of the boundary, so crossing a boundary no longer waits on a multi-megabyte download. The assets required by the default 117 view were measured at **4,696,624 bytes** before HTTP compression at an earlier run and have not been re-measured since; other eras can exceed the initial download budget. Shared geometry packaging, smaller chunks and compression need measurement before final release. The 60-fps scrub target, global shared-border topology, region-by-era coverage, detailed spatial-overlap reports, expert historical accuracy and cross-browser/device accessibility have not been certified.

The atlas is published through the GitHub Pages workflow, and the checks recorded here were run locally. Deep time, migrations, events/campaigns, religion, rankings and advanced filters remain open in Beads. Exact source presence is not proof that every historical boundary is correct. The spec's milestone-1 expert “look right” acceptance is therefore still pending.
