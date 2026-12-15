"""Run conformer optimizations in parallel."""

from __future__ import annotations

import os
import subprocess
import sys
from multiprocessing import Pool

from .config import DEFAULT_NUM_PROCESSES, MOLECULAR_FILES_DIR, RDKIT_CONFORMERS_DIR


def optimize_conformer(args: tuple[str, bool]) -> None:
    """Run xtb optimization for a single conformer.

    Args:
        args: Tuple of (conformer_idx, is_solvated).
              conformer_idx: Formatted conformer index (e.g., "0001").
              is_solvated: Whether to run solvated optimization.

    Raises:
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    conformer_idx, is_solvated = args
    prefix = "sol_conf_" if is_solvated else "conf_"

    os.chdir(f"{prefix}{conformer_idx}")
    try:
        log_file = f"conf_{conformer_idx}.log"
        xyz_file = f"conf_{conformer_idx}.xyz"

        if is_solvated:
            cmd = [
                "xtb",
                xyz_file,
                "--ohess",
                "-P",
                "1",
                "--gfn",
                "2",
                "--alpb",
                "water",
            ]
        else:
            cmd = ["xtb", xyz_file, "--opt", "-P", "1", "--gfn", "2"]

        with open(log_file, "w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    finally:
        os.chdir("../../../")


def run_optimization(
    num1: int,
    num2: int,
    num_processes: int | None = None,
    is_solvated: bool = False,
) -> None:
    """Run optimization calculations for a batch of conformers.

    Args:
        num1: Starting conformer index (inclusive).
        num2: Ending conformer index (exclusive).
        num_processes: Number of parallel processes to use.
                      Defaults to DEFAULT_NUM_PROCESSES if not specified.
        is_solvated: Whether to run solvated optimization.

    Raises:
        FileNotFoundError: If molecular_files directory not found.
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    if num_processes is None:
        num_processes = DEFAULT_NUM_PROCESSES

    if not os.path.isdir(MOLECULAR_FILES_DIR):
        raise FileNotFoundError(f"{MOLECULAR_FILES_DIR} directory not found")

    os.chdir(MOLECULAR_FILES_DIR)
    os.chdir(RDKIT_CONFORMERS_DIR)

    try:
        # Create list of conformer indices formatted as 4-digit strings
        conformer_indices: list[str] = [f"{i:04d}" for i in range(num1, num2)]

        # Pair each index with solvation flag
        tasks = [(idx, is_solvated) for idx in conformer_indices]

        # Run optimizations in parallel
        with Pool(num_processes) as pool:
            pool.map(optimize_conformer, tasks)
    finally:
        # Return to original directory
        os.chdir("../../../")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python run.py <start_idx> <end_idx> [num_processes] [solvated]")
        sys.exit(1)

    start_idx = int(sys.argv[1])
    end_idx = int(sys.argv[2])
    num_procs = int(sys.argv[3]) if len(sys.argv) > 3 else None
    is_sol = len(sys.argv) > 4 and sys.argv[4].lower() in ("true", "1", "yes")

    run_optimization(start_idx, end_idx, num_procs, is_sol)
