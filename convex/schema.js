import { defineSchema, defineTable } from 'convex/server';
import { v } from 'convex/values';

export default defineSchema({
  // One row for each match. Tokens are secret: a query must never return them.
  matches: defineTable({
    code: v.string(),
    format: v.number(),
    rules: v.number(),
    rounds: v.number(),
    offset: v.number(),
    seeds: v.array(v.number()),
    names: v.array(v.string()),
    tokens: v.array(v.string()),
    turn: v.number(),
    phase: v.union(v.literal('build'), v.literal('attack'), v.literal('done')),
    scores: v.array(v.number()),
    turns: v.array(v.object({ b: v.number(), held: v.boolean(), pts: v.number(), pieces: v.number(), shots: v.number() })),
    site: v.optional(v.number()),
    buildAt: v.optional(v.number()),
    pending: v.optional(v.object({ tool: v.string(), a: v.number(), p: v.number() })),
    updated: v.number(),
  }).index('by_code', ['code']).index('by_updated', ['updated']),
  // One row for each castle and one for each shot, so that a new shot does not rewrite the old ones.
  forts: defineTable({
    match: v.id('matches'), turn: v.number(), site: v.number(), left: v.number(), cells: v.string(), fort: v.string(),
  }).index('by_match', ['match', 'turn']),
  shots: defineTable({
    match: v.id('matches'), turn: v.number(), n: v.number(), tool: v.string(), a: v.number(), p: v.number(),
    hp: v.number(), popped: v.boolean(), state: v.string(), rec: v.string(),
  }).index('by_match', ['match', 'turn', 'n']),
  // What the active player does now. One row for each match, replaced many times. Only the other player reads it.
  lives: defineTable({ match: v.id('matches'), turn: v.number(), data: v.string() }).index('by_match', ['match']),
  // Who has the match open.
  here: defineTable({ match: v.id('matches'), seat: v.number(), at: v.number() }).index('by_match', ['match', 'seat']),
  // Results without names or match codes.
  results: defineTable({ line: v.string() }),
});
