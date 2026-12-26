# Fort Duel

A pass-and-play physics game for one phone.

Play: https://torie.github.io/fort-duel/

## Results

The **Send results** button shares one line of text for each turn. It contains no player names.

`device` is on the first line. Each line after it is:

`id|rules|supply|builder|seconds left|H or C|points|pieces|shots|map seed`

| Field | Meaning |
|---|---|
| supply | 0 Mixed yard, 1 Timber yard, 2 Quarry, 3 Foundry |
| H or C | H: the vault held. C: the vault cracked |
| pieces | W wood, B beam, S stone, T steel, V vault, then column and row |
| shots | `t` stone or `b` bomb: angle.power.vault, `r` height.vault, `c` x.y.vault (rules 9 and earlier) |
| map seed | Makes the map again with `makeMap(seed)`. The remainder of seed / 7 gives the type: 0 Plain, 1 Hill, 2 Moat, 3 Ridge, 4 Hill and moat, 5 Cliff, 6 Valley |

Angle, power, height, x and y are multiplied by 1000 (by 100 in rules 7). `vault` is the vault strength after the shot, from 60 to 0.

To collect results automatically, follow the steps in `results/Code.gs`.

## Tune the game

The rules are constants near the top of the script in `index.html`. Increase `RULES` by 1 after each change, so that old and new results stay separate.

Physics: [Planck.js](https://github.com/piqnt/planck.js), MIT licence.
