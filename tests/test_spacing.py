"""Spacing from the defaults, the environment, flags and a %% termaid: comment."""
from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from termaid import render
from termaid.claude_hook import run_claude_hook
from termaid.cli import main
from termaid.spacing import DEFAULTS, MAX_VALUE, resolve

FLOW = "graph TD\n  A[Start] --> B[End]"
NO_ENV: dict[str, str] = {}


def test_defaults_are_compact():
    spacing, source, problems = resolve(FLOW, environ=NO_ENV)
    assert spacing == DEFAULTS == {"padding_x": 2, "padding_y": 0, "gap": 2}
    assert source == FLOW and problems == []


def test_each_layer_overrides_the_one_before():
    env = {"TERMAID_GAP": "3", "TERMAID_PADDING_Y": "1", "TERMAID_PADDING_X": "5"}
    flags = {"gap": 6, "padding_y": 2, "padding_x": None}
    source = FLOW + "\n  %% termaid: gap=8"
    spacing, _, _ = resolve(source, flags, env)
    assert spacing == {"padding_x": 5, "padding_y": 2, "gap": 8}


def test_comment_is_blanked_and_keeps_line_numbers():
    source = "%% termaid: padding-y=1, gap=4\n" + FLOW
    spacing, cleaned, problems = resolve(source, environ=NO_ENV)
    assert spacing["padding_y"] == 1 and spacing["gap"] == 4
    assert cleaned == "\n" + FLOW
    assert problems == []


def test_comment_keys_take_dashes_underscores_and_any_case():
    spacing, _, _ = resolve("%% TERMAID: Padding_X=3\n" + FLOW, environ=NO_ENV)
    assert spacing["padding_x"] == 3


def test_other_comments_and_directives_are_left_alone():
    source = "%%{init: {'theme': 'dark'}}%%\n%% a note about termaid: gap=9\n" + FLOW
    spacing, cleaned, _ = resolve(source, environ=NO_ENV)
    assert spacing == DEFAULTS and cleaned == source


@pytest.mark.parametrize("options", ["gap=-1", "gap=x", "gap=²", "gap=" + "9" * 5000, f"gap={MAX_VALUE + 1}", "gap", "size=3"])
def test_bad_comment_options_are_ignored_with_a_note(options):
    spacing, _, problems = resolve(f"%% termaid: {options}\n" + FLOW, environ=NO_ENV)
    assert spacing == DEFAULTS
    assert len(problems) == 1


def test_bad_environment_values_are_ignored_with_a_note():
    spacing, _, problems = resolve(FLOW, environ={"TERMAID_GAP": "lots"})
    assert spacing == DEFAULTS
    assert "TERMAID_GAP" in problems[0]


def _cli(tmp_path: Path, source: str, *flags: str) -> str:
    mmd, out = tmp_path / "d.mmd", tmp_path / "out.txt"
    mmd.write_text(source, encoding="utf-8")
    assert main([str(mmd), "-o", str(out), *flags]) == 0
    return out.read_text(encoding="utf-8").strip("\n")


def test_cli_draws_compact_by_default(tmp_path, monkeypatch):
    for var in ("TERMAID_GAP", "TERMAID_PADDING_X", "TERMAID_PADDING_Y"):
        monkeypatch.delenv(var, raising=False)
    assert _cli(tmp_path, FLOW) == render(FLOW, **DEFAULTS).strip("\n")


def test_cli_reads_the_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("TERMAID_PADDING_Y", "2")
    assert _cli(tmp_path, FLOW) == render(FLOW, **{**DEFAULTS, "padding_y": 2}).strip("\n")


def test_cli_comment_overrides_flags(tmp_path, monkeypatch):
    monkeypatch.delenv("TERMAID_GAP", raising=False)
    drawn = _cli(tmp_path, FLOW + "\n%% termaid: gap=6", "--gap", "1")
    assert drawn == render(FLOW, **{**DEFAULTS, "gap": 6}).strip("\n")


def test_cli_warns_about_a_bad_option(tmp_path, capsys):
    _cli(tmp_path, "%% termaid: gap=lots\n" + FLOW)
    assert "gap=lots" in capsys.readouterr().err


def _hook(text: str, monkeypatch, tmp_path, **kwargs) -> str:
    monkeypatch.setattr("tempfile.gettempdir", lambda: str(tmp_path))
    out = io.StringIO()
    event = {"hook_event_name": "MessageDisplay", "delta": text, "final": True}
    run_claude_hook(io.StringIO(json.dumps(event)), out, width=100, **kwargs)
    return json.loads(out.getvalue())["hookSpecificOutput"]["displayContent"]


def _fenced(source: str) -> str:
    return "```mermaid\n" + source + "\n```\n"


def test_hook_draws_compact_by_default(tmp_path, monkeypatch):
    for var in ("TERMAID_GAP", "TERMAID_PADDING_X", "TERMAID_PADDING_Y"):
        monkeypatch.delenv(var, raising=False)
    shown = _hook(_fenced(FLOW), monkeypatch, tmp_path)
    assert render(FLOW, **DEFAULTS) in shown


def test_hook_reads_the_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("TERMAID_PADDING_Y", "1")
    shown = _hook(_fenced(FLOW), monkeypatch, tmp_path)
    assert render(FLOW, **{**DEFAULTS, "padding_y": 1}) in shown


def test_hook_comment_overrides_the_hook_flags(tmp_path, monkeypatch):
    source = FLOW + "\n%% termaid: padding-y=2"
    shown = _hook(_fenced(source), monkeypatch, tmp_path, spacing={"padding_y": 0, "gap": 1})
    assert render(FLOW, **{**DEFAULTS, "padding_y": 2, "gap": 1}) in shown
