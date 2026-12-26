// Copies only the files that players need.
import { cpSync, mkdirSync, rmSync } from 'node:fs';
rmSync('dist', { recursive: true, force: true });
mkdirSync('dist');
for (const f of ['index.html', 'planck.min.js', 'icon.png']) cpSync(f, `dist/${f}`);
