# Construction prompt

> Construct a **single, connected** semantic knowledge graph of [resource]
> to support reasoning by a large language model, using Turtle format.
> Represent key concepts and their relationships explicitly, include concise
> descriptions sufficient to interpret them, and link to supporting sources
> for further detail. Save it to [destination].

Replace square-bracket placeholders with the resource and output path.

## Emergent structure

Let the graph’s organization emerge from the material. Include rules, timelines,
examples, hierarchies, or other structures where they help represent its meaning.

Where useful, connect concepts across the supplied materials to make implicit
relationships explicit, while distinguishing interpretation from directly supported
statements.

After the graph’s vocabulary emerges, describe its introduced classes and properties
in the same Turtle file using RDF Schema, making their intended meanings explicit.

## Repository discovery

When discovering sources in a Git repository, exclude Git-ignored untracked files
by default; tracked files remain eligible even if they match ignore patterns.
Explicitly requested files or directories override this default within the requested
scope. For example, `git ls-files --cached --others --exclude-standard` lists
tracked and nonignored untracked files. Outside Git, use the requested scope without
assuming ignore rules. Review existing links to newly ignored sources rather than
silently removing them. Record the ignore selection rule and any intentional scope
overrides in the graph Headers.

## Source representation

Use labels and relationships to carry meaning. Comments should clarify conditions,
exceptions, or distinctions not otherwise expressed. **Leave implementation inventories
and procedural detail in linked sources unless central to the graph's purpose.**

Model the meaning of the source material rather than reproducing it. **Link to
supporting files, URLs, or specific passages instead of embedding their full
contents, unless explicitly requested.**

A node need not link outside the graph to be meaningful; its description and
relationships within the graph may be sufficient.

## Headers

Record the resource and scope in concise Turtle `# Resource:` and `# Scope:`
comments at the top of the graph. Describe the material covered and any selection
rules or exclusions so future updates can discover additions and removals. Resolve
relative resource paths from the containing graph file. For modular output, record
these Headers in the catalog.

## Destination handling

The default destination is `KNOWLEDGE.ttl`.

If the destination already exists, ask whether to update it, replace it, or use
another path before writing, unless the user has already specified how to proceed.

Keep graph data in separate Turtle files. Do not write graph contents into agent
instruction files such as `AGENTS.md` or `CLAUDE.md`. If requested as a graph
destination, explain the separation and propose a Turtle file instead. A plain
instruction to read the graph may be added or updated only when requested or
otherwise authorized; preserve existing project guidance.
