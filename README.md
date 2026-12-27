# Fort Duel

A physics game for two players, on one phone or online.

Play: https://torie.github.io/fort-duel/

## Results

The **Send results** button shares one line of text for each turn. It contains no player names.

`device` is on the first line. Each line after it is:

`id|rules|supply|builder|seconds left|H or C|points|pieces|shots|map|seen`

| Field | Meaning |
|---|---|
| supply | 0 Mixed yard, 1 Timber yard, 2 Quarry, 3 Foundry |
| H or C | H: the king was safe. C: the king popped |
| points | For the builder if H, for the attacker if C |
| pieces | W wood, S stone, T steel, K king, then column and row. B beam, L L-shape, Y T-shape, C corner, then column, row and quarter turns |
| shots | `t` stone, `b` bomb or `f` fire ball: angle.power.king strength |
| map | seed.castle site. `makeMap(seed)` makes the land again. `placed(land, site)` puts the castle on it. The remainder of seed / 8 gives the type: 0 Plains, 1 Hill, 2 Island, 3 Ridge, 4 Terraces, 5 Canyon, 6 Valley, 7 Twin hills |
| seen | Only for online turns from version 20: how many seconds the attacker saw the builder at work, live. 0: not seen |

The table applies to rules 12 and later. Rules 14 has 60 seconds to build, not 30. Rules 11 and earlier have a vault (`V`) in place of the king, no turned shapes and 3 shots. Rules 10 and earlier also have `r` (ram) and `c` (charge) shots, a grid with 9 columns and other maps.

Angle, power, height, x and y are multiplied by 1000 (by 100 in rules 7). King strength is the value after the shot, from 60 to 0. One heart is 20.

To collect results automatically, follow the steps in `results/Code.gs`.

## Match server

Online matches use [Convex](https://convex.dev). The server code is in `convex/`.

- `npm test` tests the rules.

The server keeps nicknames, castles and shots. It removes a match after 30 days without a turn. The table `results` keeps one line for each turn, without names. The line has the same format as in Results, with `online` in place of the ID.

## Releases

| | Test | Production |
|---|---|---|
| Branch | `dev` | `main` |
| Page | https://torie.github.io/fort-duel/next/ | https://torie.github.io/fort-duel/ |
| Server and results | test server | production server |
| Update | Each push to `dev` | Actions, **Release to production**, **Run workflow** |

- Do all work on `dev`. Do not push to `main`.
- GitHub tests the server and the game first. If a test fails, nothing changes.
- The release job puts `dev` into `main`, updates the server and then the page, and adds a version tag.
- Increase `VERSION` in `index.html` before each release.
- The folder `next/` on `main` is the test page. GitHub makes it from `dev`.

## Test the game

Run `npm ci` and `pip install playwright pillow`. Then, in `test/browser`:

- `python3 run.py join live net duel drag` plays the game in a browser.
- `balance.py` simulates attacks on the castles in `gen.json` to compare rules.

## Read the history

Actions, **Read play history**, **Run workflow**. The log shows one line for each finished online turn, with the date. The repo is public, so all people can read the log. It has no names or match codes.

## Tune the game

The rules are constants near the top of the script in `index.html`. Increase `RULES` by 1 after each change, so that old and new results stay separate.

Physics: [Planck.js](https://github.com/piqnt/planck.js), MIT licence.
