/**
 * Where the map has to leave room, and where the layout changes shape.
 *
 * The stylesheet switches to the phone layout at `max-width:650px`, so the
 * JavaScript has to agree with it exactly: 650 and below is the phone
 * layout, anything wider is the desktop layout. The breakpoint used to be
 * written out as a literal `innerWidth > 650` at sixteen call sites, and
 * each of them carried its own padding numbers, so moving the details panel
 * meant editing sixteen magic numbers.
 */

/** The last viewport width that still gets the phone layout. */
export const DESKTOP_BREAKPOINT = 650;

/** The width the browser is showing right now. */
export function viewportWidth() {
  return typeof globalThis.innerWidth === 'number' ? globalThis.innerWidth : DESKTOP_BREAKPOINT;
}

/** Is the viewport wide enough for the desktop layout? */
export function isDesktop(width = viewportWidth()) {
  return width > DESKTOP_BREAKPOINT;
}

/**
 * The padding presets, named after what they are for rather than after the
 * numbers they happen to hold today.
 *
 * A preset is either a plain object of sides or a single number for every
 * side. A preset whose bottom follows the timeline carries a `timelineGap`:
 * the timeline's own height is added to it. `openRight` is the right-hand
 * inset to use when the details panel is open.
 */
const PRESETS = {
  standard: {desktop: {left: 320, right: 80, top: 130, bottom: 250}, mobile: {left: 30, right: 30, top: 150, bottom: 260}},
  details: {desktop: {left: 320, right: 340, top: 130, bottom: 250}, mobile: {left: 30, right: 30, top: 150, bottom: 260}},
  wide: {desktop: {left: 320, right: 70, top: 130, bottom: 250}, mobile: 35},
  britain: {desktop: {left: 320, right: 100, top: 130, bottom: 250}, mobile: {left: 30, right: 30, top: 200, bottom: 260}},
  cell: {desktop: {left: 330, right: 350, top: 120, bottom: 250}, mobile: 45},
  timeline: {desktop: {left: 320, right: 80, top: 130, bottom: 0, timelineGap: 50}, mobile: {left: 25, right: 25, top: 150, bottom: 0, timelineGap: 55}},
  trade: {desktop: {left: 320, right: 340, top: 130, bottom: 0, timelineGap: 50}, mobile: {left: 25, right: 25, top: 150, bottom: 0, timelineGap: 55}},
  coverage: {desktop: {left: 330, right: 30, top: 110, bottom: 0, timelineGap: 25}, mobile: {left: 20, right: 20, top: 150, bottom: 0, timelineGap: 25}},
  evidence: {desktop: {left: 330, right: 80, top: 140, bottom: 0, timelineGap: 50}, mobile: {left: 25, right: 25, top: 150, bottom: 0, timelineGap: 55}},
  fit: {desktop: {left: 330, right: 80, top: 145, bottom: 0, timelineGap: 50, openRight: 350}, mobile: {left: 35, right: 35, top: 150, bottom: 0, timelineGap: 55}},
  inspection: {desktop: {left: 330, right: 50, top: 150, bottom: 0, timelineGap: 95}, mobile: {left: 25, right: 25, top: 150, bottom: 0, timelineGap: 100}},
};

/**
 * The padding to fit a map view with, for the layout the viewport is in.
 *
 * @param {string} preset  one of the named presets above
 * @param {object} options `width` (defaults to the window), `timelineHeight`
 *                       and `detailsOpen`
 */
export function mapPadding(preset = 'standard', {width = viewportWidth(), timelineHeight = 0, detailsOpen = false} = {}) {
  const table = PRESETS[preset];
  if (!table) throw new Error(`Unknown map padding preset: ${preset}`);
  const chosen = isDesktop(width) ? table.desktop : table.mobile;
  if (typeof chosen === 'number') return chosen;
  const padding = {left: chosen.left, right: chosen.right, top: chosen.top, bottom: chosen.bottom};
  if (chosen.timelineGap !== undefined) padding.bottom = timelineHeight + chosen.timelineGap;
  if (detailsOpen && chosen.openRight !== undefined) padding.right = chosen.openRight;
  return padding;
}

/**
 * The captions that explain what the colours on the map mean.
 *
 * The caption was a four-branch nested ternary rebuilt on every tick, even
 * though it only changes when the layer state does.
 */
export const CAPTIONS = {
  tradeHistory: 'All catalogue periods together; muted routes are inactive at this date. Paths are schematic. Click a line for its history and sources.',
  technologyModel: 'Green: evidence. Blue: regional assumptions. Hatched: inferred access, including spread that evolves with time. Click for sources and assumptions; shading does not mean uniform farming or production.',
  trade: 'Dashed trade lines connect selected places schematically. Catalogue gaps and broad date windows remain; click a line for its history.',
  default: 'Uncoloured land = no data in this layer. Boundaries are approximate. Confidence is not assessed.',
};

/** The caption for the current layer state. */
export function mapCaption(state = {}) {
  if(state.technology&&state.technologyInspection)return 'Local contact scenario · present-day terrain. Zoom does not improve historical precision. Click for evidence and assumptions.';
  if (state.trade && state.tradeMode === 'history') return CAPTIONS.tradeHistory;
  if (state.technology && state.technologyMode === 'active') return 'Documented activity. Blue: reporting areas, not farm or factory locations. Grey crossed markers: named activity ceased. Blank or expired reports mean unknown activity.';
  if (state.technology && state.technologyCoverage === 'model') return CAPTIONS.technologyModel;
  if (state.trade) return CAPTIONS.trade;
  return CAPTIONS.default;
}

