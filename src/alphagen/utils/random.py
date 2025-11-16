from typing import Optional
import random
import os
import numpy as np
import torch
from torch.backends import cudnn


def reseed_everything(seed: Optional[int], deterministic: bool = True):
    """
    Set random seeds for reproducibility across different hardware.

    Args:
        seed: Random seed value. If None, no seeding is performed.
        deterministic: If True, enables deterministic algorithms for reproducibility.
                      This may reduce performance but ensures consistent results across
                      different hardware (CPU vs GPU, different GPU models, etc.)
    """
    if seed is None:
        return

    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)  # For multi-GPU setups

    if deterministic:
        cudnn.deterministic = True
        cudnn.benchmark = False  # Must be False for deterministic behavior

        # Use deterministic algorithms (PyTorch 1.8+)
        try:
            torch.use_deterministic_algorithms(True)
        except AttributeError:
            try:
                torch.set_deterministic(True)
            except AttributeError:
                pass  # Older PyTorch versions may not support this
    else:
        cudnn.deterministic = False
        cudnn.benchmark = True  # Allows cuDNN to find fastest algorithms
