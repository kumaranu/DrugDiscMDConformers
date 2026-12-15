"""Run solvated conformer optimizations in parallel."""

from __future__ import annotations

import os
import subprocess
import sys
from multiprocessing import Pool


def optimize_solvated_conformer(conformer_idx: str) -> None:
    """Run solvated xtb optimization for a single conformer.

    Args:
        conformer_idx: Formatted conformer index (e.g., "0001").

    Raises:
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    os.chdir(f"sol_conf_{conformer_idx}")
    try:
        subprocess.run(
            f"xtb conf_{conformer_idx}.xyz --ohess -P 1 --gfn 2 --alpb water > conf_{conformer_idx}.log",
            shell=True,
            check=True,
        )
    finally:
        os.chdir("../../../")


def run_solvated_optimization(num1: int, num2: int, num_processes: int = 46) -> None:
    """Run solvated optimization calculations for a batch of conformers.

    Args:
        num1: Starting conformer index (inclusive).
        num2: Ending conformer index (exclusive).
        num_processes: Number of parallel processes to use.

    Raises:
        FileNotFoundError: If molecular_files directory not found.
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    if not os.path.isdir("molecular_files"):
        raise FileNotFoundError("molecular_files directory not found")

    os.chdir("molecular_files")
    os.chdir("rdkit_conformers")

    try:
        # Create list of conformer indices formatted as 4-digit strings
        conformer_indices: list[str] = [f"{i:04d}" for i in range(num1, num2)]

        # Run optimizations in parallel
        with Pool(num_processes) as pool:
            pool.map(optimize_solvated_conformer, conformer_indices)
    finally:
        # Return to original directory
        os.chdir("../../../")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python sol_run.py <start_idx> <end_idx> [num_processes]")
        sys.exit(1)

    start_idx = int(sys.argv[1])
    end_idx = int(sys.argv[2])
    num_procs = int(sys.argv[3]) if len(sys.argv) > 3 else 46

    run_solvated_optimization(start_idx, end_idx, num_procs)
