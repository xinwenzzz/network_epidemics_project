"""Command-line entry points for experiments, verification, and single runs."""

import argparse
import json
from pathlib import Path
import numpy as np
from .config import StudyConfig
from .networks import make_networks, initial_node, FAMILIES
from .sir import simulate_sir
from .experiments import run_study, save_graph
from .provenance import verify_results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ["study", "sensitivity", "simulate"]:
        p = sub.add_parser(command)
        p.add_argument("--config", default="configs/demo.json")
        p.add_argument("--output", default=f"results/{command}")
        if command != "simulate":
            p.add_argument("--force", action="store_true", help="Regenerate the same configuration")
        else:
            p.add_argument("--family", choices=FAMILIES, default="er")
            p.add_argument("--beta", type=float, default=0.08)
            p.add_argument("--seed", type=int, default=42)
    p = sub.add_parser("verify")
    p.add_argument("directory")
    args = parser.parse_args(argv)
    if args.command == "verify":
        manifest = verify_results(args.directory)
        print(f"Verified {len(manifest['files_sha256'])} result files and all package modules.")
        return
    config = StudyConfig.load(args.config)
    if args.command == "study":
        runs = run_study(config, args.output, force=args.force)
        print(f"Study ready: {len(runs)} epidemic runs in {args.output}")
    elif args.command == "sensitivity":
        from .sensitivity import run_sensitivity
        run_sensitivity(config, args.output, force=args.force)
        print(f"Sensitivity study ready in {args.output}")
    else:
        graph = make_networks(config, 0)[args.family]
        node = initial_node(graph, config.initial_policy, np.random.default_rng(args.seed))
        result = simulate_sir(graph, args.beta, config.gamma, args.seed, (node,), config.major_fraction)
        output = Path(args.output)
        output.mkdir(parents=True, exist_ok=True)
        result.history.to_csv(output / "history.csv", index=False)
        np.save(output / "final_state.npy", result.final_state)
        save_graph(graph, output / "graph.json")
        detail = dict(result.summary, beta=args.beta, gamma=config.gamma, seed=args.seed,
                      initial_node=node, family=args.family, config=config.to_dict())
        (output / "summary.json").write_text(json.dumps(detail, indent=2), encoding="utf-8")
        from .plotting import epidemic_history
        import matplotlib.pyplot as plt
        fig = epidemic_history(result.history)
        fig.savefig(output / "history.png")
        plt.close(fig)
        print(json.dumps(result.summary, indent=2))
