# Writing guides: where they come from

- **Source:** https://github.com/haowjy/creative-writing-skills by Jimmy Yao (haowjy)
- **Licence:** Apache-2.0, copy in `LICENSE` in this folder.
- **Version taken:** plugin release 0.5.5, as installed by Claude Code
  (`~/.claude/plugins/cache/cw/creative-writing-skills/0.5.5`), copied 2026-12-03.
  Upstream `main` was then at `0ffb394` (tag v0.11.1); this copy has not been
  compared with that newer release.

## What George uses

Nine of the plugin's skills, copied whole into the folders of the same name:
`creative-writing-craft`, `creative-writing-modes`, `writing-principles`,
`llm-writing`, `story-planning`, `story-review`, `story-memory`, `reader-sim`,
`character-sim`. They are **not** registered as OpenCode skills: `/writing`
(`MODE.md`) lists them and the model reads them as files when the task needs one.

`helpers/critic.md`, `helpers/continuity.md` and `helpers/reader.md` are George's
own system prompts for its three helper agents, written from the plugin's
`agents/critic.md`, `agents/continuity-checker.md` and `agents/reader-sim.md`
(reworded; Claude Code tool lists, `/md-validation`, `meridian kg` and kb/vocab
references dropped; each points at the guide files instead of skills).
`MODE.md` is George's own, and so are `commands/draft.md` and `commands/revise.md`:
their `{{include path#Section}}` lines are filled in from the guides above when
George starts, so an upstream edit to those sections reaches the commands.

## Changes to the copied files (Apache-2.0 §4(b))

Re-apply these after copying a newer upstream release.

1. **Links to skills George left out, removed:**
   - `llm-writing/SKILL.md`: the two lines "Load `/intent-modeling` …" and
     "Load `/information-hierarchy` …".
   - `story-memory/resources/story-reference-writing.md`: ", and `/shared-dao`
     for vocabulary discipline" → ".".
   - `story-memory/SKILL.md` description: "If you are @kb-lead, load this" →
     "Load this".
2. **Skill links became file paths:** every `` `/<guide>` `` naming one of the
   nine guides became `` `<guide>/SKILL.md` `` (7 files), since here they are
   files, not skills.
3. **Upstream broken links, fixed:**
   - `story-planning/SKILL.md`: three lines all pointed at
     `resources/story-planning.md`, which does not exist. Now
     `resources/creative-direction.md`, `resources/brainstorming.md` and
     `resources/story-architecture.md`, matching each line's description.
   - `writing-principles/SKILL.md` and
     `creative-writing-modes/resources/prose-modes.md`: `resources/prose-writing.md`,
     `resources/scene-construction.md` and `resources/style-analysis.md` meant
     the craft guide's files; they now say `creative-writing-craft/resources/…`.
4. Line endings normalised to LF in the edited files.

`tests/unit/test_writing_mode.py` checks that every guide link resolves and
that no `` `/skill` `` link is left, so a re-copy that misses a step fails there.
