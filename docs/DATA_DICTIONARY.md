# Data dictionary

All times and rates use arbitrary model units. Every run has one initial case.
CSV files use a header row, decimal points, and empty fields for undefined values.
NaN assortativity for a regular network is intentional, not a failed simulation.

## `results/demo/runs.csv`

One row per graph, transmission rate, and epidemic replicate (2,000 rows).

| Field | Meaning |
|---|---|
| graph_id | Independent graph block, zero-based; also identifies a WS/rewired pair |
| family | regular, er, preferential, clustered, or rewired |
| beta | Infection hazard per SI edge per model time |
| gamma | Recovery hazard per infected node per model time |
| replicate | Epidemic replicate within graph and beta, zero-based |
| initial_node | Actual index-case node ID |
| initial_seed | Seed used to select the initial case |
| event_seed | Seed used by the Gillespie event simulator |
| transmissibility | beta/(beta+gamma) |
| branching_approx | Transmissibility times measured mean excess degree |
| final_size | Fraction ever infected, including the initial case |
| total_infected | Number ever infected, equal to final recovered count |
| peak_fraction | Maximum simultaneous infectious count divided by N |
| time_to_peak | First time attaining maximum infectious count; may be zero |
| duration | Time of last recovery, with no truncation |
| major_outbreak | 1 if final_size >= configured major_fraction; otherwise 0 |
| events | Number of infection/recovery events; 2*total_infected-1 |

## `network_metrics.csv`

One row per graph (40 rows in the demonstration).

| Field | Meaning |
|---|---|
| graph_id, family | Graph identity, matching the run table |
| n, edges | Node count N and undirected edge count M |
| mean_degree | 2M/N, exactly 6 in the demonstration |
| degree_variance | Population variance of node degrees |
| degree_second_moment | Mean squared degree |
| max_degree | Largest node degree |
| excess_degree | `(<k^2>-<k>)/<k>` |
| mean_clustering | Mean local clustering, with zeros for degree < 2 |
| transitivity | Three times triangles divided by connected triples |
| assortativity | Pearson degree correlation across edge endpoints; may be undefined |
| components | Number of connected components |
| giant_fraction | Fraction of nodes in the largest component |
| path_length_lcc | Average shortest path within the largest connected component |
| beta_threshold_approx | gamma/(excess_degree-1) when excess_degree>1, else infinity |

## Summary and comparison tables

`summary.csv` contains one row per family, beta, and metric. `mean` is the
equal-weight mean of within-graph epidemic averages. `ci_low` and `ci_high` are
pointwise 95% graph-bootstrap percentile bounds. `graph_count` and
`epidemic_count` identify the independent graph units and the total runs.

`clustering_comparisons.csv` contains one row per beta and metric. `difference`
is rewired minus clustered, averaged over graph pairs. Its interval resamples
matched graph-pair differences; `graph_pairs` is the number of independent pairs.

`conditional_sizes.csv` contains final size conditional on a major outbreak,
the number of major outbreaks, and the total number of runs. Its conditional
mean is NaN if no major outbreak occurs. No confidence interval is claimed.

## Graph files and provenance

`graphs/<family>_<graph_id>.json` contains `n` and an `edges` list. Node labels
are 0..n-1, which preserves isolated nodes even though they have no edge rows.
`load_graph` in `experiments.py` restores these files. Every graph is simple
and undirected. A graph is reused for all beta values and epidemic replicates
within its family and graph ID.

`config.json` records the actual parameters. `manifest.json` contains the same
configuration, UTC execution time, elapsed seconds, Python/package versions,
package-source hashes, and hashes for every generated result file in that
study directory. `python -m network_epidemics verify <directory>` checks them.

## Other result directories

Each `sensitivity/<scenario>/` contains the same tables and manifest schema.
`sensitivity_summary.csv` combines their summaries with scenario, n, and
initial_policy columns; it is derived from the per-scenario verified tables.
Notebook 5 reloads the scenario tables to validate them before comparison.

`illustration/` contains a selected single-run `history.csv` (time,S,I,R), its
graph, final node states (0=S,1=I,2=R), figure, and summary including its seed and
parameters. This one realization illustrates dynamics; it is not used to estimate
ensemble outcomes.

`notebook_execution.json` records notebook execution status and code-cell counts.
`verification.json` records the checks performed for the delivered project.
