# The World in One Day — Friday 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/bagusin03/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/bagusin03/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204):
a one-page newspaper front page summing up Friday 4 December 2026 —
Kyiv's day of mourning, Kim's return from China, India's women's-reservation
bills, Nepal's flood toll, the UN's $2.8bn hunger appeal, the strongest
El Nino on record, and Gukesh's game 7 in Geneva.

`main.py` (Python 3.13, standard library only) draws the whole page in code
— a 5x7 bitmap font, flat vector icons, and a hand-rolled PNG encoder —
and writes `entry.png` (1024x1024, PNG). No network, no randomness:
two runs write byte-identical files.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

See `RESEARCH.md` for the verified sources behind each story.
