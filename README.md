# doom-spec: rebuild DOOM from a spec

This repository is a complete behavioral specification of the DOOM engine. An agent or a
person can use it to write a **demo-exact** reimplementation in any language, from this
description alone. It describes behavior only and contains no code. It was written by studying
the original GPLv2 source, so it isn't a clean-room work and stays under GPLv2. The result loads a user-supplied IWAD: the free
[Freedoom](https://freedoom.github.io) IWADs, or an original `DOOM.WAD`/`DOOM2.WAD`.

"Exact" is measurable: every implementation writes a hash of the full game state after
every tic (`spec/14`). Those hashes are compared with hashes from a reference port that
is known to be exact. That reference is Chocolate Doom plus the same hash code, built by
`tools/reference/`.

## Contents

| Path | What |
|---|---|
| `spec/00-conventions.md` | **Start here.** Notation, integer semantics, chapter map |
| `spec/01`–`12` | The engine, subsystem by subsystem: loop, math, WAD, objects, collision, monsters, weapons, sectors, renderer, UI, sound, demos/saves |
| `spec/13-conformance.md` | Which original behavior to target, decisions, acceptance tests, **build order** |
| `spec/14-state-hash.md` | Per-tic state hash and the command-line interface every build must offer |
| `spec/15-iwad-dehacked.md` | The DEHACKED subset that the Freedoom IWADs need |
| `variants/` | New behavior, one file per game variant. See `variants/README.md` for how spec, variant, build and artifact depend on each other |
| `data/` | Exact tables extracted from the GPL source (states, things, trig, RNG, …) |
| `reference-hashes/` | Reference hashes for all 8 Freedoom demos (38,897 tics) |
| `tools/extract_tables.py`, `tools/plain_data.py` | Regenerate `data/`: extract the values from the GPL source, then give them plain labels |
| `tools/reference/` | Builds the reference port (Chocolate Doom + state hash) |
| `tools/compare-hashes.py` | Scores a build: sync tics, first desync, which chapter to look at |
| `.claude/skills/pure-spec/` | How to write the spec: behavior only, no code. Checked by `tools/check-pure.py` |
| `gtm/`, `ads/` | Go-to-market plans and ad material. Not part of the spec; large media is in Git LFS |
| `GOAL.md` | The full task: four builds (Rust, WAT, WGSL/wgpu, Forth), videos, benchmark, self-improving spec loop |
| `iwads/` | Not committed. Run `tools/fetch-freedoom.sh` |

**No generated code in this repo.** Engines built from the spec live in the separate private repo
`doom-builds`, cloned next to this one (or set `DOOM_BUILDS`). Each has a `BUILD.md` with the technical
details, which names a variant and a commit of this repo, and a `src/` with the result. `tools/start-build.sh <build> <new user>` starts a fresh agent with exactly that `BUILD.md`, the variant, the spec and
the IWADs. Build agents never see any generated code.

## Quick start for an implementing agent

1. Read `spec/00` and `spec/13`. Then follow the build order in `spec/13.3`.
2. `tools/fetch-freedoom.sh` downloads the test IWADs.
3. After the game logic is in place, score the build:
   ```
   your-engine -iwad iwads/freedoom2.wad -playdemo DEMO1 -nodraw -statehash out.txt
   tools/compare-hashes.py reference-hashes/freedoom2-DEMO1.txt out.txt
   ```

Rule for the self-improving loop: if a desync is caused by a gap or error in the spec,
fix **the spec** and record it in `spec/CHANGELOG.md`. Don't silently patch the build.

## Status

- Spec: 17 chapters, about 7,800 lines, behavior only. `spec/00` §1.1 says what must be exact and what is free. Data tables were extracted and checked.
- Many claims that the agents wrote from memory have been checked against Chocolate
  Doom: the overflow emulations, renderer details and sound formats (list in
  `spec/13.1`).
- Reference hashes: generated for all Freedoom demos.
- Results of the zero-shot builds: `results/scoreboard.md`. Not done yet: the benchmark (see `GOAL.md`).

## License

GPLv2 (`LICENSE-GPLv2.txt`). The spec and data are derived from id Software's GPL
release of the DOOM source (linuxdoom-1.10), and the reference tooling builds on Chocolate
Doom (GPLv2). No game assets are included. Freedoom is BSD-licensed and is downloaded
separately.
