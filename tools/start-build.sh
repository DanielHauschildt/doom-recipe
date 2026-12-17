#!/bin/bash
# Start the build that doom-builds/heldout-<build>/BUILD.md describes, in a new sandbox: start-build.sh <build> <new user>
# The agent gets BUILD.md, the variant, the spec and the IWADs. Its whole instruction is the sentence below.
set -euo pipefail
cd "$(dirname "$0")/.."; V=$1; U=$2; H=/home/$U; X=$(mktemp -d)/in; tools/export-build.sh "$V" "$X"
sudo -n tools/sandbox/add-sandbox.sh "$U" ~/.claude/.credentials.json "$X"
echo 'Carry out the task in ~/spec/BUILD.md. The folder ~/spec is read-only. Work in the current folder.' | sudo -n tee "$H/task-$V.md" >/dev/null
sudo -n cp tools/sandbox/run-vanilla.sh "$H/"; sudo -n mkdir -p "$H/work/$V"
sudo -n chmod 755 "$H/run-vanilla.sh"; sudo -n chown -R "$U:" "$H/work" "$H/run-vanilla.sh" "$H/task-$V.md"
for p in "$HOME" /tmp/claude-1000; do ! sudo -n -u "$U" ls "$p" >/dev/null 2>&1 || { echo "$U can read $p, not starting" >&2; exit 1; }; done
! sudo -n -u "$U" curl -sm5 https://github.com -o /dev/null || { echo "$U has network access, not starting" >&2; exit 1; }
BU=$(sed -nE 's/^\| Budget \| \$([0-9]+) \|$/\1/p' "$X/BUILD.md"); BU=${BU:-60}
sudo -n systemd-run --collect --unit="doom-build-$V" "$PWD/tools/sandbox/build.sh" "$U" "$V" vanilla "$BU"; echo "budget \$$BU"
echo "follow it: python3 tools/sandbox/watch.py $U $V"
