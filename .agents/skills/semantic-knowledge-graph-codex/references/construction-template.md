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

## Source representation

Keep descriptions concise: explain what is needed to interpret a concept or
relationship, and link to supporting sources for further detail.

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

When writing to an existing `AGENTS.md` after authorization, preserve applicable
project guidance as Turtle comments or statements in the graph. The complete
resulting file must parse as Turtle.
