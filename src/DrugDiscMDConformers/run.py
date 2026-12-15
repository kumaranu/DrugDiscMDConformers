"""Run conformer optimizations in parallel."""

from __future__ import annotations

import os
import subprocess
import sys
from multiprocessing import Pool


def optimize_conformer(conformer_idx: str) -> None:
    """Run xtb optimization for a single conformer.

    Args:
        conformer_idx: Formatted conformer index (e.g., "0001").

    Raises:
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    os.chdir(f"conf_{conformer_idx}")
    try:
        subprocess.run(
            f"xtb conf_{conformer_idx}.xyz --opt -P 1 --gfn 2 > conf_{conformer_idx}.log",
            shell=True,
            check=True,
        )
    finally:
        os.chdir("../../../")


def run_optimization(num1: int, num2: int, num_processes: int = 46) -> None:
    """Run optimization calculations for a batch of conformers.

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

        # Run optimizations in parallel using 46 processes
        # (48 cores - 2 for headroom on computing machine)
        with Pool(num_processes) as pool:
            pool.map(optimize_conformer, conformer_indices)
    finally:
        # Return to original directory
        os.chdir("../../../")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python run.py <start_idx> <end_idx> [num_processes]")
        sys.exit(1)

    start_idx = int(sys.argv[1])
    end_idx = int(sys.argv[2])
    num_procs = int(sys.argv[3]) if len(sys.argv) > 3 else 46

    run_optimization(start_idx, end_idx, num_procs)
