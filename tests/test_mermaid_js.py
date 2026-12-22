"""Mermaid's own renderer draws what termaid does not, in the CLI and in the hook."""
from __future__ import annotations

import io
import json
import re
import shutil
from pathlib import Path

import pytest

from termaid import mermaid_js
from termaid.claude_hook import run_claude_hook
from termaid.cli import main
from termaid.spacing import engine, resolve
from termaid.utils import max_line_width

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
TYPES = Path(__file__).parent.parent / "claude-plugin/skills/mermaid/types.md"
EXAMPLES = re.findall(r"^```mermaid\n(.*?)^```", TYPES.read_text(encoding="utf-8"), re.S | re.M)

SANKEY = "sankey\n  Visitors,Paid,10\n  Visitors,Left,90\n"
# termaid reads neither the alias after @{ } nor the blank in "->>+ B".
SEQUENCE = 'sequenceDiagram\n  participant A@{ "type": "database" } as Orders\n  A->>B: hi\n'
FLOW = "flowchart LR\n  A --> B\n"
LANES = "swimlane LR\n" + "".join(
    f"  subgraph Team{n}\n    s{n}[Do the long step number {n}]\n  end\n" for n in range(6)
) + "  s0 --> s1 --> s2 --> s3 --> s4 --> s5\n"

CHAIN = "flowchart LR\n  " + " --> ".join(f"n{n}[Step number {n}]" for n in range(15)) + "\n"


@pytest.fixture(autouse=True)
def _auto_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TERMAID_ENGINE", raising=False)


def _cli(tmp_path: Path, capsys, source: str, *flags: str) -> tuple[int, str, str]:
    path = tmp_path / "d.mmd"
    path.write_text(source, encoding="utf-8")
    status = main([str(path), *flags])
    out, err = capsys.readouterr()
    return status, out, err


def _hook(source: str, width: int = 80) -> str:
    event = {"message_id": "", "delta": f"```mermaid\n{source}```\n", "final": True}
    out = io.StringIO()
    run_claude_hook(io.StringIO(json.dumps(event)), out, width=width)
    return json.loads(out.getvalue())["hookSpecificOutput"]["displayContent"]


@needs_node
@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source.split()[0])
def test_every_example_in_the_skill_draws_and_fits(source: str, tmp_path: Path, capsys):
    status, out, err = _cli(tmp_path, capsys, source, "--width", "100", "--strict-width")
    assert (status, err) == (0, "") and out.strip()


@needs_node
def test_the_hook_draws_a_type_termaid_does_not():
    shown = _hook(SANKEY)
    assert "Visitors" in shown and "Visitors,Paid" not in shown and "mermaid" not in shown


@needs_node
def test_a_line_termaid_cannot_read_goes_to_mermaid(tmp_path: Path, capsys):
    status, out, err = _cli(tmp_path, capsys, SEQUENCE)
    assert status == 0 and "Orders" in out and err == ""


@needs_node
@pytest.mark.parametrize("source, words", [
    ('flowchart TD\n  A["Start here"]@{ shape: stadium }\n  A --> B\n', "Start here"),
    ("stateDiagram-v2\n  accTitle: Orders\n  [*] --> Idle\n", "Idle"),
    ("flowchart TD\n  subgraph one[Group]\n    A --> B\n  end\n  one@{ view: collapsed }\n", "Group"),
])
def test_syntax_termaid_misreads_goes_to_mermaid(source: str, words: str):
    shown = _hook(source)
    assert words in shown and "@{" not in shown and "accTitle" not in shown
    assert shown == _hook(source + "%% termaid: engine=mermaid\n")


@needs_node
@pytest.mark.parametrize("source", [LANES, CHAIN], ids=["swimlane", "flowchart"])
def test_a_sideways_diagram_turns_downwards_to_fit(source: str, tmp_path: Path, capsys):
    status, out, _ = _cli(tmp_path, capsys, source, "--width", "80", "--strict-width")
    assert status == 0 and max_line_width(out) <= 80


@pytest.mark.parametrize("node", [True, False])
def test_an_embedded_diagram_that_cannot_draw_stays_source(node: bool, monkeypatch: pytest.MonkeyPatch):
    if not node:
        monkeypatch.setattr(mermaid_js.shutil, "which", lambda name: None)
    source = 'flowchart TD\n  mermaid a["Log in"] {\n    sequenceDiagram\n      A->>B\n  }\n  a --> b\n'
    assert _hook(source) == f"```mermaid\n{source}```\n"


def test_a_broken_node_says_so(tmp_path: Path, capsys, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(mermaid_js, "BUNDLE", str(tmp_path / "missing.mjs"))
    status, _, err = _cli(tmp_path, capsys, SANKEY)
    assert status == 1 and "Node.js" in err


def test_the_session_note_and_the_examples_name_the_same_types():
    note = (TYPES.parent.parent.parent / "hooks/session-start.md").read_text(encoding="utf-8")
    line = next(line for line in note.split("\n") if line.startswith("- With Node.js"))
    named = line.split(":", 1)[1].split(".")[0].replace(",", "").split()
    assert set(named) == {source.split()[0] for source in EXAMPLES} - {"flowchart"}


@needs_node
def test_a_syntax_error_names_its_line(tmp_path: Path, capsys):
    status, out, err = _cli(tmp_path, capsys, "sankey\na,b\n")
    assert status == 1 and out == "" and "line 2" in err


@needs_node
def test_a_misspelt_type_keeps_termaids_reason(tmp_path: Path, capsys):
    status, _, err = _cli(tmp_path, capsys, "grpah TD\n  A --> B\n")
    assert status == 1 and "Unknown diagram type 'grpah'" in err


@needs_node
@pytest.mark.parametrize("flags", [("--format", "styled-json"), ("--ascii",)])
def test_other_outputs(flags: tuple[str, ...], tmp_path: Path, capsys):
    status, out, _ = _cli(tmp_path, capsys, SANKEY, *flags)
    assert status == 0 and "Visitors" in out
    if flags == ("--ascii",):
        assert out.isascii()
    else:
        assert json.loads(out)["version"] == 1


@needs_node
def test_a_diagram_can_ask_for_mermaid():
    comment = "%% termaid: engine=mermaid\n"
    assert _hook(FLOW + comment) != _hook(FLOW)


def test_termaid_keeps_what_it_draws_whole(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(mermaid_js, "draw", lambda *a, **k: pytest.fail("Mermaid was asked"))
    assert "A" in _hook(FLOW)


def test_without_node_the_reason_says_so(tmp_path: Path, capsys, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(mermaid_js.shutil, "which", lambda name: None)
    status, out, err = _cli(tmp_path, capsys, SANKEY)
    assert status == 1 and out == "" and "Node.js" in err
    assert _hook(SANKEY).startswith("```mermaid\n")


def test_a_wide_drawing_replaces_nothing(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(mermaid_js, "draw", lambda *a, **k: mermaid_js.Answer("x" * 90))
    assert mermaid_js.redraw(FLOW, "y" * 85, 80) is None
    assert mermaid_js.redraw(SANKEY, "", 80) == "x" * 90


def test_engine_option():
    assert engine(FLOW, {}) == "auto"
    assert engine(FLOW, {"TERMAID_ENGINE": "mermaid"}) == "mermaid"
    source = FLOW + "%% termaid: gap=4, engine=termaid\n"
    assert engine(source, {"TERMAID_ENGINE": "mermaid"}) == "termaid"
    spacing, _, problems = resolve(source, environ={})
    assert spacing["gap"] == 4 and problems == []
    assert "engine=what" in resolve("%% termaid: engine=what", environ={})[2][0]
