"""Exact continuous-time Markov SIR simulation by the Gillespie direct method."""

from dataclasses import dataclass
import math
import numpy as np
import pandas as pd
from .networks import validate_graph


class _IndexedSet:
    """A deterministic insertion-order pool with O(1) random choice and deletion."""

    def __init__(self):
        self.items = []
        self.index = {}

    def __len__(self):
        return len(self.items)

    def add(self, item):
        if item not in self.index:
            self.index[item] = len(self.items)
            self.items.append(item)

    def remove(self, item):
        i = self.index.pop(item)
        last = self.items.pop()
        if i < len(self.items):
            self.items[i] = last
            self.index[last] = i

    def choose(self, rng):
        return self.items[int(rng.integers(len(self.items)))]


@dataclass
class SIRResult:
    summary: dict
    history: pd.DataFrame
    final_state: np.ndarray


def simulate_sir(graph, beta, gamma, seed=0, initial_infected=(0,),
                 major_fraction=0.1, record=True):
    """Run until extinction, with rate beta per SI edge and gamma per I node.

    State labels are S=0, I=1, R=2. Recovery gives permanent immunity.
    There is no time-step approximation, censoring horizon, or reinfection.
    Final size includes the index case(s); all rates use arbitrary model time.
    """
    validate_graph(graph)
    if not math.isfinite(beta) or beta < 0 or not math.isfinite(gamma) or gamma <= 0:
        raise ValueError("beta must be finite and nonnegative; gamma must be positive")
    if not 0 < major_fraction <= 1:
        raise ValueError("major_fraction must be in (0,1]")
    initial = tuple(initial_infected)
    if not initial or len(set(initial)) != len(initial) or any(u not in graph for u in initial):
        raise ValueError("Initial infected nodes must be nonempty, unique, and valid")
    n = len(graph)
    rng = np.random.default_rng(seed)
    adjacency = [tuple(sorted(graph.neighbors(u))) for u in range(n)]
    state = np.zeros(n, dtype=np.int8)
    infected, si = _IndexedSet(), _IndexedSet()
    for u in sorted(initial):
        state[u] = 1
        infected.add(u)
    for u in infected.items:
        for v in adjacency[u]:
            if state[v] == 0:
                si.add((u, v))
    susceptible, recovered = n - len(initial), 0
    time, peak_time, peak = 0.0, 0.0, len(initial)
    rows = [(0.0, susceptible, len(infected), 0)] if record else []
    events = 0
    while len(infected):
        infection_rate = beta * len(si)
        total_rate = infection_rate + gamma * len(infected)
        if not math.isfinite(total_rate):
            raise ValueError("Total event rate overflowed")
        time += float(rng.exponential(1.0 / total_rate))
        if rng.random() < infection_rate / total_rate:
            _, u = si.choose(rng)
            state[u] = 1
            susceptible -= 1
            infected.add(u)
            for v in adjacency[u]:
                if state[v] == 0:
                    si.add((u, v))
                elif state[v] == 1:
                    si.remove((v, u))
            if len(infected) > peak:
                peak, peak_time = len(infected), time
        else:
            u = infected.choose(rng)
            for v in adjacency[u]:
                if state[v] == 0:
                    si.remove((u, v))
            infected.remove(u)
            state[u] = 2
            recovered += 1
        events += 1
        if record:
            rows.append((time, susceptible, len(infected), recovered))
    summary = {
        "final_size": recovered / n, "total_infected": recovered,
        "peak_fraction": peak / n, "time_to_peak": peak_time,
        "duration": time, "major_outbreak": int(recovered / n >= major_fraction),
        "events": events,
    }
    return SIRResult(summary, pd.DataFrame(rows, columns=["time", "S", "I", "R"]), state)
