# Network Heterogeneity and Epidemic Spreading

A complete, reproducible English-language research example based on the supplied
`P_project.pdf` topic brief. It includes research questions, mathematical theory,
all Python modules, five executed Jupyter notebooks, tests, generated networks,
run-level data, figures, and a report based on the actual simulations.

**Research question:** At fixed population size and mean degree, how do degree
heterogeneity and degree-preserving changes in network organization affect the
final size, probability of a major outbreak, and peak prevalence of stochastic SIR
epidemics?

This is an original educational implementation using synthetic data and arbitrary
model units. It is not fitted to a particular disease or population. After installing
dependencies, all experiments run locally without accounts or external datasets.

## Start here

1. Read [the research plan](docs/RESEARCH_PLAN.md) and [the model theory](docs/THEORY.md).
2. Open the notebooks in numerical order. Their outputs are already saved.
3. Read [the measured example report](docs/EXAMPLE_REPORT.md) and [the limitations](docs/LIMITATIONS.md).
4. Change a configuration and run a new study in a fresh results directory.

## Installation and execution

Python 3.10 or newer is required; the delivered example was tested with Python
3.12.11. Open a terminal in this project directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[notebooks]"
python -m unittest discover -s tests -v
python scripts/run_demo.py
python scripts/run_sensitivity.py
python scripts/execute_notebooks.py
python scripts/verify_project.py
python scripts/write_report.py
python -m jupyterlab notebooks
```

On macOS/Linux, activate using `source .venv/bin/activate`. If PowerShell does not
allow activation, use `.venv\Scripts\python.exe` instead of `python`; activation
is optional. `requirements.txt` is an alternative dependency list.
`requirements-tested.txt` records the exact direct versions used for verification.

The demonstration scripts reuse existing results after checking their source,
configuration, and output hashes. To regenerate the same configuration after an
intentional source change, add `--force`. For a different configuration, use a
new output directory. The notebook executor creates temporary kernels using the
current interpreter and does not register a global kernel.
`verify_project.py` runs the tests, checks saved notebook outputs and their
execution log, and verifies all five study manifests. Add `--execute-notebooks`
to rerun notebooks during that check. `write_report.py` regenerates the English
report from the verified numerical tables.

```powershell
python -m network_epidemics study --config configs/demo.json --output results/demo
python -m network_epidemics verify results/demo
python -m network_epidemics simulate --family preferential --beta 0.08 --seed 42 --output results/single
python -m network_epidemics study --config configs/research.json --output results/research
```

The larger research preset is provided but has not been executed. It schedules
66,000 epidemic runs, plus graph generation and analysis, and takes longer than
the demonstration. Do not confuse that preset with the delivered evidence.

## Project map

```text
network_epidemics_project/
  README.md
  pyproject.toml
  requirements.txt
  requirements-tested.txt
  configs/
    demo.json                       2,000 epidemic runs on 40 networks
    research.json                   Larger, unexecuted study preset
  docs/
    RESEARCH_PLAN.md                 Questions, hypotheses, design
    THEORY.md                       Equations, derivations, algorithm
    LIMITATIONS.md                  Interpretation and extension guidance
    DATA_DICTIONARY.md              Tables, fields, and units
    EXAMPLE_REPORT.md               Actual results and their interpretation
    REFERENCES.bib                  Literature and software references
  src/network_epidemics/
    config.py                       Validated configuration and random seeds
    networks.py                     Matched network generation and index cases
    metrics.py                      Degree, clustering, paths, components
    sir.py                          Continuous-time stochastic SIR simulator
    theory.py                       Transmissibility, threshold, well-mixed ODE
    analysis.py                     Graph bootstrap and paired comparisons
    experiments.py                  Full experiments and edge-list I/O
    sensitivity.py                  Size and index-case checks
    provenance.py                   Source/data hashes and environment records
    plotting.py                     English-language scientific figures
    cli.py                          Command-line interface
    __init__.py, __main__.py         Package entry points
  notebooks/
    01_research_and_networks.ipynb
    02_stochastic_sir_and_theory.ipynb
    03_topology_experiments.ipynb
    04_degree_preserving_comparison.ipynb
    05_robustness_and_conclusions.ipynb
  scripts/
    run_demo.py
    run_sensitivity.py
    execute_notebooks.py
    verify_project.py
    write_report.py
  tests/
    test_model.py
    test_pipeline.py
  results/
    demo/                           Networks, 2,000 runs, summaries, figures
    sensitivity/                    Four scenarios; 640 additional runs
    illustration/                   Single epidemic trajectory
    notebook_execution.json
    verification.json
```

## What is controlled?

Every network in a study has exactly `n` nodes and `n * mean_degree / 2` edges.
The five families are random regular, Erdos-Renyi `G(n,m)`, preferential
attachment with a specified clique seed, low-rewiring Watts-Strogatz, and a
degree-preserving randomized copy of the Watts-Strogatz network.

The final pair has exactly the same degree for **every node**, so it controls
the full degree sequence. Rewiring can also change path lengths, assortativity,
and connectivity: its difference is an effect of network organization at fixed
degree sequence, not an isolated causal effect of clustering alone.

The main experiment uses eight independent graph blocks, ten epidemics per graph
and transmission rate, and five transmission rates. Network properties are
measured rather than inferred from model names. Epidemics run to extinction with
no artificial stopping time or integration step. Initial cases are uniform
over all nodes, including isolated nodes and small components.

## How to read the results

Final infected fraction includes the initial case. A major outbreak means at
least 10% of nodes were ever infected; this operational cutoff is not a phase
transition. Primary outcomes include all runs, including early extinction.
Conditional sizes are reported separately with their denominators.

Uncertainty intervals resample independent graph-level means. The clustering
comparison resamples matched graph-pair differences. Intervals are pointwise,
uncorrected for multiple comparisons, and exploratory with only eight graph
blocks. Matching an initial-node draw does not make epidemic trajectories
identical across networks. The experiment does not assume a universal ranking
of network families at every transmission rate.

## Computational cost and reproducibility

The simulator updates an indexed set of susceptible-infected edges. Each node
can become infected once and recover once. A realization has at most `2*n-1`
events for one index case, with expected O(n+m) total bookkeeping and O(n+m)
memory, excluding graph validation. The graph path-length diagnostic can be more
expensive than a single epidemic. Bulk experiments disable trajectory recording.

Seeds are derived with NumPy `SeedSequence` using explicit coordinates.
Initialization and epidemic-event streams are separate. Graphs are saved as edge
lists, and each run records its initial node and event seed. Dependency versions
are recorded; bitwise identity across different library versions is not promised.

## References

The project topic comes from the supplied `P_project.pdf`. Its illustration is
not reproduced. The theoretical starting point is [Pastor-Satorras et al. (2015)](https://doi.org/10.1103/RevModPhys.87.925).
The distinction between marginal transmissibility and independent bond
percolation follows [Kenah and Robins (2007)](https://doi.org/10.1103/PhysRevE.76.036113).
Full references and implementation sources appear in `docs/REFERENCES.bib`.
