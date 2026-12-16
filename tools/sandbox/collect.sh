#!/bin/bash
# Archive a finished sandbox build: collect.sh <user> <variant>. Copies only committed source (to src/, next to BUILD.md), the transcript and the binary.
set -eu
U=$1; V=$2; D=$(cd "$(dirname "$0")/../.." && pwd); B=${DOOM_BUILDS:-$D/../doom-builds}; A=$B/heldout-$V; T=$B/transcripts; W=/home/$U/work
[ -f "$A/BUILD.md" ] || { echo "no $A/BUILD.md" >&2; exit 1; }
[ ! -e "$A/src" ] || { echo "$A/src exists already" >&2; exit 1; }
mkdir -p "$A/src" "$T" "$B/bin"
sudo -n cat "$W/$V-exit.txt" "$W/$V-start.txt"
echo "uncommitted files:"; sudo -n git -c safe.directory='*' -C "$W/$V" status --short | head
sudo -n git -c safe.directory='*' -C "$W/$V" archive HEAD | tar -C "$A/src" -xf -
sudo -n cat "$W/$V-session.jsonl" > "$T/heldout-$V.jsonl"
sudo -n tar -C "/home/$U/.claude/projects" -czf - . > "$T/heldout-$V-projects.tgz"
if sudo -n test -f "$W/$V/target/release/doom-rs"; then
  sudo -n cat "$W/$V/target/release/doom-rs" > "$B/bin/heldout-$V"
else   # other languages: the project folder has one executable doom-<language>; build there (make), then run it from the copy
  E=$(find "$(realpath "$A/src")" -maxdepth 1 -type f -name 'doom-*' -perm -u+x | head -1); [ -n "$E" ] || { echo "no executable doom-* in $A/src" >&2; exit 1; }
  printf '#!/bin/bash\nexec "%s" "$@"\n' "$E" > "$B/bin/heldout-$V"
fi
chmod 755 "$B/bin/heldout-$V"
python3 -I - "$T/heldout-$V.jsonl" <<'PY'
import json,sys
for l in open(sys.argv[1]):
    try: e=json.loads(l)
    except ValueError: continue
    if e.get("subtype")=="init": print("init: skills",len(e["skills"]),"mcp",len(e["mcp_servers"]),"memory",e.get("memory_paths"),"tools",e["tools"])
    if e.get("type")=="result":
        m=e.get("modelUsage") or {}
        print("result:",e.get("subtype"),"$%.2f"%e.get("total_cost_usd",0),"%.0f min"%(e.get("duration_ms",0)/6e4),e.get("subagent_stats",{}).get("killed"))
        for k,u in m.items(): print(" ",k,"cache read %.1fM write %.2fM out %.2fM"%(u["cacheReadInputTokens"]/1e6,u["cacheCreationInputTokens"]/1e6,u["outputTokens"]/1e6))
        print(e.get("result"))
PY
echo "lines of code: $(find "$A" -type f \( -name '*.rs' -o -name '*.f90' -o -name '*.pl' -o -name '*.c' \) -print0 | xargs -0 cat | wc -l)"
