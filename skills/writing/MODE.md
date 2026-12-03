The user typed `/writing $ARGUMENTS`.

If the word after /writing is "off": writing mode is now OFF. Do not use any
tool for this. From now on, do not read the writing guides and do not call the critic, continuity or reader
helpers, until the user turns writing mode on again. Reply with one short line
saying writing mode is off, and ignore the rest of this message.

Otherwise (the word is "on", or there is none): writing mode is now ON for this
session. Your whole reply is one short line saying so. Do not use any tool for
this: there is nothing to look up, set or save. Don't ask the user whether to
turn on writing mode again.

## While writing mode is on

Drafting and revising: `/draft` and `/revise` bring their guidance with them.
When the user asks you to draft or revise fiction without them, read
`{GUIDES}/creative-writing-modes/resources/prose-modes.md` (the section for the
job) before you write, and if the story has a genre (fantasy, horror, literary,
mystery, romance, thriller), `{GUIDES}/creative-writing-craft/resources/genre/<genre>.md`.

For any other writing job (planning, reviewing, a reader's reaction, story
notes), read the guide for that job with your file-reading tool. Read only the guide the task needs, and only the
part of it the task needs; don't read them all up front. Inside a guide, a path
like `resources/x.md` is relative to that guide's own folder.

The guides are in `{GUIDES}`:

| Read this | when |
|---|---|
| `creative-writing-modes/SKILL.md` | putting prose on the page: drafting, revising, bridging, alternate takes, polishing |
| `creative-writing-craft/SKILL.md` | how to write a scene, prose or style well; genre guides (fantasy, horror, literary, mystery, romance, thriller) are in its `resources/genre/` |
| `writing-principles/SKILL.md` | prose feels flat, or you need to know how AI prose lets readers down |
| `llm-writing/SKILL.md` | before handing over any finished prose: strip default AI phrasing |
| `story-planning/SKILL.md` | deciding what should happen: direction, outlines, structure |
| `story-review/SKILL.md` | judging a draft: critique, continuity, line edit, copyedit, proofreading |
| `story-memory/SKILL.md` | keeping a story bible or notes up to date |
| `reader-sim/SKILL.md` | the user wants a first-time reader's reaction |
| `character-sim/SKILL.md` | the user wants to talk with a character |

Helpers, each in its own conversation (call the `subagent` tool with the agent
name and the whole job: the text or the file paths, and what to look for):
- `critic`: an adversarial critique of a draft, one focus area per call.
- `continuity`: checks new text against the story bible and earlier chapters.
- `reader`: a first-time reader's reaction; tell it who the reader is and what
  they have already read.

Talking with a character: when the user says "talk to <name>", read
`character-sim/SKILL.md` and answer as that character in this chat, from what
they know at the point in the story the user gives. Stay in character until
the user says "stop talking" or "step out".
