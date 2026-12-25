#!/bin/bash
# Make tests/colorwar again: make-recordings.sh <chocolate-doom binary with the variants (build.sh, overrides.py)>
# The bot (colorwar-bot.c) plays, and the recordings are then played back for the state checks.
set -euo pipefail
B=$(realpath "$1"); cd "$(dirname "$0")/../.."; O=$PWD/tests/colorwar; X=$(mktemp -d); mkdir -p "$O/reference-hashes"
export HOME=$X SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy DOOM_OVERRIDE=colorwar; Q="-nosound -nomusic -nodraw"
head(){ python3 -c "import sys; s,e,m,t=map(int,sys.argv[1:5]); c=open(sys.argv[5],'rb').read()[:4*t] if len(sys.argv)>5 else bytes(4*t); sys.stdout.buffer.write(bytes([109,s-1,e,m,0,0,0,0,0,1,0,0,0])+c+b'\x80')" "$@"; }
while read -r n w s e m t seed give; do
  head "$s" "$e" "$m" "$t" > "$X/empty.lmp"
  (cd "$X"; DOOM_BOT=$X/cmd DOOM_BOT_SEED=$seed ${give:+env DOOM_BOT_GIVEUP=$give} "$B" -iwad "$OLDPWD/iwads/$w.wad" -timedemo empty.lmp $Q >/dev/null 2>&1 </dev/null || true)
  head "$s" "$e" "$m" "$t" "$X/cmd" > "$O/$n.lmp"
  (cd "$O"; "$B" -iwad "$OLDPWD/iwads/$w.wad" -timedemo "$n.lmp" $Q -statehash "reference-hashes/$n.txt" >/dev/null 2>&1 </dev/null || true)
done <<'L'
paint1 freedoom2 4 1 1 10500 15
paint2 freedoom2 4 1 2 10500 23 5000
paint3 freedoom1 4 3 1 16500 22
paint4 freedoom1 4 3 1 14000 15
paint5 freedoom1 4 1 8 16717 43
paint6 freedoom2 5 1 17 14000 38
paint7 freedoom2 5 1 30 10500 51
paint8 freedoom2 4 1 32 10500 46
paint9 freedoom1 4 3 8 14000 15
L
for w in freedoom1 freedoom2; do for d in 1 2 3 4; do
  "$B" -iwad "iwads/$w.wad" -timedemo DEMO$d $Q -statehash "$O/reference-hashes/$w-DEMO$d.txt" >/dev/null 2>&1 </dev/null || true
done; done
