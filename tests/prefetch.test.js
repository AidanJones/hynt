import test from 'node:test';
import assert from 'node:assert/strict';
import {nextChunkToPrefetch} from '../atlas/layers.js';

// The chunk list the shipped manifest describes, as spans only.
const CHUNKS = [
  {from: -3400, to: -3000}, {from: -3000, to: -2500}, {from: -2500, to: -2000},
  {from: -2000, to: -1500}, {from: -1500, to: -1000}, {from: -1000, to: -500},
  {from: -500, to: 1}, {from: 1, to: 500}, {from: 500, to: 1000},
  {from: 1000, to: 1500}, {from: 1500, to: 1600}, {from: 1600, to: 1700},
  {from: 1700, to: 1800}, {from: 1800, to: 1900}, {from: 1900, to: 1950},
  {from: 1950, to: 2000}, {from: 2000, to: 2027},
];

test('the next chunk is prefetched well before the boundary', () => {
  const next = nextChunkToPrefetch(CHUNKS, 1750);
  assert.equal(next.from, 1800);
  assert.equal(next.to, 1900);
});

test('the old twenty-year rule would have waited far too long', () => {
  // 1750 is fifty years from the boundary, and a hundred-year chunk is
  // 2.4 MB compressed: the download has to start long before the last
  // twenty years of the previous chunk.
  const chunk = CHUNKS.find(c => c.from <= 1750 && 1750 < c.to);
  assert.ok(chunk.to - 1750 >= 20, 'the old rule would not have started the download yet');
  assert.ok(nextChunkToPrefetch(CHUNKS, 1750), 'the new rule starts it now');
});

test('the next chunk is still prefetched right at the boundary', () => {
  const next = nextChunkToPrefetch(CHUNKS, 1899);
  assert.equal(next.from, 1900);
  assert.equal(next.to, 1950);
});

test('a short chunk is prefetched only when it is close', () => {
  // The last chunk spans 27 years, so the one before it is prefetched in the
  // 27 years before 2000, not from 1950.
  assert.equal(nextChunkToPrefetch(CHUNKS, 1960), null);
  assert.equal(nextChunkToPrefetch(CHUNKS, 1980).from, 2000);
});

test('the last chunk has nothing to prefetch', () => {
  assert.equal(nextChunkToPrefetch(CHUNKS, 2020), null);
});

test('a year with no chunk has nothing to prefetch', () => {
  assert.equal(nextChunkToPrefetch(CHUNKS, 3000), null);
});

test('a year before the first chunk has nothing to prefetch', () => {
  assert.equal(nextChunkToPrefetch(CHUNKS, -4000), null);
});
