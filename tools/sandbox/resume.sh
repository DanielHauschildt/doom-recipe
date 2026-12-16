#!/bin/bash
# Continue a build that stopped for an outside reason (usage limit, expired sign-in): resume.sh <user> <build> [budget in $, default 60; the budget counts the session's earlier cost too]
# The agent gets only the word "continue" in its own session: no scores, no hints. Output is appended to the same session file.
set -eu
U=$1; V=$2; B=${3:-60}; W=/home/$U/work; T=$(cd "$(dirname "$0")" && pwd)
I=$(sudo -n grep -om1 '"session_id":"[^"]*"' "$W/$V-session.jsonl" | cut -d'"' -f4); [ -n "$I" ] || { echo "no session id" >&2; exit 1; }
echo "resume $I" | sudo -n tee -a "$W/$V-start.txt" >/dev/null
sudo -n systemd-run --collect --unit="doom-build-$V" "$T/run-isolated.sh" "$U" bash -c 'cd ~/work/'"$V"' && date -Is >> ~/work/'"$V"'-start.txt
~/run-vanilla.sh --max-budget-usd '"$B"' --resume '"$I"' -p continue --model claude-opus-5-5 --output-format stream-json --verbose < /dev/null >> ~/work/'"$V"'-session.jsonl 2>> ~/work/'"$V"'-session.err
echo "exit $?" > ~/work/'"$V"'-exit.txt; date -Is >> ~/work/'"$V"'-start.txt'
