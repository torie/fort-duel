import { queryGeneric as query } from 'convex/server';

// The game and the release job call this to see if the server works.
export const check = query({
  args: {},
  handler: async () => ({ ok: true, version: 1 }),
});
