# Technology exploration behaviours

Default inferred-map and trade-history journeys are in `inferred_reach_e2e.py` and `trade_routes_e2e.py`. They verify area/line clicks, source drill-down, model timing, intellectual-link exclusions, history/type/search filters, canal dates and persistence. Evidence-only mode is an explicit saved choice.

The migrated S2/day system adds `python tests/subyear_spread_e2e.py URL`. It checks Julian/Gregorian conversion, daily Hastings visibility, BCE/CE stepping, source precision, real S2 rendering and failed claim-shard recovery on desktop/mobile. Geometry/source precision and storage contracts are documented in [MAP_CELLS_AND_TIME.md](../MAP_CELLS_AND_TIME.md). The year-overview journeys below retain their original behaviour.

Automated domain scenarios: `node --test tests/technology-behavior.test.js`.
Real-browser journeys: `python tests/technology_journey_e2e.py http://127.0.0.1:8001`.
Serve `atlas/` over HTTP first. The browser suite runs desktop and phone-size Chromium contexts, saves screenshots and Playwright traces under ignored `test-results/`, and is included in CI.

| Given | When | Expected behaviour |
| --- | --- | --- |
| A new reader on the home map | Choose **Explore technology spread** | Writing opens at 3200 BCE with two selected sources; dated navigation is visible and unrelated overlays are hidden. |
| Writing at its first selected evidence date | Advance, then go back | Harappan evidence appears at 2600 BCE and disappears when returning to 3200 BCE. Later evidence never leaks backwards. |
| An approximate dating window | Move through and beyond it | Hollow markers distinguish uncertainty; coverage inference waits for the latest endpoint. |
| Independent writing traditions | Follow the evidence across the world | Chinese evidence appears without an invented Uruk-to-China transfer line. |
| A visible evidence marker | Select it | Details explain what is evidenced, show source links, and distinguish an attestation from uniform or continuous adoption. |
| A selected year, package and coverage mode | Copy the view link and reopen it | The same year, package and coverage mode return. |
| Ironworking, mathematics or algebra selected | Start at first selected evidence | Each package uses its own chronology; algebra steps from 628 to 820 to 1145 CE. |
| The first or last evidence date | Try to step beyond the available evidence | The corresponding button is disabled. Keyboard activation works for enabled buttons. |
| Regional data fails to download | Choose **Retry regional evidence** | Markers remain available and regional data recovers without changing selectors. |
| Direct evidence coverage | Enable polity assumptions, inspect a modelled chunk, then turn assumptions off | Modelled coverage is identified with its seed and provenance; it disappears when returning to evidence-only mode. |
| A phone-size viewport | Start and step through a journey | Controls can be hidden; date buttons remain visible, at least 44px high, with no horizontal overflow. |

These tests validate application behaviour and the current curated selection. They do not establish globally earliest invention dates, complete diffusion paths, the historical accuracy of each polygon, or physical-phone performance. Those limits remain visible in the atlas and in the existing follow-up tasks.
