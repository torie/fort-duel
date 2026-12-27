#!/bin/sh
# Shows the saved online turns, oldest first. CONVEX_DEPLOY_KEY selects the server. Rules 0 are automatic tests.
npx convex data results --order desc --limit 8000 --format jsonLines > history.jsonl || exit 1
node -e '
const a=require("fs").readFileSync("history.jsonl","utf8").split("\n").filter(x=>x.startsWith("{")).map(x=>JSON.parse(x)).reverse(),b=a.filter(x=>x.line.split("|")[1]!=="0");
console.log("turns:",b.length,"automatic tests:",a.length-b.length);for(const x of b)console.log(new Date(x._creationTime).toISOString().slice(0,10)+" "+x.line)'
rm -f history.jsonl
