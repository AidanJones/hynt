import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const FILES = ['atlas/style.css', 'atlas/technology.css'];

const read = file => readFileSync(new URL(`../${file}`, import.meta.url), 'utf8');

test('the stylesheets are readable, not hand-minified', () => {
  for (const file of FILES) {
    const lines = read(file).split('\n');
    const longest = Math.max(...lines.map(line => line.length));
    assert.ok(longest <= 120,
      `${file} has a ${longest}-character line; a stylesheet that wide cannot be reviewed in a diff`);
    assert.ok(lines.length > 200,
      `${file} has only ${lines.length} lines; it has been minified by hand`);
  }
});

test('the stylesheets are not one declaration per physical line', () => {
  for (const file of FILES) {
    const lines = read(file).split('\n').filter(line => line.trim());
    const declarations = lines.filter(line => line.trim().endsWith(';')).length;
    assert.ok(declarations > 50,
      `${file} has only ${declarations} declarations; it looks hand-minified`);
  }
});

test('the readable stylesheets still carry the rules the viewer needs', () => {
  const style = read('atlas/style.css');
  const technology = read('atlas/technology.css');
  for (const selector of ['.layer-switcher', '.controls', '.details', '.timeline-top', ':root']) {
    assert.ok(style.includes(selector), `style.css no longer mentions ${selector}`);
  }
  for (const selector of ['.technology-region-stop', '.technology-date-buttons', '#religion-explorer']) {
    assert.ok(technology.includes(selector), `technology.css no longer mentions ${selector}`);
  }
});

test('the stylesheets still declare the layout variables the viewer reads', () => {
  const style = read('atlas/style.css');
  for (const variable of ['--controls-gap', '--controls-toggle-top', '--paper', '--line']) {
    assert.ok(style.includes(variable), `style.css no longer declares ${variable}`);
  }
});
