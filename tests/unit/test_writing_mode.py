"""Writing mode in OpenCode: /writing, the guides it points at, the three helpers."""
import json
import re
from pathlib import Path

import lc_launch

ROOT = Path(lc_launch.__file__).resolve().parent
GUIDES = ROOT / "skills" / "writing"
BONSAI = {"name": "Bonsai-PTQ1_0", "ctx": 65536}


def config(tmp_path, passthrough=()):
    env = {}
    cmd = lc_launch.build_command("opencode", BONSAI, tmp_path, list(passthrough), env)
    return cmd, json.loads(env["OPENCODE_CONFIG_CONTENT"])


def test_writing_and_writing_mode_are_both_commands(tmp_path):
    _, cfg = config(tmp_path)
    cmds = cfg["commands"]
    assert cmds["writing"]["template"] == cmds["writing-mode"]["template"]
    body = cmds["writing"]["template"]
    assert "$ARGUMENTS" in body and "{GUIDES}" not in body
    assert str(GUIDES) in body


def test_the_guides_are_not_registered_as_skills(tmp_path):
    # Registered skills put their descriptions in every prompt; the guides are
    # read as files only when writing mode needs them.
    _, cfg = config(tmp_path)
    assert "skills" not in cfg


def test_every_guide_the_writing_command_names_exists(tmp_path):
    _, cfg = config(tmp_path)
    named = set(re.findall(r"`([a-z-]+/SKILL\.md)`", cfg["commands"]["writing"]["template"]))
    assert len(named) == 9
    for rel in named:
        assert (GUIDES / rel).is_file(), rel


def test_links_inside_the_guides_point_at_real_files():
    broken = []
    for md in GUIDES.rglob("*.md"):
        if md.name in ("MODE.md", "SOURCE.md") or "helpers" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        for rel in re.findall(r"`(resources/[^`*]+\.md)`", text):
            guide = md.parents[len(md.relative_to(GUIDES).parts) - 2]  # the guide's own folder
            if not (guide / rel).is_file():
                broken.append(f"{md.relative_to(GUIDES)} -> {rel}")
        for rel in re.findall(r"`([a-z-]+/(?:SKILL\.md|resources/[^`*]+\.md))`", text):
            if not (GUIDES / rel).is_file():
                broken.append(f"{md.relative_to(GUIDES)} -> {rel}")
        assert not re.search(r"`/[a-z][a-z-]+`", text), f"skill link left in {md}"
    assert not broken, broken


def test_every_vendored_skill_md_has_a_valid_name():
    found = sorted(GUIDES.glob("*/SKILL.md"))
    assert len(found) == 9
    for f in found:
        head = f.read_text(encoding="utf-8").split("---")[1]
        name = re.search(r"^name:\s*(\S+)\s*$", head, re.M).group(1)
        assert name == f.parent.name
        assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64
        assert re.search(r"^description:", head, re.M)


def test_three_writing_helpers_that_cannot_edit_or_hand_off(tmp_path):
    _, cfg = config(tmp_path)
    for name in ("critic", "continuity", "reader"):
        a = cfg["agents"][name]
        assert a["mode"] == "subagent" and a["description"]
        assert "{GUIDES}" not in a["system"] and str(GUIDES) in a["system"]
        for action in ("subagent", "edit", "write"):
            assert {"action": action, "resource": "*", "effect": "deny"} in a["permissions"]


def test_writing_helpers_sit_beside_the_image_helper(tmp_path, monkeypatch):
    bow = tmp_path / "bow-desktop.exe"
    bow.write_text("")
    monkeypatch.setattr(lc_launch, "BOW_EXE", bow)
    _, cfg = config(tmp_path)
    assert {"images", "critic", "continuity", "reader"} <= set(cfg["agents"])


def test_reading_the_guides_does_not_ask_permission(tmp_path):
    _, cfg = config(tmp_path)
    assert {"action": "external_directory", "resource": str(GUIDES / "*"), "effect": "allow"} in cfg["permissions"]


def test_writing_flag_only_adds_the_opening_writing_command(tmp_path):
    plain, cfg_plain = config(tmp_path, ["--auto"])
    on = lc_launch.build_command("opencode", BONSAI, tmp_path, ["--auto"], {}, writing=True)
    assert on[: len(plain)] == plain
    assert on[len(plain):] == ["--prompt", "/writing on"]


def test_the_notes_tell_the_model_to_offer_writing_mode_once():
    notes = (ROOT / "opencode-notes.md").read_text(encoding="utf-8")
    assert "Turn on writing mode? (type /writing)" in notes


def test_draft_and_revise_carry_their_guidance(tmp_path):
    # A local model skipped "read the guide first", so these two commands bring
    # the guide text with them instead of pointing at it.
    _, cfg = config(tmp_path)
    for name, section in (("draft", "## Fresh Draft"), ("revise", "## Revision")):
        body = cfg["commands"][name]["template"]
        assert body.startswith(f"The user typed `/{name} $ARGUMENTS`.")
        assert "{{" not in body and "{GUIDES}" not in body and "\n---\n" not in body
        assert section in body
        for must in ("## Trust the Reader", "## What to Delete", "# Mystery Prose Addendum", "# Romance"):
            assert must in body, (name, must)
        assert len(body) < 16000, (name, len(body))  # about 4,000 tokens, paid only when typed


def test_an_include_of_a_missing_section_fails_loudly():
    import pytest
    with pytest.raises(ValueError):
        lc_launch.expand_includes("{{include llm-writing/SKILL.md#No Such Part}}")
