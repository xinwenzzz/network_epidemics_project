"""Consistent English-language figures for notebooks and command-line studies."""

from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from .networks import FAMILIES, LABELS

COLORS = dict(zip(FAMILIES, ["#2864a6", "#da7c30", "#8a55a2", "#16847a", "#c44355"]))


def style():
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 160, "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": 0.18})


def outcome_curves(summary):
    style()
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), layout="constrained")
    for ax, metric, label in zip(axes, ["final_size", "major_outbreak", "peak_fraction"],
                                ["Mean final infected fraction", "Probability of >= 10% infected",
                                 "Mean peak infected fraction"]):
        for family in FAMILIES:
            data = summary[(summary.metric == metric) & (summary.family == family)].sort_values("beta")
            ax.plot(data.beta, data["mean"], "o-", color=COLORS[family], label=LABELS[family], ms=4)
            ax.fill_between(data.beta, data.ci_low, data.ci_high, color=COLORS[family], alpha=0.12)
        ax.set(xlabel="Transmission rate per SI edge, beta", ylabel=label, ylim=(-0.02, 1.02))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.suptitle("Stochastic SIR on matched-size networks | pointwise 95% graph bootstrap intervals")
    return fig


def degree_distributions(graphs):
    style()
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    for family, graph in graphs.items():
        degrees = np.array([d for _, d in graph.degree()])
        bins = np.arange(degrees.max() + 1)
        ccdf = np.array([(degrees >= k).mean() for k in bins])
        ax.step(bins, ccdf, where="post", color=COLORS[family], label=LABELS[family], alpha=0.8)
    ax.set(xlabel="Degree k", ylabel="Fraction with degree >= k", yscale="log",
           title="Degree heterogeneity at the same mean degree")
    ax.legend(frameon=False)
    return fig


def graph_diagnostics(metrics):
    style()
    columns = ["degree_variance", "mean_clustering", "path_length_lcc"]
    titles = ["Degree variance", "Mean local clustering", "Mean path length (largest component)"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), layout="constrained")
    short = ["Regular", "ER", "PA", "WS", "Rewired"]
    for ax, column, title in zip(axes, columns, titles):
        for i, family in enumerate(FAMILIES):
            values = metrics.loc[metrics.family == family, column].to_numpy()
            ax.scatter(i + np.linspace(-0.1, 0.1, len(values)), values, color=COLORS[family], s=22)
            ax.plot([i-0.22, i+0.22], [values.mean()]*2, color="black", lw=2)
        ax.set(xticks=range(5), xticklabels=short, ylabel=title)
    fig.suptitle("Measured network properties | dots are independent network realizations")
    return fig


def clustering_effect(comparisons):
    style()
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    for i, metric in enumerate(["final_size", "major_outbreak", "peak_fraction"]):
        data = comparisons[comparisons.metric == metric].sort_values("beta")
        offset = (i - 1) * 0.0015
        # Percentile intervals need not contain the point estimate in general.
        ax.vlines(data.beta + offset, data.ci_low, data.ci_high, color=f"C{i}", lw=1.8)
        ax.plot(data.beta + offset, data.difference, "o-", label=metric.replace("_", " "), color=f"C{i}")
    ax.axhline(0, color="black", lw=0.8)
    ax.set(xlabel="Transmission rate per SI edge, beta", ylabel="Rewired minus clustered",
           title="Paired degree-sequence comparison | pointwise 95% intervals")
    ax.legend(frameon=False)
    return fig


def epidemic_history(history, ode=None):
    style()
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    for column, color in zip(["S", "I", "R"], ["#2864a6", "#c44355", "#16847a"]):
        ax.step(history.time, history[column], where="post", label=f"Network {column}", color=color)
        if ode is not None:
            ax.plot(ode.time, ode[column], "--", color=color, alpha=0.55, label=f"Well-mixed {column}")
    ax.set(xlabel="Model time", ylabel="Number of nodes", title="One realization and a deterministic reference")
    ax.legend(frameon=False, ncol=2)
    return fig


def save_study_figures(directory):
    directory = Path(directory)
    figures = directory / "figures"
    figures.mkdir(exist_ok=True)
    config = __import__("json").loads((directory / "config.json").read_text(encoding="utf-8"))
    fig = outcome_curves(pd.read_csv(directory / "summary.csv"))
    fig.axes[1].set_ylabel(f"Probability of >= {100 * config['major_fraction']:g}% infected")
    fig.savefig(figures / "outcome_curves.png")
    plt.close(fig)
    for name, fig in [
        ("network_diagnostics", graph_diagnostics(pd.read_csv(directory / "network_metrics.csv"))),
        ("clustering_effect", clustering_effect(pd.read_csv(directory / "clustering_comparisons.csv"))),
    ]:
        fig.savefig(figures / f"{name}.png")
        plt.close(fig)
