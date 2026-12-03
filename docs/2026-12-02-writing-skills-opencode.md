# Writing skills in George (OpenCode)

**Status:** built 2026-12-03. Live on the default local model: `/writing on|off`, the ask-once offer, coding (no offer) and `/draft` `/revise` (prose, no tool calls) pass. The model skipped "read the guide first", so `/draft` and `/revise` carry their guidance inside the command instead; it still writes em dashes whatever it is told. Not tried live: the helpers, `--writing` in the TUI.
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

First set, nine skills chosen for writing work rather than project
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
| `character-sim` | talk with a character in their voice, to find their dialogue |

Left out for now: `kb-management`, `knowledge-layers`, `qi-layer`,
`md-validation`, `structured-artifact`, `zoom-out`, `writing-staffing`
(project scaffolding, or about running many helpers, which a single local
model can't afford).

Edits to the copy: replace Claude Code tool names (`Read`, `Bash`, `Agent`)
with OpenCode's, and drop references to skills that were left out.
Record every edit in `SOURCE.md` so an upstream update can be re-applied.

### 2. Writing mode: `/writing` (or `/writing-mode`), and the AI offers it
Owner decision 2026-12-02: a toggle inside the session, not a question at launch.

**Step 0, verify first.** OpenCode 2.4.3's own text says "Skills are invoked as
slash commands", and its config takes skill folders and plugin commands. Before
building anything, confirm by hand which of these makes `/writing` work: a skill
named `writing`, or a custom command. Use whichever OpenCode supports natively.
Its build also contains Claude Code plugin-format handling (plugin commands,
agent paths relative to the plugin root). If it can load the Claude plugin
as-is, part of step 1 may not be needed. Check that too.

**How it works:**
- George always registers one tiny skill folder, `skills/mode/`, holding
  `writing` and `writing-mode` (same body, two names, so both commands work).
  That is the only startup cost: two short descriptions, well under 200 tokens.
- The nine writing skills from step 1 are **not** registered as skills. The
  `writing` body lists their files with a one-line "read this when..." each, and
  the model reads them with its file tool only when the task needs them. So
  coding sessions pay nothing for them.
- `/writing` (or `/writing on`): the body tells the model that writing mode is
  on, which guide to read for drafting, revising, planning or review, and that
  the three helpers below are available.
- `/writing off`: the model stops reading the guides and stops using the
  helpers. **Limit, stated plainly:** text already read stays in the chat
  until OpenCode compacts it. Off stops further use; it doesn't free memory.
  A fresh window is the clean reset.
- `--writing` flag on `lc_launch.py`: starts the session with `/writing` already
  sent, for scripts.

**The AI offers it.** One rule in `opencode-notes.md` (and in the skill's
description): *if writing mode is off and the user is drafting or revising
fiction (a story, scene, chapter or dialogue), ask once: "This looks like
story writing. Turn on writing mode?" If they say no, don't ask again in this
session.* Ask, never switch on silently. Code comments, commit messages, docs
and READMEs are not prose for this rule.
- Risk: small local models follow such a rule unevenly. Test it live (step 5)
  on the default model. If it misses or over-asks, tighten the wording before
  trying anything heavier.

### 3. Three helper agents, defined in code
Port only the helpers whose job is worth a separate conversation on a local
model, in the `agents.images` style (`mode: subagent`, system text from a
file, subagent calls denied so it can't hand work to itself):

- `critic`: one focus area per call, adversarial.
- `continuity`: reads the story bible and the new text, lists contradictions.
- `reader`: a first-time reader's reaction from a given persona.

The writer, outliner, muse and character talk stay in the main chat. A
character talk *is* the conversation with the user, so it can't run in a
helper's separate conversation; `/writing` lists it as "say *talk to <name>*",
and "stop talking" or "step out" ends it. On one local model a
separate writer only adds a second copy of the context.

### 4. Measure, then trim
`tests/measure_startup.py` already counts startup tokens. Measure a plain
session before and after this change (target: under 200 extra tokens at
startup), and the cost of `/writing` itself plus one guide read.

### 5. Tests
- Unit: the config always holds the `skills/mode` path and the three agents;
  `--writing` only adds the opening `/writing`.
- Unit: every file the `writing` body names exists (a renamed guide would
  otherwise fail silently mid-session).
- Unit: every vendored `SKILL.md` parses (frontmatter, valid name).
- Live (`tests/run_tests.py` style), on the default model:
  - `/writing`, then "revise this paragraph for a mystery": the log shows the
    mystery guide being read.
  - With writing mode off, "write the opening scene of a ghost story": the
    model asks the question once, and doesn't ask again after "no".
  - A coding task ("fix this function"): no question.
  - `/writing off`, then a revise request: no guide is read.
- `fresh_clone_check.py` still passes.

### 6. Claude Code mode
Unchanged. Claude Code users keep using the plugin itself.
`claude-settings.json` keeps it off for local models unless a later
measurement says it fits.

## Decided (2026-12-02)
- Toggle with `/writing` or `/writing-mode`, inside the session.
- The AI asks to turn it on when the user seems to be writing fiction prose.
- `character-sim` is in the set (owner, 2026-12-02: a way to find character dialogue).
