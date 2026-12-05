# Visualization tools

```bash
python "<skill-dir>/scripts/export_graph.py" KNOWLEDGE.ttl --output-dir visualizations
```

Replace `<skill-dir>` with the installed skill directory and `KNOWLEDGE.ttl`
with the chosen graph path. The default output directory is `visualizations/`.
Output filenames default to a filename-safe version of the input stem, such as
`KNOWLEDGE.html`. Use `--stem` and `--title` to customize filenames and the display
title. Existing outputs are not replaced unless `--force` is explicitly used.

Select formats with `--formats`, for example `--formats html svg`. Available
outputs are:

- `html`: an offline interactive viewer, usable when a browser is available.
- `svg`: a complete static diagram for an SVG-capable viewer.
- `mermaid`: Mermaid source (`.mmd`).
- `markdown`: the Mermaid source in a fenced Markdown block (`.md`).

Mermaid and Markdown exports include `.mermaid-config.json` for rendering hosts.
Without `--formats`, the exporter generates all formats. Generating the files
requires Python and RDFLib, not a browser or Mermaid installation. Do not install
Mermaid or a browser merely to generate them. Rendering Mermaid requires a
compatible viewer.

Layout positions show grouping, not semantic distance. Large graphs can be dense
in SVG or impractical for Mermaid layout. When a browser is available, the HTML
viewer's search and neighborhoods can make those graphs easier to explore.

Link the generated files and describe the checks actually performed.

Characters XML cannot represent are displayed as Unicode escapes in SVG. The
HTML dataset retains the original RDF terms and literal spellings.

For modular graphs, the agent reads the catalog and resolves its module file links.
Combine those module files into one visualization with the catalog as the naming
input, for example:

```bash
python "<skill-dir>/scripts/export_graph.py" KNOWLEDGE.ttl --modules .knowledge/architecture.ttl .knowledge/testing.ttl --formats html svg --output-dir visualizations
```

Replace the example module paths with all modules described by the supplied catalog.
The command exports the union of module contents, excluding catalog metadata. Shared
IRIs identify the same resource, duplicate triples are removed, and blank nodes stay
local to their source file. All inputs are protected from overwrite, including the
catalog. Each path is resolved from the command's working directory; resolve catalog
links first, rather than assuming they are relative to that directory.

No file links, source URLs, or imports are followed by the exporter. Omit `--modules`
for a catalog-only view, or pass an individual module as the input to view it alone.
