"""Run four exploratory scenarios with fresh random streams."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from network_epidemics.config import StudyConfig
from network_epidemics.sensitivity import run_sensitivity

if __name__ == "__main__":
    run_sensitivity(StudyConfig.load(ROOT / "configs/demo.json"), ROOT / "results/sensitivity", "--force" in sys.argv)
