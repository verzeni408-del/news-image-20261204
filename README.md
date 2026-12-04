# The World in One Day — Friday 4 December 2026

One image that sums up Friday 4 December 2026: 32 sourced stories on a
single newspaper front page.

## What is on the page

- **Masthead** — "Friday 4 December 2026", with the day's three biggest
  threads underneath.
- **Friday in numbers** — 13 killed in Kyiv in two days; 90,000 US jobs
  expected; 20,000 tents flooded in Gaza; Sindarov leads Gukesh 5–3;
  Sydney at 38°C; 7.7m US job openings.
- **Friday in UTC → WIB** — the day's timed events, from Kim's dawn
  crossing into North Korea to the end of Italy's rail strike.
- **Three leads** — Kyiv's day of mourning after three days of daylight
  strikes; the US November jobs report due at 13:30 UTC, the last data
  before the Fed meets on 8–9 December; Kim Jong Un coming home at dawn
  after his first state visit to China. Each lead carries a "why it
  matters" line, its sources, and a status badge.
- **Ten more stories (4–13)** — Gaza's flooded tent camps, the Hormuz
  mine claims, Italy's general strike, chess Game 9, Sydney's heatwave,
  gold near $3,600, the US 10-year yield above 5%, Bank of Japan hike
  odds near 80%, US job openings at 7.7 million, and the Monash IVF
  data breach disclosed on Friday.
- **Where it happened** — a world map with numbered pins for stories 1–13.
- **19 more sourced briefs (14–32)** — one line each, from the UAE
  leaving the Sudan Quad to tech giants urging faster post-quantum
  encryption.
- **Date check** — the big stories of 3 December and earlier that were
  deliberately left out: India's quota vote, the Kyiv mall strike, the
  Gaza force announcement, the Nvidia subpoenas, the Nobel chair's
  removal, Estonia's border closure, Spain's election, and more.

Every story carries a status badge: CONFIRMED (2+ outlets), OFFICIAL (on
the record), CLAIM (one side, unverified), TODAY (happened today),
FORECAST (scheduled), REPORTED (as reported). Scenes are editorial
illustrations, not photographs.

## How it works

`main.py` checks `entry.png` (exists, PNG signature, at most 1 MiB, at
most 1024×1024 pixels from its IHDR header) and copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). The image was drawn
with the Python standard library plus Pillow at build time; the program
itself needs no network and writes identical bytes on every run.

## Stories

1. Kyiv day of mourning — Reuters / Kyiv Independent
2. US November jobs report — BLS / FactSet
3. Kim returns home at dawn — KCNA / Reuters
4. Gaza storm floods tent camps — Gaza Winter Committee / Al Jazeera
5. Hormuz mine claims — IRIB / CENTCOM
6. Italy general strike — MIT calendar / la Repubblica
7. Chess Game 9, Geneva — FIDE / Chess.com
8. Sydney heatwave — BOM / weather.com
9. Gold near $3,600 — Reuters
10. US 10-year yield above 5% — US Treasury
11. Bank of Japan hike odds — Reuters
12. US job openings 7.7m — BLS
13. Monash IVF breach — Monash IVF / Reuters
14–32. Briefs, one line each, sources as printed on the page.
