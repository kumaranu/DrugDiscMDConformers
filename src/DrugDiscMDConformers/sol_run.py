"""Run solvated conformer optimizations in parallel.

This module is deprecated. Use run.py with is_solvated=True instead.
"""

from __future__ import annotations

import sys

from .run import run_optimization


def run_solvated_optimization(num1: int, num2: int, num_processes: int = 46) -> None:
    """Run solvated optimization calculations for a batch of conformers.

    Deprecated: Use run_optimization(num1, num2, num_processes, is_solvated=True) instead.

    Args:
        num1: Starting conformer index (inclusive).
        num2: Ending conformer index (exclusive).
        num_processes: Number of parallel processes to use.

    Raises:
        FileNotFoundError: If molecular_files directory not found.
        subprocess.CalledProcessError: If xtb optimization fails.
    """
    run_optimization(num1, num2, num_processes, is_solvated=True)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python sol_run.py <start_idx> <end_idx> [num_processes]")
        sys.exit(1)

    start_idx = int(sys.argv[1])
    end_idx = int(sys.argv[2])
    num_procs = int(sys.argv[3]) if len(sys.argv) > 3 else 46

    run_solvated_optimization(start_idx, end_idx, num_procs)
