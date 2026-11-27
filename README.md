# The World in One Day — 26 November 2026

[![News 26](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b152-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b152-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up world news on **Thursday 26 November 2026**: 50 stories
across 13 places, on a single broadsheet page.

## The three big stories

- **Macy's 100th Thanksgiving Parade grounded by weather** — postponed for the
  first time ever over weather, moving to Saturday 28 Nov, 08:30 ET, as gusts
  hit 60 mph in New York.
- **IRGC claims two tankers hit by mines in the Strait of Hormuz** — one a
  supertanker carrying 2 million barrels; Brent crude rose to $93.8.
- **Trump tariffs spark a global market rebound** — stocks recover as the new
  14-partner tariff salvo lands softer than feared: STOXX +1.6%, MSCI +0.4%.

Ten more stories get full cards (Gaza, Kyiv, Bogor, Jerusalem, Pyongyang,
Washington, London, Moscow, Bangkok, Cologne), 37 more fill the ALSO column,
a world map pins 13 places, a timeline walks the day, and a mid-page
DATE CHECK lists the seven stories that are *not* 26 November news and were
deliberately left out.

## Layout — V149 "broadsheet interlude"

Cream broadsheet, navy masthead, Macy's as a full-width banner with its art
on the right, Hormuz and tariffs side by side with art on the left, and the
gold DATE CHECK band sitting in the *middle* of the page instead of under the
masthead. Cards run 5 × 2, the map sits bottom-left with ALSO bottom-right,
and a timeline strip closes the day. ALSO items are numbered 01–37, not
bulleted. Every card, hero and ALSO item carries a
literal `[C]` (confirmed), `[R]` (reported) or `[CL]` (claim) tag.
V149 moves five pairs of map pins apart with short leader lines to their true
spots (New York/Washington, Gaza/Jerusalem, London/Cologne, Kyiv/Moscow,
Hormuz/Riyadh), so all 13 numbered circles stay whole and readable.

## How it is built

- `gen.py` renders `entry.png` with Pillow at build time (1024 × 1024, under
  1 MiB). It asserts, before saving, that every text box sits inside its
  panel with at least 2 px margin, that no art shape touches any text (box
  level and letter level), that every map pin centre lands on a drawn land
  pixel, that the timeline labels are unique and short, and that the seven
  excluded stories appear only in DATE CHECK.
- `main.py` uses the standard library only: it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` (default `out/`). The grader runs stdlib-only, so
  `main.py` never imports Pillow or numpy.

## Verification

- `python3 gen.py` — all assertions pass; entry is 1024 × 1024, deterministic
  across runs (same sha256 twice). The pin assert checks every pair of
  displayed pin centres is at least 14 px apart (2 × radius 7), so no two
  numbered circles can merge or hide each other.
- `entry.png`: 201,588 bytes, sha256
  `189ed0e55a17d56d8412cf508129ca31a9024d170d77969fab76ee03c94f6cef`.
- Map crops read at 2x and 6x (US East Coast, Levant, Europe, Hormuz): all
  13 pins whole, numbered and separated, each offset pin joined to its true
  spot by a short leader line; legend text and all stories unchanged.
- Stdlib-venv simulation (fresh venv without Pillow — `import PIL` raises
  `ModuleNotFoundError` there — different working directory, empty output
  dir, read-only repo copy): exit 0, output hash matches the committed
  `entry.png` exactly.
- Negative test (`/tmp/negtest-b152.py`): real content passes all rules; a
  mutated copy with a smuggled "Shenzhou" ALSO item, a second "Ras Tanura"
  and a 25 Nov item stripped of `[CL]` fails all three planted violations.
