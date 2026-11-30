# Super Reels Edits

**Super Reels Edits** is an Adobe-first Codex skill for editing short-form video. It adapts the same workflow to creator reels, interviews, product demos, tutorials, food and travel videos, event recaps, and social campaigns.

## What it includes

- An editable Premiere workflow with After Effects for focused composites and motion graphics.
- Compact progressive Arabic and English captions with bundled, licensed Noto Kufi Arabic and Geist fonts.
- Reproducible zoom and bridge curves, direction-matched cuts, and eight timed stereo sound effects.
- Guidance for color, sound mixing, alpha handoff, synchronized before-and-after edits and export QA.

## Install

1. Clone or download this repository.
2. Copy the inner `super-reels-edits` directory into `~/.codex/skills/`.
3. See the [Adobe MCP setup guide](super-reels-edits/references/adobe-mcp.md) to connect the installed Adobe apps. The helper scripts require Python and FFmpeg/FFprobe. Install their Python dependencies with `python -m pip install -r super-reels-edits/requirements.txt` from the repository root.
4. Start a new Codex session and invoke `$super-reels-edits`.

> Use $super-reels-edits to turn these two takes into a vertical product reel. Use progressive bilingual captions and keep the product clear during the zoom. Export the final and a synchronized before-and-after version.

The [skill entrypoint](super-reels-edits/SKILL.md) links the editing, caption, motion, sound and verification workflows. The two Adobe connectors are maintained by their respective upstream projects.
