# Atlas follow-ups

- [ ] **Extend regional technology coverage through historical periods.** The modern maths/writing assumptions and regional claim infrastructure are implemented; add independently sourced regional milestones without backdating the modern benchmark. Bead `hynt-yyx` remains in progress. See [implemented scope](REGIONAL_TECHNOLOGY_COVERAGE.md).
- [ ] **Add technology-specific spread mechanisms and component controls.** Track migration, exchange, translation and workshop relocation separately; distinguish imported iron from smelting. Beads `hynt-oey` and `hynt-dnb`; [review](TECHNOLOGY_MAP_REVIEW.md).

- [ ] **Add terrain-aware valley/river connectivity.** Retain S2 storage cells, review catchment data and licences, and model barriers, passes and overlapping memberships. The current 100 km reach model is explicitly distance-based. Tracked in Beads as `hynt-v3g`; [model direction](TRADE_ROUTES_AND_REACH.md).

The S2 grid and sparse subyear prototype have been implemented and integrated. See [MAP_CELLS_AND_TIME.md](MAP_CELLS_AND_TIME.md); the checked items below retain the original task scope.

- [x] **Pilot hierarchical map cells.** Compare the current 5° grid with S2 levels 6–9 using real evidence and polity boundaries, including coasts, islands, the antimeridian and uncertainty. Measure memberships, transfer size and phone rendering before selecting a grid. Tracked in Beads as `hynt-yk1`; [design and measurements](SPREAD_STORAGE_DESIGN.md).
- [x] **Prototype sparse subyear claims.** Preserve original calendars and precision, distinguish uncertainty from validity, and store dated changes/shared cell sets rather than daily snapshots. Test BCE/CE conversion, revision/provenance, inferred coverage and existing links before migrating the viewer. Tracked in Beads as `hynt-3ed`; [proposed schema](SPREAD_STORAGE_DESIGN.md).

- [ ] **Run the check on a physical phone or tablet.** Open [the device check](https://aidanjones.github.io/hynt/device-check.html), enter the device model and browser, keep the tab visible while it runs, then paste the exported JSON into this chat. Ideally collect both iOS and Android reports. Tracked in Beads as `hynt-device-performance`; awaiting physical-device evidence.
- [ ] **Review unresolved historical borders and polity continuity.** Investigate the remaining ambiguous identities and sampled spatial overlaps against historical scholarship, including Roman, Mongol and British aggregate/component interpretations. Record cited decisions without inferring control from overlap alone. Tracked in Beads as `hynt-border-review`; the reference-led correction pass is already complete.
