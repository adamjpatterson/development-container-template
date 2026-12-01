---
name: semantic-knowledge-graph-codex
description: Build source-grounded, connected semantic knowledge graphs from books, directories, documentation, or other supplied resources in Turtle, and validate or export RDF graphs to offline HTML, SVG, Mermaid, and Markdown. Use when asked to construct or visualize a semantic knowledge graph.
license: MIT
compatibility: Python 3.10+ and RDFLib are required for validation and visualization.
metadata:
  author: Adam Patterson
  version: "0.4.0"
---

# Semantic Knowledge Graph

## Create the graph

Use [the construction prompt](references/construction-template.md), replacing
`[resource]` and `[destination]` with the user's choices. Default to
`KNOWLEDGE.ttl`; write `AGENTS.md` only when explicitly requested.

## Validate the graph

Run structural validation after construction to check Turtle syntax and resource
connectivity, and address any reported errors before delivery.

Use an available Python 3.10+ environment, respecting the user’s chosen
environment. Install RDFLib from the installed skill’s `requirements.txt` only
if missing. Replace
`<skill-dir>` with the installed skill directory and use the chosen graph path:

```bash
python <skill-dir>/scripts/validate_graph.py KNOWLEDGE.ttl
```

Use `--namespace` to check local definitions when needed; see
`validate_graph.py --help` for options.

## Visualize the graph

Visualization is a separate task after graph creation and validation. Use
[the visualization prompt](references/visualization-template.md) with the user's
graph path, formats, and output directory. Follow
[the tool documentation](references/visualization-tools.md) to generate the views.

Link the graph or generated views and report validation results.
