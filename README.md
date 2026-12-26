# Fort Duel

A pass-and-play physics game for one phone.

Play: https://torie.github.io/fort-duel/

## Results

The **Send results** button shares one line of text for each turn. It contains no player names.

`device` is on the first line. Each line after it is:

`id|rules|supply|builder|seconds left|H or C|points|pieces|shots|map`

| Field | Meaning |
|---|---|
| supply | 0 Mixed yard, 1 Timber yard, 2 Quarry, 3 Foundry |
| H or C | H: the king was safe. C: the king popped |
| points | For the builder if H, for the attacker if C |
| pieces | W wood, S stone, T steel, K king, then column and row. B beam, L L-shape, Y T-shape, C corner, then column, row and quarter turns |
| shots | `t` stone, `b` bomb or `f` fire ball: angle.power.king strength |
| map | seed.castle site. `makeMap(seed)` makes the land again. `placed(land, site)` puts the castle on it. The remainder of seed / 8 gives the type: 0 Plains, 1 Hill, 2 Island, 3 Ridge, 4 Terraces, 5 Canyon, 6 Valley, 7 Twin hills |

The table applies to rules 12 to 14. Rules 14 has 60 seconds to build, not 30. Rules 11 and earlier have a vault (`V`) in place of the king, no turned shapes and 3 shots. Rules 10 and earlier also have `r` (ram) and `c` (charge) shots, a grid with 9 columns and other maps.

Angle, power, height, x and y are multiplied by 1000 (by 100 in rules 7). King strength is the value after the shot, from 60 to 0. One heart is 20.

To collect results automatically, follow the steps in `results/Code.gs`.

## Server

`wrangler.jsonc` and `server/` run the game on Cloudflare Workers. `npm run dev` starts it on your computer. `/api/health` answers `{"ok":true}` when the server works.

## Tune the game

The rules are constants near the top of the script in `index.html`. Increase `RULES` by 1 after each change, so that old and new results stay separate.

Physics: [Planck.js](https://github.com/piqnt/planck.js), MIT licence.
