---
name: mermaid
description: Draw diagrams in the terminal with termaid. When you draw any diagram in a reply (any Mermaid type: flowchart, sequence, class, ER, state, gantt, mindmap, and also swimlane, use case, C4, sankey, radar, venn, fishbone, Wardley, JSON, railroad and more), write it as a ```mermaid code block. The termaid hook draws the block in place, so do not draw boxes by hand or paste termaid's output for it. Drawings are compact; when one needs more room, add a line such as `%% termaid: gap=4 padding-x=4` inside the block (keys padding-x, padding-y, gap, 0-16). Read its types.md for the syntax of the less common types. Use this skill when asked to render Mermaid that already exists, such as a .mmd file or the diagrams in a Markdown document, README or PR description, or to check that a diagram draws.
---

# Render Mermaid with termaid

When you write a new diagram in your reply, put it in a ```mermaid code block.
The termaid hook draws the block in place, fitted to the terminal. Pasting
termaid's output for it as well shows the diagram twice.

A diagram that cannot fit the terminal even after fitting stays as source,
which is what the user wanted to avoid. For a big diagram (many nodes, LR with
several subgraphs, long labels), check it before you send it, and keep the
check's output to yourself:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/termaid.py" --width 100 --strict-width > /dev/null <<'EOF'
<mermaid source>
EOF
```

Exit status 2 means it is too wide: turn LR into TD, shorten labels, or split
it into two diagrams. Status 1 means it does not draw, and stderr says why.

## Types

Every Mermaid 13 type draws. [types.md](types.md) says when each of the less
common ones helps, with a small working example to start from. Read it before
writing one of them, as their syntax is new and easy to misremember.

termaid draws the common types itself. Mermaid's own renderer, bundled with
the plugin and run with Node.js, draws the others, and steps in where termaid
says it cannot read a line or cannot fit the width. To have it draw a certain diagram,
such as one whose termaid drawing leaves something out, add
`%% termaid: engine=mermaid` inside the block.

Drawings have no colour, so let labels and shapes carry the meaning, not
`style` or `classDef`.

## Spacing

Drawings are compact by default, which suits most diagrams. When one reads
better with more room, such as edge labels crowding each other or a small
diagram that looks cramped, add a line inside the block:

```mermaid
flowchart TD
  %% termaid: padding-x=4 gap=4
  A[Request] -->|validated| B[Handler]
```

The keys are `padding-x` (room beside a box's label), `padding-y` (rows above
and below it; even numbers keep the label centered) and `gap` (space between boxes), each a whole number from 0 to
16. Mermaid reads the line as a comment, so the diagram still renders on GitHub
and elsewhere. More room makes a diagram taller and wider, so add it only
where it helps.

For diagrams that live somewhere else, run the copy of termaid bundled with
this plugin using the Bash tool, and show the output in a fenced code block so
the box characters stay aligned. The Bash tool is not a terminal, so termaid
cannot see the screen width: pass `--width 100`, or a smaller number if the
user's terminal is narrow.

- One diagram, from a file: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/termaid.py" --width 100 path/to/diagram.mmd`
- One diagram, inline: `printf '%s\n' '<mermaid source>' | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/termaid.py" --width 100`
- Every diagram in a Markdown document, in place: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/termaid.py" --width 100 --markdown README.md`
- A PR description: `gh pr view 42 | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/termaid.py" --width 100 --markdown`
- Plain ASCII: add `--ascii`.

To check a diagram, run termaid on it. termaid exits non-zero and prints the
reason on stderr when it cannot draw anything, with the line and column of a
syntax error. termaid's own types are parsed leniently, so a drawing does not
prove the source is valid Mermaid. Compare the drawing with
the nodes and edges the user meant. Paste the drawing verbatim. Do not
describe it in words.
