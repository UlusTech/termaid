# termaid for Claude Code

This plugin draws the Mermaid diagrams in Claude's replies as text diagrams, in place. Every Mermaid 13 type draws. They are fitted to the width of your terminal. Only the display changes. The transcript keeps the Mermaid source.

## Install

Run this in Claude Code 2.1.275 or later:

```
/plugin marketplace add UlusTech/termaid
/plugin install termaid@termaid
```

## Skill

The `/termaid:mermaid` skill draws diagrams that live in files, Markdown documents and PR descriptions.

## What it runs

The plugin has two hooks. A SessionStart hook prints a short note at the start of each session that tells Claude to write diagrams as `mermaid` blocks, which types termaid draws, and to keep them narrow. It only reads a text file bundled with the plugin; set `TERMAID_SESSION_HINT=off` to turn it off. A MessageDisplay hook draws the blocks. That hook runs `python3`, or `python` when `python3` fails, on the copy of termaid bundled in `lib/`. For a diagram termaid cannot draw, it also runs `node` on the copy of Mermaid bundled in `lib/termaid/mermaid_js/`. Both run locally and use no network access.

The hook keeps a small state file for each message in a private folder under the system temp directory. This lets it draw a diagram that is split across several streamed batches.

## Spacing

Drawings are compact by default. Set `TERMAID_PADDING_X`, `TERMAID_PADDING_Y` or `TERMAID_GAP`
in the `env` block of your Claude Code settings to change it for every diagram. A
`%% termaid: padding-x=4 gap=4` line inside a diagram changes it for that one diagram.

Mermaid's renderer steps in where termaid falls short. `TERMAID_ENGINE=termaid` turns it off, and
`TERMAID_ENGINE=mermaid` uses it for everything.

## Requirements

You need Python 3.9 or later, available as `python3` or `python`. macOS and most Linux systems include it. Without it the plugin does nothing, and replies show as written. Node.js 20 or later, as `node`, draws the types termaid does not; without it those show as source. On Windows the hook also needs Git Bash, which Claude Code then uses to run hooks. Windows support is untested.

## Source

The `lib/` folder is generated from https://github.com/UlusTech/termaid, a fork of https://github.com/fasouto/termaid. Send changes there, not to this branch.

## License

MIT
