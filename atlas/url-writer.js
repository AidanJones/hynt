/**
 * URL writes during continuous interaction.
 *
 * `history.replaceState` is a main-thread navigation API that browsers throttle.
 * The atlas used to call it once per year tick, so a three-second playback at
 * ten years a second produced thirty navigation calls and visibly janked the
 * timeline.
 *
 * The writer keeps one pending value and writes it at most once per interval.
 * Discrete actions -- a year typed into the box, a layer switched on, a shared
 * link -- call `write` and land immediately. Continuous ones -- playback, a
 * dragged slider -- call `schedule` and land about once a second, with a final
 * write when the reader stops.
 */
export function createUrlWriter(commit, {interval = 1000, setTimer = setTimeout, clearTimer = clearTimeout} = {}) {
  let handle = null;
  let pending = null;

  function land() {
    if (handle !== null) { clearTimer(handle); handle = null; }
    if (pending === null) return false;
    const value = pending;
    pending = null;
    commit(value);
    return true;
  }

  return {
    /** Discard a queued write when another navigation takes ownership. */
    cancel() {
      if (handle !== null) { clearTimer(handle); handle = null; }
      pending = null;
    },
    /** Write now, dropping anything that was waiting. */
    write(value) {
      if (handle !== null) { clearTimer(handle); handle = null; }
      pending = null;
      commit(value);
    },
    /** Write at most once per interval, keeping the most recent value. */
    schedule(value) {
      pending = value;
      if (handle === null) handle = setTimer(land, interval);
    },
    /** Write the waiting value now. Returns whether anything was written. */
    flush: land,
    get pending() { return pending !== null; },
    get scheduled() { return handle !== null; },
  };
}
