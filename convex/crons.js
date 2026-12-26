import { cronJobs, makeFunctionReference } from 'convex/server';

const crons = cronJobs();
crons.interval('remove old matches', { hours: 6 }, makeFunctionReference('matches:clean'), {});
export default crons;
