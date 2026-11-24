# Hynt — Code Review & Improvement Plan

**Reviewed:** 23 November 2026 · working tree at `9de4118` ("Add regional technology spread, trade routes and daily map cells")
**Scope:** `atlas/` (viewer, 20 ES modules), `pipeline/` (Python data build, 24 modules), `tests/` (14 Node test files, 20 pytest files, 19 browser scripts), root documentation (23 markdown files), CI workflow.

This is a code review, not a historical review of the atlas's content. Every finding below was verified against the source or measured in a running browser; where something could not be verified, it is marked as such.

---

## How this was verified

| Check | Result |
|---|---|
| `python -m pytest tests -q` (`.venv`, Python 3.12.10) | **96 passed in 22.58 s** |
| `node --test tests/*.test.js` | **Not run** — `node` is not installed on this machine. CI runs it on Node 24. |
| Live app | Served `atlas/` on `http://127.0.0.1:8765/` and measured layout, hit-testing, playback frame timing and DOM state in Chromium at a 639 × 630 viewport. |
| Static analysis | `grep` sweeps for duplication patterns, import maps for test coverage, `python -O` assert-stripping check. |

---

## 1. The headline: on a phone-sized viewport, no layer can be switched

**This is the most important finding in the review, and it is not visible from the code alone.**

Measured in the running app at a 639 × 630 viewport (below the `max-width: 650px` breakpoint):

```
#map-controls  clientHeight = 98px   scrollHeight = 2974px     → 30.3× overflow
.layer-row elements hit-testable      = 0 of 9
```

Not one of the nine layer toggles — "Polities & empires", "Migrations & early presence", "Britain & Wales evidence", "Technologies & knowledge", "Archaeological cultures", "Trade routes", "Events & campaigns", "Religion evidence", "Territorial extent ranking" — is visible or clickable. `document.elementFromPoint` at each toggle's centre returns `DIV.ticks` (the timeline), `DIV.playback` (the timeline), or `CANVAS.maplibregl-canvas` (the map).

### The causal chain

1. `atlas/index.html:150` places `#technology-navigation` (the technology evidence-date buttons) **inside** the timeline card.
2. `atlas/app.js:554` opens `#technology-explorer` by default, so `atlas/index.html:72-101` renders 2,010 px of explorer content inside the 268 px-wide controls column.
3. The timeline grows to **365 px — 58 % of a 630 px viewport** (measured: `#technology-navigation` 92 px + `.timeline-top` 74 px + `.track` 42 px + `.timeline-bottom` 65 px + `.time-controls` 32 px).
4. `atlas/technology.css:17` then sizes the controls panel *from* that timeline height:
   `max-height: calc(100dvh - var(--timeline-height, 250px) - 165px)` → `630 − 365 − 165 = 99 px`.
5. A 2,974 px column of controls is rendered into a 99 px window.

The escape hatch exists but only on small screens: `atlas/technology.css:12` sets `#controls-toggle { display: none }` and only reveals it at `max-width: 650px`. **On desktop the controls column cannot be collapsed at all** — it is a permanent 315 px-wide, ~9.4×-overflowing scroll region.

> **Task 1** — move `#technology-navigation` out of the timeline card, or make it a collapsible strip that does not participate in the timeline's height budget.
> **Task 2** — give the controls panel a `min-height` floor and a "Layers" disclosure that is collapsed by default, so the nine toggles are reachable in one click rather than by scrolling 3,000 px in a 99 px window.
> **Task 3** — show the "Hide controls" affordance on desktop too, and let the panel be collapsed.

---

## 2. UI / UX findings

### 2.1 The search control is mislabelled and its ARIA is incomplete

`atlas/index.html:39` labels the field **"Find a polity"**, but `atlas/app.js:322-327` also searches British evidence records and `atlas/app.js:333` prints *"No matching polity **or British evidence** in this dataset."* The label and the empty-state message disagree with each other.

Measured ARIA shape:

| Element | Actual |
|---|---|
| `#search` | implicit role `searchbox` (from `type="search"`), with `aria-expanded="false"` and `aria-controls="search-results"` |
| `#search-results` | a plain `DIV` — **no** `role="listbox"` |
| result children | `<button>` — **no** `role="option"` |
| `[role=listbox]` / `[role=option]` anywhere | **none** |

`aria-expanded` is not a valid attribute on a `searchbox`, and without `listbox`/`option` roles the widget is not an announced combobox. `atlas/app.js:335-338` adds ArrowDown/Escape handling, so the *behaviour* is combobox-like but the *semantics* are not.

> **Task 4** — give `#search` `role="combobox"`, `#search-results` `role="listbox"`, results `role="option"`, add `aria-activedescendant` for the highlighted option, and reword the label to "Find a polity or evidence".

### 2.2 Nine decorative "available" dots carry no information

`atlas/index.html` renders `<span class="live-dot" title="Available">●</span>` on all nine layer rows (lines 52, 54, 62, 71, 102, 103, 119, 128, 137). All nine layers are unconditionally available — verified: all nine `title` values are the literal string `"Available"`. The dots are noise that suggests a per-layer status that does not exist.

> **Task 5** — remove the dots, or replace them with a real per-layer state (e.g. "loading" / "no data at this date" / count of visible features).

### 2.3 "MAP LAYERS 09 AVAILABLE" is a hand-maintained number

`atlas/index.html:51` hardcodes the count. There are currently exactly 9 `.layer-row` elements (verified), so it is correct today — but adding or removing a layer silently desynchronises it.

> **Task 6** — set the count from the DOM at load, or drop the number.

### 2.4 The About dialog has no accessible name

`atlas/index.html:155` — `<dialog id="about">` has no `aria-labelledby` or `aria-label`. Verified: `document.querySelector('#about[aria-labelledby]')` → `null`.

> **Task 7** — add `aria-labelledby` pointing at the dialog's `<h2>`.

### 2.5 The map caption is a four-branch nested ternary evaluated on every tick

`atlas/app.js:255` builds the caption with a nested ternary chain spanning three string literals. It is recomputed on every `update()` even though it changes only when the layer state changes.

> **Task 8** — replace with a small lookup table or named constants, and only recompute when the relevant state changes.

### 2.6 The `#controls-toggle` label never resets

`atlas/app.js:457` sets the button text to "Show controls"/"Hide controls" on click, but the label is initialised to "Hide controls" in `atlas/index.html:32` regardless of the initial visibility state. If the panel starts hidden the label lies.

---

## 3. Frontend redundancy

### 3.1 The selection-reset block is duplicated eleven times

`clearTradeSelection()` appears 11 times in `atlas/app.js` and `cultureLayer?.clear()` 11 times. The full "clear every other selection" sequence is spelled out at `atlas/app.js:78-83`, `103-108`, `135-136`, `160`, `181-187`, `207-213`, `293-298`, `347`, `448`, `533` and `543` — roughly **50 lines** of near-identical code.

The individual call sites *are* currently consistent (checked each one), so this is not a live bug. It is a drift hazard: any future layer added to the app must be added to eleven places, and forgetting one produces a stale detail panel rather than an error.

> **Task 9** — extract `resetSelection()` (and a `hasOpenDetails()` predicate) into one place; the 9-condition boolean currently duplicated at `atlas/app.js:266` and `atlas/app.js:277` collapses to a single call.

### 3.2 `fitBounds` padding literals appear 15 times with 15 different values

`atlas/app.js` contains 15 `fitBounds(` calls and 15 literal `innerWidth > 650` breakpoint checks (`69`, `88`, `166`, `309`, `348`, `369`, `384`, `408`, `432`, `440`, `441`, `452`, `466`, `481`, `538`), plus `atlas/technology-regions.js:162`. The padding values differ per call site (`{left:320,right:340,top:130,bottom:250}`, `{left:330,right:80,…}`, `{left:320,right:70,…}`, …). Moving the details panel means editing fifteen magic numbers.

> **Task 10** — introduce a single `mapPadding()` helper driven by the same breakpoint constant the CSS uses, and export the breakpoint from one module.

### 3.3 Two modules own the same DOM nodes

`atlas/app.js` and `atlas/technology-regions.js` both write to four elements:

| Element | `app.js` | `technology-regions.js` |
|---|---|---|
| `#technology-regional-controls` | 132, 140 | 84 |
| `#technology-regional-hint` | 129 | 85 |
| `#technology-regional-retry` | 131, 138 | 107, 113 |
| `#technology-region-count` | 132, 138 | 98, 112, 152 |

Whichever module runs last wins. It currently works because `app.js:130` only creates `TechnologyRegions` when it is absent, but the failure mode is a silent flicker or a stuck "Loading regional evidence…" message.

> **Task 11** — give `TechnologyRegions` exclusive ownership of those four elements; `app.js` should only decide *whether* to construct it.

### 3.4 The detail-panel boilerplate is duplicated ten times

`panel.replaceChildren(); panel.hidden=false;` plus close-button construction appears in `atlas/britain.js:38`, `cultures.js:37`, `events.js:78`, `migrations.js:55`, `panel.js:18`, `religion.js:69`, `technology-regions.js:175` and `:213`, `technology.js:114`, `trade-routes.js:54`. Each also re-implements the close button and its `aria-label`.

> **Task 12** — add `openPanel({eyebrow, title, onClose})` to `atlas/panel.js` and let each layer supply only its body.

### 3.5 `atlas/events.js` re-implements date arithmetic with native `Date`

`atlas/temporal.js` opens with the comment *"Arithmetic day coordinates; no JavaScript Date or timezone-dependent BCE parsing"* — and `atlas/events.js` does exactly that, twice:

- `atlas/events.js:5` — `Date.parse(iso+'T00:00:00Z')`
- `atlas/events.js:64` — `new Date(Date.UTC(state.year, 0, state.campaignDay))`

`Date.UTC` remaps years 0–99 to 1900–1999. Verified in-browser: `Date.UTC(50, 0, 1).getUTCFullYear()` → `1950`. The displayed day/month happens to survive today (no event data falls in years 1–99), so this is latent, not a live defect — but it is exactly the failure mode `temporal.js` was written to prevent.

> **Task 13** — express `dayOfYear` and the campaign-date label with `dayNumber`/`dateParts` from `temporal.js`.

### 3.6 The stylesheets are hand-minified into 4 and 23 physical lines

`atlas/style.css` is 8,169 bytes across **4 lines**; `atlas/technology.css` is 11,355 bytes across **23 lines**. There is no build step (README: *"No viewer build, package install, CDN, API key or backend is required"*) and no unminified source, so these are hand-minified files. They are unreadable in a diff, unreviewable in a pull request, and impossible to edit safely.

> **Task 14** — commit readable CSS and add a 10-line minifier step to the build, or accept the readable form and rely on HTTP compression.

### 3.7 `atlas/app.js` is a 583-line monolith

It owns the state object, the DOM wiring for nine layers, ~40 event handlers, the map bootstrap and the detail routing. It is also the **only substantial viewer module with no unit test** (see §5).

> **Task 15** — split into `layers/<name>.js` controllers with a shared `LayerController` interface, leaving `app.js` as a thin composition root.

---

## 4. Frontend performance

### 4.1 The URL is rewritten on every timeline tick

`atlas/app.js:247` calls `writeState(state)` inside `update()`, and `atlas/state.js:69` calls `history.replaceState`. Measured at the "100 years / sec" playback setting:

```
239 history.replaceState calls in ~4 s      (≈ 60 calls/second)
4 frames > 50 ms,  longest frame 99.8 ms
median frame 16.7 ms,  p95 16.9 ms
```

So the fastest playback setting is visibly janky, and `replaceState` — a main-thread navigation API that browsers throttle — is being called roughly 60 times a second.

> **Task 16** — debounce URL writes to ~1/second during playback and flush once on `stop()`/idle. Keep the synchronous write for discrete user actions (year entry, layer toggle, share).

### 4.2 `atlas/technology-regions.js` rebuilds three large JSON keys per update

`atlas/technology-regions.js:125-129` constructs and stringifies a `band` key from `attestations.filter(...)`, `data.direct.map(...)`, `data.inferred.map(...)` and `(data.regional||[]).map(...)`; line 133 then stringifies a second key over `this.rows.map(...)`. Both run on **every** year change, over 8,412 cells and 70 partitions. This is the dominant per-tick cost whenever the technology layer is active — and the technology layer is on by default.

> **Task 17** — replace the JSON keys with a monotonically increasing revision counter or a cheap numeric hash, so the change check is O(1) rather than O(n) string building.

### 4.3 `countActive()` re-filters the whole collection per tick

`atlas/app.js:220` filters `collection.features` on every `update()`, and `update()` calls it up to twice (lines 267 and 284).

> **Task 18** — compute the active set once per chunk load and reuse it, or move the count into the map filter.

### 4.4 The largest era chunk is 2.4 MB gzipped

```
era_1800_1900.json.gz   2,398 KB   1,741 features
era_1900_1950.json.gz   2,190 KB     978 features
map-cells/index.json.gz   275 KB
```

Crossing a chunk boundary mid-interaction means a multi-megabyte download. `atlas/layers.js:63-67` prefetches only the *next* chunk, and only when `chunk.to - state.year < 20` — so the 500-year chunk is not prefetched until its final 20 years.

> **Task 19** — prefetch on approach (e.g. when the viewport is within one chunk of the next boundary) and consider splitting the 1800–1900 chunk.

---

## 5. Test suite

### 5.1 Coverage is concentrated on pure functions; every layer class is untested

| Area | Status |
|---|---|
| `atlas/state.js` | **covered** — imported by 12 of 14 Node test files |
| `atlas/codec.js`, `atlas/polity-loader.js` | **covered** |
| `atlas/app.js` (583 lines, the orchestrator) | **untested** |
| `atlas/panel.js` | **untested** |
| `atlas/spread-store.js` (the lazy shard loader with SHA-256 verification) | **partial** — only `materialize`; `loadCompressed`'s byte-count and checksum failure paths are untested |
| `atlas/polity-worker.js`, `atlas/review.js`, `atlas/device-check.js` | **untested** at unit level |
| Every `*Layer` class (`TechnologyLayer`, `TechnologyRegions`, `EventsLayer`, `ReligionLayer`, `BritainLayer`, `MigrationLayer`, `CultureLayer`, `Ranking`, `TradeRoutes`, `BoxFilter`, `SpreadStore`) | **untested** — only their pure sibling functions are |
| `pipeline/reconcile.py` (applies the reviewed identity crosswalk, called out by name in the README) | **untested** |
| `pipeline/review_pack.py`, `culture_review.py`, `cell_pilot.py`, `fetch_assets.py` | **untested** |

> **Task 20** — extract the pure decision logic from the layer classes into exported functions and unit-test those; add `tests/panel.test.js` and `tests/app.test.js`.

### 5.2 The Playwright suite duplicates 16 % of itself

19 browser scripts, 1,035 lines, **167 lines (16 %) matching the same boilerplate**. Fourteen of nineteen copy the same platform-conditional GPU launch line; **five hardcode `--enable-unsafe-swiftshader`** (`audit_smoke.py:6`, `browser_performance.py:18`, `browser_smoke.py:23`, `deep_time_smoke.py:14`) — i.e. the suite measures two different renderers, software on Windows for five scripts and D3D11 for fourteen.

There are **three different default ports** (`8001` × 17, `8000` × 1, `8765` × 2), and **no script captures `console` output** — only `pageerror` — so a test can pass while the app logs `console.error`.

> **Task 21** — land `tests/harness.py` exporting `URL`, `LAUNCH_ARGS`, `open_page()`, `wait_ready()`, `go_year()`, `shot()` and `finish()`; route all 19 scripts through it. Saves ≈130 lines, unifies the renderer, and adds console-error capture.

### 5.3 Test-quality problems that can turn a real failure into a pass

| Problem | Location |
|---|---|
| Self-healing conditional: a mis-targeted map click is converted into a pass by clicking a different target | `tests/inferred_reach_e2e.py:42-46` |
| Unbounded `while` loop with no iteration cap — can hang instead of fail | `tests/technology_journey_e2e.py:63-64` |
| Fixed `asyncio.sleep(1.5)` instead of a wait | `tests/cross_era_smoke.py:21` |
| Assert immediately after an action with no wait (7 sites) | `cultures_review_smoke.py:20-21`, `events_smoke.py:13-14`, `focus_ranking_smoke.py:29-30`, … |
| Order-dependent `.first.click()` selectors (13 sites) | `religion_smoke.py:26`, `technology_regions_smoke.py:19`, `:34`, … |
| Magic-number assertion on an exact call count (`assert.equal(calls.length, 7)`) | `tests/performance.test.js:14` |
| Conditional assertion fires for only 1 of 3 cases | `tests/audit_smoke.py:16` |

> **Task 22** — replace sleeps with `wait_for_function`, cap loops, assert on the *identity* of the clicked feature, and replace exact call counts with shape assertions.

### 5.4 README, tests and CI do not agree

No README command references a missing file. But README lists **16** browser scripts while CI runs **14**:

| Discrepancy | Scripts |
|---|---|
| In README, not in CI | `deep_time_smoke.py`, `audit_smoke.py`, `cross_era_smoke.py`, `browser_performance.py` |
| In CI, not in README | `local_startup_e2e.py`, `modern_coverage_e2e.py` |
| In neither | `tests/network_performance.py` |

> **Task 23** — make README's "Checks" list match `.github/workflows/pages.yml:44-58` exactly.

### 5.5 CI never runs the data pipeline

`.github/workflows/pages.yml` runs pytest, the Node suite and 14 browser scripts — but never `python -m pipeline.build --offline`. A broken pipeline module passes CI and only fails at release time.

> **Task 24** — add an offline pipeline build to CI and assert the output tree is unchanged (`git diff --exit-code atlas/data`).

### 5.6 No lint or format tooling exists

No ESLint, ruff, black, prettier or `.editorconfig` anywhere in the repo. For hand-written JS, hand-written Python and hand-minified CSS, this is a notable gap.

> **Task 25** — add `eslint.config.js` (flat config) and `ruff` with a minimal rule set; run both in CI.

---

## 6. Python pipeline

**Good news first:** the civil-year model is correct. Verified against the shipped data — **zero** features expose year `0` in `from`/`to`; the 6 zero-endpoint source records correctly carry `source_to: 0` / `display_to: -1` / `to: 1`; and `pipeline/temporal.py:day_number` matches an independent implementation exactly for BCE and CE years. The README's build contract (pinned revision, SHA-256 check, `--offline`, `build-report.md`, `quarantine.json`) is honoured. The problems below are **robustness and duplication**, not wrong arithmetic.

### 6.1 The entire validation layer is `assert`-based — and `python -O` strips it

**104 bare `assert` statements across 16 files** (`pipeline/technologies.py:28-72`, `build.py:90-97`, `package.py:87`, `events.py:13-38`, `migrations.py:11-22`, …). Verified locally:

```
python -O -c "assert False"   →  passes silently
```

The README states the policy as *"Invalid source dates are quarantined without guessing; other validation failures stop the build."* Under `-O` that guarantee is false: bad coordinates, missing citations, broken date ranges and lossy packing all ship silently. `package.py:87` (`assert unpack_collection(packed) == original`) is exactly the README's *"Every chunk must reproduce all validated coordinates and properties exactly"* guarantee.

> **Task 26** — replace bare `assert` with explicit `raise ValueError(...)` carrying the record id. A 15-line `pipeline/validate.py::require(condition, message)` keeps every call site one line and survives `-O`.

### 6.2 Two civil-ordinal conventions that disagree by one year

```python
# pipeline/chronology.py:2-3
def civil(ordinal): return ordinal if ordinal > 0 else ordinal - 1

# pipeline/review_entities.py:61
ordinal = lambda year: year if year < 0 else year - 1
```

Verified: `chronology.civil(-100) == -101`, the lambda gives `-100`. Both call sites are correct *today* — `chronology.civil` is a BP-offset helper used only by `bp_to_civil`, and `review_entities.civil_years` correctly computes 149 for `[−100, 50)`. But two near-identically named functions with opposite conventions is a trap: swapping one for the other shifts every BCE interval by a year.

> **Task 27** — rename `chronology.civil` → `bp_offset_to_civil_year` and add a canonical `chronology.civil_ordinal(year)` for the other semantics.

### 6.3 Six modules independently re-read and re-unpack all 17 packed chunks

`pipeline/audit.py:70`, `ranking.py:48`, `review_pack.py:13`, `review_entities.py:72`, `reconcile.py:9` and `spread.py:74` each open the manifest, iterate the chunks and call `read_collection`. Measured **4.61 s per copy ≈ 27 s of pure duplication per build** — and the copies have already drifted: only `audit.py:73` checks for an *"Inconsistent boundary-spanning copy"*, so the other five silently accept divergent copies.

> **Task 28** — add `pipeline/io.py::load_features()` and pass the loaded dict down from `build.py`.

### 6.4 `ranking.derive()` is the build's hot path

Profiling the real dataset: **12,349 `unary_union` calls consuming 20.7 s of a 35.9 s profile** (`pipeline/ranking.py:30`); `derive()` wall-clock **26.2 s**. Each entity change re-unions all of that entity's active polygons from scratch across 506 year intervals.

> **Task 29** — cache each entity's union and update incrementally on addition (`unary_union([prev_union, new_geometry])`); fully re-union only when a member is removed.

### 6.5 `spread.build_claims()` re-parses every polygon once per attestation

`pipeline/spread.py:34` calls `shape(f['geometry'])` inside the per-attestation loop. Measured **0.119 ms × 13,412 features × 35 attestations ≈ 56 s** of pure `shape()` parsing, followed by ~0.8 s of per-cell area intersections for a single 1,920-cell polity.

> **Task 30** — parse each polity geometry once, index polities by live year, use an `STRtree` over polities, and use `shapely.prepared.prep()` for the cell hit test so exact areas are computed only for survivors.

### 6.6 Other confirmed pipeline defects

| # | Finding | Evidence |
|---|---|---|
| 1 | `--offline` on a fresh clone raises a bare `FileNotFoundError` instead of the helpful *"run once without --offline"* message | `pipeline/build.py:110-115` |
| 2 | The 43.9 MB archive is read and hashed twice per build | `pipeline/build.py:114` and `:126` |
| 3 | `reconcile.py` patches the entity count into `build-report.md` with a regex; `re.sub` with no match silently leaves a stale count | `pipeline/reconcile.py:37-43` |
| 4 | `review_pack.py` publishes from an unversioned snapshot — it never compares `polity_revision` to the current manifest (they match today; the check is simply absent) | `pipeline/review_pack.py:9-10` vs `review_entities.py:85-86` |
| 5 | The BP epoch (1950) is forced onto non-BP age systems — curated records declare `system` values of `'approximate years ago'` and `'ka age estimate, including OSL'`, but the validator treats all as calibrated BP | `pipeline/migrations.py:20-22`; `pipeline/curated/migrations.json` |
| 6 | ISO-date parsing cannot express BCE years — `'-500-01-01'.split('-')` yields four parts | `pipeline/temporal.py:56-58`, `trade_routes.py:21`, `events.py:23` (all current dated records are CE, so latent) |
| 7 | Entities whose union rounds to 0 km² silently vanish from both the leaderboard and the per-entity history | `pipeline/ranking.py:30-32` |
| 8 | A package with zero claims crashes the build (`min()` of an empty sequence) | `pipeline/spread.py:100` (latent — all 7 packages have claims) |
| 9 | `quarantine.json` is written only after the whole feature loop succeeds, so a later geometry abort leaves the *previous* run's file in place | `pipeline/build.py:161` vs `:68,75` |
| 10 | Quarantine semantics differ between the two entry points for the same condition — `build.main()` quarantines, `normalize()` raises | `pipeline/build.py:61-62` vs `:135-137` |

> **Task 31** — fix findings 1–4 and 9; they are small, mechanical, and each is a silent-failure mode.

### 6.7 Duplication across the pipeline

| Duplicated logic | Locations | Est. saving |
|---|---|---|
| Load all packed features from the manifest | `audit.py:70`, `ranking.py:48`, `review_pack.py:13`, `review_entities.py:72`, `reconcile.py:9`, `spread.py:74` | ~24 LOC **+ 27 s/build** |
| Entity aggregation (from/to min-max + aliases) | `identity.py:22-30` (canonical), `build.py:147-152`, `reconcile.py:21-24` — `build.py`'s copy silently omits `aliases` | ~12 LOC |
| Recursive coordinate rounding — the `map_cells.py` copy is *defined inside a `for` loop*, re-created 70×, and lacks the `isinstance(float)` guard | `build.py:44-47`, `map_cells.py:92-94` | ~6 LOC |
| "Keep only polygonal parts", under two names — production imports the *second* | `build.py:50-55` (`polygonal`), `technology_regions.py:42-44` (`polygons_only`) | ~8 LOC |
| A second, independent day-numbering implementation (verified to return identical values) | `temporal.py:13-23`, `storage_study.py:23-33` | ~9 LOC |
| Date-field checks (int, non-zero, in range) | `technologies.py:35,52`, `britain.py:14`, `migrations.py:13`, `religion.py:10`, `events.py:14`, `trade_routes.py:12` | ~12 LOC |
| Source URL + author + locator check — **three variants**: `'https://'` (4 sites), weaker `'https:'` (`trade_routes.py:26`), **missing entirely** (`migrations.py`) | see above | ~8 LOC |
| `json.dumps(..., separators=(',',':'))` + `write_text` — a `write()` helper already exists at `build.py:39-41` but is not shared | 15 sites | ~12 LOC |
| "Meaningful overlap" thresholds expressed as divergent magic numbers | `1e-9` (`map_cells.py:72`, `spread.py:36`), `1e-5` (`technology_regions.py:53`), `1e-6` (`:85`), 1 km² (`audit.py:20`) | ~5 LOC |

**Total: ~130 LOC of duplicated logic, ~27 s of duplicated I/O per build, and two divergent civil-year conventions removed.**

One divergence inside that duplication is worth calling out: `pipeline/build.py:41` and `pipeline/package.py:88` write with `allow_nan=False`, but the other twelve write sites omit it. So `python -m pipeline.events` can emit `NaN` into `atlas/data/events.json` while `python -m pipeline.build` would reject the same value.

> **Task 32** — land `pipeline/io.py` (`load_features`, `write_json`), `pipeline/geo.py` (`round_coords`, `polygons_only`, named thresholds) and `pipeline/curated_schema.py` (`validate_sources`, `validate_civil_years`), and delete the duplicates.

### 6.8 Structural issues

- **`pipeline/build.py:main()` is a 125-line monolith** (`build.py:100-224`) that mixes fetching, normalisation, chunking, report generation and 12 lazily-imported steps. Split it into `fetch_archive()`, `build_features()`, `write_era_chunks()`, `write_reports()`, `run_steps()`.
- **Three curated inputs are consumed with no schema validation at all**: `entity-crosswalk.json` (`identity.py:4`), `identity-review.json` (`review_pack.py:10`), `review-notes.json` (`audit.py:76`).
- **`validate()` mutates its input** (`technologies.py:26,41`; `events.py:24,31,35`), so the same data is re-validated and re-derived several times per build. Split pure `validate(data) -> None` from `enrich(data) -> data`.
- **`pipeline/identity.py:4` performs file I/O at import time** into a module-level list, using a path relative to the module rather than `ROOT` like every other module.
- **The legacy v1 grid is dead production code shipped in the package**: `technology_regions.py:42-89` is used only by `tests/test_technology_regions.py`, and `map_cells.py:13` imports *from* that module — so the production S2 code depends on a module whose other half is dead.
- **Two conflicting code styles coexist** — PEP 8-ish (`build.py`, `britain.py`, `technologies.py`) versus semicolon-packed (`spread.py`, `ranking.py`, `reconcile.py`, `audit.py`) — with no formatter config.

> **Task 33** — split `build.py`, validate the three unvalidated curated inputs, split `validate`/`enrich`, move the v1 grid into `tests/`, and pick one code style.

### 6.9 `requirements.txt` pins an unused Python-2 backport

`pipeline/requirements.txt` lists `future==1.0.0`. Grep across the whole repository finds **no import of `future`** — it is a Python 2 compatibility shim, unnecessary on Python 3.12. The file also mixes runtime dependencies (`shapely`, `pyproj`, `s2sphere`) with development dependencies (`pytest`, `playwright`).

> **Task 34** — drop `future`; split `requirements.txt` and `requirements-dev.txt`.

### 6.10 `python -m pipeline.package` is a no-op on the current tree

`pipeline/package.py:78-80` prints *"Packed manifest already current"* and exits without repacking. README describes this command as the way to "convert a legacy manifest/GeoJSON export to the packed format", which it does not do in the current state.

> **Task 35** — either add a `--force` path or reword the README to match the actual behaviour.

---

## 7. Documentation

23 root markdown files, **156 KB**. Nine are dated point-in-time logs whose figures have since drifted.

### 7.1 The same artifact is documented with different numbers in different files

| Figure | Values found | Actual (from `atlas/data/`) |
|---|---|---|
| Sparse spread claims | 88, 90, **114** | **114** |
| Shared cell sets | 52, 53, **74** | **74** |
| Era bytes shipped | 10,914,286 / 10,912,031 / 10,911,192 | **10,925,000** |
| Total atlas size | 12.24 MB / 13.4 MB / 14.01 MB / 14.3 MB | **14,326,124 B** (13.66 MiB) |

`REGIONAL_TECHNOLOGY_COVERAGE.md` contradicts itself inside one file — `:11` says "114 sparse claims and 74 shared cell sets", `:44` says "90 sparse claims and 53 shared cell sets". `performance-report.md:38` claims "every era … fits under the 5 MB byte budget" while `:39` states the atlas is 12.24 MB.

> **Task 36** — regenerate every figure from the shipped data and add a "figures current as of `<commit>`" banner to each report.

### 7.2 Generated reports have no do-not-edit marker

`build-report.md` is written by `pipeline/build.py:209` and then **rewritten and truncated** by `pipeline/reconcile.py:36-43`. `audit-report.md` is written by `pipeline/audit.py:113`. Hand edits to either are silently lost.

> **Task 37** — prefix both with `<!-- GENERATED — do not edit -->`.

### 7.3 README points at a closed Beads task

`README.md:106` shows `bd show hynt-deep`; `hynt-deep` has status `closed` (16 November). The three live tasks — `hynt-yyx`, `hynt-oey`, `hynt-dnb` — are never named in the README.

> **Task 38** — point the example at `hynt-yyx` and list the live tasks.

### 7.4 Consolidation plan

23 root files → **12** (156 KB → ≈85 KB):

- **Keep** — `README.md`, `Human History Atlas — Build Spec.md`, `SPEC_REVIEW.md`, `TODO.md`, `MAP_CELLS_AND_TIME.md`, `TRADE_ROUTES_AND_REACH.md`, `PRE_ROMAN_BRITAIN.md`, `REGIONAL_TECHNOLOGY_COVERAGE.md`, `pipeline/LICENCES.md`
- **Merge** — `performance-report.md` + `verification.md` → `VERIFICATION.md`; `technology-report.md` + `technology-regions-report.md` + `TECHNOLOGY_MAP_REVIEW.md` → `TECHNOLOGY.md`; `milestones-report.md` + `source-review-report.md` + `review-pass-2026-11-16.md` → `DATA_REVIEW.md`
- **Archive** — `SPREAD_STORAGE_DESIGN.md` → `docs/archive/` (its live content is already in `MAP_CELLS_AND_TIME.md`; its §"Current implementation" heading still describes the pre-migration 955-cell v1 grid as current)
- **Fold away** — `technology-usability-report.md` (its scenario table already lives in `tests/BEHAVIOURS.md`)
- **Banner, don't delete** — `build-report.md`, `audit-report.md`

---

## 8. Prioritised task list

### P0 — user-visible breakage

| # | Task | Where | Effort |
|---|---|---|---|
| 1 | Make the nine layer toggles reachable at small viewports | `atlas/technology.css:17`, `atlas/index.html:150` | M |
| 2 | Stop the technology navigation inflating the timeline height budget | `atlas/index.html:150` | M |
| 3 | Show the "Hide controls" affordance on desktop; allow collapsing the panel | `atlas/technology.css:12` | S |
| 4 | Complete the search combobox ARIA and fix the "Find a polity" label | `atlas/app.js:314-338`, `atlas/index.html:39` | S |
| 5 | Replace the 9 decorative "available" dots with real per-layer state | `atlas/index.html` | S |
| 6 | Derive "MAP LAYERS 09 AVAILABLE" from the DOM | `atlas/index.html:51` | S |
| 7 | Give the About dialog an accessible name | `atlas/index.html:155` | S |

### P1 — correctness and performance

| # | Task | Where | Effort |
|---|---|---|---|
| 16 | Debounce `history.replaceState` during playback (60 calls/s → ~1/s) | `atlas/app.js:247`, `atlas/state.js:69` | S |
| 17 | Replace the per-tick JSON keys in `TechnologyRegions.update` with a cheap revision check | `atlas/technology-regions.js:125-133` | M |
| 18 | Stop re-filtering the whole collection in `countActive()` on every tick | `atlas/app.js:220` | S |
| 19 | Prefetch era chunks on approach; consider splitting 1800–1900 (2.4 MB) | `atlas/layers.js:63-67` | M |
| 26 | Replace 104 bare `assert`s with explicit raises carrying the record id | 16 pipeline files | M |
| 27 | Rename `chronology.civil` and add one canonical `civil_ordinal` | `pipeline/chronology.py:2-3`, `review_entities.py:61` | S |
| 28 | One cached `load_features()` instead of six chunk loaders (saves ~27 s/build) | 6 pipeline modules | M |
| 29 | Cache each entity's union in `ranking.derive()` (12,349 unions → ~20 s) | `pipeline/ranking.py:30` | M |
| 30 | Hoist polity geometry parsing out of the per-attestation loop (~56 s) | `pipeline/spread.py:31-36` | M |
| 31 | Fix `--offline` on an empty cache, the double archive hash, the `build-report.md` regex patch, the missing review-snapshot revision check, and the stale `quarantine.json` | `pipeline/build.py:110-161`, `reconcile.py:37-43`, `review_pack.py:9-10` | S |
| 13 | Express `events.js` dates with `temporal.js`, not native `Date` (two-digit-year remap confirmed) | `atlas/events.js:5,64` | S |
| 25 | Add ESLint + ruff, run both in CI | repo root | M |
| 24 | Run `pipeline.build --offline` in CI and assert `atlas/data` is unchanged | `.github/workflows/pages.yml` | S |

### P2 — maintainability and consolidation

| # | Task | Where | Effort |
|---|---|---|---|
| 9 | Extract `resetSelection()` / `hasOpenDetails()` | `atlas/app.js` (11 sites) | S |
| 10 | One `mapPadding()` helper and one exported breakpoint constant | `atlas/app.js` (15 sites) | S |
| 11 | Give `TechnologyRegions` exclusive DOM ownership | `atlas/app.js` ↔ `atlas/technology-regions.js` | S |
| 12 | `openPanel()` helper in `panel.js` | 10 sites | M |
| 14 | Readable CSS plus a minifier step | `atlas/style.css` (4 lines), `atlas/technology.css` (23 lines) | M |
| 15 | Split `app.js` into per-layer controllers | `atlas/app.js` (583 lines) | L |
| 20 | Unit-test the layer classes, `app.js`, `panel.js`, `spread-store.js` | `tests/` | L |
| 21 | Land `tests/harness.py` and route all 19 browser scripts through it | `tests/` | M |
| 22 | Fix the 19 test-quality problems (sleeps, unbounded loops, self-healing branches, magic counts) | `tests/` | M |
| 23 | Make README's check list match CI exactly | `README.md:78-96` | XS |
| 32 | Land `pipeline/io.py`, `pipeline/geo.py`, `pipeline/curated_schema.py`; delete the duplicates (~130 LOC) | `pipeline/` | M |
| 33 | Split `build.py`, validate the three unvalidated curated inputs, split `validate`/`enrich`, move the v1 grid into `tests/`, pick one code style | `pipeline/` | L |
| 34 | Drop `future`; split runtime and dev requirements | `pipeline/requirements.txt` | XS |
| 35 | Fix or reword `python -m pipeline.package` | `pipeline/package.py:78-80`, `README.md:59` | XS |
| 36 | Regenerate every stale figure; add currency banners | 8 markdown files | M |
| 37 | Add generated-file banners | `build-report.md`, `audit-report.md` | XS |
| 38 | Point README at a live Beads task | `README.md:106` | XS |
| — | Consolidate 23 root markdown files → 12 (156 KB → ≈85 KB) | repo root | M |

---

## 9. What this review did not cover

- **The Node test suite was not executed** — `node` is not installed on this machine. CI runs it on Node 24. Its *contents* were reviewed statically.
- **The Playwright scripts were not executed** — they need a live server and Chromium. Their code was reviewed statically and their findings above are code-level, not run-level.
- **`python -m pipeline.build` was not run** — it fetches a pinned archive from the network. The build was reviewed statically and its outputs cross-checked against the shipped `atlas/data/` tree.
- **Historical accuracy of the atlas content was not assessed** — that is the subject of the existing `audit-report.md` / `source-review-report.md` and the open Beads tasks `hynt-yyx`, `hynt-oey`, `hynt-dnb`, `hynt-v3g`, `hynt-border-review`.
