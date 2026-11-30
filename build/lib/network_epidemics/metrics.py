"""Measured graph properties; undefined quantities remain NaN."""

import networkx as nx
import numpy as np


def network_metrics(graph):
    degree = np.array([graph.degree(i) for i in range(len(graph))], dtype=float)
    mean = float(degree.mean())
    second = float(np.mean(degree ** 2))
    components = list(nx.connected_components(graph))
    largest = max(components, key=len)
    assortativity = (float(nx.degree_assortativity_coefficient(graph))
                     if degree.var() > 0 and graph.number_of_edges() else float("nan"))
    return {
        "n": len(graph), "edges": graph.number_of_edges(), "mean_degree": mean,
        "degree_variance": float(degree.var()), "degree_second_moment": second,
        "max_degree": int(degree.max()),
        "excess_degree": (second - mean) / mean if mean > 0 else 0.0,
        "mean_clustering": float(nx.average_clustering(graph)),
        "transitivity": float(nx.transitivity(graph)),
        "assortativity": assortativity, "components": len(components),
        "giant_fraction": len(largest) / len(graph),
        "path_length_lcc": float(nx.average_shortest_path_length(graph.subgraph(largest))),
    }
