"""Statistical-unit, saved-result replay, and provenance integration tests."""

from pathlib import Path
import sys
import tempfile
import unittest
import pandas as pd
import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from network_epidemics.config import StudyConfig
from network_epidemics.analysis import mean_interval, summarize_runs, paired_clustering_comparison, OUTCOMES
from network_epidemics.experiments import run_study, load_graph, save_graph
from network_epidemics.provenance import verify_results
from network_epidemics.sir import simulate_sir


class AnalysisTests(unittest.TestCase):
    def test_interval_constant(self):
        self.assertEqual(mean_interval([0.25] * 4), (0.25, 0.25, 0.25))

    def test_graph_is_sampling_unit(self):
        rows = []
        for graph in range(3):
            for family in ["clustered", "rewired"]:
                for replicate in range(4):
                    value = graph / 10 + (0.2 if family == "rewired" else 0)
                    rows.append(dict(graph_id=graph, family=family, beta=0.1,
                                     **{key: value for key in OUTCOMES}))
        runs = pd.DataFrame(rows)
        summary = summarize_runs(runs)
        self.assertTrue((summary.graph_count == 3).all())
        self.assertTrue((summary.epidemic_count == 12).all())
        paired = paired_clustering_comparison(runs)
        for value in paired.difference:
            self.assertAlmostEqual(value, 0.2)

    def test_unbalanced_design_rejected(self):
        rows = [dict(graph_id=i, family="er", beta=0.1, **{k: 0 for k in OUTCOMES}) for i in [0, 0, 1]]
        with self.assertRaises(ValueError):
            summarize_runs(pd.DataFrame(rows))


class PipelineTests(unittest.TestCase):
    def test_graph_roundtrip_preserves_isolates(self):
        with tempfile.TemporaryDirectory() as tmp:
            graph = nx.empty_graph(5)
            graph.add_edge(0, 1)
            path = Path(tmp) / "graph.json"
            save_graph(graph, path)
            restored = load_graph(path)
            self.assertEqual(set(restored.nodes), set(graph.nodes))
            self.assertEqual(set(restored.edges), set(graph.edges))

    def test_complete_study_and_cache_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = StudyConfig(n=30, mean_degree=4, graph_replicates=2,
                                 epidemic_replicates=2, betas=(0.08,), bootstrap_samples=100)
            runs = run_study(config, tmp, progress=False)
            self.assertEqual(len(runs), 20)
            verify_results(tmp, config)
            row = runs.iloc[0]
            graph = load_graph(Path(tmp) / "graphs" / f"{row.family}_{int(row.graph_id):03d}.json")
            replay = simulate_sir(graph, row.beta, row.gamma, int(row.event_seed),
                                  (int(row.initial_node),), config.major_fraction, record=False)
            self.assertEqual(replay.summary["final_size"], row.final_size)
            self.assertEqual(replay.summary["duration"], row.duration)
            cached = run_study(config, tmp, progress=False)
            self.assertEqual(len(cached), 20)
            with (Path(tmp) / "runs.csv").open("a") as stream:
                stream.write("tampered\n")
            with self.assertRaisesRegex(ValueError, "changed output"):
                verify_results(tmp)


if __name__ == "__main__":
    unittest.main()
