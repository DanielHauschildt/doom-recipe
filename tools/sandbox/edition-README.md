# Everything you may use

- `BUILD.md`: the technical side: what to build with which tools, and what to deliver. Start here.
- `VARIANT.md`: the new behavior. Where it differs from the spec, the variant wins. Some builds have none.
- `VARIANT-<name>.md`: only if `VARIANT.md` says that it builds on this other variant. That one applies too, after `VARIANT.md` and
  before the spec.
- `spec/`: the behavior of the base game. `data/`: its exact tables.
- `TEST-INTERFACE.md`: only if `BUILD.md` names it. The output a scored build must write. It is not part of the game.
- `iwads/`: the Freedoom 0.13 IWADs (BSD license, see `iwads/COPYING.txt`).
- `LICENSE-GPLv2.txt`: the spec is derived from id Software's GPL release.

There is no source code, no reference implementation and no reference output here, and there is no network access except to the
model API.
