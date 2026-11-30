# Limitations and responsible interpretation

## What the demonstration establishes

It implements and verifies one well-specified stochastic process, measures its
behavior on several reproducible synthetic network ensembles, and illustrates
how to separate graph randomness from epidemic randomness. The numerical
results describe these simulations and parameter settings.

## What remains unresolved

1. **Clustering is not independently manipulated.** Degree-preserving rewiring
   controls every node degree, but also changes distances, degree correlations,
   community structure, and potentially connectivity. Call the paired result an
   effect of network organization at fixed degree sequence. Report measured
   clustering, path length, assortativity, and component size together.
2. **Network families differ in multiple ways.** Matching node and edge counts
   removes a basic contact-budget confound. It does not make the random-regular,
   ER, and preferential-attachment comparison a causal estimate of degree
   variance alone. The PA seed clique also affects finite-size structure.
3. **The graphs are finite and synthetic.** There is no claim about an infinite
   network, a fitted scale-free exponent, a real contact survey, or a universal
   threshold. The 10% major-outbreak cutoff is an analysis choice.
4. **Eight graph blocks are a demonstration.** Percentile bootstrap intervals
   can be unstable, and zero-width intervals at a boundary are not proof of zero
   uncertainty. Multiple rates and metrics are inspected without multiplicity
   adjustment. Increase independent graph blocks for stronger inference.
5. **Conditional outcomes select on the result.** Size among major outbreaks
   answers a different question from unconditional mean size. Always report
   the number of qualifying outbreaks and the outbreak probability.
6. **Uniform introduction is only one assumption.** Uniform cases include
   isolates and small components. Highest-degree seeding explores a different
   assumption; it is not necessarily representative of real introductions.
7. **Transmission is per edge.** High-degree nodes have higher aggregate
   infection hazard. A fixed per-person contact budget would be another model
   and could change the effect of heterogeneity.
8. **Recovery is exponential and homogeneous.** There is no latent period,
   symptom-dependent behavior, non-exponential recovery, varying susceptibility,
   seasonal forcing, or reinfection. All nodes recover permanently.
9. **Networks are static and unweighted.** Household, workplace, or mobility
   structure from the brief's illustration is motivation, not data used here.
   There are no demographic datasets or inferred real-world parameters.
10. **Randomization has finite mixing.** Ten successful swaps per edge is a
    practical recipe. It does not certify an independent uniform sample of all
    simple graphs with the specified degree sequence. Repeat with larger swap
    counts and compare diagnostics before interpreting a larger study.
11. **The analytical threshold is approximate.** The excess-degree formula
    assumes a locally tree-like, uncorrelated large network. It is not an exact
    prediction for the WS graphs, nor a replacement for stochastic simulation.
12. **Reproducibility is environment-dependent.** Seeds, graphs, and versions
    are recorded, but different library releases can change graph generators
    or floating-point behavior. Source and result hashes detect stale caches;
    they do not themselves establish scientific validity.

## Suggested extensions

Increase independent graph replicates; inspect finite-size trends across several
values of N; vary the major-outbreak cutoff; test additional WS rewiring values;
measure the stability of results with more swaps; compare degree sequences using
a carefully validated configuration-model ensemble; or implement a temporal
network or SEIR process in a separate, explicitly specified module.

If adding interventions, distinguish removing nodes from removing edges, specify
whether the denominator is the original population, and draw intervention
randomness independently from epidemic-event randomness. If adding real data,
document sampling and contact-definition assumptions before fitting parameters.
