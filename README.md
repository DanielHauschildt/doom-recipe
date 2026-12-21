# DOOM recipe: a Freedoom engine from a spec

**Try it:** [play one build in the browser](https://danielhauschildt.com/posts/20261221152000-can-it-generate-doom/#on-your-own-graphics-card) (needs WebGPU) ·
[build your own with one prompt](https://danielhauschildt.com/posts/20261221152000-can-it-generate-doom/#build-it-yourself) ·
[the article: Can it generate DOOM?](https://danielhauschildt.com/posts/20261221152000-can-it-generate-doom/)

This repository is a complete behavioral specification of an engine for the Freedoom game files, which behaves exactly like id Software's GPL DOOM engine. An agent or a
person can use it to write a **demo-exact** reimplementation in any language, from this
description alone. It describes behavior only and contains no code. It was written by studying
the original GPLv2 source, so it isn't a clean-room work and stays under GPLv2. The result loads a user-supplied IWAD: the free
[Freedoom](https://freedoom.github.io) IWADs, or an original `DOOM.WAD`/`DOOM2.WAD`.

**The recipe stands alone:** `spec/`, `data/` and `variants/` hold behavior only, with no tests or validations. Builds are
generated from the recipe alone.

Checks live apart, in `checks/`, and build agents never get them. They were used to write the recipe and are used to score
builds: a build that is to be scored also gets the test interface `checks/state-check.md` (named in its `BUILD.md`) and writes a hash of
the full game state after every tic. Those hashes are compared with hashes from a reference port, Chocolate Doom plus the same hash
code, built by `tools/reference/`. A reference is optional for the method: builds can also be checked against each other.

## Contents

The public copy of this repo holds the recipe (`spec/`, `data/`, `variants/`) and `tools/`. Paths marked † are not in it.

| Path | What |
|---|---|
| `spec/00-conventions.md` | **Start here.** Notation, integer semantics, chapter map |
| `spec/01`–`12` | The engine, subsystem by subsystem: loop, math, WAD, objects, collision, monsters, weapons, sectors, renderer, UI, sound, demos/saves |
| `spec/13-conformance.md` | Which original behavior to target, decisions, order of reading. There is no chapter 14 |
| `spec/15-iwad-dehacked.md` | The DEHACKED subset that the Freedoom IWADs need |
| `variants/` | New behavior, one file per game variant. See `variants/README.md` for how spec, variant, build and artifact depend on each other |
| `checks/` † | **Not part of the recipe.** Checks moved out of the chapters and variants, the test interface `state-check.md`, and how builds are scored |
| `data/` | Exact tables extracted from the GPL source (states, things, trig, RNG, …) |
| `reference-hashes/` † | Reference hashes for all 8 Freedoom demos (38,897 tics) |
| `tools/extract_tables.py`, `tools/plain_data.py` | Regenerate `data/`: extract the values from the GPL source, then give them plain labels |
| `tools/reference/` | Builds the reference port (Chocolate Doom + state hash) |
| `tools/compare-hashes.py` | Scores a build: sync tics, first desync, which chapter to look at |
| `iwads/` | Not committed. Run `tools/fetch-freedoom.sh` |

**No generated code in this repo.** Engines built from the spec live in a separate repo,
`doom-builds` (not public yet), cloned next to this one (or set `DOOM_BUILDS`). Each has a `BUILD.md` with the technical
details, which names a variant and a commit of this repo, and a `src/` with the result. `tools/start-build.sh <build> <new user>` starts a fresh agent with exactly that `BUILD.md`, the variant, the spec and
the IWADs. Build agents never see any generated code.

## Quick start

1. An implementing agent reads `spec/00` and `spec/13`, then follows the order of reading in `spec/13.3`.
2. `tools/fetch-freedoom.sh` downloads the Freedoom IWADs.
3. Scoring happens outside the build, with the test interface of `checks/state-check.md` (†):
   ```
   your-engine -iwad iwads/freedoom2.wad -playdemo DEMO1 -nodraw -statehash out.txt
   tools/compare-hashes.py reference-hashes/freedoom2-DEMO1.txt out.txt
   ```

Rule for the self-improving loop: if a desync is caused by a gap or error in the spec,
fix **the spec** and record it in `spec/CHANGELOG.md`. Don't silently patch the build.

## Status

- Spec: 16 chapters (00–13, 15, 16), behavior only, without checks (since 2026-12-17; `checks/`). `spec/00` §1.1 says what must be exact and what is free. Data tables were extracted and checked.
- Many claims that the agents wrote from memory have been checked against Chocolate
  Doom: the overflow emulations, renderer details and sound formats (list in
  `spec/13.1`).
- Reference hashes: generated for all Freedoom demos.
- Results of the zero-shot builds: `results/scoreboard.md` (†). Not done yet: the benchmark.

## License

GPLv2 (`LICENSE-GPLv2.txt`). The spec and data are derived from id Software's GPL
release of the DOOM source (linuxdoom-1.10), and the reference tooling builds on Chocolate
Doom (GPLv2). No game assets are included. Freedoom is BSD-licensed and is downloaded
separately.
