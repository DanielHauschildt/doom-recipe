#!/bin/bash
# State checks of a collected build for the recordings of a variant: score-recordings.sh <build> <tests folder> [more options of the game]
# Compares with <tests folder>/reference-hashes, for its own recordings and for the 8 of the IWADs.
set -u
V=$1; cd "$(dirname "$0")/../.."; D=$PWD; T=$(realpath "$2"); shift 2; B=$(realpath "${DOOM_BUILDS:-../doom-builds}/bin/heldout-$V"); O=$D/results/heldout-$V-hashes; mkdir -p "$O"
one(){ n=$1; w=$2; r=$3; x=$O/$n.txt; s=$(date +%s.%N)
  timeout 900 "$B" -iwad "$D/iwads/$w.wad" -playdemo "$r" -nodraw -statehash "$x" "${@:4}" >"$x.log" 2>&1 </dev/null; e=$?
  echo "$n exit=$e $(python3 tools/compare-hashes.py "$T/reference-hashes/$n.txt" "$x" 2>&1 | tail -3 | tr '\n' ' ') $(awk -v a="$s" -v b="$(date +%s.%N)" 'BEGIN{printf "%.1f s", b-a}')"; rm -f "$x.log"; }
{ for w in freedoom1 freedoom2; do for d in 1 2 3 4; do one $w-DEMO$d $w DEMO$d "$@" & done; done
  while read -r n w _; do [ -f "$T/$n.lmp" ] && one "$n" "$w" "$T/$n.lmp" "$@" & done < <(sed -n "/<<'L'/,/^L$/p" tools/reference/make-recordings.sh)
  wait; } | sort -V | tee "results/heldout-$V-scores.txt"
