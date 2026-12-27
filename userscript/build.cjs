// Generate both distribution files from one metadata block and the extension renderer.
const fs = require('node:fs');
const path = require('node:path');
const read = file => fs.readFileSync(path.resolve(__dirname, file), 'utf8').replace(/\r\n/g, '\n').trim();
const flags = Object.values(JSON.parse(read('../mapping.json'))).map(({ sequence }) => sequence);
if (new Set(flags).size !== 262) throw Error('Expected 262 unique flags');
const font = fs.readFileSync(path.resolve(__dirname, '../dist/browser-extensions/FluentFlags.woff2'));
if (font.toString('ascii', 0, 4) !== 'wOF2') throw Error('Expected WOFF2');

const source = `(() => {
"use strict";
${read('../browser-extension/src/renderer.js')}
const render = flagRenderer(${JSON.stringify(flags)}, () =>
  Uint8Array.from(atob("${font.toString('base64')}"), c => c.charCodeAt(0)).buffer);
${read('menu.js')}
})();`;

const header = read('header.txt').replace(/\{\{icon(32|64)\}\}/g, (_, size) => {
  const file = path.resolve(__dirname, '../dist/browser-extensions/fluentflags-chrome/icons', size + '.png');
  return 'data:image/png;base64,' + fs.readFileSync(file).toString('base64');
}) + '\n';
const credit = '// Adapted colors, geometry and lighting from https://github.com/jdecked/twemoji\n' +
  '// Artwork by Twitter, Inc. and other contributors, https://creativecommons.org/licenses/by/4.0/\n';
const write = (name, data) => fs.writeFileSync(path.join(__dirname, name), data);
write('FluentFlags.meta.js', header);
write('FluentFlags.user.js', header + credit + '/*\n' + read('../LICENSE') + '\n*/\n' + source + '\n');