"""Exploratory finite-size and index-case checks using fresh seed namespaces."""

from dataclasses import replace
from pathlib import Path
import pandas as pd
from .experiments import run_study


def sensitivity_configs(base):
    common = replace(base, graph_replicates=4, epidemic_replicates=8,
                     betas=(0.08,), seed=base.seed + 100000)
    return {
        "small_uniform": replace(common, n=120, initial_policy="uniform", seed=common.seed + 1),
        "reference_uniform": replace(common, n=240, initial_policy="uniform", seed=common.seed + 2),
        "large_uniform": replace(common, n=480, initial_policy="uniform", seed=common.seed + 3),
        "reference_hub": replace(common, n=240, initial_policy="highest_degree", seed=common.seed + 4),
    }


def run_sensitivity(base, output, force=False):
    output = Path(output)
    tables = []
    for scenario, config in sensitivity_configs(base).items():
        directory = output / scenario
        run_study(config, directory, force=force)
        table = pd.read_csv(directory / "summary.csv")
        table.insert(0, "scenario", scenario)
        table["n"] = config.n
        table["initial_policy"] = config.initial_policy
        tables.append(table)
    combined = pd.concat(tables, ignore_index=True)
    combined.to_csv(output / "sensitivity_summary.csv", index=False)
    return combined
