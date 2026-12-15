"""Extract energies from solvated xtb calculations.

This module is deprecated. Use getEnergy.py with is_solvated=True instead.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from .getEnergy import get_energy


def get_energy_sol(n_conformers: int) -> list[str]:
    """Extract energies from solvated conformer log files.

    Deprecated: Use get_energy(n_conformers, is_solvated=True) instead.

    Args:
        n_conformers: Number of conformers to process.

    Returns:
        List of "conformer_id energy" strings.
    """
    return get_energy(n_conformers, is_solvated=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python getEnergy_sol.py <n_conformers>")
        sys.exit(1)

    n = int(sys.argv[1])

    # Navigate to the correct directory
    original_cwd = Path.cwd()
    try:
        os.chdir("molecular_files")
        os.chdir("rdkit_conformers")

        energies = get_energy_sol(n)
        for energy_line in energies:
            print(energy_line)

    finally:
        os.chdir(original_cwd)
