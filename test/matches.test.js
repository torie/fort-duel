// @vitest-environment edge-runtime
import { convexTest } from 'convex-test';
import { anyApi } from 'convex/server';
import { expect, test, vi } from 'vitest';
import schema from '../convex/schema.js';

const modules = { ...import.meta.glob('../convex/**/*.js'), '../convex/_generated/api.js': async () => ({}) };
const api = anyApi.matches, code = 'c'.repeat(22), A = { code, token: 'a'.repeat(22) }, B = { code, token: 'b'.repeat(22) }, X = { code, token: 'x'.repeat(22) };
const cells = JSON.stringify([{ t: 'king', c: 3, r: 0 }, { t: 'ell', c: 0, r: 0, k: 1 }, { t: 'wood', c: 4, r: 0 }]), fort = JSON.stringify([{ t: 'king', x: 3.5, y: .5, a: 0, hp: 60 }]);
const start = async (rounds = 1) => { const t = convexTest(schema, modules); await t.mutation(api.create, { ...A, name: ' Ada ', rounds, offset: 1, seeds: Array(rounds).fill(9), rules: 13 }); return t; };
const build = async (t, w, turn) => { await t.mutation(api.startBuild, { ...w, turn, site: 9.5 }); await t.mutation(api.finishBuild, { ...w, turn, left: 12, cells, fort }); };
const shoot = async (t, w, turn, n, popped = false, tool = 'treb') => { await t.mutation(api.fire, { ...w, turn, n, tool, a: .7, p: .5 }); await t.mutation(api.land, { ...w, turn, n, hp: 40, popped, state: fort, rec: '{}' }); };

test('a full match gives the right points and results without names', async () => {
  const t = await start();
  await build(t, A, 0);
  expect(await t.mutation(api.join, { ...B, name: 'Bo' })).toBe(1);
  await shoot(t, B, 0, 0); await shoot(t, B, 0, 1, true);
  let m = await t.query(api.get, B);
  expect(m).toMatchObject({ you: 1, names: ['Ada', 'Bo'], turn: 1, phase: 'build', scores: [0, 12], turns: [{ b: 0, held: false, pts: 12, pieces: 2, shots: 2 }] });
  await build(t, B, 1);
  for (let n = 0; n < 5; n++) await shoot(t, A, 1, n);
  m = await t.query(api.get, A);
  expect(m).toMatchObject({ phase: 'done', scores: [0, 26] });
  const rows = await t.run(ctx => ctx.db.query('results').collect());
  expect(rows[0].line).toBe('online|13|1|0|12|C|12|K30L001W40|t700.500.40/t700.500.0|9.9.5|');
  expect(JSON.stringify(rows)).not.toMatch(/Ada|Bo|ccc/);
});
test('secrets and hidden castles stay hidden', async () => {
  const t = await start(2);
  await t.mutation(api.startBuild, { ...A, turn: 0, site: 9 });
  await t.mutation(api.join, { ...B, name: 'Bo' });
  expect(await t.query(api.turn, { ...B, turn: 0 })).toBe(null);
  expect(JSON.stringify(await t.query(api.get, X))).not.toMatch(/aaaa|bbbb/);
  expect((await t.query(api.get, X)).seeds.length).toBe(1);
  await expect(t.query(api.turn, { ...X, turn: 0 })).rejects.toThrow('Not your match');
  await expect(t.mutation(api.join, { ...X, name: 'Eve' })).rejects.toThrow('full');
  expect(await t.mutation(api.join, { ...B, name: 'Other' })).toBe(1);
});
test('nobody can play out of turn, fire twice or use too many bombs', async () => {
  const t = await start();
  await expect(t.mutation(api.startBuild, { ...B, turn: 0, site: 9 })).rejects.toThrow('Not your turn');
  await build(t, A, 0); await t.mutation(api.join, { ...B, name: 'Bo' });
  await expect(build(t, A, 0)).rejects.toThrow('Not your turn');
  await expect(t.mutation(api.fire, { ...A, turn: 0, n: 0, tool: 'treb', a: 1, p: 1 })).rejects.toThrow('Not your turn');
  await expect(t.mutation(api.land, { ...B, turn: 0, n: 0, hp: 0, popped: true, state: '[]', rec: '' })).rejects.toThrow('No shot');
  await shoot(t, B, 0, 0, false, 'bomb');
  await expect(t.mutation(api.fire, { ...B, turn: 0, n: 1, tool: 'bomb', a: 1, p: 1 })).rejects.toThrow('None left');
  await expect(t.mutation(api.fire, { ...B, turn: 0, n: 1, tool: 'constructor', a: 1, p: 1 })).rejects.toThrow('None left');
  await t.mutation(api.fire, { ...B, turn: 0, n: 1, tool: 'treb', a: 1, p: 1 });
  await expect(t.mutation(api.fire, { ...B, turn: 0, n: 1, tool: 'treb', a: 1, p: .4 })).rejects.toThrow('already');
  expect((await t.query(api.turn, { ...B, turn: 0 })).pending).toMatchObject({ tool: 'treb', p: 1 });
});
test('a reload does not give more time to build', async () => {
  vi.useFakeTimers(); const t = await start();
  expect(await t.mutation(api.clock, { ...A, turn: 0 })).toBe(null);
  await t.mutation(api.startBuild, { ...A, turn: 0, site: 9 }); vi.advanceTimersByTime(20000);
  expect(await t.mutation(api.startBuild, { ...A, turn: 0, site: 12 })).toMatchObject({ gone: expect.closeTo(20, 1), site: 9 });
  vi.useRealTimers();
});
test('old matches are removed, new ones stay', async () => {
  vi.useFakeTimers(); const t = await start(); await build(t, A, 0);
  expect(await t.mutation(api.clean, {})).toBe(0);
  vi.advanceTimersByTime(31 * 864e5);
  expect(await t.mutation(api.clean, {})).toBe(1);
  expect(await t.query(api.get, A)).toBe(null);
  expect(await t.run(ctx => ctx.db.query('forts').collect())).toEqual([]);
  vi.useRealTimers();
});
test('the start screen list shows whose turn it is', async () => {
  const t = await start();
  expect(await t.query(api.list, { seats: [A, X] })).toMatchObject([{ yours: true, you: 0 }, null]);
  await build(t, A, 0);
  expect((await t.query(api.list, { seats: [A] }))[0].yours).toBe(false);
});
test('only the active player can show, only a player can look', async () => {
  const t = await start(); await t.mutation(api.join, { ...B, name: 'Bo' });
  await t.mutation(api.show, { ...B, turn: 0, data: 'no' }); expect(await t.query(api.live, A)).toBe(null);
  await t.mutation(api.show, { ...A, turn: 0, data: 'one' }); await t.mutation(api.show, { ...A, turn: 0, data: 'two' });
  expect(await t.query(api.live, B)).toEqual({ turn: 0, data: 'two' });
  await expect(t.query(api.live, X)).rejects.toThrow('Not your match');
  expect(await t.query(api.peer, A)).toBe(null); await t.mutation(api.here, B); await t.mutation(api.here, X);
  expect(await t.query(api.peer, A)).toBeGreaterThan(0); expect(await t.query(api.peer, X)).toBe(null);
});
test('the result keeps how long the attacker saw the builder at work', async () => {
  const t = await start(); await build(t, A, 0); await t.mutation(api.join, { ...B, name: 'Bo' });
  await t.mutation(api.fire, { ...B, turn: 0, n: 0, tool: 'treb', a: .7, p: .5 });
  const land = saw => t.mutation(api.land, { ...B, turn: 0, n: 0, hp: 0, popped: true, state: '[]', rec: '{}', saw });
  await expect(land(-1)).rejects.toThrow(); await land(21);
  expect((await t.run(ctx => ctx.db.query('results').collect()))[0].line).toMatch(/\|21$/);
});
