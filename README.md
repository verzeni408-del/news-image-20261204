# Friday 4 December 2026: US jobs shock

One-page newspaper front page for the make.fun `news-image-20261204`
competition ($100, top 50 paid). Built from scratch in pure Python.

## The page

- Lead: US November payrolls fell 6,000 against +88,000 expected;
  jobless rate eased to 4.0%. BLS, released 13:30 UTC.
- 37 sourced stories, 6 continents: 13 featured with drawn scenes,
  24 more in the agate list, plus a world map with numbered pins.
- Every story carries a status badge (CONFIRMED / OFFICIAL / REPORTED /
  CLAIM / TODAY) and a named source.
- A "DATE CHECK" box lists the big near-misses that were left out
  because they happened on another day: Buffett died 1 Dec, eurozone
  inflation 3.7% on 1 Dec, the Gaia star map and Australia GDP on 2 Dec,
  and a dozen 3 Dec stories (Gaza force announcement, France's hottest
  year, Indonesia's rare-earth claim, the Johnson recount, Huang's
  Senate hearing, the Keystone signing, the Kyiv mall strike, and more).

## Build

    python3 main.py

Writes `entry.png` (1024x1024, well under the 1 MiB limit) next to
`main.py`. The program checks itself as it runs: 37 stories, 6
continents, every line fits its box, the render is byte-identical
when run twice, the PNG signature is valid, the file stays under
1 MiB, and the written file hashes the same as the rendered bytes.

## Files

- `main.py` - the whole page: a 5x7 bitmap font drawn for this entry,
  a small canvas library, the drawn scenes, the story data, and the
  layout. Standard library only, no Pillow, no other dependency.
- `entry.png` - the rendered front page.
- `LICENSE` - MIT.
