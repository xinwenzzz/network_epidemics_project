"""Full graph ensembles, epidemic replicates, summaries, and saved edge lists."""

import json
from pathlib import Path
from time import perf_counter
import networkx as nx
import numpy as np
import pandas as pd
from .config import seed_for
from .networks import FAMILIES, initial_node, make_networks
from .sir import simulate_sir
from .metrics import network_metrics
from .theory import branching_factor, threshold_beta, transmissibility
from .analysis import summarize_runs, paired_clustering_comparison, conditional_sizes
from .provenance import verify_results, write_manifest


def save_graph(graph, path):
    edges = sorted([min(u, v), max(u, v)] for u, v in graph.edges())
    Path(path).write_text(json.dumps({"n": len(graph), "edges": edges}), encoding="utf-8")


def load_graph(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    graph = nx.Graph()
    graph.add_nodes_from(range(data["n"]))
    graph.add_edges_from(data["edges"])
    return graph


def run_study(config, output, force=False, progress=True):
    """Run every scheduled replicate, or return a verified existing result."""
    output = Path(output)
    if (output / "manifest.json").exists() and not force:
        verify_results(output, config)
        return pd.read_csv(output / "runs.csv")
    if (output / "manifest.json").exists() and force:
        old = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
        if old["config"] != config.to_dict():
            raise ValueError("Use a new output directory when changing the study configuration")
    output.mkdir(parents=True, exist_ok=True)
    (output / "graphs").mkdir(exist_ok=True)
    # Invalidate the old manifest before replacing any generated result.
    (output / "manifest.json").unlink(missing_ok=True)
    started = perf_counter()
    rows, graph_rows = [], []
    for graph_id in range(config.graph_replicates):
        graphs = make_networks(config, graph_id)
        for family_id, family in enumerate(FAMILIES):
            graph = graphs[family]
            measurements = network_metrics(graph)
            graph_rows.append(dict(graph_id=graph_id, family=family, **measurements,
                beta_threshold_approx=threshold_beta(config.gamma,
                    measurements["mean_degree"], measurements["degree_second_moment"])))
            save_graph(graph, output / "graphs" / f"{family}_{graph_id:03d}.json")
            for beta_id, beta in enumerate(config.betas):
                for replicate in range(config.epidemic_replicates):
                    # Matched initial-node draws within graph ID; epidemic streams
                    # are separate across families and beta values.
                    init_seed = seed_for(config.seed, 2, graph_id, replicate)
                    event_seed = seed_for(config.seed, 3, graph_id, family_id, beta_id, replicate)
                    node = initial_node(graph, config.initial_policy, np.random.default_rng(init_seed))
                    result = simulate_sir(graph, beta, config.gamma, event_seed,
                        (node,), config.major_fraction, record=False)
                    rows.append(dict(graph_id=graph_id, family=family, beta=beta,
                        gamma=config.gamma, replicate=replicate, initial_node=node,
                        initial_seed=init_seed, event_seed=event_seed,
                        transmissibility=transmissibility(beta, config.gamma),
                        branching_approx=branching_factor(beta, config.gamma,
                            measurements["mean_degree"], measurements["degree_second_moment"]),
                        **result.summary))
        if progress:
            print(f"Completed graph block {graph_id + 1}/{config.graph_replicates}: "
                  f"{len(rows)} epidemics", flush=True)
    runs = pd.DataFrame(rows)
    runs.to_csv(output / "runs.csv", index=False)
    pd.DataFrame(graph_rows).to_csv(output / "network_metrics.csv", index=False)
    summarize_runs(runs, config.bootstrap_samples).to_csv(output / "summary.csv", index=False)
    paired_clustering_comparison(runs, config.bootstrap_samples).to_csv(
        output / "clustering_comparisons.csv", index=False)
    conditional_sizes(runs).to_csv(output / "conditional_sizes.csv", index=False)
    (output / "config.json").write_text(json.dumps(config.to_dict(), indent=2), encoding="utf-8")
    from .plotting import save_study_figures
    save_study_figures(output)
    write_manifest(output, config, perf_counter() - started)
    return runs


def ensure_study(config, output):
    """Create absent results; reject a stale cache with a useful error message."""
    return run_study(config, output)
