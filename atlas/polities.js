/**
 * How many polities are on the map right now.
 *
 * The count used to be a filter over every feature in the loaded era, followed
 * by a second pass to collect the distinct entities, and it ran again on every
 * year tick. This is the same rule in one pass, with no intermediate array.
 */

function isActive(properties, year, allowed, confidence) {
  if (properties.from > year || year >= properties.to) return false;
  if (allowed && !allowed.has(properties.id)) return false;
  if (confidence !== 'all' && properties.confidence !== confidence) return false;
  return true;
}

/**
 * Count the distinct polities alive in `year`.
 *
 * @param {Array<{properties:object}>} features the era's features
 * @param {number} year the civil year on screen
 * @param {Set<string>|null} allowed the feature ids inside the spatial window,
 *   or null when no window is applied
 * @param {string} confidence 'all' or the one confidence value to keep
 * @returns {number} distinct polities
 */
export function activePolityCount(features, year, allowed = null, confidence = 'all') {
  if (!features || !features.length) return 0;
  const entities = new Set();
  for (const feature of features) {
    if (!isActive(feature.properties, year, allowed, confidence)) continue;
    entities.add(feature.properties.entity);
  }
  return entities.size;
}

/** Is this polity on the map in this year? */
export function isEntityActive(features, year, entity, allowed = null, confidence = 'all') {
  if (!features) return false;
  for (const feature of features) {
    if (feature.properties.entity !== entity) continue;
    if (isActive(feature.properties, year, allowed, confidence)) return true;
  }
  return false;
}

/** The shape for a selected id, while it is alive and on the map. */
export function findActiveFeature(features, year, id, allowed = null, confidence = 'all') {
  if (!features) return null;
  for (const feature of features) {
    if (feature.properties.id !== id) continue;
    if (isActive(feature.properties, year, allowed, confidence)) return feature;
  }
  return null;
}
