#!/usr/bin/env python3
"""Export local Turtle graphs to one offline HTML, SVG, Mermaid, or Markdown view."""
import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

from rdflib import Literal, RDF, RDFS

from graph_io import load_graph, load_graphs, local_name, local_path, ordered_terms, ordered_triples, term_label

PALETTE = ['#2563eb', '#b56916', '#7c3aed', '#b91c1c', '#0f766e', '#475569']
ASSET = Path(__file__).resolve().parents[1] / 'assets' / 'viewer.html'


def mermaid_escape(text):
    safe = ' ._:/-'
    return ''.join(char if char.isascii() and (char.isalnum() or char in safe)
                   else f'#{ord(char)};' for char in text)


def to_mermaid(graph):
    terms = ordered_terms(graph)
    ids = {term: f'n{i:05d}' for i, term in enumerate(terms)}
    labels = {term: term_label(graph, term) for term in terms}
    predicates = {p: term_label(graph, p) for p in set(graph.predicates())}
    lines = ['flowchart LR', f'%% Complete RDF export: {len(terms)} nodes; {len(graph)} edges (one per triple).',
             '%% Literal nodes retain complete RDF values and datatype/language.']
    for prefix, namespace in sorted(graph.namespaces()):
        lines.append(f'%% Prefix {prefix}: {namespace}')
    for term in terms:
        style = 'literal' if isinstance(term, Literal) else 'resource'
        lines.append(f'    {ids[term]}["{mermaid_escape(labels[term])}"]:::{style}')
    for s, p, o in ordered_triples(graph):
        lines.append(f'    {ids[s]} -->|"{mermaid_escape(predicates[p])}"| {ids[o]}')
    lines += ['    classDef resource fill:#eef5ff,stroke:#45668e,color:#10233e;',
              '    classDef literal fill:#fff7df,stroke:#9b8538,color:#302800;']
    return '\n'.join(lines) + '\n'


def graph_data(graph, title):
    terms = ordered_terms(graph)
    ids = {term: i for i, term in enumerate(terms)}
    nodes = []
    for term in terms:
        types = sorted(graph.objects(term, RDF.type), key=str)
        kind = 'Literal' if isinstance(term, Literal) else term_label(graph, types[0]) if types else 'Resource'
        group = str(types[0]) if types and not isinstance(term, Literal) else kind
        color = '#a3a3a3' if isinstance(term, Literal) else PALETTE[int.from_bytes(hashlib.sha256(group.encode()).digest()[:4], 'big') % len(PALETTE)]
        labels = sorted(str(label) for label in graph.objects(term, RDFS.label))
        label = labels[0] if labels else term_label(graph, term)
        if isinstance(term, Literal):
            label = term.n3()
        nodes.append({'id': ids[term], 'label': label, 'term': term.n3(), 'kind': kind,
                      'group': group, 'color': color})
    # Radial clusters are a deterministic grouping, not a semantic-distance metric.
    groups = sorted({n['group'] for n in nodes})
    population = Counter(n['group'] for n in nodes)
    largest_radius = 32 * math.sqrt(max(population.values(), default=1))
    cluster_radius = max(1000, len(groups) * 55, largest_radius * 2)
    counts = Counter()
    for node in nodes:
        group_index = groups.index(node['group'])
        angle = group_index * 2 * math.pi / max(len(groups), 1)
        cx, cy = cluster_radius * math.cos(angle), cluster_radius * math.sin(angle)
        index = counts[node['group']]
        counts[node['group']] += 1
        radius, phase = 32 * math.sqrt(index), index * 2.399963229728653
        node['x'] = round(cx + radius * math.cos(phase), 2)
        node['y'] = round(cy + radius * math.sin(phase), 2)
    edges = [[ids[s], ids[o], term_label(graph, p), local_name(p), str(p)]
             for s, p, o in ordered_triples(graph)]
    return {'title': title, 'nodes': nodes, 'edges': edges}



def xml_escape(text):
    # XML 1.0 cannot represent these characters, even as numeric references.
    # Show an explicit Unicode escape in SVG; retain original terms in HTML data.
    text = ''.join(char if ord(char) in (9, 10, 13) or 0x20 <= ord(char) <= 0xD7FF
                   or 0xE000 <= ord(char) <= 0xFFFD or 0x10000 <= ord(char) <= 0x10FFFF
                   else f'\\u{ord(char):04X}' for char in str(text))
    return escape(text)


def svg_text(data):
    nodes = data['nodes']
    xs, ys = [n['x'] for n in nodes], [n['y'] for n in nodes]
    left, top = min(xs, default=0)-100, min(ys, default=0)-100
    width = max(xs, default=0)-left+400
    height = max(ys, default=0)-top+100
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{math.ceil(width)}" height="{math.ceil(height)}" viewBox="{left} {top} {width} {height}" role="img" aria-labelledby="title desc">',
           f'<title id="title">{xml_escape(data["title"])}</title>',
           f'<desc id="desc">{len(nodes)} nodes and {len(data["edges"])} directed edges. Labels may be shortened; tooltips contain full RDF terms.</desc>',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="13" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10z" fill="#94a3b8"/></marker></defs>',
           f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="#f8fafc"/>',
           '<g stroke="#94a3b8" stroke-width="0.7" stroke-opacity="0.15" marker-end="url(#arrow)">']
    for a, b, predicate, _, full_iri in data['edges']:
        s, t = nodes[a], nodes[b]
        title = f'<title>{xml_escape(predicate)} ({xml_escape(full_iri)})</title>'
        if a == b:
            x, y = s['x'], s['y']
            out.append(f'<path d="M {x-4} {y-3} C {x-40} {y-55}, {x+40} {y-55}, {x+4} {y-3}" fill="none">{title}</path>')
        else:
            out.append(f'<line x1="{s["x"]}" y1="{s["y"]}" x2="{t["x"]}" y2="{t["y"]}">{title}</line>')
    out.append('</g>')
    for node in nodes:
        label = node['label'][:42] + ('…' if len(node['label']) > 42 else '')
        out.append(f'<g><title>{xml_escape(node["term"])}</title><circle cx="{node["x"]}" cy="{node["y"]}" r="4" fill="{node["color"]}"/><text x="{node["x"]+6}" y="{node["y"]+3}" font-family="sans-serif" font-size="9" fill="#172033">{xml_escape(label)}</text></g>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def html_text(data):
    payload = json.dumps(data, ensure_ascii=True, separators=(',', ':'))
    payload = payload.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    return ASSET.read_text(encoding='utf-8').replace('__GRAPH_DATA__', payload)


def export(graph, output_dir, stem='knowledge-graph', title='Semantic knowledge graph', formats=None, input_path=None, force=False, input_paths=()):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', stem):
        raise ValueError('Stem must be a filename without directory separators')
    if not len(graph):
        raise ValueError('Cannot export an empty graph')
    output_dir = local_path(output_dir)
    formats = set(formats or ['html', 'svg', 'mermaid', 'markdown'])
    unknown = formats - {'html', 'svg', 'mermaid', 'markdown'}
    if unknown:
        raise ValueError('Unknown formats: ' + ', '.join(sorted(unknown)))
    outputs = {}
    if formats & {'html', 'svg'}:
        data = graph_data(graph, title)
        if 'html' in formats:
            outputs['.html'] = html_text(data)
        if 'svg' in formats:
            outputs['.svg'] = svg_text(data)
    if formats & {'mermaid', 'markdown'}:
        mermaid = to_mermaid(graph)
        if 'mermaid' in formats:
            outputs['.mmd'] = mermaid
        if 'markdown' in formats:
            fence = '`' * max(3, max((len(run) for run in re.findall(r'`+', mermaid)), default=0)+1)
            # Do not interpolate a user title as Markdown/HTML markup.
            md_title = ' '.join(title.splitlines())
            md_title = escape(md_title)
            outputs['.md'] = f'# {md_title}\n\nComplete graph: {len(ordered_terms(graph)):,} nodes and {len(graph):,} edges.\n\nRendering requires a Mermaid-enabled viewer and suitable host limits.\n\n{fence}mermaid\n{mermaid}{fence}\n'
        config = {'maxEdges': max(501, len(graph)+1), 'maxTextSize': max(50000, len(mermaid.encode('utf-8'))+1000),
                  'flowchart': {'htmlLabels': False}}
        outputs['.mermaid-config.json'] = json.dumps(config, indent=2) + '\n'
    paths = [local_path(output_dir / (stem + suffix)) for suffix in outputs]
    sources = [local_path(source) for source in input_paths]
    if input_path:
        sources.append(local_path(input_path))
    for path in paths:
        for source in sources:
            if path.resolve() == source.resolve() or (path.exists() and source.exists() and path.samefile(source)):
                raise ValueError(f'Output would overwrite input: {path}')
        if path.exists() and not path.is_file():
            raise ValueError(f'Output is not a regular file: {path}')
        if path.exists() and not force:
            raise FileExistsError(f'Output already exists: {path}; choose another directory/stem or use --force to replace it')
    for index, path in enumerate(paths):
        for other in paths[:index]:
            if path.resolve() == other.resolve() or (
                    path.exists() and other.exists() and path.samefile(other)):
                raise ValueError(f'Output paths refer to the same file: {other} and {path}')
    output_dir.mkdir(parents=True, exist_ok=True)
    for path, text in zip(paths, outputs.values()):
        with path.open('w' if force else 'x', encoding='utf-8') as stream:
            stream.write(text)
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='Local Turtle graph or catalog (used for the output name)')
    parser.add_argument('--modules', nargs='+', metavar='PATH',
                        help='Explicit module files to combine instead of catalog contents; links are not followed')
    parser.add_argument('--output-dir', default='visualizations')
    parser.add_argument('--stem', help='Output filename stem; defaults to a filename-safe version of the input stem')
    parser.add_argument('--force', action='store_true', help='Replace existing outputs; never overwrite any input graph or catalog')
    parser.add_argument('--title', default='Semantic knowledge graph')
    parser.add_argument('--formats', nargs='+', choices=['html', 'svg', 'mermaid', 'markdown'])
    args = parser.parse_args(argv)
    try:
        graph = load_graph(args.input)
        if args.modules:
            graph = load_graphs(args.modules)
        stem = args.stem if args.stem is not None else re.sub(r'[^A-Za-z0-9._-]+', '-', local_path(args.input).stem).strip('.-') or 'knowledge-graph'
        paths = export(graph, args.output_dir, stem, args.title, args.formats,
                       input_path=args.input, force=args.force, input_paths=args.modules or ())
    except Exception as exc:
        print(f'Export failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'triples': len(graph), 'nodes': len(ordered_terms(graph)),
                      'outputs': [str(path.resolve()) for path in paths]}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
