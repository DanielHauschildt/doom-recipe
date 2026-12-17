# Spec, variant, build, artifact

| Step | Question | Where | Refers to |
|---|---|---|---|
| 1. **Spec** | How does the game behave? | `spec/`, `data/` | nothing |
| — **Checks** | How do we know a build is right? Not part of the recipe, never given to a build agent | `checks/` | the spec and variants |
| 2. **Variant** | What is different in this one? | `variants/<variant>.md`, here | the spec |
| 3. **Build** | How is it made? Language, platform, tools, what to deliver | `doom-builds/<build>/BUILD.md` | one variant, and one commit of this repo, which fixes the variant and the spec |
| 4. **Artifact** | What comes out? | `doom-builds/<build>/src/`, and the game made from it | made from steps 1 to 3 only |

An agent writes the source code from the build, the variant and the spec. The command in `BUILD.md` makes the game from the source code.
The source code is never edited by hand and never taken from another build. Changes are made in steps 1 to 3, and the artifact is made again.

One spec has many variants, and one variant can have many builds, such as Rust and a browser version.

A variant can build on one other variant: the line `**Builds on:**` at its top names it, and the agent gets both.

**What goes where.** A variant is written like the spec: behavior only, no code and no checks (those go to `checks/variants/`) (`.claude/skills/pure-spec`). A language, a tool or a
platform belongs in `BUILD.md`. The three kinds of rules in `spec/00` §1.1 (exact; exact result, free method; free) apply to variants too. A `BUILD.md` adds no behavior.

Builds up to 2026-12-16 name their variant by its old place, `spec/overrides/`, because the commit they name has it there.
