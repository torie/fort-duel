// Plays one round on a real Convex server: node test/smoke.mjs http://127.0.0.1:3210
import { ConvexHttpClient } from 'convex/browser';
import { anyApi } from 'convex/server';
import assert from 'node:assert/strict';
import { randomBytes } from 'node:crypto';
const c = new ConvexHttpClient(process.argv[2]), api = anyApi.matches, id = () => randomBytes(18).toString('base64url');
const code = id(), P = [{ code, token: id() }, { code, token: id() }];
const cells = JSON.stringify([{ t: 'king', c: 3, r: 0 }, { t: 'wood', c: 4, r: 0 }]), fort = JSON.stringify([{ t: 'king', x: 3.5, y: .5, a: 0, hp: 60 }]);
await c.mutation(api.create, { ...P[0], name: 'Test A', rounds: 1, offset: 0, seeds: [9], rules: 0 });
for (const turn of [0, 1]) {
  await c.mutation(api.startBuild, { ...P[turn], turn, site: 9 });
  await c.mutation(api.finishBuild, { ...P[turn], turn, left: 30, cells, fort });
  if (!turn) assert.equal(await c.mutation(api.join, { ...P[1], name: 'Test B' }), 1);
  await assert.rejects(c.mutation(api.fire, { ...P[turn], turn, n: 0, tool: 'treb', a: 1, p: .5 }));
  for (let n = 0; n < 2; n++) {
    await c.mutation(api.fire, { ...P[1 - turn], turn, n, tool: 'treb', a: 1, p: .5 });
    await c.mutation(api.land, { ...P[1 - turn], turn, n, hp: 20, popped: n === 1, state: fort, rec: '{"s":[],"f":[],"e":[]}' });
  }
}
const m = await c.query(api.get, P[0]);
assert.equal(m.phase, 'done'); assert.deepEqual(m.scores, [12, 12]); assert.deepEqual(m.names, ['Test A', 'Test B']);
assert.equal((await c.query(api.turn, { ...P[0], turn: 0 })).shots.length, 2);
assert.equal((await c.query(api.list, { seats: P })).length, 2);
console.log('Match OK on', process.argv[2]);
