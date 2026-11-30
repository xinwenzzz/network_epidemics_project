"""Check tests, saved notebooks, and result manifests; write a delivery record.

Use --execute-notebooks to run every notebook again before checking its outputs.
Without that flag, notebook checks inspect the saved execution and its log.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import sys
import unittest

import nbformat
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from network_epidemics.config import StudyConfig
from network_epidemics.provenance import digest, verify_results
from network_epidemics.sensitivity import sensitivity_configs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-notebooks", action="store_true")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit("Verification requires all discovered tests to pass.")

    if args.execute_notebooks:
        subprocess.run([sys.executable, str(ROOT / "scripts/execute_notebooks.py")],
                       cwd=ROOT, check=True)
    execution_log = json.loads((ROOT / "results/notebook_execution.json").read_text(encoding="utf-8"))
    records = {record["notebook"]: record for record in execution_log}
    notebooks = []
    for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        cells = [cell for cell in notebook.cells if cell.cell_type == "code" and cell.source.strip()]
        if not cells or any(cell.execution_count is None for cell in cells):
            raise ValueError(f"Unexecuted code cells in {path.name}")
        if any(output.output_type == "error" for cell in cells for output in cell.outputs):
            raise ValueError(f"Error output in {path.name}")
        record = records[path.name]
        if record["status"] != "passed" or record["executed_cells"] != len(cells):
            raise ValueError(f"Execution log mismatch for {path.name}")
        notebooks.append(dict(record, sha256=digest(path)))
    if len(notebooks) != 5:
        raise ValueError("This project expects five delivered notebooks.")

    config = StudyConfig.load(ROOT / "configs/demo.json")
    studies = {"demo": config, **{f"sensitivity/{name}": value
               for name, value in sensitivity_configs(config).items()}}
    checked = []
    for name, parameters in studies.items():
        directory = ROOT / "results" / name
        manifest = verify_results(directory, parameters)
        runs = pd.read_csv(directory / "runs.csv")
        checked.append({"study": name, "status": "passed", "epidemic_runs": len(runs),
                        "hashed_files": len(manifest["files_sha256"])})
    record = {
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "unit_tests": {"passed": result.testsRun, "failures": 0, "errors": 0,
                       "source_sha256": {p.name: digest(p) for p in sorted((ROOT / "tests").glob("test_*.py"))}},
        "notebook_check": "fresh execution" if args.execute_notebooks else "saved execution outputs and execution log",
        "notebooks": notebooks,
        "studies": checked,
        "total_epidemic_runs": sum(item["epidemic_runs"] for item in checked),
    }
    (ROOT / "results/verification.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"Verified {result.testsRun} tests, {len(notebooks)} notebooks, and {record['total_epidemic_runs']} epidemic runs.")


if __name__ == "__main__":
    main()
