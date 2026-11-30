# Example report: Network heterogeneity and epidemic spreading

## Abstract

This synthetic study asks whether matched-size networks with the same total
number of contacts can produce different stochastic SIR outcomes. We simulated
2,000 epidemics on 40 graphs from five ensembles, plus
640 exploratory sensitivity runs. All main networks have
240 nodes and mean degree 6. A paired comparison
holds every node's degree fixed while randomizing a clustered network.
At beta=0.08 and gamma=0.2, the mean rewired-minus-clustered final
infected fraction was 0.361, with a pointwise 95% paired
graph-bootstrap interval [0.285, 0.419]. Network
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

The main design uses 8 independent graph blocks and
10 epidemics per graph and beta. The rates are
[0.03, 0.05, 0.08, 0.12, 0.2], with gamma=0.2. Each run begins with one
uniformly selected node and ends at extinction. Major outbreaks infect at
least 10% of the population. Early extinctions remain
in every unconditional mean.

Graphs are random regular, G(N,M), preferential attachment with an explicitly
specified clique seed, clustered Watts-Strogatz, and a degree-preserving
randomized copy of each WS graph. We do not reject disconnected networks.
Intervals resample independent graph means; paired intervals resample graph-pair
differences. They are pointwise and uncorrected for multiple comparisons.

## Measured network properties

The table averages the graph diagnostics within each family. All edge counts
match exactly, and all WS/rewired degree sequences match node by node.

| Family | Mean degree | Degree variance | Clustering | LCC path length | Giant fraction |
| --- | --- | --- | --- | --- | --- |
| Random regular | 6.0000 | 0.0000 | 0.0177 | 3.2949 | 1.0000 |
| Erdos-Renyi G(n,m) | 6.0000 | 5.8010 | 0.0239 | 3.2480 | 0.9974 |
| Preferential attachment | 6.0000 | 38.8208 | 0.1003 | 2.9074 | 1.0000 |
| Clustered WS | 6.0000 | 0.2896 | 0.5215 | 5.6972 | 1.0000 |
| Degree-preserving rewired | 6.0000 | 0.2896 | 0.0188 | 3.2913 | 1.0000 |

![Measured network diagnostics](../results/demo/figures/network_diagnostics.png)

Rewiring lowers clustering and shortens paths in the delivered ensemble.
Consequently, the paired comparison cannot separate those two mechanisms.
The PA graphs have the largest measured degree variance; the seeded finite
graphs are not evidence of a fitted power-law distribution.

## Main outcomes at beta=0.08

Entries are mean [pointwise 95% graph-bootstrap interval]. Each family/rate
cell contains 80 epidemics
on 8 independently generated networks.

| Family | Final infected fraction | Major-outbreak probability | Peak fraction |
| --- | --- | --- | --- |
| Random regular | 0.318 [0.258, 0.377] | 0.462 [0.375, 0.550] | 0.072 [0.062, 0.082] |
| Erdos-Renyi G(n,m) | 0.368 [0.289, 0.442] | 0.500 [0.387, 0.612] | 0.100 [0.082, 0.120] |
| Preferential attachment | 0.315 [0.270, 0.360] | 0.475 [0.412, 0.538] | 0.108 [0.093, 0.123] |
| Clustered WS | 0.046 [0.032, 0.060] | 0.150 [0.075, 0.212] | 0.019 [0.015, 0.022] |
| Degree-preserving rewired | 0.407 [0.327, 0.467] | 0.587 [0.462, 0.688] | 0.090 [0.075, 0.100] |

The paired final-size difference is 0.361
[0.285, 0.419] in fraction units
(36.1 percentage points). This controls the complete degree
sequence. It supports an effect of the specified network randomization on the
model outcomes, without identifying clustering as the sole cause.

![Paired graph comparison](../results/demo/figures/clustering_effect.png)

## Dependence on transmission rate

The following table reports unconditional mean final infected fractions.
Uncertainty for every cell is retained in `results/demo/summary.csv`.

| beta | Random regular | Erdos-Renyi G(n,m) | Preferential attachment | Clustered WS | Degree-preserving rewired |
| --- | --- | --- | --- | --- | --- |
| 0.03 | 0.016 | 0.016 | 0.049 | 0.012 | 0.011 |
| 0.05 | 0.059 | 0.067 | 0.151 | 0.020 | 0.042 |
| 0.08 | 0.318 | 0.368 | 0.315 | 0.046 | 0.407 |
| 0.12 | 0.623 | 0.594 | 0.558 | 0.227 | 0.668 |
| 0.20 | 0.834 | 0.824 | 0.703 | 0.602 | 0.796 |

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

| Scenario | Random regular | Erdos-Renyi G(n,m) | Preferential attachment | Clustered WS | Degree-preserving rewired |
| --- | --- | --- | --- | --- | --- |
| small_uniform | 0.270 | 0.375 | 0.495 | 0.090 | 0.311 |
| reference_uniform | 0.401 | 0.273 | 0.314 | 0.049 | 0.379 |
| large_uniform | 0.282 | 0.319 | 0.348 | 0.027 | 0.273 |
| reference_hub | 0.378 | 0.583 | 0.591 | 0.068 | 0.267 |

These small scenarios show sensitivity to population size and introduction
rule. They are not a convergence proof or a paired cross-scenario experiment.
The full scenario tables retain their intervals and run-level results.

## Verification and reproducibility

The delivery verification records 26 passing tests, 5 executed notebooks without error outputs. The report generator also verified source, configuration, and output hashes for the main experiment and all four sensitivity scenarios.

Tests check population conservation, monotone S/R counts, permanent recovery,
component confinement, zero transmission, exact rate rescaling, a two-node
analytical benchmark, graph budgets, degree preservation, and stale-result
detection. The main experiment took 8.93 seconds
on the recorded execution host; that is not a portable runtime guarantee.
The manifest records Python 3.12.11, dependency versions, source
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
