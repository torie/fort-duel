// Runs the match server in memory, for tests on one computer.
import http from 'node:http';
import { convexTest } from 'convex-test';
import { anyApi } from 'convex/server';
import schema from '../convex/schema.js';
const t = convexTest(schema, { '../convex/matches.js': () => import('../convex/matches.js'), '../convex/health.js': () => import('../convex/health.js'), '../convex/_generated/api.js': async () => ({}) });
const reads = new Set(['get', 'list', 'turn', 'live', 'peer']);const count = {}; let bytes = 0, calls = 0, queue = Promise.resolve();
http.createServer((q, r) => { let b = ''; q.on('data', c => b += c).on('end', () => {
  r.setHeader('Access-Control-Allow-Origin', '*'); r.setHeader('Access-Control-Allow-Headers', '*');
  if (q.method === 'OPTIONS') return r.end();
  if (q.url === '/stats') return t.run(async c => ({ calls, bytes, count, results: (await c.db.query('results').collect()).map(x => x.line) })).then(x => r.end(JSON.stringify(x)));
  const { name, args } = JSON.parse(b); calls++;
  queue = queue.then(() => t[reads.has(name) ? 'query' : 'mutation'](anyApi.matches[name], args)).then(x => { const s = JSON.stringify({ ok: x ?? null }); count[name] = (count[name] || 0) + 1; if (!['get', 'live', 'peer'].includes(name)) bytes += s.length + b.length; r.end(s); }, e => r.end(JSON.stringify({ error: String(e.data ?? e.message) })));
}); }).listen(8801, () => console.log('ready'));
