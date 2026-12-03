# Writing skills in George (OpenCode)

**Status:** plan, 2026-12-02, awaiting owner review.
**Source:** [haowjy/creative-writing-skills](https://github.com/haowjy/creative-writing-skills),
Apache-2.0, v0.5.5 (24 skills, 11 helper agents, about 240 KB of text).

## Goal

A George session in OpenCode can do creative writing with the same know-how the
Claude Code plugin gives: craft guides, planning, review, continuity, reader
reactions. It has to fit a local model's memory (32k to 64k).

## What we found

- **OpenCode 2.4.3 loads standard skill folders** (a folder with a `SKILL.md`
  that has `name` and `description` frontmatter). Names must be lowercase with
  dashes, 1 to 64 characters. The plugin's names already follow that rule.
- **Its config takes extra skill folders:** `"skills": {"paths": [...]}`. George
  already builds the OpenCode config in `opencode_config()` (`lc_launch.py`), so
  no files have to go into the user's project or `~/.claude`.
- **Helper agents don't carry over as files.** The plugin's `agents/*.md` use
  Claude Code's format (`model: claude-opus-4-6`, Claude tool names). George
  already defines an OpenCode helper in code (`agents.images` in
  `opencode_addons()`), and the writing helpers can use the same pattern.
- **Size is the real limit.** Each skill's name and description sit in every
  prompt, and the full text loads only when a skill is used. 24 descriptions is
  already a noticeable startup cost on a 32k model, and the larger skills
  (`writing-principles` with its resources, `story-review`) are 10 to 20 KB each
  once loaded.

## Plan

### 1. Vendor a trimmed copy (`skills/writing/`)
Copy the skills George needs into the George repo, with the Apache-2.0 notice
and a `SOURCE.md` naming the upstream commit. A copy beats pointing at
`~/.claude/plugins/cache/...`: that path changes on every plugin update and is
absent on a fresh clone (which `tests/fresh_clone_check.py` exists to prove).

First set, eight skills chosen for writing work rather than project
management:

| Skill | Why |
|---|---|
| `creative-writing-craft` | prose, scene and genre guides |
| `creative-writing-modes` | draft / revise / bridge / polish modes |
| `writing-principles` | what readers want, and how AI prose fails them |
| `llm-writing` | strips default AI phrasing |
| `story-planning` | direction, outlines, structure |
| `story-review` | critique, continuity, copyedit |
| `story-memory` | keeping a story bible up to date |
| `reader-sim` | a first-time reader's reaction |

Left out for now: `kb-management`, `knowledge-layers`, `qi-layer`,
`md-validation`, `structured-artifact`, `zoom-out`, `writing-staffing`
(project scaffolding, or about running many helpers, which a single local
model can't afford).

Edits to the copy: replace Claude Code tool names (`Read`, `Bash`, `Agent`)
with OpenCode's, and drop references to skills that were left out.
Record every edit in `SOURCE.md` so an upstream update can be re-applied.

### 2. A "Writing" option at launch
After the tool pick, when OpenCode is chosen: `Writing skills? (y/N)`, and a
`--writing` flag for scripts. When on, `opencode_config()` adds
`"skills": {"paths": [<ROOT>/skills/writing]}` and the helper agents below.
When off, nothing changes, so coding sessions keep their current startup size.

### 3. Three helper agents, defined in code
Port only the helpers whose job is worth a separate conversation on a local
model, in the `agents.images` style (`mode: subagent`, system text from a
file, subagent calls denied so it can't hand work to itself):

- `critic`: one focus area per call, adversarial.
- `continuity`: reads the story bible and the new text, lists contradictions.
- `reader`: a first-time reader's reaction from a given persona.

The writer, outliner and muse stay in the main chat. On one local model a
separate writer only adds a second copy of the context.

### 4. Measure, then trim
`tests/measure_startup.py` already counts startup tokens. Run it with and
without `--writing` on the default model. Target: under 3k extra tokens at
startup. If it's over, shorten the copied descriptions (they are ours to edit).

### 5. Tests
- Unit: `--writing` adds the skills path and the three agents; without it, the
  config is byte-identical to today's.
- Unit: every vendored `SKILL.md` parses (frontmatter, valid name).
- Live (`tests/run_tests.py` style): one short writing task, such as "revise this
  paragraph for a mystery", that must load `creative-writing-craft`, checked in
  the session log.
- `fresh_clone_check.py` still passes.

### 6. Claude Code mode
Unchanged. Claude Code users keep using the plugin itself.
`claude-settings.json` keeps it off for local models unless a later
measurement says it fits.

## Open questions for the owner
1. Is the eight-skill set right, or is anything missing (e.g. `character-sim`
   for voice work)?
2. Ask at launch, or turn writing on automatically when the folder holds a
   story (e.g. a `kb/` folder or `.md` chapters)?
