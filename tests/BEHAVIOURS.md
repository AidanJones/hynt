# Technology exploration behaviours

`test_diffusion.py` checks connected land paths, blocked/disconnected targets,
maximum path cost, source dating windows, source/capability preservation,
coastal fragments, crop introduction guards and BCE/CE day arithmetic.
`diffusion.test.js` checks computed arrival boundaries for every technology
package and excludes scenarios from evidence-only, polity-only and documented
activity views. Imported objects and other species cannot gain manufacturing
or husbandry capabilities through the model. `diffusion_e2e.py` follows actual
shaded cells into source citations across all seven packages on desktop and
phone-sized viewports, using model-derived dates rather than a fixed year.

`historical-farming.test.js` checks that sourced regional potato/chicken adoption
appears before 1961, waits for each regional scenario date, spans multiple cells,
and remains separate from direct observations, other species and documented activity.
`historical_farming_e2e.py` clicks actual shaded areas for Ireland in 1700,
Highland Scotland in 1775, southwest China in 1800 and southern Britain in 300 BCE
on desktop and phone-sized viewports, checking assumptions and source links.
The same script also checks actual 1746 shading and source panels in mainland
Spain, southeast China, German-speaking Europe and the Peruvian Andes.
The 1746 unit scenario checks earlier garden/circulation phases without
backdating the later northern-European staple or southwest-China adoption phases.

`institutional_history_e2e.py` now also checks Tāmihana's year-level writing record and the exact source-day gates for Ōtaki teacher testimony, Maketū's teacher account and later Ōtaki assessment on desktop/mobile. It verifies source links, account/proficiency caveats and exclusion from the geometry component. `test_school_access.py` checks independent subjects, no school-opening backdating, bounded vicinity geometry, and unchanged national policy dates.

`test_radiocarbon_check.py` verifies calendar-year alignment, missing-support mass, malformed external probabilities, optional-software/version/source drift and committed-result provenance. It checks both wide-cutoff density agreement and the documented native HPD boundary difference. These ordinary-CI tests require no IOSACal installation. The separate optional research command executes the installed, pinned external implementation; [method and results](../INDEPENDENT_CALIBRATION_CHECK.md).

The production/provenance browser journey also opens the IntCal20 comparison on desktop/mobile, checks four separate D10 ranges and probability shares, and confirms the map year remains unchanged. `test_radiocarbon.py` uses analytic/synthetic distributions to verify combined uncertainty, separated modes, threshold ties, boundary rejection and no civil year zero, plus malformed provenance and interval-set failures. Node checks ensure a comparison cannot introduce an earlier evidence date or change journey navigation. [Model and limits](../CALIBRATION_COMPARISON.md).

`production_provenance_e2e.py` checks Tieshenggou production and source links, Akhsiket versus ore-smelting, the revised Merv interpretation, Dresden Codex links across maths/paper/writing, and separate directly dated maize specimens on desktop/mobile. It follows evidence dates, reads raw AMS and published calibrated bounds, and confirms that the cultivation filter excludes maize-presence-only records. `test_evidence_provenance.py` rejects unsupported dating fields, unknown sources, missing provenance, invalid measurements, mismatched calendar ranges and day-level sharpening.

The object/process journey also follows Jikji from metal-type printing to paper use and Chinese written text, checks that incompatible component filters reset, verifies the BnF catalogue link and distinguishes Coalbrookdale cast-iron production from the Xinzheng cast specimen on desktop/mobile. The offline arrival-validation tests check held-out-date independence, a spatial buffer across block boundaries, duplicate-coordinate grouping, explicit exclusions and source-row provenance. These tests do not validate true arrival times or calibrate the map's terrain rules; see [the benchmark](../ARRIVAL_VALIDATION.md).

`institutional_history_e2e.py` checks French policy activation on the two document dates, source/implementation caveats and Māori teaching/learner evidence before 1878 on desktop/mobile. Unit checks reproduce the historical outline and test excluded territories, source hashes, missing/inactive/empty scopes, independent capabilities and the contact model's latest-day rule. The writing journey reloads its copied link and compares the selected year while allowing the research catalogue to grow.

`technology_context_e2e.py` follows the same scroll across printing, paper and writing on desktop/mobile, checks manufacture exclusions and metal-process filtering, opens the Maya calendar evidence and reads the research-only Bakhshālī comparison without changing the map date. `test_technology_context.py` rejects dangling object/source links, duplicate package members, mismatched year/day envelopes and mapped research reviews; it checks contextual regional dates and material-versus-writing roles.

`local_inspection_e2e.py` checks both catchment pilots on desktop/mobile: fitting above overview zoom, hiding coarse fills, real footprint-to-evidence clicks, shared-link reload, safe exit and unavailable-claim recovery. `test_modern_regions.py` checks New Zealand's exact commencement and excluded dependencies, arithmetic component limits, and Mexican workshop dates without polity-wide manufacture.

`followup_research_e2e.py` adds desktop/mobile journeys for the NRW Welsh catchment, real river context and attribution, the exact 1912 steel date, steel versus smelting, woodblock versus movable type, scoped institutional coverage before the global benchmark, and comparison-only mechanism research. The archaeology/production and current-terrain limits are documented in [the six follow-up passes](../TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md).

The default journey now includes dated regional milestones. Choose **Evidence dates only** for the observation chronology below. `technology_components_e2e.py` adds desktop/mobile journeys for component-specific source/region/reach filtering, copied component state, regional navigation, and the 1690 catchment pilot's source drill-down. Iron objects never establish smelting; paper supply never establishes manufacture. `test_basins.py` checks pinned real geometry, downstream direction, closed/missing links, partial-cell fractions, bounded costs and seed containment.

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

### Date-line cameras

`camera.test.js` checks target-policy ordering, responsive world wrapping and canonical longitudes. `institutional_history_e2e.py` verifies source-day-gated Māori teaching/inspection records and capabilities, direct New Zealand cameras, selected-record centring, panning through 180°, share/reload and the wide overview on desktop/mobile.

### Help, legends and keyboard access

`help_e2e.py` verifies Help and Map key at 1440, 390 and 320 pixel widths: reachable header buttons, named native dialogs, focus containment and return, Escape and close buttons, scrolling without overflow, a visible close button at the bottom, the `?` shortcut without intercepting typing, unchanged shared-view state, paused playback, quick-start controls and continued access to About & sources. The map key pairs every visual sample with a text explanation and distinguishes coverage hypotheses from observations. It is registered in the shared browser suite.

### Crops, livestock and dated activity

`crop_activity_e2e.py` follows potato and chicken components, checks grouped species controls and example buttons, clicks the actual rendered India reporting area, opens its source, crosses the annual-report endpoint, reloads a shared activity view, and crosses the last documented Port Talbot legacy-route day on desktop/mobile. A sourced closure remains a grey crossed marker; expired crop statistics do not become closure markers. Separate UK output still exists in the 2025 country report. The browser test pans targets into the unobscured phone map area before clicking.

`test_activity.py` and `activity.test.js` check half-open cessation dates, unknown activity on archaeological windows, no inferred daily operation from annual snapshots, species and manufacturing separation, lossless phase compaction, missing/zero-year gaps, retained history, country scope omissions, compressed hydration and checksum refusal. A La Gomera source point outside the coarse land mask keeps its coordinates and has an empty cell target, never an invented mainland location.

The activity browser journey also selects a New Zealand cell from a world overview, checking that the regional-list camera uses the same date-line policy as direct evidence selection. Switching from an activity view to mathematics keeps the modern-availability action reachable and changes explicitly to the separate cumulative availability view.
