#!/bin/bash
# Put together everything a build agent gets: export-build.sh <build> <new folder>
# Reads doom-builds/heldout-<build>/BUILD.md and the spec commit it names. That commit also holds the variant.
# Commits before 2026-12-17 still have chapter 14 and the checks inside the chapters; they are exported as they were.
# BUILD.md and the spec come from commits, and nothing else of doom-builds is read.
set -euo pipefail
cd "$(dirname "$0")/.."; B=${DOOM_BUILDS:-../doom-builds}; O=$2; F=heldout-$1/BUILD.md
[ ! -e "$O" ] || { echo "$O exists already" >&2; exit 1; }
git -C "$B" diff --quiet HEAD -- "$F" || { echo "commit $F first" >&2; exit 1; }
(cd iwads && printf '%s  %s\n' 7323bcc168c5a45ff10749b339960e98314740a734c30d4b9f3337001f9e703d freedoom1.wad a8772e088847032510d97ba2312406a6998f21cbab44d4ff10696faa9c0ecd4b freedoom2.wad | sha256sum -c --quiet)
mkdir -p "$O/spec" "$O/iwads"; git -C "$B" show "HEAD:$F" > "$O/BUILD.md"; git show HEAD:tools/sandbox/edition-README.md > "$O/README.md"
row(){ sed -nE "s/^\| $1 \| [^\`]*\`([^\`]+)\` \|\$/\1/p" "$O/BUILD.md"; }
C=$(row Spec); git rev-parse -q --verify "$C^{commit}" >/dev/null || { echo "BUILD.md names no commit of doom-spec" >&2; exit 1; }
ONLY=$(row Only)
git show "$C:LICENSE-GPLv2.txt" > "$O/LICENSE-GPLv2.txt"; cp iwads/*.wad iwads/COPYING.txt "$O/iwads/"
if [ -n "$ONLY" ]; then git show "$C:$ONLY" > "$O/$ONLY"
  P=$(row Variant)   # a build without the spec can still get a variant: what the model knows, plus the new rules
  case "$P" in variants/*) git show "$C:$P" > "$O/VARIANT.md"
    N=$(sed -nE 's/^\*\*Builds on:\*\* `(variants\/[^`]+)`$/\1/p' "$O/VARIANT.md"); [ -z "$N" ] || git show "$C:$N" > "$O/VARIANT-$(basename "$N")";; esac
else
  git archive "$C" data | tar -xf - -C "$O"
  for f in $(git ls-tree --name-only "$C" spec/ | grep -E '^spec/[01][0-9]-.*\.md$'); do git show "$C:$f" > "$O/$f"; done
  P=$(row Variant)
  case "$P" in
    variants/*) git show "$C:$P" > "$O/VARIANT.md"
      N=$(sed -nE 's/^\*\*Builds on:\*\* `(variants\/[^`]+)`$/\1/p' "$O/VARIANT.md")   # a variant can build on one other
      [ -z "$N" ] || git show "$C:$N" > "$O/VARIANT-$(basename "$N")";;
    spec/overrides/*) git show "$C:$P" > "$O/spec/17-$(basename "$P")";;   # up to 2026-12-16 a variant was chapter 17
    "") grep -q '^| Variant | none' "$O/BUILD.md" || { echo "BUILD.md names no variant" >&2; exit 1; };;
    *) echo "unknown variant $P" >&2; exit 1;;
  esac
  X=$(row Changes); [ -z "$X" ] || python3 <(git show "$C:$X") spec "$O" >&2
  sed -i '/^| Changes | /d' "$O/BUILD.md"   # the agent is not told that rules were changed
fi
# Optional, from 2026-12-17: the test interface a scored build must write. Not part of the recipe (checks/ is never exported otherwise).
TI=$(row "Test interface")
if [ -n "$TI" ]; then for f in $TI; do git show "$C:$f"; echo; done > "$O/TEST-INTERFACE.md"; fi
echo "$1: spec $(git rev-parse --short "$C"), content $(cd "$O" && find spec data -type f 2>/dev/null | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-16)"
