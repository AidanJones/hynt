import test from 'node:test';
import assert from 'node:assert/strict';
import {SpreadStore, intersects, loadCompressed, materialize} from '../atlas/spread-store.js';

async function gzip(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new CompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

async function sha256(bytes) {
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(digest)].map(x => x.toString(16).padStart(2, '0')).join('');
}

function stubFetch(response, seen = []) {
  const previous = globalThis.fetch;
  globalThis.fetch = async url => {
    seen.push(String(url));
    return response;
  };
  return () => { globalThis.fetch = previous; };
}

function responseOf(bytes, {ok = true} = {}) {
  return {ok, arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)};
}

test('two boxes overlap when they share an edge or a corner', () => {
  assert.equal(intersects([-10, -10, 10, 10], [-5, -5, 5, 5]), true);
  assert.equal(intersects([-10, -10, 10, 10], [0, 0, 0, 0]), true);
  assert.equal(intersects([-10, -10, 10, 10], [-10, -10, -10, -10]), true);
});

test('two boxes do not overlap when they are apart on either axis', () => {
  assert.equal(intersects([-10, -10, 10, 10], [20, 0, 30, 5]), false);
  assert.equal(intersects([-10, -10, 10, 10], [0, 20, 5, 30]), false);
});

test('a failed response says which part could not be loaded', async () => {
  const restore = stubFetch(responseOf(new Uint8Array(), {ok: false}));
  try {
    await assert.rejects(loadCompressed({url: 'data/part.json.gz', bytes: 0, sha256: 'x'}), /Could not load data\/part\.json\.gz/);
  } finally {
    restore();
  }
});

test('a download of the wrong length is refused', async () => {
  const bytes = await gzip(new TextEncoder().encode('{"a":1}'));
  const restore = stubFetch(responseOf(bytes));
  try {
    await assert.rejects(loadCompressed({url: 'p', bytes: bytes.byteLength + 1, sha256: await sha256(bytes)}),
      /Incomplete map-cell download/);
  } finally {
    restore();
  }
});

test('a download whose checksum does not match is refused', async () => {
  const bytes = await gzip(new TextEncoder().encode('{"a":1}'));
  const restore = stubFetch(responseOf(bytes));
  try {
    await assert.rejects(loadCompressed({url: 'p', bytes: bytes.byteLength, sha256: '0'.repeat(64)}),
      /Map-cell checksum mismatch/);
  } finally {
    restore();
  }
});

test('a verified download is decompressed and parsed', async () => {
  const bytes = await gzip(new TextEncoder().encode('{"a":1}'));
  const seen = [];
  const restore = stubFetch(responseOf(bytes), seen);
  try {
    const result = await loadCompressed({url: 'data/part.json.gz', bytes: bytes.byteLength, sha256: await sha256(bytes)});
    assert.deepEqual(result, {a: 1});
    assert.equal(seen.length, 1);
    assert.match(seen[0], /^data\/part\.json\.gz\?v=[0-9a-f]{12}$/,
      'the request should carry the cache-busting revision');
  } finally {
    restore();
  }
});

const INDEX = {grid: {version: 's2-v1'}, polity_revision: 'abc'};

function claim(extra) {
  return {id: 'c', technology: 'writing', evidence: 'e', basis: 'direct', ...extra};
}

test('materialize sorts the claims by what they claim', () => {
  const result = materialize(
    INDEX,
    [{id: 'cell-1'}],
    [{id: 'cell-1', geometry: {type: 'Point', coordinates: [0, 0]}}],
    {
      claims: [
        claim({id: 'direct', basis: 'direct', target: 'set-a'}),
        claim({id: 'polity', basis: 'polity assumption', target: 'set-b', index_year: 1200}),
        claim({id: 'regional', basis: 'regional assumption', target: 'set-c', coverage_id: 'cov-1'}),
        claim({id: 'reach', basis: 'local reach scenario'}),
      ],
      cell_sets: {'set-a': ['cell-1'], 'set-b': ['cell-1'], 'set-c': ['cell-1']},
    });
  assert.deepEqual(result.direct.map(d => d.cell), ['cell-1']);
  assert.equal(result.direct[0].attestation, 'e');
  assert.equal(result.inferred.length, 1);
  assert.equal(result.inferred[0].year, 1200);
  assert.deepEqual(result.inferred[0].cells, ['cell-1']);
  assert.equal(result.regional.length, 1);
  assert.equal(result.regional[0].coverage_id, 'cov-1');
  assert.equal(result.reach.length, 1);
  assert.equal(result.reach[0].id, 'reach');
});

test('materialize builds a feature collection for the cells', () => {
  const result = materialize(INDEX, [{id: 'cell-1'}, {id: 'cell-2'}],
    [{id: 'cell-1', geometry: {type: 'Point', coordinates: [0, 0]}}],
    {claims: [], cell_sets: {}});
  assert.equal(result.cells.type, 'FeatureCollection');
  assert.equal(result.cells.features.length, 2);
  assert.equal(result.cells.features[0].id, 'cell-1');
  assert.deepEqual(result.cells.features[0].geometry, {type: 'Point', coordinates: [0, 0]});
  assert.equal(result.cells.features[1].geometry, null, 'a cell with no geometry stays null');
});

test('materialize carries the grid and the revision it was built from', () => {
  const result = materialize(INDEX, [], [], {claims: [], cell_sets: {}});
  assert.deepEqual(result.grid, {version: 's2-v1'});
  assert.equal(result.polity_revision, 'abc');
});

const STORE_INDEX = {
  grid: {
    index: {url: 'data/map-cells/index.json.gz'},
    cell_sets: {url: 'data/spread/cell-sets.json.gz'},
    partitions: [
      {id: 'aa', url: 'data/map-cells/aa.json.gz', bounds: [-45, -23, -39, -16]},
      {id: 'bb', url: 'data/map-cells/bb.json.gz', bounds: [100, 0, 150, 60]},
    ],
  },
  cell_sets: {url: 'data/spread/cell-sets.json.gz'},
  packages: [{id: 'writing', url: 'data/spread/writing.json.gz'}],
};

class FakeStore extends SpreadStore {
  constructor(index) {
    super(index);
    this.loaded = [];
  }
  load(part) {
    this.loaded.push(part.url);
    if (part.url === 'data/map-cells/index.json.gz') return Promise.resolve([{id: 'cell-1'}]);
    if (part.url === 'data/spread/cell-sets.json.gz') return Promise.resolve({});
    if (part.url === 'data/spread/writing.json.gz') return Promise.resolve({claims: []});
    return Promise.resolve({features: [{id: 'cell-1', geometry: null}]});
  }
}

test('a frame loads only the partitions the viewport touches', async () => {
  const store = new FakeStore(STORE_INDEX);
  await store.frame('writing', [-40, -20, -38, -15]);
  assert.ok(store.loaded.includes('data/map-cells/aa.json.gz'));
  assert.ok(!store.loaded.includes('data/map-cells/bb.json.gz'));
});

test('a viewport that wraps the antimeridian loads every partition', async () => {
  const store = new FakeStore(STORE_INDEX);
  await store.frame('writing', [-200, -20, 200, 60]);
  assert.ok(store.loaded.includes('data/map-cells/aa.json.gz'));
  assert.ok(store.loaded.includes('data/map-cells/bb.json.gz'));
});

test('the same frame is not loaded twice', async () => {
  const store = new FakeStore(STORE_INDEX);
  await store.frame('writing', [-40, -20, -38, -15]);
  const before = store.loaded.length;
  await store.frame('writing', [-40, -20, -38, -15]);
  assert.equal(store.loaded.length, before, 'the frame should be cached');
});

test('an unknown technology package is refused', async () => {
  const store = new FakeStore(STORE_INDEX);
  await assert.rejects(store.frame('nonexistent', [-40, -20, -38, -15]), /Unknown technology package/);
});
