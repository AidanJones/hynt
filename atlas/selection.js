/**
 * Which layers can hold a selection, and the two questions the app asks
 * about them.
 *
 * The old code cleared "every other selection" by hand at fifteen call
 * sites, so a new layer had to be added in fifteen places and forgetting one
 * left a stale detail panel behind instead of an error. The registry below
 * is the single list.
 */

/** Every layer that can hold a selection, in the order they are cleared. */
export const SELECTABLE_LAYERS = ['trade', 'cultures', 'religion', 'events', 'technologyRegions'];

/**
 * Clear the selection held by every layer in the registry.
 *
 * `keep` names the layer that is about to take the selection, so it is left
 * alone. Layers that have not loaded yet are skipped rather than throwing.
 *
 * @returns {string[]} the names of the layers that were actually cleared
 */
export function clearSelections(layers, {keep = []} = {}) {
  const cleared = [];
  for (const name of SELECTABLE_LAYERS) {
    if (keep.includes(name)) continue;
    const layer = layers?.[name];
    if (!layer || typeof layer.clear !== 'function') continue;
    layer.clear();
    cleared.push(name);
  }
  return cleared;
}

/**
 * Is anything open in the detail panel?
 *
 * The nine conditions this replaces were written out twice, and a layer added
 * later would have been forgotten in both places.
 */
export function hasOpenDetails({
  selectedID = '',
  selectedTechnology = null,
  selectedTechnologyReview = null,
  selectedBritish = null,
  selectedMigration = null,
  trade = null,
  cultures = null,
  religion = null,
  events = null,
  technologyRegions = null,
} = {}) {
  if (selectedID || selectedTechnology || selectedTechnologyReview || selectedBritish || selectedMigration) return true;
  if (trade?.selected) return true;
  if (cultures?.selected) return true;
  if (religion?.selected) return true;
  if (events?.selected) return true;
  if (technologyRegions?.selected || technologyRegions?.selectedReach) return true;
  return false;
}
