"""Execute notebooks with the current interpreter in temporary local kernels."""

import argparse
import json
from pathlib import Path
import sys
import tempfile
import time
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=1200)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    verification = []
    with tempfile.TemporaryDirectory(prefix="network_epidemics_kernel_") as tmp:
        kernel_name = "network-epidemics-local"
        kernel = Path(tmp) / kernel_name
        kernel.mkdir()
        (kernel / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Network epidemics (local)", "language": "python"}), encoding="utf-8")
        for path in sorted((root / "notebooks").glob("*.ipynb")):
            started = time.perf_counter()
            notebook = nbformat.read(path, as_version=4)
            manager = KernelManager(kernel_name=kernel_name,
                kernel_spec_manager=KernelSpecManager(kernel_dirs=[tmp]))
            client = NotebookClient(notebook, km=manager, timeout=args.timeout, startup_timeout=60,
                allow_errors=False, resources={"metadata": {"path": str(root)}})
            print(f"Executing {path.name}", flush=True)
            client.execute(cleanup_kc=True)
            notebook.metadata.kernelspec = {
                "display_name": "Python 3", "language": "python", "name": "python3"}
            nbformat.write(notebook, path)
            verification.append({"notebook": path.name, "status": "passed",
                "executed_cells": sum(c.cell_type == "code" and c.execution_count is not None for c in notebook.cells),
                "elapsed_seconds": round(time.perf_counter() - started, 3)})
    (root / "results").mkdir(exist_ok=True)
    (root / "results/notebook_execution.json").write_text(json.dumps(verification, indent=2), encoding="utf-8")
    print(json.dumps(verification, indent=2))


if __name__ == "__main__":
    main()
