"""Analytical reference quantities, with explicit approximation boundaries."""

import math
import numpy as np
import pandas as pd


def transmissibility(beta, gamma):
    """Marginal probability Exp(beta) transmission precedes Exp(gamma) recovery."""
    if not math.isfinite(beta) or beta < 0 or not math.isfinite(gamma) or gamma <= 0:
        raise ValueError("Invalid rates")
    return beta / (beta + gamma)


def branching_factor(beta, gamma, mean_degree, second_moment):
    if mean_degree <= 0:
        return 0.0
    return transmissibility(beta, gamma) * (second_moment - mean_degree) / mean_degree


def threshold_beta(gamma, mean_degree, second_moment):
    """Tree-like, uncorrelated benchmark; infinity means no finite crossing."""
    if gamma <= 0:
        raise ValueError("gamma must be positive")
    excess = (second_moment - mean_degree) / mean_degree if mean_degree else 0
    return gamma / (excess - 1) if excess > 1 else math.inf


def well_mixed_sir(n, mean_degree, beta, gamma, times, initial_count=1):
    """Integrate the homogeneous SIR ODE with explicit RK4 (step <= 0.01).

    This is a pedagogical deterministic reference, not the network expectation.
    beta_homogeneous = beta * mean_degree; no scipy dependency is required.
    """
    transmissibility(beta, gamma)
    times = np.asarray(times, dtype=float)
    if (len(times) < 1 or times[0] != 0 or not np.isfinite(times).all()
            or np.any(np.diff(times) <= 0) or not 0 < initial_count <= n or mean_degree < 0):
        raise ValueError("Invalid initial count, degree, or time grid")
    y = np.array([1 - initial_count / n, initial_count / n, 0.0])
    rows = [y.copy()]
    rate = beta * mean_degree

    def rhs(v):
        incidence = rate * v[0] * v[1]
        return np.array([-incidence, incidence - gamma * v[1], gamma * v[1]])

    for left, right in zip(times[:-1], times[1:]):
        count = max(1, math.ceil((right - left) / min(0.01, 0.1 / (rate + gamma))))
        h = (right - left) / count
        for _ in range(count):
            a = rhs(y)
            b = rhs(y + h * a / 2)
            c = rhs(y + h * b / 2)
            d = rhs(y + h * c)
            y += h * (a + 2*b + 2*c + d) / 6
        rows.append(y.copy())
    table = pd.DataFrame(np.asarray(rows) * n, columns=["S", "I", "R"])
    table.insert(0, "time", times)
    return table
