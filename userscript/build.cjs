// Generate both distribution files from one metadata block and the extension renderer.
const fs = require('node:fs');
const path = require('node:path');
const read = file => fs.readFileSync(path.resolve(__dirname, file), 'utf8').replace(/\r\n/g, '\n').trim();
const flags = Object.values(JSON.parse(read('../mapping.json'))).map(({ sequence }) => [sequence]);
if (new Set(flags.flat()).size !== 262) throw Error('Expected 262 unique flags');
const font = fs.readFileSync(path.resolve(__dirname, '../dist/browser-extensions/FluentFlags.woff2'));
if (font.toString('ascii', 0, 4) !== 'wOF2') throw Error('Expected WOFF2');

let source = read('../browser-extension/src/content.js');
// Substitute the extension-specific data, storage, font loader and change listener.
// Fail on upstream changes instead of silently shipping an incomplete script.
function substitute(pattern, replacement) {
  if (!pattern.test(source)) throw Error('Renderer changed: ' + pattern);
  source = source.replace(pattern, () => replacement);
}
substitute(/  const api = .*;/, '  const flags = ' + JSON.stringify(flags) + ';');
source = source.replaceAll('globalThis.FLUENT_FLAGS', 'flags')
  .replaceAll('data-fluentflags', 'data-fluentflags-userscript')
  .replace('FluentFlags WebExtension', 'FluentFlags Userscript');
substitute(/    const saved = await api\.storage.*?const enabled = .*?;/s,
  '    settings = preferences();\n    const enabled = settings.enabled;');
substitute(/      const response = await fetch\(api\.runtime.*?await response\.arrayBuffer\(\);/s,
  '      const bytes = Uint8Array.from(atob("' + font.toString('base64') + '"), c => c.charCodeAt(0)).buffer;');
substitute(/  api\.storage\.onChanged[\s\S]+$/, '  ' + read('menu.js'));
if (/api\.|globalThis\.FLUENT_FLAGS|fetch\(/.test(source)) throw Error('Unexpected extension dependency');

const header = read('header.txt') + '\n';
const credit = '// Adapted colors, geometry and lighting from https://github.com/jdecked/twemoji\n' +
  '// Artwork by Twitter, Inc. and other contributors, https://creativecommons.org/licenses/by/4.0/\n';
const write = (name, data) => fs.writeFileSync(path.join(__dirname, name), data);
write('FluentFlags.meta.js', header);
write('FluentFlags.user.js', header + credit + '/*\n' + read('../LICENSE') + '\n*/\n' + source + '\n');