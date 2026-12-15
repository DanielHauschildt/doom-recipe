#!/usr/bin/env python3
"""Follow a sandbox build live, read-only: watch.py <user> <variant>. Closing it does not stop the build."""
import json, re, subprocess, sys, time
U, V = sys.argv[1:]; W = f"/home/{U}/work/{V}"
clean = lambda s, n: re.sub(r"[\x00-\x1f\x7f-\x9f]+", " ", str(s)).strip()[:n]
sudo = ["sudo", "-n"]
print(f"\x1b]0;{V}\x07\x1b[1mDOOM in {V}, built from the spec by a fresh agent ({U}). View only.\x1b[0m\n", flush=True)
while subprocess.run(sudo + ["test", "-f", W + "-session.jsonl"]).returncode: time.sleep(1)
p = subprocess.Popen(sudo + ["tail", "-n", "+1", "-F", W + "-session.jsonl"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
for line in p.stdout:
    try: e = json.loads(line)
    except ValueError: continue
    if e.get("type") == "assistant":
        sub = "  │ " if e.get("parent_tool_use_id") else ""
        for b in e["message"]["content"]:
            if b["type"] == "text" and b["text"].strip(): print(f"\n{sub}\x1b[1m●\x1b[0m {clean(b['text'], 1500)}", flush=True)
            elif b["type"] == "tool_use":
                i = b["input"]; print(f"{sub}\x1b[36m{b['name']}\x1b[0m \x1b[2m{clean(i.get('description') or i.get('file_path') or i.get('command') or '', 150)}\x1b[0m", flush=True)
    elif e.get("type") == "result":
        print(f"\n\x1b[1mFINISHED: {clean(e.get('subtype'), 40)}, ${e.get('total_cost_usd', 0):.2f}, {e.get('duration_ms', 0) / 6e4:.0f} min\x1b[0m\n{clean(e.get('result'), 3000)}", flush=True); break
p.terminate()
try: input("\nPress Enter to close. ")
except EOFError: pass
