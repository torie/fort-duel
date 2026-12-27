import { queryGeneric as query, mutationGeneric as mutation, internalMutationGeneric as internalMutation } from 'convex/server';
import { v, ConvexError } from 'convex/values';

// These numbers must agree with index.html.
export const FORMAT = 1, SHOTS = 5, PRIZE = 16, SHOT_COST = 3, MAX_PIECES = 12, KEEP_DAYS = 30;
const LIMIT = { treb: SHOTS, bomb: 1, fire: 1 };

const no = message => { throw new ConvexError(message); };
const secret = s => /^[A-Za-z0-9_-]{20,40}$/.test(s) || no('Bad code');
const nick = s => s.trim().replace(/\s+/g, ' ').slice(0, 12) || no('Name is missing');
const text = (s, max) => s.length <= max || no('Too much data');
const number = (n, min, max) => (Number.isFinite(n) && n >= min && n <= max) || no('Bad number');

const find = (ctx, code) => ctx.db.query('matches').withIndex('by_code', q => q.eq('code', code)).unique();
/* the match and the seat of this player: 0, 1 or -1 */
async function seat(ctx, { code, token }) {
  const m = await find(ctx, code);
  if (!m) no('No match');
  return [m, m.tokens.indexOf(token)];
}
/* the match, if it is this player's turn to do this */
async function mine(ctx, args, phase) {
  const [m, s] = await seat(ctx, args), builder = m.turn % 2;
  if (m.phase !== phase || m.turn !== args.turn || s !== (phase === 'build' ? builder : 1 - builder)) no('Not your turn');
  return m;
}
const shotsOf = (ctx, m, turn) => ctx.db.query('shots').withIndex('by_match', q => q.eq('match', m._id).eq('turn', turn)).collect();
const fortOf = (ctx, m, turn) => ctx.db.query('forts').withIndex('by_match', q => q.eq('match', m._id).eq('turn', turn)).unique();
const who = { code: v.string(), token: v.string() };

export const create = mutation({
  args: { ...who, name: v.string(), rounds: v.number(), offset: v.number(), seeds: v.array(v.number()), rules: v.number() },
  handler: async (ctx, { code, token, name, rounds, offset, seeds, rules }) => {
    secret(code); secret(token);
    if (!Number.isInteger(rounds) || rounds < 1 || rounds > 10 || seeds.length !== rounds) no('Bad number of rounds');
    for (const n of [offset, rules, ...seeds]) number(n, 0, 1e6);
    const old = await find(ctx, code);
    if (old) return old.tokens[0] === token ? null : no('Bad code');
    await ctx.db.insert('matches', {
      code, format: FORMAT, rules, rounds, offset, seeds, names: [nick(name)], tokens: [token],
      turn: 0, phase: 'build', scores: [0, 0], turns: [], updated: Date.now(),
    });
    return null;
  },
});

export const join = mutation({
  args: { ...who, name: v.string() },
  handler: async (ctx, args) => {
    secret(args.token);
    const [m, s] = await seat(ctx, args);
    if (s >= 0) return s;
    if (m.tokens.length > 1) no('Match is full');
    await ctx.db.patch(m._id, { names: [...m.names, nick(args.name)], tokens: [...m.tokens, args.token], updated: Date.now() });
    return 1;
  },
});

/* what both phones may see. The castle stays hidden until it is finished. */
export const get = query({
  args: who,
  handler: async (ctx, args) => {
    const m = await find(ctx, args.code);
    if (!m) return null;
    const { format, rules, rounds, offset, names, turn, phase, scores, turns, updated } = m;
    const shots = phase === 'attack' ? (await shotsOf(ctx, m, turn)).length : 0;
    return { you: m.tokens.indexOf(args.token), joined: m.tokens.length > 1, format, rules, rounds, offset, names, turn, phase, scores, turns, updated,
      seeds: m.seeds.slice(0, Math.floor(turn / 2) + 1), shots };
  },
});

/* short status for the list on the start screen */
export const list = query({
  args: { seats: v.array(v.object(who)) },
  handler: async (ctx, { seats }) => Promise.all(seats.slice(0, 20).map(async a => {
    const m = await find(ctx, a.code), s = m ? m.tokens.indexOf(a.token) : -1;
    if (s < 0) return null;
    const b = m.turn % 2;
    return { code: a.code, names: m.names, you: s, scores: m.scores, done: m.phase === 'done', yours: m.phase !== 'done' && s === (m.phase === 'build' ? b : 1 - b) };
  })),
});

/* castle and shots of one turn, for the attacker and for the replay */
export const turn = query({
  args: { ...who, turn: v.number() },
  handler: async (ctx, args) => {
    const [m, s] = await seat(ctx, args);
    if (s < 0) no('Not your match');
    const f = await fortOf(ctx, m, args.turn);
    if (!f) return null;
    const shots = await shotsOf(ctx, m, args.turn);
    return { site: f.site, cells: f.cells, fort: f.fort, pending: args.turn === m.turn ? m.pending ?? null : null,
      shots: shots.map(({ tool, a, p, hp, popped, state, rec }) => ({ tool, a, p, hp, popped, state, rec })) };
  },
});

/* starts the clock. A second call gives the time that has gone, so that a reload does not give more time. */
export const startBuild = mutation({
  args: { ...who, turn: v.number(), site: v.number() },
  handler: async (ctx, args) => {
    const m = await mine(ctx, args, 'build');
    number(args.site, 0, 100);
    if (m.buildAt == null) { await ctx.db.patch(m._id, { buildAt: Date.now(), site: args.site, updated: Date.now() }); return { gone: 0, site: args.site }; }
    return { gone: (Date.now() - m.buildAt) / 1000, site: m.site };
  },
});
/* the running clock, if there is one */
export const clock = mutation({
  args: { ...who, turn: v.number() },
  handler: async (ctx, args) => {
    const m = await mine(ctx, args, 'build');
    return m.buildAt == null ? null : { gone: (Date.now() - m.buildAt) / 1000, site: m.site };
  },
});

export const finishBuild = mutation({
  args: { ...who, turn: v.number(), left: v.number(), cells: v.string(), fort: v.string() },
  handler: async (ctx, args) => {
    const m = await mine(ctx, args, 'build');
    if (m.buildAt == null) no('Build has not started');
    text(args.cells, 3000); text(args.fort, 4000); number(args.left, 0, 600);
    const cells = JSON.parse(args.cells), fort = JSON.parse(args.fort);
    if (!Array.isArray(cells) || !Array.isArray(fort) || cells.length > MAX_PIECES + 1 || cells.filter(c => c.t === 'king').length !== 1 || !fort.some(c => c.t === 'king')) no('Bad castle');
    await ctx.db.insert('forts', { match: m._id, turn: m.turn, site: m.site, left: args.left, cells: args.cells, fort: args.fort });
    await ctx.db.patch(m._id, { phase: 'attack', buildAt: undefined, site: undefined, updated: Date.now() });
    return null;
  },
});

/* a shot counts from the moment it is fired. After a reload the same shot is fired again. */
export const fire = mutation({
  args: { ...who, turn: v.number(), n: v.number(), tool: v.string(), a: v.number(), p: v.number() },
  handler: async (ctx, args) => {
    const m = await mine(ctx, args, 'attack'), { tool, a, p } = args;
    number(a, -1, 2); number(p, 0, 1);
    const shots = await shotsOf(ctx, m, m.turn);
    if (args.n !== shots.length || m.pending) no('Shot is already fired');
    if (!Object.hasOwn(LIMIT, tool) || shots.filter(s => s.tool === tool).length >= LIMIT[tool]) no('None left');
    await ctx.db.patch(m._id, { pending: { tool, a, p }, updated: Date.now() });
    return null;
  },
});

export const land = mutation({
  args: { ...who, turn: v.number(), n: v.number(), hp: v.number(), popped: v.boolean(), state: v.string(), rec: v.string(), saw: v.optional(v.number()) },
  handler: async (ctx, args) => {
    const m = await mine(ctx, args, 'attack'), shots = await shotsOf(ctx, m, m.turn);
    if (args.n !== shots.length || !m.pending) no('No shot in the air');
    text(args.state, 4000); text(args.rec, 200000); number(args.hp, 0, 60); if (args.saw !== undefined) number(args.saw, 0, 3600);
    const { popped, hp, state, rec } = args, n = args.n + 1, over = popped || n >= SHOTS;
    await ctx.db.insert('shots', { match: m._id, turn: m.turn, n: args.n, ...m.pending, hp: popped ? 0 : hp, popped, state, rec });
    const next = { pending: undefined, updated: Date.now() };
    if (over) {
      const f = await fortOf(ctx, m, m.turn), cells = JSON.parse(f.cells), pieces = cells.length - 1, b = m.turn % 2;
      const pts = popped ? SHOT_COST * (SHOTS - n + 1) : Math.max(1, PRIZE - pieces), scores = [...m.scores];
      scores[popped ? 1 - b : b] += pts;
      const last = m.turn + 1 >= m.rounds * 2;
      Object.assign(next, { scores, turns: [...m.turns, { b, held: !popped, pts, pieces, shots: n }], turn: last ? m.turn : m.turn + 1, phase: last ? 'done' : 'build' });
      const all = [...shots, { ...m.pending, hp: popped ? 0 : hp }], h = x => Math.round(x * 1000), CODE = { wood: 'W', beam: 'B', stone: 'S', steel: 'T', king: 'K', ell: 'L', tee: 'Y', corner: 'C' };
      await ctx.db.insert('results', { line: ['online', m.rules, (Math.floor(m.turn / 2) + m.offset) % 4, b, f.left, popped ? 'C' : 'H', pts,
        cells.map(c => `${CODE[c.t] ?? '?'}${c.c}${c.r}${'BLYC'.includes(CODE[c.t]) ? c.k ?? 0 : ''}`).join(''),
        all.map(s => `${s.tool[0]}${h(s.a)}.${h(s.p)}.${Math.round(s.hp)}`).join('/'), `${m.seeds[Math.floor(m.turn / 2)]}.${f.site}`, args.saw === undefined ? '' : Math.round(args.saw)].join('|') });
    }
    await ctx.db.patch(m._id, next);
    return null;
  },
});

/* ----- live view ----- */
const liveOf = (ctx, m) => ctx.db.query('lives').withIndex('by_match', q => q.eq('match', m._id)).unique();
const hereOf = (ctx, m, s) => ctx.db.query('here').withIndex('by_match', q => q.eq('match', m._id).eq('seat', s)).unique();

/* the active player shows what he does. A late message is ignored. */
export const show = mutation({
  args: { ...who, turn: v.number(), data: v.string() },
  handler: async (ctx, args) => {
    const [m, s] = await seat(ctx, args), b = m.turn % 2;
    if (m.phase === 'done' || m.turn !== args.turn || s !== (m.phase === 'build' ? b : 1 - b)) return null;
    text(args.data, 20000);
    const row = await liveOf(ctx, m);
    if (row) await ctx.db.patch(row._id, { turn: m.turn, data: args.data });
    else await ctx.db.insert('lives', { match: m._id, turn: m.turn, data: args.data });
    return null;
  },
});
export const live = query({
  args: who,
  handler: async (ctx, args) => {
    const [m, s] = await seat(ctx, args);
    if (s < 0) no('Not your match');
    const row = await liveOf(ctx, m);
    return row && { turn: row.turn, data: row.data };
  },
});
export const here = mutation({
  args: who,
  handler: async (ctx, args) => {
    const [m, s] = await seat(ctx, args);
    if (s < 0) return null;
    const row = await hereOf(ctx, m, s);
    if (row) await ctx.db.patch(row._id, { at: Date.now() });
    else await ctx.db.insert('here', { match: m._id, seat: s, at: Date.now() });
    return null;
  },
});
/* the last time that the other player had the match open */
export const peer = query({
  args: who,
  handler: async (ctx, args) => {
    const [m, s] = await seat(ctx, args);
    return s < 0 ? null : (await hereOf(ctx, m, 1 - s))?.at ?? null;
  },
});

/* removes matches that nobody has touched for 30 days */
export const clean = internalMutation({
  args: {},
  handler: async ctx => {
    const old = await ctx.db.query('matches').withIndex('by_updated', q => q.lt('updated', Date.now() - KEEP_DAYS * 864e5)).take(20);
    for (const m of old) {
      for (const t of ['shots', 'forts', 'lives', 'here']) for (const r of await ctx.db.query(t).withIndex('by_match', q => q.eq('match', m._id)).collect()) await ctx.db.delete(r._id);
      await ctx.db.delete(m._id);
    }
    return old.length;
  },
});
