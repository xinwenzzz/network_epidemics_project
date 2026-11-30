# Research plan

## Scope and relation to the brief

The supplied `P_project.pdf` asks for an investigation of how network degree
distributions and clustering affect stochastic SIR spreading. This example
turns that broad topic into a reproducible computational study. The specific
ensembles, parameter values, hypotheses, and analysis protocol below are design
choices for this example, rather than additional requirements from the brief.

## Main research question

At fixed population size and mean degree, how do degree heterogeneity and
degree-preserving changes in network organization affect epidemic outcomes?

Three operational questions make this testable:

1. How do final infected fraction, major-outbreak probability, and peak infected
   fraction vary across random regular, random, and preferential-attachment
   networks as the per-edge transmission rate changes?
2. When each node's degree is held fixed, how do these outcomes differ between
   a clustered small-world network and its degree-preserving randomized copy?
3. How do finite population size and the choice of index case affect the pattern
   observed at an intermediate transmission rate?

## Hypotheses

**H1: Early branching.** Higher measured excess degree should increase the
tree-like branching benchmark at the same transmission and recovery rates.
This motivates, but does not guarantee, more spreading near the benchmark
threshold in the preferential-attachment ensemble. Uniformly selected initial
cases often have low degree, and correlations can matter.

**H2: Network organization.** The randomized degree-preserving copies should
typically have lower clustering and shorter paths than their clustered parents.
At intermediate transmission rates, they may have greater final size and peak
prevalence because more contacts reach previously unexposed neighborhoods.
Both the structural and epidemic differences must be checked in the data.

**H3: No universal ranking.** A network that more easily supports early spread
need not have the greatest unconditional final size at every rate. Near-certain
transmission, low-degree nodes, finite components, and early extinction can
change rankings. Increasing heterogeneity is not assumed to increase every metric.

**H4: Seeding sensitivity.** Choosing a highest-degree initial case can increase
the opportunity for early transmission, especially in heterogeneous networks.
This is an exploratory sensitivity exercise, not an intervention trial.

## Experimental design

| Item | Demonstration choice | Reason |
|---|---|---|
| Population | 240 nodes | Small enough for a fully runnable example |
| Mean degree | Exactly 6 | Fix total contacts across families |
| Recovery rate | 0.2 per model time | Mean infectious duration is 5 time units |
| Transmission rates | 0.03, 0.05, 0.08, 0.12, 0.20 | Cover below/around/above a regular-tree benchmark |
| Graph blocks | 8 | Replicate network randomness |
| Epidemics | 10 per graph and rate | Replicate seeding and transmission randomness |
| Initial infection | One uniformly selected node | Standardized introduction rule |
| Termination | No infectious nodes remain | Observe uncensored final sizes |
| Major-outbreak cutoff | Final size >= 0.10 | Explicit operational outcome |
| WS rewiring probability | 0.05 | Retain substantial local structure |
| Degree-preserving swaps | 10 successful swaps per edge | Practical randomized comparison |

The experiment contains 5 families x 8 graph blocks x 5 rates x 10 epidemic
replicates = **2,000 epidemic runs** on 40 saved graphs. Within each graph block,
the WS parent and rewired graph are paired. Other family comparisons describe
network ensembles and do not isolate a single structural variable.

Initial-node random draws are shared across families and rates for a graph block
and epidemic replicate. Epidemic-event seeds are unique to each run's coordinates.
Across beta values this induces repeated-measures dependence; the confidence
intervals are calculated separately at each beta, with no independent-curve claim.

## Outcomes and statistical analysis

The primary estimand is the ensemble expectation of final infected fraction,
averaging over both the graph generator and epidemic randomness. All runs are
included. Secondary outcomes are the probability of reaching the 10% cutoff,
peak prevalence, first time of peak prevalence, and extinction time.

First average the ten epidemic outcomes within a graph at a fixed beta. Then
bootstrap those eight independent graph-level averages 2,000 times. The central
95% percentile interval summarizes computational sampling uncertainty. It does
not represent variation between individuals or uncertainty about real diseases.

For the WS/rewired comparison, subtract the WS mean from the rewired mean within
each graph block, then bootstrap the eight paired differences. Shared degree
sequences are the reason for pairing. There is no claim that random event numbers
correspond to the same event on different networks.

Conditional final size among major outbreaks is a descriptive secondary table.
Its number of major outbreaks is always retained. It must not replace the
unconditional primary result or be compared without noting selection effects.

## Sensitivity and extension protocol

Four fresh-seed scenarios at beta=0.08 use 4 graph blocks and 8 epidemics per
family: n=120, n=240, and n=480 with uniform index cases, plus n=240 with a
highest-degree index case. This produces **640 additional epidemic runs**.
These scenarios use independent seed namespaces and modest sample sizes; they
do not establish convergence or support a strong comparative hypothesis test.

The larger preset uses 1,000 nodes, 30 graph blocks, 40 epidemics per cell, and
11 beta values, for 66,000 runs. It is supplied as an unexecuted extension.
For a rigorous continuation, first increase graph blocks, inspect uncertainty,
refine beta spacing, vary the major-outbreak cutoff, and test the mixing of the
rewiring procedure. Specify these choices before interpreting new outcomes.

## Success criteria

The project succeeds if all modules and notebooks run, conservation laws and
small-system benchmarks pass, matched quantities are verified, empirical results
are reproducible, and the conclusions respect uncertainty and structural
confounding. Confirming every hypothesis is not a success criterion.
