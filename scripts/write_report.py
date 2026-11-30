"""Assemble an English report from verified demonstration result tables."""

from pathlib import Path
import json
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from network_epidemics.config import StudyConfig
from network_epidemics.networks import FAMILIES, LABELS
from network_epidemics.provenance import verify_results
from network_epidemics.sensitivity import sensitivity_configs


def markdown_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
    return "\n".join(lines)


def main():
    config = StudyConfig.load(ROOT / "configs/demo.json")
    directory = ROOT / "results/demo"
    manifest = verify_results(directory, config)
    runs = pd.read_csv(directory / "runs.csv")
    summary = pd.read_csv(directory / "summary.csv")
    metrics = pd.read_csv(directory / "network_metrics.csv")
    comparisons = pd.read_csv(directory / "clustering_comparisons.csv")
    focus = 0.08
    if focus not in config.betas:
        raise ValueError("This example report requires the demonstration beta=0.08")
    means = metrics.groupby("family").mean(numeric_only=True)
    graph_table = markdown_table(
        ["Family", "Mean degree", "Degree variance", "Clustering", "LCC path length", "Giant fraction"],
        [[LABELS[f], *[f"{means.loc[f, c]:.4f}" for c in
            ["mean_degree", "degree_variance", "mean_clustering", "path_length_lcc", "giant_fraction"]]]
         for f in FAMILIES])
    focus_table = summary[summary.beta == focus].set_index(["family", "metric"])

    def interval(family, metric):
        row = focus_table.loc[(family, metric)]
        return f"{row['mean']:.3f} [{row.ci_low:.3f}, {row.ci_high:.3f}]"

    outcome_table = markdown_table(["Family", "Final infected fraction", "Major-outbreak probability", "Peak fraction"],
        [[LABELS[f], *[interval(f, m) for m in ["final_size", "major_outbreak", "peak_fraction"]]] for f in FAMILIES])
    size = summary[summary.metric == "final_size"].pivot(index="beta", columns="family", values="mean")
    curve_table = markdown_table(["beta", *[LABELS[f] for f in FAMILIES]],
        [[f"{beta:.2f}", *[f"{row[f]:.3f}" for f in FAMILIES]] for beta, row in size.iterrows()])
    paired = comparisons[(comparisons.beta == focus) & (comparisons.metric == "final_size")].iloc[0]
    sensitivity_rows = []
    sensitivity_runs = 0
    for scenario, parameters in sensitivity_configs(config).items():
        path = ROOT / "results/sensitivity" / scenario
        verify_results(path, parameters)
        table = pd.read_csv(path / "summary.csv")
        sensitivity_runs += len(pd.read_csv(path / "runs.csv"))
        values = table[table.metric == "final_size"].set_index("family")["mean"]
        sensitivity_rows.append([scenario, *[f"{values[f]:.3f}" for f in FAMILIES]])
    sensitivity_table = markdown_table(["Scenario", *[LABELS[f] for f in FAMILIES]], sensitivity_rows)
    verification_path = ROOT / "results/verification.json"
    if verification_path.exists():
        verification = json.loads(verification_path.read_text(encoding="utf-8"))
        check_text = (f"The delivery verification records {verification['unit_tests']['passed']} passing tests, "
                      f"{len(verification['notebooks'])} executed notebooks without error outputs. "
                      "The report generator also verified source, configuration, and output hashes "
                      "for the main experiment and all four sensitivity scenarios.")
    else:
        check_text = "See `results/verification.json` for the delivery verification record."
    report = f"""# Example report: Network heterogeneity and epidemic spreading

## Abstract

This synthetic study asks whether matched-size networks with the same total
number of contacts can produce different stochastic SIR outcomes. We simulated
{len(runs):,} epidemics on {len(metrics)} graphs from five ensembles, plus
{sensitivity_runs:,} exploratory sensitivity runs. All main networks have
{config.n} nodes and mean degree {config.mean_degree}. A paired comparison
holds every node's degree fixed while randomizing a clustered network.
At beta={focus} and gamma={config.gamma}, the mean rewired-minus-clustered final
infected fraction was {paired.difference:.3f}, with a pointwise 95% paired
graph-bootstrap interval [{paired.ci_low:.3f}, {paired.ci_high:.3f}]. Network
organization matters in this example, but the manipulation changes more than
clustering. Family rankings vary across the rate grid. The results are
exploratory simulation evidence, not estimates for a real disease.

## Research question and theoretical basis

At fixed N and mean degree, how do degree heterogeneity and degree-preserving
changes in network organization affect final size, major-outbreak probability,
and peak prevalence? The continuous-time model uses infection rate beta per
SI edge and recovery rate gamma per infectious node. Its marginal edge
transmissibility is T=beta/(beta+gamma). A locally tree-like, uncorrelated
branching approximation multiplies T by `(<k^2>-<k>)/<k>`.

This benchmark motivates the degree comparison but omits triangles, finite
components, and degree correlations. It also predicts identical values for
each WS/rewired pair. The full process is simulated using the Gillespie direct
method. See [theory](THEORY.md) for derivations and
[the research plan](RESEARCH_PLAN.md) for the stated hypotheses and design.

## Methods

The main design uses {config.graph_replicates} independent graph blocks and
{config.epidemic_replicates} epidemics per graph and beta. The rates are
{list(config.betas)}, with gamma={config.gamma}. Each run begins with one
uniformly selected node and ends at extinction. Major outbreaks infect at
least {config.major_fraction:.0%} of the population. Early extinctions remain
in every unconditional mean.

Graphs are random regular, G(N,M), preferential attachment with an explicitly
specified clique seed, clustered Watts-Strogatz, and a degree-preserving
randomized copy of each WS graph. We do not reject disconnected networks.
Intervals resample independent graph means; paired intervals resample graph-pair
differences. They are pointwise and uncorrected for multiple comparisons.

## Measured network properties

The table averages the graph diagnostics within each family. All edge counts
match exactly, and all WS/rewired degree sequences match node by node.

{graph_table}

![Measured network diagnostics](../results/demo/figures/network_diagnostics.png)

Rewiring lowers clustering and shortens paths in the delivered ensemble.
Consequently, the paired comparison cannot separate those two mechanisms.
The PA graphs have the largest measured degree variance; the seeded finite
graphs are not evidence of a fitted power-law distribution.

## Main outcomes at beta={focus}

Entries are mean [pointwise 95% graph-bootstrap interval]. Each family/rate
cell contains {config.graph_replicates * config.epidemic_replicates} epidemics
on {config.graph_replicates} independently generated networks.

{outcome_table}

The paired final-size difference is {paired.difference:.3f}
[{paired.ci_low:.3f}, {paired.ci_high:.3f}] in fraction units
({100*paired.difference:.1f} percentage points). This controls the complete degree
sequence. It supports an effect of the specified network randomization on the
model outcomes, without identifying clustering as the sole cause.

![Paired graph comparison](../results/demo/figures/clustering_effect.png)

## Dependence on transmission rate

The following table reports unconditional mean final infected fractions.
Uncertainty for every cell is retained in `results/demo/summary.csv`.

{curve_table}

![Outcome curves](../results/demo/figures/outcome_curves.png)

The preferential-attachment ensemble has larger mean final size at the lower
rates in this delivered run, but does not dominate at the higher rates. This is
consistent with distinguishing easier early branching from the eventual fraction
reached after an introduction. It is not a formal test of every family contrast.
The main inferential comparison is the paired WS/rewired difference.

## Sensitivity

The following mean final sizes use fresh seed namespaces, beta=0.08, four graph
blocks, and eight epidemics per family/graph. The uniform scenarios use N=120,
240, or 480; the hub scenario uses N=240 and a highest-degree initial node.

{sensitivity_table}

These small scenarios show sensitivity to population size and introduction
rule. They are not a convergence proof or a paired cross-scenario experiment.
The full scenario tables retain their intervals and run-level results.

## Verification and reproducibility

{check_text}

Tests check population conservation, monotone S/R counts, permanent recovery,
component confinement, zero transmission, exact rate rescaling, a two-node
analytical benchmark, graph budgets, degree preservation, and stale-result
detection. The main experiment took {manifest['elapsed_seconds']:.2f} seconds
on the recorded execution host; that is not a portable runtime guarantee.
The manifest records Python {manifest['python']}, dependency versions, source
hashes, configuration, and output hashes. All generated edge lists are supplied.

## Limitations and conclusion

The demonstration supports the conclusion that equal mean degree does not
determine SIR outcomes for these ensembles. Degree-only branching intuition is
useful but insufficient for the clustered-pair comparison. Eight graph blocks,
finite-size networks, an arbitrary major-outbreak cutoff, and simultaneous
changes in several structural properties limit broader claims.

The 66,000-run research preset has not been executed. A stronger continuation
would increase independent graph blocks, refine the rate grid, vary cutoff and
swap count, and examine additional population sizes. No fit to real epidemic
data has been performed. See [limitations](LIMITATIONS.md) and
[data definitions](DATA_DICTIONARY.md).

## References

- Pastor-Satorras et al. (2015), [Epidemic processes in complex networks](https://doi.org/10.1103/RevModPhys.87.925).
- Newman (2002), [Exact solutions of epidemic models on networks](https://arxiv.org/abs/cond-mat/0201433).
- Kenah and Robins (2007), [Second look at the spread of epidemics on networks](https://doi.org/10.1103/PhysRevE.76.036113).
- Gillespie (1977), [Exact stochastic simulation of coupled chemical reactions](https://doi.org/10.1021/j100540a008).

The supplied `P_project.pdf` is the topic source. Equations, implementation,
experiment design, and numerical analysis in this project form an educational
example; no source illustration is redistributed.
"""
    (ROOT / "docs/EXAMPLE_REPORT.md").write_text(report, encoding="utf-8")
    print("Wrote docs/EXAMPLE_REPORT.md from verified results.")


if __name__ == "__main__":
    main()
