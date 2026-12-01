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

After the graph’s vocabulary emerges, describe its introduced classes and properties
in the same Turtle file using RDF Schema, making their intended meanings explicit.

## Source representation

Model the meaning of the source material rather than reproducing it. **Link to
supporting files, URLs, or specific passages instead of embedding their full
contents, unless explicitly requested.**

## Destination handling

The default destination is `KNOWLEDGE.ttl`.

If the destination already exists, ask whether to update it, replace it, or use
another path before writing, unless the user has already specified how to proceed.

When writing to an existing `AGENTS.md` after authorization, preserve applicable
project guidance as Turtle comments or statements in the graph. The complete
resulting file must parse as Turtle.
