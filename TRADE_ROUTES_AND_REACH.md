# Trade-route history and default inferred reach

Implemented locally on 22 November 2026. The atlas opens with writing and **Inferred reach** selected. Trade networks for the selected date are also enabled on a fresh view. Explicit layer selections and `tc=evidence` links remain respected.

## Explore areas and their evidence

Green cells and small pins index observations. Other shading represents model assumptions: ochre polity coverage, teal nearby reach, purple relocation corridors and blue-violet trade-network reach. Clicking an area opens its seed evidence, sources, dating limits and modelling rule. Evidence buttons lead to the original observation; trade-network models also open the relevant route's history. Larger point controls remain available in evidence-only mode and on hover/focus.

**Inferred reach** combines these models. **Polity assumptions only** retains just the dated-polity model; **Evidence only** removes the hypothesis footprints. The chosen mode survives a copied view link and reload.

The current model contains 570 claims: 109 observations, 37 polity hypotheses, 407 regional records, 13 selected local-contact scenarios, one relocation connector, one paper trade-network scenario and two real-catchment experiments. No hypothesis creates additional seed evidence or recursively spreads to neighbours. See [implementation scope](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md) and [subsequent additions](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md).

## Current model assumptions

Nearby reach uses explicit technology/seed-specific contact rules in `technology-mechanisms.json`, with illustrative 10–30 km radii. Observations without a rule receive no automatic circle. These selected production, exchange, migration and administrative scenarios wait for the latest source date and retain only the seed's components. An imported object never implies local smelting. Distances are uncalibrated; the source supports the seed activity, not uniform nearby adoption. The separate USGS WBD pilot constrains paper-use contact using real catchment geometry and downstream links; it is not a calibrated travel or adoption model.

The Caxton model joins the documented Bruges and Westminster relocation endpoints with a hypothetical 20 km buffered connector. The source supports the relocation, not its itinerary or intermediate adoption. The corridor appears after the destination's date; no daily travel speed, arrival front or unrecorded workshop is invented. The Baghdad–Segovia intellectual relation receives no such corridor because it does not identify a traveller or physical itinerary. [Merton College's Caxton account](https://www.merton.ox.ac.uk/library-and-archives/exhibitions/caxtons-first-edition-of-canterbury-tales).

Paper use, with no inferred manufacture, has an explicitly curated possible-reach model on the eastern Silk Roads network, linked to the Chinese paper source and the network's institutional reference. This is a possible exchange channel over the source/route time envelope, not evidence that paper arrived at every intermediate place simultaneously. A trade route is never automatically associated with every technology. [UNESCO's network description](https://whc.unesco.org/en/list/1442/).

## Trade history controls

Use **Explore trade-route history** or enable **Trade routes through history**. **Selected date only** shows catalogue phases whose broad envelopes include that date. **All catalogue periods** permits historical comparison, with inactive phases muted; these routes are not simultaneous. Search by network, place or goods, filter land/sea/canal routes, browse all entries, and select one to jump to its display period. **Show all routes for this filter** clears the route focus. **Fit route overview** returns to a global overview.

| Catalogue entry | Selected display envelope |
| --- | --- |
| Phoenician Mediterranean connections | c. 900–300 BCE |
| Incense Route, selected Negev branch | c. 300 BCE–200 CE |
| Silk Roads, Chang'an–Tianshan | c. 200 BCE–1600 CE |
| Silk Roads, Zarafshan–Karakum | c. 200 BCE–1600 CE |
| Indian Ocean monsoon networks | Selected 1st–15th-century phases |
| Trans-Saharan gold/salt connections | Selected 7th–14th-century phase |
| Grand Canal, selected early connections | c. 600–1299 CE |
| Grand Canal, selected later spine | c. 1300–2026 CE |
| Hanseatic connections | Selected 13th–16th-century phase |
| Qhapaq Ñan | Selected 15th–early 16th-century imperial phase |
| Manila–Acapulco exchange | 1565–1815 envelope |
| Santa Fe Trail | 1821–1880 commercial phase |
| Suez Canal | Opening 1869 onward, with a coarse major-closure mask |
| Panama Canal | Commercial opening 15 August 1914 onward |

These **14 phases are a starting global catalogue**, not an inventory of every historical route. Some are selected scholarly periods rather than full lifespans. Each record states what its dates mean. Grand Canal phases are separated to avoid projecting its later northern spine into its early history. The Suez mask conservatively excludes 1967–1975 as whole years; shorter closures and changing capacity are not fully modelled. Modern entries stop at the atlas's fixed 2026 endpoint and are not live traffic reports.

Lines connect selected place vicinities and sea control points. They are original schematic geometry, not copied survey maps or reconstructed voyage tracks. Ocean connectors split at the date line. Every entry includes its citations, goods/exchanges, date note and geometry caveat. The source catalogue is `pipeline/curated/trade-routes.json`; its packaged output is `atlas/data/trade-routes.json`.

## Valleys and storage cells

Keep S2 cells as stable storage/query identifiers. Add river catchments, connected valley corridors, passes and trade routes as geographic model memberships. A drainage basin can contain several socially disconnected tributaries; membership alone does not establish contact or adoption. Sea routes and mountain passes also connect communities across basin boundaries. River geography changes over historical and deep time.

Nine pinned, real USGS WBD catchments are now used around the Philadelphia mill. A local S2 level-12 graph splits cells by basin; same-basin and adjacent documented downstream contacts can connect, while unrelated divides and missing links stop them. The scenario is limited to paper supply, with explicit cost parameters and current-hydrology caveats. See [data, provenance and graph details](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md). Normal builds are offline; `python -m pipeline.basins --fetch` caches a new candidate only. HydroBASINS was reviewed but not redistributed because its licence restricts stand-alone distribution. Welsh/global data, passes and calibration remain tracked by `hynt-dkm` and `hynt-hc7`.

## Build and verification

`python -m pipeline.trade_routes` validates and packages the catalogue. `python -m pipeline.spread` rebuilds it alongside technology hypotheses; the full/identity regional rebuild paths call the same builder. Hypothesis revision hashes cover technology evidence, route curation, grid contract, polity revision, explicit mechanism rules, pinned basin source/parameters and model code. Public shards retain byte counts and checksums.

`tests/inferred_reach_e2e.py` checks default areas, real map clicks, evidence drill-down, source links, route timing, exclusion of intellectual-only corridors and evidence-only persistence. `tests/trade_routes_e2e.py` checks catalogue search/history/type filters, actual route clicks, Suez closure, Panama's exact opening, date-line handling, copied state and the paper-to-route link on desktop/mobile. Unit tests cover geometry, chronology and source-specific model eligibility. See [verification.md](verification.md) for current results. Changes remain local and unpublished.

## Subsequent research pass

[Updated mechanisms, source scope and components](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md): removed unsupported regional-anchor circles; a documented supply-region envelope replaces the mill radius; reported Korea–Japan teaching is a dated connection without a physical corridor. The farmer-spread study is a comparison-only reference, not a universal rate. NRW WFD geography adds a Welsh iron-object pilot and current river context; [sensitivity results](TERRAIN_SENSITIVITY.md) retain uncertainty rather than claiming probabilities.

Shared-object links added on 9 December are catalogue relationships, not transmission routes. The Bakhshali dating review is research-only: neither bark ranges nor modelled phase boundaries activate a spread claim.
