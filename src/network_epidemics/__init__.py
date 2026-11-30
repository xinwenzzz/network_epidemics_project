"""Network structure and stochastic SIR dynamics, in arbitrary model units."""

from .config import StudyConfig
from .sir import SIRResult, simulate_sir

__version__ = "0.1.0"
__all__ = ["StudyConfig", "SIRResult", "simulate_sir"]
