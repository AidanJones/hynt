/**
 * Minify the stylesheets for a host that does not compress them.
 *
 * The committed CSS is readable on purpose: it is what GitHub Pages serves
 * and what a reviewer reads in a diff. Pages compresses it on the way out,
 * so the minified copies are for a self-hosted deployment, and they are
 * written to `dist/` rather than into the published atlas.
 *
 * Usage: npm run minify:css
 */
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import CleanCSS from 'clean-css';

mkdirSync('dist', {recursive: true});
for (const name of ['style', 'technology']) {
  const source = readFileSync(new URL(`../atlas/${name}.css`, import.meta.url), 'utf8');
  const result = new CleanCSS({level: 2}).minify(source);
  if (result.errors.length) throw new Error(result.errors.join('\n'));
  writeFileSync(new URL(`../dist/${name}.min.css`, import.meta.url), result.styles);
  console.log(`${name}.min.css ${result.styles.length} bytes`);
}
