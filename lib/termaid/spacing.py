"""How roomy a drawing is: padding inside boxes and the gap between them.

The values come from four places, each overriding the one before it:

1. the defaults here, which keep drawings compact;
2. the ``TERMAID_PADDING_X``, ``TERMAID_PADDING_Y`` and ``TERMAID_GAP``
   environment variables;
3. the command line flags, ``--padding-x``, ``--padding-y`` and ``--gap``;
4. a comment in the diagram itself, which knows best what it needs::

       %% termaid: padding-x=4 gap=4

Mermaid reads ``%%`` lines as comments, so the diagram stays valid Mermaid.
The comment line is blanked before the diagram is drawn.

The same comment, or ``TERMAID_ENGINE``, picks who draws: ``engine=mermaid``
for Mermaid's own renderer, ``engine=termaid`` for termaid alone, or ``auto``,
the default, for termaid with Mermaid where termaid falls short.
"""
from __future__ import annotations

import os
import re
from collections.abc import Mapping

DEFAULTS = {"padding_x": 2, "padding_y": 0, "gap": 2}
ENV_VARS = {"padding_x": "TERMAID_PADDING_X", "padding_y": "TERMAID_PADDING_Y", "gap": "TERMAID_GAP"}
ENGINES = ("auto", "termaid", "mermaid")
ENGINE_VAR = "TERMAID_ENGINE"
# A drawing with huge spacing takes long to route and is never what anyone means.
MAX_VALUE = 16

_COMMENT = re.compile(r"^[ \t]*%%[ \t]*termaid[ \t]*:(?P<options>[^\n]*)$", re.M | re.I)


def _parse_value(text: str) -> int | None:
    """A whole number from 0 to MAX_VALUE, or None."""
    text = text.strip()
    if not re.fullmatch(r"[0-9]{1,2}", text):
        return None
    value = int(text)
    return value if value <= MAX_VALUE else None


def _option_key(name: str) -> str | None:
    key = name.strip().lower().replace("-", "_")
    return key if key in DEFAULTS else None


def _engine_value(text: str) -> str | None:
    text = text.strip().lower()
    return text if text in ENGINES else None


def engine(source: str, environ: Mapping[str, str] | None = None) -> str:
    """Who draws *source*, before its comment is blanked: one of ENGINES."""
    environ = os.environ if environ is None else environ
    chosen = _engine_value(environ.get(ENGINE_VAR, "")) or "auto"
    for match in _COMMENT.finditer(source):
        for raw in re.findall(r"(?:^|[\s,])engine=([^\s,]*)", match.group("options"), re.I):
            chosen = _engine_value(raw) or chosen
    return chosen


def from_env(environ: Mapping[str, str] | None = None) -> tuple[dict[str, int], list[str]]:
    """Spacing set by the environment, and a note for each value it ignores, TERMAID_ENGINE's included."""
    environ = os.environ if environ is None else environ
    values, problems = {}, []
    for key, var in ENV_VARS.items():
        raw = environ.get(var, "").strip()
        if not raw:
            continue
        value = _parse_value(raw)
        if value is None:
            problems.append(f"{var}={raw} ignored: use a whole number from 0 to {MAX_VALUE}")
        else:
            values[key] = value
    chosen = environ.get(ENGINE_VAR, "").strip()
    if chosen and _engine_value(chosen) is None:
        problems.append(f"{ENGINE_VAR}={chosen} ignored: use {', '.join(ENGINES)}")
    return values, problems


def from_comment(source: str) -> tuple[dict[str, int], str, list[str]]:
    """Spacing set by ``%% termaid:`` comments, the source with them blanked, and notes on bad options."""
    values, problems = {}, []

    def take(match: re.Match) -> str:
        for token in re.split(r"[\s,]+", match.group("options").strip()):
            if not token:
                continue
            name, sep, raw = token.partition("=")
            if name.lower() == "engine":
                if _engine_value(raw) is None:
                    problems.append(f"termaid option '{token}' ignored: use engine={', engine='.join(ENGINES)}")
                continue
            key = _option_key(name)
            value = _parse_value(raw) if sep else None
            if key is None:
                problems.append(f"unknown termaid option '{name}': use padding-x, padding-y, gap or engine")
            elif value is None:
                problems.append(f"termaid option '{token}' ignored: use a whole number from 0 to {MAX_VALUE}")
            else:
                values[key] = value
        return ""

    return values, _COMMENT.sub(take, source), problems


def resolve(
    source: str,
    flags: Mapping[str, int | None] | None = None,
    environ: Mapping[str, str] | None = None,
) -> tuple[dict[str, int], str, list[str]]:
    """The spacing to draw *source* with, the source to draw, and notes on ignored values.

    *flags* holds values given on the command line; None means not given.
    """
    env_values, env_problems = from_env(environ)
    comment_values, cleaned, comment_problems = from_comment(source)
    given = {k: v for k, v in (flags or {}).items() if k in DEFAULTS and v is not None}
    return {**DEFAULTS, **env_values, **given, **comment_values}, cleaned, env_problems + comment_problems
