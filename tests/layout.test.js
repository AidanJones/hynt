import test from 'node:test';
import assert from 'node:assert/strict';
import {DESKTOP_BREAKPOINT, isDesktop, mapCaption, mapPadding} from '../atlas/layout.js';

test('the breakpoint is the one the stylesheet switches at', () => {
  // style.css uses @media(max-width:650px), so 650 is the last phone width.
  assert.equal(DESKTOP_BREAKPOINT, 650);
});

test('650 is still the phone layout and 651 is the desktop layout', () => {
  assert.equal(isDesktop(650), false);
  assert.equal(isDesktop(651), true);
  assert.equal(isDesktop(390), false);
  assert.equal(isDesktop(1440), true);
});

test('the desktop padding leaves room for the controls and the closed details panel', () => {
  assert.deepEqual(mapPadding('standard', {width: 1440}), {left: 320, right: 80, top: 130, bottom: 250});
});

test('the phone padding is the small inset', () => {
  assert.deepEqual(mapPadding('standard', {width: 390}), {left: 30, right: 30, top: 150, bottom: 260});
});

test('a preset that used one number for every side still returns one number', () => {
  assert.equal(mapPadding('wide', {width: 390}), 35);
  assert.equal(mapPadding('cell', {width: 390}), 45);
});

test('the details preset leaves room for the open details panel', () => {
  assert.equal(mapPadding('details', {width: 1440}).right, 340);
  assert.equal(mapPadding('standard', {width: 1440}).right, 80);
});

test('a timeline-aware preset measures its bottom from the timeline height', () => {
  assert.deepEqual(mapPadding('timeline', {width: 1440, timelineHeight: 60}), {left: 320, right: 80, top: 130, bottom: 110});
  assert.deepEqual(mapPadding('timeline', {width: 390, timelineHeight: 60}), {left: 25, right: 25, top: 150, bottom: 115});
});

test('every preset answers for both layouts', () => {
  for (const preset of ['standard', 'details', 'wide', 'britain', 'cell', 'timeline', 'trade', 'coverage', 'evidence', 'fit']) {
    const mobile = mapPadding(preset, {width: 390, timelineHeight: 60});
    const desktop = mapPadding(preset, {width: 1440, timelineHeight: 60});
    assert.notEqual(mobile, undefined, `${preset} has no phone padding`);
    assert.notEqual(desktop, undefined, `${preset} has no desktop padding`);
  }
});

test('a preset can widen the right inset when the details panel is open', () => {
  assert.equal(mapPadding('fit', {width: 1440}).right, 80);
  assert.equal(mapPadding('fit', {width: 1440, detailsOpen: true}).right, 350);
  assert.equal(mapPadding('standard', {width: 1440, detailsOpen: true}).right, 80, 'only a preset that says so changes');
});

test('each call returns a fresh object so one caller cannot corrupt the table', () => {
  const first = mapPadding('standard', {width: 1440});
  first.right = 9999;
  assert.equal(mapPadding('standard', {width: 1440}).right, 80);
});

test('an unknown preset is an error rather than a silent fallback', () => {
  assert.throws(() => mapPadding('nonsense', {width: 1440}), /nonsense/);
});

test('the viewport width comes from the window when it is not given', () => {
  const previous = globalThis.innerWidth;
  globalThis.innerWidth = 390;
  try {
    assert.equal(isDesktop(), false);
    assert.deepEqual(mapPadding('standard'), {left: 30, right: 30, top: 150, bottom: 260});
  } finally {
    if (previous === undefined) delete globalThis.innerWidth;
    else globalThis.innerWidth = previous;
  }
});

test('the caption explains the trade catalogue when its whole history is shown', () => {
  const caption = mapCaption({trade: true, tradeMode: 'history'});
  assert.match(caption, /All catalogue periods together/);
});

test('the caption explains the model coverage when the technology model is shown', () => {
  const caption = mapCaption({technology: true, technologyCoverage: 'model'});
  assert.match(caption, /Green: evidence/);
});

test('the caption explains the trade routes on their own', () => {
  const caption = mapCaption({trade: true, tradeMode: 'active'});
  assert.match(caption, /Dashed trade lines/);
});

test('the caption falls back to the default when nothing is layered on', () => {
  const caption = mapCaption({});
  assert.match(caption, /Uncoloured land = no data/);
});

test('the trade history caption wins over the technology model', () => {
  const caption = mapCaption({trade: true, tradeMode: 'history', technology: true, technologyCoverage: 'model'});
  assert.match(caption, /All catalogue periods together/);
});
