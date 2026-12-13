// Allow local views across the date line without repeating the wide overview.
export function renderWorldCopies(zoom, width) {
  return 512 * 2 ** zoom >= width;
}

export function wrapLongitude(longitude) {
  return ((longitude + 180) % 360 + 360) % 360 - 180;
}

const controllers = new WeakMap();
export function cameraControls(map) {
  if (controllers.has(map)) return controllers.get(map);
  const prepare = zoom => map.setRenderWorldCopies(renderWorldCopies(zoom, map.getContainer().clientWidth));
  const controls = {};
  for (const method of ['jumpTo', 'flyTo', 'fitBounds']) {
    controls[method] = (...args) => {
      const target = method === 'fitBounds' ? map.cameraForBounds(...args) : args[0];
      prepare(target?.zoom ?? map.getZoom());
      return map[method](...args);
    };
  }
  map.on('zoomend', () => prepare(map.getZoom()));
  map.on('resize', () => prepare(map.getZoom()));
  controllers.set(map, controls);
  return controls;
}
