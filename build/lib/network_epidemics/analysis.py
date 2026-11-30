"""Uncertainty across independent graph realizations, not individual nodes."""

import numpy as np
import pandas as pd

OUTCOMES = ("final_size", "major_outbreak", "peak_fraction", "time_to_peak", "duration")


def mean_interval(values, samples=2000, seed=42):
    """Percentile bootstrap of graph-level means; intervals are pointwise."""
    values = np.asarray(values, dtype=float)
    if len(values) < 2 or not np.isfinite(values).all():
        raise ValueError("At least two finite independent graph means are required")
    rng = np.random.default_rng(seed)
    draw = rng.choice(values, size=(samples, len(values)), replace=True).mean(axis=1)
    lo, hi = np.quantile(draw, [0.025, 0.975])
    return float(values.mean()), float(lo), float(hi)


def summarize_runs(runs, samples=2000, seed=42):
    """Average epidemics within each graph, then bootstrap independent graphs.

    Each graph has the same scheduled number of epidemics. This cluster
    bootstrap retains within-graph dependence. It does not double-resample
    epidemics or pretend that all epidemic runs have independent networks.
    """
    rows = []
    for (family, beta), group in runs.groupby(["family", "beta"], sort=True):
        graph_means = group.groupby("graph_id")[list(OUTCOMES)].mean()
        counts = group.groupby("graph_id").size()
        if counts.nunique() != 1:
            raise ValueError("The analysis requires a balanced number of epidemics per graph")
        for metric in OUTCOMES:
            mean, low, high = mean_interval(graph_means[metric], samples, seed)
            rows.append(dict(family=family, beta=beta, metric=metric, mean=mean,
                             ci_low=low, ci_high=high, graph_count=len(graph_means),
                             epidemic_count=len(group)))
    return pd.DataFrame(rows)


def paired_clustering_comparison(runs, samples=2000, seed=43):
    """Rewired minus clustered; resample matched graph-pair differences."""
    rows = []
    subset = runs[runs.family.isin(["clustered", "rewired"])]
    for beta, group in subset.groupby("beta", sort=True):
        for metric in OUTCOMES:
            means = group.groupby(["graph_id", "family"])[metric].mean().unstack()
            if means.isna().any().any():
                raise ValueError("Missing member of a graph pair")
            differences = means["rewired"] - means["clustered"]
            mean, low, high = mean_interval(differences, samples, seed)
            rows.append(dict(beta=beta, metric=metric, difference=mean,
                             ci_low=low, ci_high=high, graph_pairs=len(means)))
    return pd.DataFrame(rows)


def conditional_sizes(runs):
    """Descriptive size among major outbreaks; no interval is implied."""
    rows = []
    for (family, beta), group in runs.groupby(["family", "beta"]):
        major = group[group.major_outbreak == 1]
        rows.append(dict(family=family, beta=beta, major_count=len(major),
                         total_count=len(group), conditional_final_size=major.final_size.mean()))
    return pd.DataFrame(rows)
