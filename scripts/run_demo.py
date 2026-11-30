"""Run the demonstration without requiring an editable package installation."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from network_epidemics.config import StudyConfig
from network_epidemics.experiments import run_study

if __name__ == "__main__":
    run_study(StudyConfig.load(ROOT / "configs/demo.json"), ROOT / "results/demo", "--force" in sys.argv)
