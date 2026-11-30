"""Validated experiment parameters and deterministic random-stream identifiers."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import math
import numpy as np


def seed_for(master: int, *coordinates: int) -> int:
    """Derive a reproducible uint32 seed without Python's salted hash()."""
    return int(np.random.SeedSequence([master, *coordinates]).generate_state(1)[0])


@dataclass(frozen=True)
class StudyConfig:
    n: int = 240
    mean_degree: int = 6
    graph_replicates: int = 8
    epidemic_replicates: int = 10
    betas: tuple[float, ...] = (0.03, 0.05, 0.08, 0.12, 0.20)
    gamma: float = 0.2
    ws_rewiring: float = 0.05
    swaps_per_edge: int = 10
    major_fraction: float = 0.1
    initial_policy: str = "uniform"
    seed: int = 20261130
    bootstrap_samples: int = 2000

    def __post_init__(self):
        object.__setattr__(self, "betas", tuple(self.betas))
        for name in ("n", "mean_degree", "graph_replicates", "epidemic_replicates",
                     "swaps_per_edge", "bootstrap_samples", "seed"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a nonnegative integer")
        if not 2 <= self.mean_degree < self.n - 1 or self.mean_degree % 2:
            raise ValueError("mean_degree must be even, >= 2, and < n - 1")
        if self.graph_replicates < 2 or self.epidemic_replicates < 1:
            raise ValueError("Use at least two graphs and one epidemic per graph")
        if self.swaps_per_edge < 1 or self.bootstrap_samples < 100:
            raise ValueError("Use positive swaps_per_edge and >= 100 bootstrap samples")
        if not self.betas or any(not math.isfinite(b) or b < 0 for b in self.betas):
            raise ValueError("betas must be finite and nonnegative")
        if len(set(self.betas)) != len(self.betas):
            raise ValueError("betas must be unique")
        if not math.isfinite(self.gamma) or self.gamma <= 0:
            raise ValueError("gamma must be finite and positive")
        if not 0 <= self.ws_rewiring <= 1 or not 0 < self.major_fraction <= 1:
            raise ValueError("Invalid rewiring probability or major-outbreak fraction")
        if self.initial_policy not in {"uniform", "highest_degree"}:
            raise ValueError("Unknown initial_policy")

    @classmethod
    def load(cls, path):
        return cls(**json.loads(Path(path).read_text(encoding="utf-8")))

    def to_dict(self):
        return json.loads(json.dumps(asdict(self)))
