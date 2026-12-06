"""Global seed control and deterministic execution.

Ensures reproducible experiments across Python random, NumPy, and PyTorch.
Every experiment script should call set_seed() at entry.

Usage:
    from src.reproducibility import set_seed
    set_seed(42)
"""

import os
import random

import numpy as np


def set_seed(seed: int = 42, deterministic: bool = True) -> None:
    """Set all random seeds for reproducibility.

    Controls Python random, NumPy, PyTorch CPU/CUDA/MPS, and enables PyTorch
    deterministic algorithms where possible. See the comments below for what
    PYTHONHASHSEED and ``warn_only`` do and do not guarantee.

    Args:
        seed: Random seed value.
        deterministic: If True, enables torch deterministic algorithms
            (may slow execution; set False for performance runs).
    """
    random.seed(seed)
    np.random.seed(seed)
    # Python fixes its own hash seed at interpreter start, so this does NOT change
    # string-hash order in the running process. It only reaches child processes
    # (DataLoader workers, subprocesses). For set/dict-of-strings order in this
    # process, export PYTHONHASHSEED before launching Python.
    os.environ["PYTHONHASHSEED"] = str(seed)

    try:
        import torch
    except ImportError:
        return

    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

    # MPS (Apple Silicon) support
    if hasattr(torch, "mps") and torch.mps.is_available():
        torch.mps.manual_seed(seed)

    if deterministic:
        try:
            # warn_only: some CUDA kernels have no deterministic variant. They warn
            # instead of raising, so a GPU run is reproducible only up to those kernels
            # (the manifests record the device); CPU runs are deterministic.
            torch.use_deterministic_algorithms(True, warn_only=True)
        except AttributeError:
            pass  # older PyTorch version
        os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
