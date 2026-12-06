# Today's News in One Image — Monday 7 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=todays-news-in-one-image-20261207)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/chnasa/todays-news-in-one-image-20261207/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=todays-news-in-one-image-20261207)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/chnasa/todays-news-in-one-image-20261207/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=todays-news-in-one-image-20261207)

**Bounty:** https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202 — $4, Growth, 10 paid places. Entries close 7 Dec 2026 23:15 WIB.

A deterministic program that draws one newspaper front page (1024×1024 PNG) summing up world news for **Monday 7 December 2026**: **10 stories dated 7 Dec + 25 background stories from 6 Dec, all sourced, from all 6 continents**.

## The page

- **Masthead** — "THE WORLD IN ONE DAY" + giant date "Monday 7 December 2026"
- **MONDAY IN NUMBERS** — 6 real figures (2,000 kg Reko Diq bomb; 309,674 Barrow votes; 26 Fujian deaths; 45°C in South Australia; 1.5 million accounts under Australia's under-16 ban; 2 billion Gaia stars)
- **MONDAY 7 DECEMBER — TODAY'S NEWS** — lead: Barrow wins a third term in Gambia (final results announced 7 Dec 00:08 WIB); heroes: Le Pen meets Meloni in Rome, Virgin Australia cabin-crew strike (announced 4 Dec); **DUE TODAY** strip lists scheduled events (Japan GDP, eurozone GDP, Canada by-elections, Bailey speech) explicitly as *not yet released* — no invented results — plus an **ALSO TODAY** line with three more dated 7 Dec items (BoJ reported to raise its rate to 1.5%, SPM leak charges in Ipoh, India trading rules in force)
- **STILL DEVELOPING — THE WEEKEND'S BIGGEST STORIES (BACKGROUND, 6 DEC)** — lead: 8 hostages killed at the Reko Diq mine; heroes: first U.S. military execution since 1961, Israel says it killed Hamas's military chief; grid G1–G10 across 6 continents; 12 weekend briefs
- **DATE CHECK** strip names the near-miss stories deliberately left out of the 7 Dec label, plus a badge legend and "Scenes are illustrations, not photographs"

Every story is dated and sourced on the page. Stories from 6 December are labelled **BACKGROUND — 6 DEC**, never dated 7 Dec.

## Run it

```sh
python3 main.py
# writes ./entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

Python 3.12+ with Pillow, stdlib only otherwise. No network, no wall clock, no unseeded randomness — two runs are byte-identical. News data lives in `news.json`, so the page can be refreshed by editing data only. If Pillow or the DejaVu fonts are unavailable, the program copies the committed `entry.png` to the output path and still exits 0.

## Files

- `main.py` — the program (draws the page with Pillow)
- `news.json` — all 35 stories (10 dated 7 Dec, 25 background 6 Dec), numbers, due-today agenda and date-check items
- `entry.png` — the rendered page (1024×1024)

## License

MIT — see `LICENSE`.
