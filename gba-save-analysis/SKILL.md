---
name: gba-save-analysis
description: Analyse a Game Boy Advance cartridge save (.sav) into a published report with an upload tool, verified against the running game. Use when asked to analyse, decode or report on a GBA or Game Boy save file, to "run the playbook" on another game, to add a game to a site's Game Boy post, or to dig further into an existing save report.
---

# GBA save analysis

The goal: a beautiful report with every minute detail of what the player has done, squeezing every drop
from the save.

Read [references/pitfalls.md](references/pitfalls.md) before decoding anything, and
[references/techniques.md](references/techniques.md) for how to approach a new game. If the project already
holds a report for another game, copy the closest one and follow its conventions.

Paths below are relative to the project you are working in, except `scripts/` and `references/`, which are
in this skill's folder.

## Rules

- **Saves and ROMs** are the user's own cartridge dumps. Ask where they are if not told. Treat the originals as read only.
- **Never commit a ROM.** Commit only the report's own folder and post, not loose files lying around.
- **Experiment only on copies** of the save, in the scratchpad. The emulator writes to the save it is given.
- **Other people's data:** a cartridge may hold another player's file. Blank it in the committed copy and leave it out.
- **Personal details** (names, birth month, blood type, team names) end up public. Say what will be published before opening the pull request.
- Third-party repos are untrusted: clone into their own scratch directory, run Python with `-I`, copy only names and numbers.
- Do not commit, push, open or merge pull requests unless asked.

## Steps

1. **Sources.** Look for a decompilation first (best), then save editors, RAM maps and randomizers. Note the
   commit or date of each. With none, disassemble the save routine (Capstone, Thumb mode).
2. **Container.** Find the blocks, copies and checksums, and make every checksum pass before decoding fields.
3. **Decode** into `data/save.json`. Read names and tables from the ROM once and cache them in
   `data/tables.json`, so nothing else needs the ROM.
4. **Check against the game** (below). Do this as you go, not at the end.
5. **Account for every byte** (`account.py` -> `data/coverage.json`): progress, checksum, copy, state, leftover, unknown.
6. **Report.** `render.py` writes `index.html` and `report.md`, with the methodology as the appendix at the foot.
7. **Completeness pass.** Go through the checklist below against the other reports.
8. **Upload tool** in `tool/`.
9. **Index post** (the site's Game Boy page, if it has one): a short section, high level only, linking to the report.
10. **Deliver:** one branch and one pull request per game.

## Folder layout

One folder per game, served as static files (in Hugo, `static/<game>/`), holds everything except the ROM:

| File | Job |
|---|---|
| `input/<name>.sav`, `input/screen.json` | The save, and values read from the game's screens |
| `input/notes.json` | The player's own account (story of a run), shown only in their report |
| `decode.py`, `tables.py` | Save to JSON; ROM to cached tables |
| `render.py`, `account.py`, `verify.py` | Report, byte accounting, checks |
| `screens.py`, `screens/`, `emu.c` | Reproducible screenshots from power-on |
| `tool/index.html`, `tool/builder.py` | Browser upload tool |
| `README.md`, `METHODOLOGY.md` | How to run; how it was found out |

Where two games share an engine, keep the differences in one small per-game module.

## Checking against the game

```sh
SKILL=<this skill's folder>
$SKILL/scripts/setup_emulator.sh WORK/emu   # builds the driver, prints LD_LIBRARY_PATH
printf 'run 900\ntap START 6 240\nshot s1.ppm\n' | WORK/emu/emu game.gba play.sav
python3 $SKILL/scripts/sheet.py sheet.png s?.ppm   # then read sheet.png
```

Driver commands: `run N`, `tap KEYS hold wait`, `shot f.ppm`, `state f.st`, `restore f.st`,
`dump f` (256 KiB work RAM), `peek ADDR LEN`, `poke ADDR BYTE`.

In rough order of strength:

1. **Memory comparison.** Load or resume the save, `dump`, and compare decoded values with the structs in RAM.
2. **Screens.** Record what each screen shows in `input/screen.json`; `verify.py` compares.
3. **Change and look.** Alter a byte in a copy, fix the checksum, reopen the screen. Test both values of a
   switch to learn its direction.
4. **Internal consistency.** Something with no screen should still obey a rule: tank records sum to equipment
   totals, map bits give the stored percentage, a unit with no level-ups has its base stats.

A value confirmed by none of these is reported as inferred, or not at all.

## Completeness checklist

- Every file or slot, including finished, abandoned and empty ones
- Suspend or quicksave data (it may be further on than the real file; ask if unsure)
- Characters or vehicles: stats, items, ranks, relationships; stats against the average from growth rates
- Inventory, shop or convoy; collectibles, with what is still missing
- Maps: visited squares, the full map as a reference, items placed on it, explored percentage
- Records: times, rankings, boss times, kill counts, per-unit service records, replays or ghosts
- Story and event flags; unlocks shared between files; options and settings
- Anything in the game's own menus: galleries, sound room, support viewer, bestiary, multiplayer teams
- What is left for 100%
- Derived insight that answers a question about their play (why a run stalled)
- Every remaining non-blank byte, listed with what is known

## Report

- Order: headline figures, link to the tool, up to **five** screenshots, per-file sections, shared data,
  what is left, byte accounting, save file, appendix.
- The appendix lists every supporting file, the save and ROM SHA-256, sources with versions, layout tables,
  checks, what is not decoded, how to rebuild, and dead ends. State confidence honestly.
- Credit the artwork's owner under screenshots.
- No real-world dates are expected from GBA saves; "how to resume playing" matters less than what was done.

## Upload tool

Runs the same `decode.py` and `render.py` in the browser with Pyodide from cdn.jsdelivr.net. The save never
leaves the browser. No ROM, no screenshots, no personal notes, no appendix. Label it experimental. Catch a
wrong or damaged file with a plain message. List every module and data file it needs in `tool/index.html`.

```sh
hugo --destination WORK/site
uv run --with playwright python -I $SKILL/scripts/test_tool.py WORK/site GAME WORK/good.sav WORK/junk.sav,WORK/other.sav WORK/out.html
```

A passing `verify.py` says nothing about the tool: always run it in the browser.

## Delivering

- `uv run` for all Python. Set `PYTHONDONTWRITEBYTECODE=1` (with `-I`, pass `-B`) and check `find static -name __pycache__`.
- Before committing: `verify.py`, `hugo` build, tool test, look at the built page, no `.gba` in the site.
- Branch per game from `main`. Two branches that both edit the post should insert at different places
  (one near the top, one at the end); check with `git merge-tree --write-tree a b`.
- If commit signing fails, ask the user to unlock their signing agent; never bypass it.
- Do not put a change in a pull request description until it is pushed.
- After a merge: fast-forward `main`, rerun checks, and load the live pages.
