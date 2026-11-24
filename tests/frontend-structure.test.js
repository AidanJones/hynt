import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const read = name => readFileSync(new URL(`../atlas/${name}`, import.meta.url), 'utf8');

const app = read('app.js');
const regions = read('technology-regions.js');

const LAYER_MODULES = [
  'britain.js', 'cultures.js', 'events.js', 'migrations.js',
  'religion.js', 'technology-regions.js', 'technology.js', 'trade-routes.js',
];

const REGIONAL_ELEMENTS = [
  '#technology-regional-controls',
  '#technology-regional-hint',
  '#technology-regional-retry',
  '#technology-region-count',
];

test('the app takes its viewport breakpoint from the shared helper', () => {
  assert.equal(/innerWidth/.test(app), false, 'app.js still measures the viewport itself');
  assert.equal(/innerWidth/.test(regions), false, 'technology-regions.js still measures the viewport itself');
  assert.match(app, /from '\.\/layout\.js'/);
});

test('the regional controls have exactly one owner', () => {
  for (const id of REGIONAL_ELEMENTS) {
    assert.equal(app.includes(id), false, `app.js still writes ${id}`);
    assert.equal(regions.includes(id), true, `technology-regions.js does not own ${id}`);
  }
});

test('the selection reset is written down once', () => {
  const definitions = app.match(/function resetSelection\s*\(/g) || [];
  assert.equal(definitions.length, 1, 'resetSelection must be defined exactly once');
  assert.match(app, /from '\.\/selection\.js'/);
});

test('the nine-condition detail check is gone', () => {
  assert.equal(/!selectedTechnology\s*&&\s*!selectedBritish/.test(app), false);
  assert.match(app, /import\s*\{[^}]*hasOpenDetails[^}]*\}\s*from\s*'\.\/selection\.js'/);
  const calls = app.match(/detailsAreOpen\(\)/g) || [];
  assert.ok(calls.length >= 2, 'both former call sites should use the shared predicate');
});

test('every layer opens the detail panel through the shared helper', () => {
  for (const name of LAYER_MODULES) {
    const source = read(name);
    assert.match(source, /openPanel\(/, `${name} does not use openPanel`);
    assert.match(source, /import\s*\{[^}]*openPanel[^}]*\}\s*from\s*'\.\/panel\.js'/, `${name} does not import openPanel`);
  }
});

test('the panel-opening boilerplate lives in exactly one file', () => {
  const owners = [];
  for (const name of ['app.js', 'panel.js', ...LAYER_MODULES]) {
    const source = read(name);
    if (/replaceChildren\(\)\s*;?\s*\w+\.hidden\s*=\s*false/.test(source)) owners.push(name);
  }
  assert.deepEqual(owners, ['panel.js'], 'only panel.js may open the panel by hand');
});
