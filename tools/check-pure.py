#!/usr/bin/env python3
"""Report code and source names left in the spec: check-pure.py [file …]. Default: all chapters and variants.
Rule: the spec describes behavior only, with no code, pseudocode or names from the source. Exit status 1 if anything is found."""
import glob, os, re, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
files = sys.argv[1:] or sorted(glob.glob(root + "/spec/[01]*.md") + glob.glob(root + "/variants/*.md"))
RULES = [
    ("code block", r"^\s*(```|~~~)(?!text)\S*\s*$"),
    ("source function", r"\b(?:[APGRSTVWMDIFZ]|EV|PIT|PTR|AM|ST|HU|WI|STlib|HUlib|MIDI|OPL)_[A-Za-z]\w+\b(?!\.)"),
    ("source file", r"\b[a-z]+_?[a-z]+\d?\.[ch]\b|linuxdoom|Chocolate"),
    ("source constant", r"\b(?:MF|MT|ML|MTF|SPR|S|ANG|FRAC|GS|GA|PST|CF|BT|DI|SIL|KEY|WIF?|NUM|MAX|BASE)_?[A-Z][A-Z0-9_]{2,}\b|\b(?:sfx|mus|wp|am|pw|it|sk|exe|ga|ev|ps)_[a-z]\w*\b"),
    ("operator", r":=|&&|\|\||->|<<|>>|(?<![=<>!])==(?!=)|!=|\+=|-=|&="),
    ("field or variable", r"\b(?:mo|mobj|actor|target|player|players|sector|sec|line|thing|info|cmd|psp)\.[a-z]\w*|\b(?:mobjs?|mobjinfo|thinkers?|psprites?|ticcmds?|numspechit|validcount|spechit|tm[a-z]+z?|floorz|ceilingz|mom[xyz]|fixed_t|angle_t|finesine|finecosine|boolean|struct|int32|uint32)\b"),
]
# names that are in the game files or in the settings file, not in the source
DATA_NAMES = re.compile(r"`STORM(?: READY)?`|`(?:F_SKY1|sfx_volume|S_START|S_END|SS_START|F_START|F_END|SIDEDEFS|D_[A-Z0-9]+|M_[A-Z0-9]+|ST[A-Z0-9]+|WI[A-Z0-9]+)`")
total = 0
for f in files:
    counts, shown = {}, []
    text = re.sub(r"(?ms)^```text\n.*?^```$", lambda m: "\n" * m[0].count("\n"), open(f, encoding="utf-8").read())   # sample output is fine
    for n, line in enumerate(text.split("\n"), 1):
        line = DATA_NAMES.sub("", line)
        for name, rx in RULES:
            m = re.search(rx, line.rstrip("\n"))
            if m:
                counts[name] = counts.get(name, 0) + 1
                if len(shown) < (40 if sys.argv[1:] else 0): shown.append(f"  {n}: {name}: {line.strip()[:110]}")
    total += sum(counts.values())
    print(f"{os.path.relpath(f, root):40} {sum(counts.values()) or 'clean'}  " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    print("\n".join(shown), end="\n" if shown else "")
sys.exit(1 if total else 0)
