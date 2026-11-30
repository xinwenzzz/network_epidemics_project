"""Simple undirected network ensembles with exactly matched node/edge counts."""

import networkx as nx
import numpy as np
from .config import StudyConfig, seed_for

FAMILIES = ("regular", "er", "preferential", "clustered", "rewired")
LABELS = {"regular": "Random regular", "er": "Erdos-Renyi G(n,m)",
          "preferential": "Preferential attachment", "clustered": "Clustered WS",
          "rewired": "Degree-preserving rewired"}


def make_networks(config: StudyConfig, graph_id: int) -> dict[str, nx.Graph]:
    """Return five networks; the last two form an exact degree-sequence pair.

    Preferential attachment starts from K_(k+1), then adds k/2 edges per
    new node. This seed choice makes M = n*k/2 exactly, unlike the default
    Barabasi-Albert seed. No graphs are conditioned on connectivity.
    """
    n, k = config.n, config.mean_degree
    s = lambda family: seed_for(config.seed, 1, graph_id, family)
    graphs = {
        "regular": nx.random_regular_graph(k, n, seed=s(0)),
        "er": nx.gnm_random_graph(n, n * k // 2, seed=s(1)),
        "preferential": nx.barabasi_albert_graph(
            n, k // 2, seed=s(2), initial_graph=nx.complete_graph(k + 1)),
        "clustered": nx.watts_strogatz_graph(n, k, config.ws_rewiring, seed=s(3)),
    }
    graphs["rewired"] = graphs["clustered"].copy()
    swaps = config.swaps_per_edge * graphs["rewired"].number_of_edges()
    nx.double_edge_swap(graphs["rewired"], nswap=swaps,
                        max_tries=100 * swaps, seed=s(4))
    for family, graph in graphs.items():
        validate_graph(graph)
        if graph.number_of_edges() != n * k // 2:
            raise AssertionError(f"Edge budget changed for {family}")
    if dict(graphs["clustered"].degree()) != dict(graphs["rewired"].degree()):
        raise AssertionError("Rewiring did not preserve node degrees")
    return graphs


def validate_graph(graph):
    """Require nodes 0..n-1, undirected edges, no self-loops or parallel edges."""
    if graph.is_directed() or graph.is_multigraph() or nx.number_of_selfloops(graph):
        raise ValueError("A simple undirected graph without self-loops is required")
    if len(graph) < 1 or set(graph.nodes) != set(range(len(graph))):
        raise ValueError("Node labels must be the integers 0..n-1")


def initial_node(graph, policy, rng):
    """Sample one index case; break highest-degree ties uniformly."""
    if policy == "uniform":
        return int(rng.integers(len(graph)))
    if policy == "highest_degree":
        degrees = np.array([graph.degree(i) for i in range(len(graph))])
        return int(rng.choice(np.flatnonzero(degrees == degrees.max())))
    raise ValueError(f"Unknown seeding policy: {policy}")
