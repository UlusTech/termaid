"""Mermaid's own text renderer, for what termaid does not draw itself.

``mermaid.mjs`` is Mermaid bundled into one file, which Node.js runs without
a browser or an install. It knows every diagram type and all of the current
syntax. termaid's drawings stay the first choice, and :func:`redraw` says
when Mermaid's is the better one. Without Node.js nothing here draws, and
termaid works as it does alone.

The bundle is built from ``scripts/mermaid_js``.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from typing import NamedTuple

from ..utils import max_line_width

BUNDLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mermaid.mjs")
SECONDS = 5.0
NEEDS_NODE = "Mermaid's own renderer draws every type, and needs Node.js 20 or later as 'node'."

# A diagram drawn inside a node of another one, new in Mermaid 13:
#     mermaid login["Log in"] {
_EMBEDDED = re.compile(r"^[ \t]*mermaid[ \t]+\S.*\{[ \t]*$", re.M)
# Syntax termaid's lenient parsers draw wrongly without a warning: a collapsed
# subgraph, an accessibility line in a state diagram (it becomes a state), and
# shape data that ends up as text in the drawing.
_MISREAD = re.compile(r"@\{[^}\n]*\bview[ \t]*:|^[ \t]*stateDiagram[\s\S]*?^[ \t]*acc(?:Title|Descr)\b", re.M)
_LEAKED = re.compile(r"@\{")
_UNKNOWN_TYPE = "No diagram type detected"


class Answer(NamedTuple):
    """Mermaid's drawing, or why there is none. Both are empty when Mermaid has nothing to add."""

    text: str = ""
    problem: str = ""


def draw(source: str, width: int | None = None, *, use_ascii: bool = False, seconds: float = SECONDS) -> Answer:
    """Draw *source* with Mermaid, as near to *width* columns as it gets."""
    node = shutil.which("node")
    if node is None:
        return Answer(problem=NEEDS_NODE)
    if seconds <= 0:
        return Answer()
    request = json.dumps({"source": source, "width": width, "ascii": use_ascii})
    try:
        done = subprocess.run(
            [node, BUNDLE], input=request.encode("utf-8"), capture_output=True, timeout=seconds, check=False,
        )
        answer = json.loads(done.stdout)
    except subprocess.TimeoutExpired:
        return Answer(problem="Mermaid's own renderer took too long.")
    except (OSError, ValueError):
        return Answer(problem=f"Mermaid's own renderer did not run. {NEEDS_NODE}")
    problem = answer.get("error", "")
    if problem.startswith(_UNKNOWN_TYPE):
        problem = ""
    return Answer(answer.get("text", "").rstrip("\n"), problem)


def _falls_short(source: str, drawn: str, width: int | None) -> bool:
    """Whether termaid's drawing is missing, too wide or leaves out part of *source*."""
    from .. import _warnings

    if not drawn.strip() or (width is not None and max_line_width(drawn) > width):
        return True
    if _EMBEDDED.search(source) or _MISREAD.search(source) or _LEAKED.search(drawn):
        return True
    return any(warning.startswith("Unrecognized line") for warning in _warnings(source))


def redraw(
    source: str,
    drawn: str,
    width: int | None = None,
    *,
    engine: str = "auto",
    use_ascii: bool = False,
    seconds: float = SECONDS,
) -> str | None:
    """Mermaid's drawing of *source* when it should replace termaid's *drawn*, else None.

    A drawing wider than *width* never replaces one, except where termaid
    drew nothing at all. An embedded diagram Mermaid cannot draw gives "",
    for no drawing: termaid would show its lines as boxes.
    """
    if engine == "termaid" or (engine == "auto" and not _falls_short(source, drawn, width)):
        return None
    text = draw(source, width, use_ascii=use_ascii, seconds=seconds).text
    if not text.strip():
        return "" if engine == "auto" and _EMBEDDED.search(source) else None
    fits = width is None or max_line_width(text) <= width
    return text if fits or not drawn.strip() else None
