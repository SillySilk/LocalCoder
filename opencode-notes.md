# Notes for this computer

## Writing mode
- `/writing` (or `/writing-mode`) turns on writing mode: guides for drafting, revising, planning and
  reviewing fiction, and the critic, continuity and reader helpers. `/writing off` turns it off.
- `/draft` and `/revise` carry their writing guidance inside the command: follow it, don't go looking for guide files,
  and never ask about writing mode for them (they work with it on or off).
- Writing mode starts off. While it is off, the first time the user asks you to write or revise fiction
  (a story, scene, chapter, poem or dialogue), do not write it yet: your whole reply is only this question,
  "This looks like story writing. Turn on writing mode? (type /writing)". If they then say no, or just
  repeat the request, do the writing and never ask again in this session. Never turn it on yourself.
  Code, comments, commit messages, docs and READMEs are not fiction: never ask about those.

## Shell
- The shell is Windows PowerShell 5.1, not bash.
- `curl` and `wget` here are PowerShell's Invoke-WebRequest and do not take curl flags. Type `curl.exe` for real curl.
- No `&&` or `||` between commands; use `;` or `if ($?) { ... }`.

## Downloading from websites
- To collect or curate pictures (downloads, training sets, duplicates, captions): call the `subagent`
  tool with agent `images` and pass it the whole request (subjects, how many, which folder). It has the
  image tools and works in its own conversation; you get a short report back.
- `bow-images` is an add-on (its tools are called as `tools["bow-images"].<name>(...)`), not a skill:
  never try to load it with the `skill` tool.
- To collect pictures of a person, character, object or style, use the bow-images `image_download` tool
  (one call per subject) rather than hand-written download scripts. It searches four image engines and skips
  small images, error pages and duplicates. It is fast but does not check that each picture matches the
  search; for one person, the `images` agent cleans the set with face matching afterwards.
- Finding real pictures and making new ones are different tools. bow-images `image_download` finds and
  downloads existing photos. Forge Neo (`forge-neo` tools, the forge-neo-image-gen skill) generates new
  images with AI; it cannot search for or download anything, and its pictures are not real photos of anyone.
  Use Forge Neo only when the user asks for an image to be created, edited or upscaled.
- Identify yourself honestly with a descriptive User-Agent, e.g.
  `curl.exe -L -A "GeorgeDownloader/1.0 (personal project)" -o out.jpg URL`.
  Do not pretend to be a browser ("Mozilla/5.0"): many sites, Wikimedia included, block that from scripts.
- On HTTP 429 (too many requests) or 403, waiting longer and retrying the same request rarely helps.
  Change what you send (User-Agent, an official API, a smaller batch), or move to another source.
- Wikimedia: get file URLs from the API
  (`https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url&format=json&titles=File:NAME`),
  then download them one at a time, a few seconds apart.
- If webfetch gets 403/blocked or an empty page, read it with the firecrawl scrape tool instead.
- After downloading, check each file is really an image (size, and not starting with `<!DOCTYPE`/`<html`);
  an error page saved under a .jpg name is a failed download.
- If the same approach has failed twice, stop and try a different approach rather than a variation of it.
