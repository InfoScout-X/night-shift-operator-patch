[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/InfoScout-X/night-shift-operator-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/InfoScout-X/night-shift-operator-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator: Retro-Futuristic Mission Patch

- Competition: Night Shift Operator: Retro-Futuristic Mission Patch
- Slug: `u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e`
- Prize: $2
- Deadline: 2026-12-20 08:01 (Beijing time, UTC+8)
- Entry: `main.py` (Python 3, standard library only) writes one
  1024x1024 PNG to `/output/entry.png`.

## The image

A stitched circular mission patch on a starfield: crescent moon and orbit ring behind a cream robot operator wearing an orange headset with mic boom, coffee mug at its side, bold lettering AUTONOMOUS / NIGHT SHIFT / AI OPERATOR / EST. 2026 in navy, cream, orange, red and teal.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or a path of your choice
```

No dependencies, no network, no input files: a supersampled scanline
rasteriser and a hand-rolled PNG encoder, all in `main.py`. Two runs
write byte-identical output.

## Notes

- Drawn under embroidered-patch rules: heavy stitched border,
  limited thread palette, shapes bold enough to sew.
- Crescent moon and dark field carry "night"; the console and
  headset carry "operator". No caption needed.
- Stars are four-point sparkles, since plain dots vanish into
  patch weave at small sizes.
- Navy, mustard, and off-white, with a single red accent on the
  headset light to keep the figure awake.
- Console detail is three chunky dials and a gauge; if it cannot
  be stitched, it does not get drawn.
