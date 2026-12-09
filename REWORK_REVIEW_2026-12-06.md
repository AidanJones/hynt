# Review of the atlas rework — 6 December 2026

Compared `9de4118` with `8134a1c`: four intervening commits, 145 changed paths. The working tree was clean when the review began. This review adds notes and Beads follow-ups; it does not change application code or publish anything.

**Implementation follow-up:** all three findings below have now been fixed and have integration regressions. They remain here as the dated review record. The subsequent [H3 pilot](H3_PILOT_RESULTS.md) leaves the published S2 index intact.

## Assessment

The direction is sound. Keep the shared panel, layout, selection and polity-filter helpers; explicit pipeline validation that survives Python optimisation; shared input/geometry utilities; separation of validation from enrichment; stricter browser error capture; and computed report figures. The corrected docs distinguish source evidence, availability assumptions and incomplete historical coverage more clearly.

Compared all seven compressed spread packages against the original commit after removing only `recorded_revision`: all 114 claims are unchanged. The regenerated hashes do not conceal altered technology dates, footprints or provenance. This was a software review, not independent scholarly validation of the historical assumptions.

I would fix the following three reproducible regressions before calling the refactor finished.

## Findings

### P2 — An incoming link can be replaced by an old pending URL write

`atlas/app.js:512–513` calls `timeline.stop()` before reading the incoming hash. The new stop callback flushes the pending writer, which replaces that incoming hash with the previous playback state. In Chromium, navigating to `#y=1771&t=mathematics&l=technology` during playback at 119 CE left the app at 119 CE with writing selected.

Read/capture the incoming state before stopping, or explicitly discard the pending old URL write for external navigation. Add a browser regression that opens another hash while playback has a queued write. Bead: `hynt-2nm`.

### P2 — URL throttling does not cover daily playback or scrubbing

`atlas/timeline.js:45–47` labels every daily playback update as discrete. The slider input handler at line 81 calls `stop()` on each event; its new idle callback flushes the preceding scheduled write. With independent page loads, 2.2 seconds of annual playback caused 2 writes, daily playback caused 22, and 20 synchronous slider input events caused 19 immediate writes. The existing browser test exercises annual playback only.

Pass the continuous interaction type through `onDay`, and flush scrubbing on the interaction's actual end rather than every input event. Add daily and drag integration tests. Bead: `hynt-co0`.

### P2 — Expired hypotheses remain in the sidebar

`atlas/technology-regions.js:212–225` updates the reach geometry when its active set changes, but rebuilds the sidebar only when coverage rows change. Paper at 1600 → 1601 removes the expired Silk Roads hypothesis from the map source while leaving its sidebar button and a count of three possible-reach footprints; only two local footprints remain active. Source tile duplication was accounted for when inspecting the map features.

Refresh the list and counts when either the reach set or the coverage rows changes. The map's `setData` calls can remain independently cached. Add a route-expiry check that compares map geometry with sidebar contents. Bead: `hynt-ege`.

## Verification

- 260 Python tests and 127 Node tests passed.
- Ruff, ESLint and the CSS formatting check passed. The JS tools were invoked through their installed Node entry points because `npm` was not on this shell's PATH.
- First full browser run: 14/19 passed. Deep-time, events and inferred-reach checks timed out; subyear and URL-write checks reported local connection refusals. A separate deep-time diagnostic run passed. All five checks then passed on serial retry against a temporary server with a larger socket backlog (128). Thus all 19 scripts passed across the initial run and retries, rather than in one clean run. This points to local transport/contention sensitivity; it does not excuse the three separately reproduced regressions.
- The three findings above have direct, independent browser reproductions, separate from those suite failures. Diagnostics are under ignored `test-results/`.
- The full data pipeline was not rebuilt during this review. Published shard consistency is covered by tests and the direct claim comparison above.

See [the H3 assessment](H3_ASSESSMENT.md) for the next architectural experiment. No S2/H3 migration has been made. Temporary review servers are stopped after verification.
