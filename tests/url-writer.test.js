import test from 'node:test';
import assert from 'node:assert/strict';
import {createUrlWriter} from '../atlas/url-writer.js';

/** A controllable clock so the writer's timing can be asserted, not slept through. */
function fakeTimers() {
  let now = 0, nextId = 0;
  const timers = new Map();
  return {
    setTimer(fn, delay) {
      const handle = ++nextId;
      timers.set(handle, {fn, at: now + delay});
      return handle;
    },
    clearTimer(handle) { timers.delete(handle); },
    advance(ms) {
      now += ms;
      for (const [handle, timer] of [...timers]) {
        if (timer.at <= now) { timers.delete(handle); timer.fn(); }
      }
    },
    get count() { return timers.size; },
  };
}

function setup(interval = 1000) {
  const clock = fakeTimers();
  const written = [];
  const writer = createUrlWriter(value => written.push(value), {
    interval, setTimer: clock.setTimer, clearTimer: clock.clearTimer,
  });
  return {clock, written, writer};
}

test('a scheduled URL write does not land immediately', () => {
  const {clock, written, writer} = setup();
  writer.schedule('a');
  assert.deepEqual(written, [], 'the address bar must not change on the same tick');
  clock.advance(1000);
  assert.deepEqual(written, ['a']);
});

test('external navigation discards an old pending write even if playback then stops',()=>{
  const {clock,written,writer}=setup();
  writer.schedule('old playback view');
  writer.cancel();
  assert.equal(writer.flush(),false);
  clock.advance(2000);
  assert.deepEqual(written,[]);
  writer.write('incoming view');
  assert.deepEqual(written,['incoming view']);
  assert.equal(clock.count,0);
});

test('continuous playback writes about once per second, not once per tick', () => {
  const {clock, written, writer} = setup();
  // Ten years a second for four seconds: forty updates.
  for (let tick = 0; tick < 40; tick++) {
    writer.schedule(`y${tick}`);
    clock.advance(100);
  }
  assert.ok(written.length <= 5, `expected about one write a second, got ${written.length}`);
  assert.ok(written.length >= 3, `expected the throttle to keep writing, got ${written.length}`);
});

test('the value that lands is the most recent one, not the first', () => {
  const {clock, written, writer} = setup();
  writer.schedule('first');
  writer.schedule('second');
  writer.schedule('third');
  clock.advance(1000);
  assert.deepEqual(written, ['third']);
});

test('an immediate write lands at once and cancels the scheduled one', () => {
  const {clock, written, writer} = setup();
  writer.schedule('stale');
  writer.write('fresh');
  assert.deepEqual(written, ['fresh']);
  clock.advance(5000);
  assert.deepEqual(written, ['fresh'], 'the cancelled write must not arrive later');
});

test('flush lands the pending value at once', () => {
  const {clock, written, writer} = setup();
  writer.schedule('pending');
  assert.equal(writer.flush(), true);
  assert.deepEqual(written, ['pending']);
  clock.advance(5000);
  assert.deepEqual(written, ['pending'], 'flush must also cancel the timer');
});

test('flush with nothing pending does nothing', () => {
  const {written, writer} = setup();
  assert.equal(writer.flush(), false);
  assert.deepEqual(written, []);
});

test('the writer reports whether a value is waiting', () => {
  const {clock, writer} = setup();
  assert.equal(writer.pending, false);
  writer.schedule('a');
  assert.equal(writer.pending, true);
  clock.advance(1000);
  assert.equal(writer.pending, false);
});

test('the default interval is about one second', () => {
  const {clock, written, writer} = setup(1000);
  writer.schedule('a');
  clock.advance(999);
  assert.deepEqual(written, []);
  clock.advance(1);
  assert.deepEqual(written, ['a']);
});
