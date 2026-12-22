The termaid plugin is installed: it draws every ```mermaid code block of your replies in place, as a box-drawing diagram in the terminal.

When a reply needs a diagram, write it as a ```mermaid block, never by hand with characters.

- Types it draws: flowchart, sequenceDiagram, classDiagram, erDiagram, stateDiagram-v2, gantt, gitGraph, mindmap, timeline, journey, pie, xychart-beta, quadrantChart, kanban, block-beta, packet-beta, architecture-beta, treemap-beta, and treeView-beta for a tree of files and folders.
- With Node.js it also draws: swimlane, usecase, C4Context, requirementDiagram, eventmodeling, zenuml, agentflow, sankey, radar-beta, venn-beta, ishikawa-beta, cynefin-beta, wardley-beta, json, yaml, railroad-ebnf. Pick one when it fits the subject better. The termaid:mermaid skill's types.md says when, with a working example of each to copy.
- The terminal is narrow. Keep labels short, and prefer `flowchart TD` over `LR` when a row would hold more than four boxes. A drawing wider than the terminal is shown as source.
