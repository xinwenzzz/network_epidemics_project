"""Scientific invariants, exact small-system checks, and numerical identities."""

from pathlib import Path
import sys
import unittest
import numpy as np
import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from network_epidemics.config import StudyConfig, seed_for
from network_epidemics.networks import make_networks, initial_node
from network_epidemics.sir import simulate_sir
from network_epidemics.theory import transmissibility, threshold_beta, branching_factor, well_mixed_sir
from network_epidemics.metrics import network_metrics


class SIRTests(unittest.TestCase):
    def test_population_conservation_and_monotonicity(self):
        result = simulate_sir(nx.complete_graph(20), 0.2, 0.1, seed=21)
        h = result.history
        np.testing.assert_array_equal(h.S + h.I + h.R, np.full(len(h), 20))
        self.assertTrue((h[["S", "I", "R"]] >= 0).all().all())
        self.assertTrue((h.S.diff().dropna() <= 0).all())
        self.assertTrue((h.R.diff().dropna() >= 0).all())
        self.assertTrue((h.time.diff().dropna() > 0).all())
        self.assertEqual(h.I.iloc[-1], 0)
        self.assertEqual(result.summary["events"], 2 * result.summary["total_infected"] - 1)
        self.assertEqual(result.summary["peak_fraction"], h.I.max() / 20)
        self.assertEqual(result.summary["time_to_peak"], h.loc[h.I.idxmax(), "time"])

    def test_zero_transmission(self):
        r = simulate_sir(nx.complete_graph(10), 0, 0.2, initial_infected=(0, 1))
        self.assertEqual(r.summary["total_infected"], 2)
        self.assertEqual(r.summary["events"], 2)

    def test_edgeless_graph(self):
        r = simulate_sir(nx.empty_graph(5), 10, 0.2)
        self.assertEqual(r.summary["total_infected"], 1)

    def test_disconnected_confinement(self):
        g = nx.disjoint_union(nx.complete_graph(5), nx.complete_graph(7))
        r = simulate_sir(g, 100, 0.1)
        self.assertTrue(np.all(r.final_state[5:] == 0))
        self.assertLessEqual(r.summary["total_infected"], 5)

    def test_all_initially_infected(self):
        r = simulate_sir(nx.path_graph(5), 1, 1, initial_infected=tuple(range(5)))
        self.assertEqual(r.summary["events"], 5)
        self.assertEqual(r.summary["peak_fraction"], 1)
        self.assertEqual(r.summary["time_to_peak"], 0)

    def test_two_node_transmission_probability(self):
        # The only competition is beta transmission versus gamma recovery.
        g = nx.path_graph(2)
        outcomes = [simulate_sir(g, 0.3, 0.7, seed=i, record=False).summary["total_infected"] == 2
                    for i in range(3000)]
        self.assertAlmostEqual(np.mean(outcomes), 0.3, delta=0.035)

    def test_exact_rate_rescaling(self):
        g = nx.gnm_random_graph(30, 90, seed=7)
        a = simulate_sir(g, 0.12, 0.2, seed=91)
        b = simulate_sir(g, 0.48, 0.8, seed=91)
        np.testing.assert_array_equal(a.history[["S", "I", "R"]], b.history[["S", "I", "R"]])
        np.testing.assert_allclose(a.history.time / 4, b.history.time)

    def test_triangle_exact_final_size_distribution(self):
        # With beta=gamma=1, the first case recovers before transmitting with
        # probability 1/3. After the first transmission, both infected nodes
        # must recover before either infects the last susceptible: (1/2)^2.
        # Hence P(Z=1,2,3) = (1/3, (2/3)/4, 1/2). This checks the combined
        # hazard from multiple infected neighbors and SI-edge removal.
        graph = nx.complete_graph(3)
        sizes = [simulate_sir(graph, 1, 1, seed=i, record=False).summary["total_infected"]
                 for i in range(6000)]
        frequencies = np.bincount(sizes, minlength=4)[1:] / len(sizes)
        np.testing.assert_allclose(frequencies, [1/3, 1/6, 1/2], atol=0.025, rtol=0)

    def test_reproducibility_and_record_flag(self):
        g = nx.cycle_graph(20)
        a = simulate_sir(g, 0.4, 0.2, seed=22)
        b = simulate_sir(g, 0.4, 0.2, seed=22, record=False)
        self.assertEqual(a.summary, b.summary)
        np.testing.assert_array_equal(a.final_state, b.final_state)
        self.assertTrue(b.history.empty)

    def test_invalid_inputs(self):
        for beta, gamma in [(-1, 1), (1, 0), (float("nan"), 1), (1, float("inf"))]:
            with self.assertRaises(ValueError):
                simulate_sir(nx.path_graph(3), beta, gamma)
        for nodes in [(), (0, 0), (99,)]:
            with self.assertRaises(ValueError):
                simulate_sir(nx.path_graph(3), 1, 1, initial_infected=nodes)

    def test_rejects_unsupported_graphs(self):
        for g in [nx.DiGraph([(0, 1)]), nx.MultiGraph([(0, 1)]), nx.Graph([(0, 0)]), nx.Graph([(2, 3)])]:
            with self.assertRaises(ValueError):
                simulate_sir(g, 1, 1)


class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = StudyConfig(n=100, graph_replicates=2, epidemic_replicates=2)
        cls.graphs = make_networks(cls.config, 0)

    def test_exact_edge_budgets(self):
        for graph in self.graphs.values():
            self.assertEqual(len(graph), 100)
            self.assertEqual(graph.number_of_edges(), 300)
            self.assertEqual(nx.number_of_selfloops(graph), 0)

    def test_degree_sequence_control(self):
        self.assertEqual(dict(self.graphs["clustered"].degree()), dict(self.graphs["rewired"].degree()))
        self.assertNotEqual(set(self.graphs["clustered"].edges()), set(self.graphs["rewired"].edges()))

    def test_generation_reproducibility(self):
        again = make_networks(self.config, 0)
        for family in self.graphs:
            self.assertEqual(set(self.graphs[family].edges()), set(again[family].edges()))

    def test_measured_regular_properties(self):
        metrics = network_metrics(self.graphs["regular"])
        self.assertEqual(metrics["degree_variance"], 0)
        self.assertEqual(metrics["excess_degree"], 5)
        self.assertTrue(np.isnan(metrics["assortativity"]))

    def test_highest_degree_seed(self):
        for seed in range(5):
            self.assertEqual(initial_node(nx.star_graph(8), "highest_degree", np.random.default_rng(seed)), 0)

    def test_config_validation(self):
        for args in [dict(mean_degree=5), dict(n=6), dict(gamma=0), dict(seed=-1),
                     dict(graph_replicates=1), dict(betas=[0.1, 0.1]), dict(major_fraction=0),
                     dict(initial_policy="bad")]:
            with self.assertRaises(ValueError):
                StudyConfig(**args)

    def test_seed_coordinates(self):
        self.assertEqual(seed_for(10, 1, 2), seed_for(10, 1, 2))
        self.assertNotEqual(seed_for(10, 1, 2), seed_for(10, 2, 1))


class TheoryTests(unittest.TestCase):
    def test_transmissibility(self):
        self.assertAlmostEqual(transmissibility(0.1, 0.2), 1/3)

    def test_regular_tree_threshold(self):
        self.assertAlmostEqual(threshold_beta(0.2, 6, 36), 0.05)
        self.assertAlmostEqual(branching_factor(0.05, 0.2, 6, 36), 1)
        self.assertEqual(threshold_beta(0.2, 2, 4), float("inf"))

    def test_ode_conservation_and_zero_infection(self):
        table = well_mixed_sir(100, 6, 0, 0.2, np.linspace(0, 10, 11))
        np.testing.assert_allclose(table.S + table.I + table.R, 100)
        np.testing.assert_allclose(table.I, np.exp(-0.2 * table.time), rtol=1e-10)


if __name__ == "__main__":
    unittest.main()
