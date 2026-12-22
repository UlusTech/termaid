// Ships Mermaid's licence, and the third-party notices of every package bundled, beside the bundle.
import { copyFileSync, existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';

const modules = new URL('node_modules/', import.meta.url);
const out = new URL('../../src/termaid/mermaid_js/', import.meta.url);
const packages = ['mermaid', ...readdirSync(new URL('@mermaid-js/', modules)).map((name) => `@mermaid-js/${name}`)];
const notices = packages
  .map((name) => new URL(`${name}/THIRD_PARTY_NOTICES`, modules))
  .filter((url) => existsSync(url))
  .map((url) => readFileSync(url, 'utf8').trim());

copyFileSync(new URL('mermaid/LICENSE', modules), new URL('LICENSE', out));
writeFileSync(new URL('THIRD_PARTY_NOTICES', out), `${notices.join('\n\n')}\n`);
