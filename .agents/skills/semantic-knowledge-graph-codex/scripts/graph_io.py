"""Local-only RDF loading and shared identity/display helpers."""
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.plugins.parsers.notation3 import RDFSink, SinkParser


def local_path(value):
    return Path(value).expanduser()


class LexicalSink(RDFSink):
    """Keep typed literal spellings instead of RDFLib's value normalization."""
    def newLiteral(self, value, datatype, language):
        return Literal(value, datatype=datatype, lang=language, normalize=False)


def load_graph(path):
    path = local_path(path)
    if not path.is_file():
        raise ValueError(f'Input is not a local file: {path}')
    original = Graph()
    parser = SinkParser(LexicalSink(original), baseURI=path.resolve().as_uri(), turtle=True)
    with path.open('rb') as stream:
        parser.loadStream(stream)
    for prefix, namespace in parser._bindings.items():
        original.bind(prefix, namespace)
    graph = Graph()
    for prefix, namespace in original.namespaces():
        graph.bind(prefix, namespace)
    for triple in to_canonical_graph(original):
        graph.add(triple)
    return graph


def local_name(value):
    text = str(value)
    return text.rsplit('#', 1)[-1].rsplit('/', 1)[-1].rsplit(':', 1)[-1]


def ordered_terms(graph):
    return sorted({term for s, _, o in graph for term in (s, o)}, key=lambda term: term.n3())


def ordered_triples(graph):
    return sorted(graph, key=lambda triple: tuple(term.n3() for term in triple))


def term_label(graph, term):
    # Prefixes are an abbreviation only; full identities are stored in viewer data.
    return term.n3(namespace_manager=graph.namespace_manager)


def resource_components(graph):
    """Components of subject-object resource links; literals never connect them."""
    adjacency = {}
    for s, _, o in graph:
        adjacency.setdefault(s, set())
        if isinstance(o, (URIRef, BNode)):
            adjacency.setdefault(o, set()).add(s)
            adjacency[s].add(o)
    unseen = set(adjacency)
    components = []
    while unseen:
        seed = min(unseen, key=str)
        stack, component = [seed], set()
        while stack:
            node = stack.pop()
            if node in component:
                continue
            component.add(node)
            stack.extend(adjacency[node] - component)
        unseen.difference_update(component)
        components.append(component)
    return sorted(components, key=lambda group: (-len(group), min(str(n) for n in group)))
