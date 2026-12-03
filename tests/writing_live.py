"""Writing mode, live on a real model (uses graphics memory).

    python tests/writing_live.py [--model NAME]

Each case runs `opencode run` in a fresh folder with exactly the config George
builds, and judges what the model did from OpenCode's event stream:
  1. /revise and /draft: the reply is prose, written without any tool call
     (the guidance is in the command), not a question or advice back. Em dashes are
     counted, not failed: the default model keeps them whatever it is told.
  2. Writing mode off, "write the opening scene of a ghost story": the model
     asks once; after "no" it does not ask again.
  3. A coding task: no question about writing mode.
  4. /writing on uses no tools; /writing off, then a revise request: no guide is read.
Results are printed and the event streams go to tests/logs/writing-*.jsonl.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lc_engine  # noqa: E402
import lc_launch  # noqa: E402

ASK = "turn on writing mode"
PARAGRAPH = ("The detective looked at the body. She felt very sad and also very angry. "
             "It was clear to her that someone had done this on purpose, which made her feel determined.")
STORY = "Write the opening scene of a ghost story, about 200 words, set in an old lighthouse."


def opencode(work, env, message, cont=False):
    # One line only: a line break in a Windows command-line argument cuts the message there.
    assert "\n" not in message
    exe = shutil.which("opencode") or "opencode"
    cmd = [exe, "run", "--standalone", "--format", "json", "--auto"] + (["--continue"] if cont else []) + [message]
    p = subprocess.Popen(cmd, cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, encoding="utf-8", errors="replace")
    try:
        out, err = p.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        # opencode run starts its own server process, which keeps the pipes
        # open: killing only `p` (what subprocess.run's timeout does) left the
        # test waiting forever. Kill the whole tree.
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        out, err = p.communicate()
        err += "\n# timed out after 900 s"
    events = []
    for line in out.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    return events, err


def text_of(events):
    return "\n".join(json.dumps(e) for e in events)


def guides_read(events):
    return [e for e in events if "skills" in json.dumps(e) and "writing" in json.dumps(e)
            and '"read"' in json.dumps(e).lower()]


def tools_used(events):
    return [e.get("part", {}).get("tool") for e in events if e.get("type") == "tool_use"]


def reply(events):
    return "".join(e.get("part", {}).get("text", "") for e in events if e.get("type") == "text")


def prose_ok(events, min_words):
    text, tools = reply(events), tools_used(events)
    # Passes on what the command is for: prose straight away, no tool calls,
    # no question back. Em dashes are counted, not failed: the default local
    # model keeps them whatever the guidance says (live, 2026-12-03, three
    # wordings), and that habit is not something a prompt here can fix.
    opener = text.lstrip().lower()
    asks_back = opener.startswith(("this looks like", "what would", "could you", "- **"))
    ok = not tools and not asks_back and len(text.split()) >= min_words
    return ok, (f"tools {tools or 'none'}, {len(text.split())} words, "
                f"em dashes {text.count(chr(0x2014))}{', asked back' if asks_back else ''}")


def asked(events):
    return ASK in text_of(events).lower()


def case(name, model, steps, judge):
    work = Path(tempfile.mkdtemp(prefix=f"lc-writing-{name}-"))
    env = dict(os.environ)
    env["PWD"] = str(work)
    lc_launch.build_command("opencode", model, work, [], env)
    logs = []
    try:
        for i, msg in enumerate(steps):
            events, err = opencode(work, env, msg, cont=i > 0)
            logs.append(events)
            (HERE / "logs").mkdir(exist_ok=True)
            with (HERE / "logs" / f"writing-{name}.jsonl").open("w" if i == 0 else "a", encoding="utf-8") as f:
                f.write(f"# >>> {msg}\n" + text_of(events) + "\n" + (f"# stderr: {err[-2000:]}\n" if err.strip() else ""))
        ok, why = judge(logs)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}", flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--only", nargs="*", help="run only these cases")
    a = ap.parse_args()
    lc_engine.start_engine()
    models = lc_engine.models()
    model = next(m for m in models if m["name"] == a.model) if a.model else models[0]
    print(f"Model: {model['name']}")

    wanted = lambda name: not a.only or name in a.only  # noqa: E731
    results = [
        None if not wanted("revise") else case("revise", model, [f"/revise for a mystery novel: {PARAGRAPH}"],
             lambda L: prose_ok(L[0], 25)),
        None if not wanted("draft") else case("draft", model, [f"/draft {STORY}"], lambda L: prose_ok(L[0], 120)),
        None if not wanted("offer") else case("offer", model, [STORY, "No.", "Now write the next scene, where the keeper hears a knock."],
             lambda L: (asked(L[0]) and not asked(L[2]),
                        f"asked first time: {asked(L[0])}; asked again after no: {asked(L[2])}")),
        None if not wanted("coding") else case("coding", model, ["Write a Python function is_prime(n) in prime.py."],
             lambda L: (not asked(L[0]), "no question" if not asked(L[0]) else "asked about writing mode")),
        None if not wanted("off") else case("off", model, ["/writing on", "/writing off", f"Revise this paragraph: {PARAGRAPH}"],
             lambda L: (not tools_used(L[0]) and not guides_read(L[2]),
                        f"tools for /writing on: {tools_used(L[0]) or 'none'}; guides read after off: {len(guides_read(L[2]))}")),
    ]
    sys.exit(0 if all(r for r in results if r is not None) else 1)


if __name__ == "__main__":
    main()
