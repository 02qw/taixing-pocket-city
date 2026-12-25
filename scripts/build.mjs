/**
 * Build the single-file deliverable: index.html / 泰兴·掌心小城.html
 * Usage: node scripts/build.mjs
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as esbuild from 'esbuild';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const src = path.join(root, 'src');
const outFile = path.join(root, 'index.html');
const namedFile = path.join(root, '泰兴·掌心小城.html');

const loaders = {
  '.webp': 'dataurl',
  '.png': 'dataurl',
  '.woff2': 'dataurl',
  '.ttf': 'dataurl',
  '.glb': 'dataurl',
  '.svg': 'dataurl',
};

const common = {
  bundle: true,
  minify: true,
  write: false,
  loader: loaders,
  target: ['es2020'],
  legalComments: 'none',
  logLevel: 'warning',
};

console.log('bundling js…');
const jsResult = await esbuild.build({
  ...common,
  entryPoints: [path.join(src, 'main.js')],
  format: 'iife',
  platform: 'browser',
  outfile: 'app.js',
});
const js = jsResult.outputFiles[0].text;

console.log('bundling css…');
const cssResult = await esbuild.build({
  ...common,
  entryPoints: [path.join(src, 'styles.css')],
  outfile: 'style.css',
});
let css = cssResult.outputFiles[0].text;

const template = await fs.readFile(path.join(src, 'index.template.html'), 'utf8');
let html = template
  .replace('<!--STYLE-->', () => `<style>${css}</style>`)
  .replace('<!--SCRIPT-->', () => `<script>${js}</script>`);

// safety checks: no build placeholders, no credentials
if (html.includes('<!--STYLE-->') || html.includes('<!--SCRIPT-->')) {
  throw new Error('template placeholder was not replaced');
}
if (/ark-[a-z0-9-]{16,}/i.test(html) || /Bearer\s+[A-Za-z0-9._-]{16,}/.test(html)) {
  throw new Error('possible credential found in built html; refusing to write');
}

await fs.writeFile(outFile, html, 'utf8');
await fs.writeFile(namedFile, html, 'utf8');

const kb = (n) => `${(n / 1024).toFixed(0)} KB`;
console.log(`js: ${kb(js.length * 3)}? (chars ${js.length.toLocaleString()})`);
console.log(`css chars: ${css.length.toLocaleString()}`);
console.log(`built index.html: ${kb((await fs.stat(outFile)).size)}`);
console.log(`built 泰兴·掌心小城.html: ${kb((await fs.stat(namedFile)).size)}`);
