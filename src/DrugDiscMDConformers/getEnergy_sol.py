"""Extract energies from solvated xtb calculations."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path


def get_energy_sol(n_conformers: int) -> list[str]:
    """Extract energies from solvated conformer log files.

    Args:
        n_conformers: Number of conformers to process.

    Returns:
        List of "conformer_id energy" strings.

    Raises:
        FileNotFoundError: If conformer log files not found.
    """
    energies = []
    conformer_indices = [f"{i:04d}" for i in range(n_conformers)]

    for num in conformer_indices:
        log_file = Path(f"sol_conf_{num}") / f"conf_{num}.log"
        if not log_file.exists():
            continue

        try:
            with log_file.open() as f:
                content = f.read()

            energy_matches = re.findall(r"TOTAL ENERGY\s+(\S+)\s+\S+\s+\S+", content)
            if energy_matches:
                energies.append(f"{num} {energy_matches[0]}")
        except (OSError, IndexError) as e:
            print(f"Warning: Could not read energy from {log_file}: {e}")

    return energies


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
