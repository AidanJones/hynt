import test from 'node:test';
import assert from 'node:assert/strict';
import {installDom} from './dom-stub.js';
import {openPanel} from '../atlas/panel.js';

const panelDom = () => {
  const dom = installDom();
  return {...dom, panel: dom.byId.get('#details')};
};

test('opening the panel empties it and shows it', () => {
  const {panel} = panelDom();
  panel.children.push({stale: true});
  panel.hidden = true;
  openPanel({eyebrow: 'A HEADING', title: 'A title'});
  assert.equal(panel.hidden, false);
  assert.equal(panel.children.length, 3, 'the stale content should be gone');
});

test('the close button comes first, then the eyebrow, then the title', () => {
  const {panel} = panelDom();
  openPanel({eyebrow: 'THE HISTORICAL RECORD', title: 'Rome'});
  assert.equal(panel.children[0].className, 'close');
  assert.equal(panel.children[1].className, 'eyebrow');
  assert.equal(panel.children[1].textContent, 'THE HISTORICAL RECORD');
  assert.equal(panel.children[2].tagName, 'H2');
  assert.equal(panel.children[2].textContent, 'Rome');
});

test('the close button carries the accessible name it was given', () => {
  const {panel} = panelDom();
  openPanel({eyebrow: 'A', title: 'B', closeLabel: 'Close regional technology details'});
  assert.equal(panel.children[0].getAttribute('aria-label'), 'Close regional technology details');
});

test('closing the panel hides it and tells the caller', () => {
  const {panel} = panelDom();
  let closed = 0;
  openPanel({eyebrow: 'A', title: 'B', onClose: () => { closed += 1; }});
  panel.children[0].click();
  assert.equal(panel.hidden, true);
  assert.equal(closed, 1);
});

test('closing works when the caller has nothing to clean up', () => {
  const {panel} = panelDom();
  openPanel({eyebrow: 'A', title: 'B'});
  assert.doesNotThrow(() => panel.children[0].click());
  assert.equal(panel.hidden, true);
});

test('the panel is returned so the layer can add its own body', () => {
  const {panel} = panelDom();
  const returned = openPanel({eyebrow: 'A', title: 'B'});
  assert.equal(returned, panel);
});

test('the eyebrow and the title are optional', () => {
  const {panel} = panelDom();
  openPanel({});
  assert.equal(panel.children.length, 1);
  assert.equal(panel.children[0].className, 'close');
});
