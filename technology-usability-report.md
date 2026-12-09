# Technology exploration QA — 19 November 2026

**8 December 2026 update:** the default journey now includes regional milestones, with an explicit **Evidence dates only** option. **Show a component** filters points, regions, polity hypotheses and reach together, survives share/reload, and resets on package changes. The catchment pilot exposes original references and modelling limits through the same details panel. Desktop/mobile interaction checks and visual inspection passed; [current scope](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md) and [verification](verification.md) supersede the dated counts below.

**22 November integration:** [MAP_CELLS_AND_TIME.md](MAP_CELLS_AND_TIME.md) documents the implemented S2/day migration. The source journeys below remain in CI alongside the new daily calendar/cell tests. [verification.md](verification.md) records the latest results.

The technology view now has a prominent **Explore technology spread** entry point. It starts writing at its earliest selected evidence date, opens a worldwide view of the researched places and hides unrelated overlays. Select another package and choose **Start at first selected evidence** to follow its own chronology. Previous/next evidence-date buttons remain above the timeline, including when mobile controls are hidden. They stop at the available evidence and support keyboard activation.

Markers accumulate as evidence, with hollow icons for date windows. Only cited connections are drawn; unrelated inventions are not automatically linked. Regional evidence and optional polity assumptions remain separate. Sparse evidence cannot support a complete global diffusion animation; blanks are research gaps, and the UI states that these are selected sources, not universally earliest dates or uniform adoption.

Usability fixes include a direct regional-download retry, technology-specific status text, quieter outlines for unknown chunks, a readable entry-button hover state, and panel spacing around the new navigation. Date buttons have a minimum 44px touch height.

## Behavioural coverage

See [the scenario table](tests/BEHAVIOURS.md). Domain tests cover writing chronology and independent inventions, iron/mathematics/algebra navigation, uncertainty windows and optional polity coverage. Playwright follows the visible UI from a fresh home page on 1440×1000 and 390×844 Chromium contexts: start, advance/rewind, inspect a map marker and citations, finish writing, copy/reopen a view link, switch packages, use keyboard navigation and inspect rendered map features. A separate scenario aborts the regional download, retries it and checks reversible inferred coverage with seed provenance.

## Results

- 75 Python tests and 34 Node tests passed.
- New desktop, phone-size and network-recovery journeys passed.
- Existing regional technology, main map, source-review, culture and religion-comparison browser suites passed.
- Desktop/mobile screenshots were inspected; traces and JSON scenario results are saved under ignored `test-results/`.
- The new Playwright journey is included in the GitHub verification workflow. This report records local results; a new remote CI run is not claimed.

The phone-size context runs on a desktop GPU, not physical iOS/Android hardware. The existing physical-device performance and scholarly border-review follow-ups remain open. No historical data, technology dates or inferred spread rules changed in this increment.
