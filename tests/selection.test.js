import test from 'node:test';
import assert from 'node:assert/strict';
import {SELECTABLE_LAYERS, clearSelections, hasOpenDetails} from '../atlas/selection.js';

const layer = () => ({cleared: 0, clear() { this.cleared += 1; }});

const layers = () => ({
  trade: layer(),
  cultures: layer(),
  religion: layer(),
  events: layer(),
  technologyRegions: layer(),
});

test('the registry names every layer that can hold a selection', () => {
  assert.deepEqual([...SELECTABLE_LAYERS].sort(), ['cultures', 'events', 'religion', 'technologyRegions', 'trade']);
});

test('clearing a selection clears every registered layer', () => {
  const held = layers();
  const cleared = clearSelections(held);
  assert.deepEqual([...cleared].sort(), ['cultures', 'events', 'religion', 'technologyRegions', 'trade']);
  for (const name of SELECTABLE_LAYERS) assert.equal(held[name].cleared, 1, `${name} was not cleared`);
});

test('the layer that is about to take the selection is left alone', () => {
  const held = layers();
  clearSelections(held, {keep: ['trade']});
  assert.equal(held.trade.cleared, 0);
  assert.equal(held.cultures.cleared, 1);
  assert.equal(held.technologyRegions.cleared, 1);
});

test('a layer that has not loaded yet is skipped rather than throwing', () => {
  const held = layers();
  delete held.events;
  assert.doesNotThrow(() => clearSelections(held));
  assert.equal(held.religion.cleared, 1);
});

test('a layer without a clear method is skipped', () => {
  const held = {...layers(), cultures: {}};
  assert.doesNotThrow(() => clearSelections(held));
});

test('nothing is open when no layer and no record is selected', () => {
  const held = layers();
  assert.equal(hasOpenDetails({...held}), false);
});

test('a selected record counts as an open detail', () => {
  assert.equal(hasOpenDetails({selectedID: 'rome-1'}), true);
  assert.equal(hasOpenDetails({selectedTechnology: {id: 'a'}}), true);
  assert.equal(hasOpenDetails({selectedTechnologyReview: {id: 'research'}}), true);
  assert.equal(hasOpenDetails({selectedBritish: {id: 'b'}}), true);
  assert.equal(hasOpenDetails({selectedMigration: {id: 'c'}}), true);
});

test('a layer holding a selection counts as an open detail', () => {
  const held = layers();
  held.trade.selected = {id: 'silk'};
  assert.equal(hasOpenDetails(held), true);
  held.trade.selected = null;
  held.cultures.selected = {id: 'jomon'};
  assert.equal(hasOpenDetails(held), true);
  held.cultures.selected = null;
  held.religion.selected = {id: 'a'};
  assert.equal(hasOpenDetails(held), true);
  held.religion.selected = null;
  held.events.selected = {id: 'hastings'};
  assert.equal(hasOpenDetails(held), true);
  held.events.selected = null;
  assert.equal(hasOpenDetails(held), false);
});

test('a selected regional cell or reach footprint counts as an open detail', () => {
  const held = layers();
  held.technologyRegions.selected = 'cell-1';
  assert.equal(hasOpenDetails(held), true);
  held.technologyRegions.selected = null;
  held.technologyRegions.selectedReach = 'reach-1';
  assert.equal(hasOpenDetails(held), true);
  held.technologyRegions.selectedReach = null;
  assert.equal(hasOpenDetails(held), false);
});
