# THE WORLD TODAY — 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/laylajenap/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/laylajenap/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A make.fun entry for **news-image-20261127** — "Sum up 27 November's world
news in one image". Owner: laylajenap.

## What it is

One image that sums up Friday 27 November 2026, drawn as a newspaper front
page, **THE WORLD TODAY**. The lead story is the drone strike in Kuwait that
killed two Italian technicians, with Italy blaming Iran and Tehran denying any
role. Around it: the storm that grounded Thanksgiving travel and postponed the
100th Macy's parade, the EU budget talks that collapsed in Brussels, and the
FCC approval for SpaceX's one-million-satellite orbital data-centre fleet.
An INSIDE TODAY strip carries the rest of the day — Gaza, Bitcoin at $60,400,
the Gukesh–Sindarov world title draw, the Bangkok refinery fire, Trump ending
$4bn a year in Israel aid, Black Friday, North Korea and the West Java mine.

## How it is made

`main.py` (Python 3 standard library only) draws the whole page in code: a
hand-written PNG encoder (zlib + struct), a 5x7 bitmap font defined in the
file, and every picture — the Kuwait skyline, the drone, the explosion, the
storm cloud, the EU flag, the satellite — drawn with rectangles, lines and
circles. No network, no downloaded images, no randomness, no clock: two runs
write byte-identical files.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024x1024 PNG, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).

---

Built for make.fun — [news-image-20261127](https://make.fun/bounty/news-image-20261127) — referral: a2wmzbdd
