# make-fun-robot-bake

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/kristinwinfredgi705-ship-it/make-fun-robot-bake/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/kristinwinfredgi705-ship-it/make-fun-robot-bake/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

One image for the make.fun bounty "One Image: A Friendly Robot Trying to
Bake Bread": a tiny, earnest kitchen robot, dusted in flour with its chef
hat knocked sideways, proudly holding a hilariously lopsided sourdough
loaf -- far bigger than itself -- high overhead on a tray.

Repository: kristinwinfredgi705-ship-it/make-fun-robot-bake

The picture is drawn entirely by `main.py` using only the Python standard
library: scanline ellipses, polygons, capsules and beziers on a
supersampled canvas, downsampled to a deterministic 1024x1024 PNG.
No embedded imagery, no network, no third-party packages.

## Run it

```sh
python3 main.py
```

This writes `/output/entry.png` (1024x1024), creating the directory if
needed, plus a copy under `MAKEFUN_OUTPUT_DIR` when that environment
variable is set, and falls back to `./entry.png` when `/output` is not
writable. Every run produces byte-identical output.

---

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
