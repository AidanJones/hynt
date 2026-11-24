import test from 'node:test';
import assert from 'node:assert/strict';
import {activePolityCount, isEntityActive, findActiveFeature} from '../atlas/polities.js';

const feature = (id, entity, from, to, confidence = 'unknown') => ({
  properties: {id, entity, from, to, confidence},
});

test('counts only the polities alive in the given year', () => {
  const features = [
    feature('a', 'Rome', -100, 500),
    feature('b', 'Carthage', -300, 500),
    feature('c', 'Han', -200, 220),
  ];
  assert.equal(activePolityCount(features, 100), 3);
  assert.equal(activePolityCount(features, 300), 2, 'Han ended in 220');
  assert.equal(activePolityCount(features, -250), 1, 'only Carthage had started');
  assert.equal(activePolityCount(features, -150), 2, 'Rome had started by then');
  assert.equal(activePolityCount(features, 600), 0, 'every polity had ended');
});

test('the start year is included and the end year is not', () => {
  const features = [feature('a', 'Rome', -100, 500)];
  assert.equal(activePolityCount(features, -100), 1);
  assert.equal(activePolityCount(features, 499), 1);
  assert.equal(activePolityCount(features, 500), 0);
});

test('two periods of one polity count as one polity', () => {
  const features = [
    feature('a', 'Rome', -753, -509),
    feature('b', 'Rome', -27, 476),
  ];
  assert.equal(activePolityCount(features, -600), 1);
  assert.equal(activePolityCount(features, 100), 1);
  assert.equal(activePolityCount(features, 100, null, 'all'), 1);
});

test('a spatial window restricts the count to the polities inside it', () => {
  const features = [
    feature('a', 'Rome', -100, 500),
    feature('b', 'Carthage', -300, 500),
  ];
  assert.equal(activePolityCount(features, 100, new Set(['a']), 'all'), 1);
  assert.equal(activePolityCount(features, 100, new Set(['a', 'b']), 'all'), 2);
  assert.equal(activePolityCount(features, 100, new Set(), 'all'), 0);
});

test('a confidence filter restricts the count', () => {
  const features = [
    feature('a', 'Rome', -100, 500, 'unknown'),
    feature('b', 'Carthage', -300, 500, 'high'),
  ];
  assert.equal(activePolityCount(features, 100, null, 'all'), 2);
  assert.equal(activePolityCount(features, 100, null, 'unknown'), 1);
  assert.equal(activePolityCount(features, 100, null, 'high'), 1);
  assert.equal(activePolityCount(features, 100, null, 'low'), 0);
});

test('no features means no polities', () => {
  assert.equal(activePolityCount([], 100), 0);
  assert.equal(activePolityCount(null, 100), 0);
});

test('a polity is on the map only while one of its shapes is alive', () => {
  const features = [
    feature('a', 'Rome', -100, 500),
    feature('b', 'Carthage', -300, 500),
  ];
  assert.equal(isEntityActive(features, 100, 'Rome'), true);
  assert.equal(isEntityActive(features, 100, 'Carthage'), true);
  assert.equal(isEntityActive(features, 100, 'Han'), false);
  assert.equal(isEntityActive(features, 600, 'Rome'), false, 'Rome had ended');
  assert.equal(isEntityActive(null, 100, 'Rome'), false);
});

test('a polity outside the window is not on the map', () => {
  const features = [feature('a', 'Rome', -100, 500)];
  assert.equal(isEntityActive(features, 100, 'Rome', new Set(['a'])), true);
  assert.equal(isEntityActive(features, 100, 'Rome', new Set(['b'])), false);
  assert.equal(isEntityActive(features, 100, 'Rome', null, 'high'), false);
});

test('a selected shape is found only while it is alive and on the map', () => {
  const features = [
    feature('a', 'Rome', -100, 500),
    feature('b', 'Rome', -753, -509),
  ];
  assert.equal(findActiveFeature(features, 100, 'a').properties.id, 'a');
  assert.equal(findActiveFeature(features, -600, 'a'), null, 'that shape had ended');
  assert.equal(findActiveFeature(features, -600, 'b').properties.id, 'b');
  assert.equal(findActiveFeature(features, 100, 'missing'), null);
  assert.equal(findActiveFeature(features, 100, 'a', new Set(['b'])), null);
  assert.equal(findActiveFeature(null, 100, 'a'), null);
});
