"""Conformer generation using CREST and xtb tools."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


def optimize_and_sample_conformers(
    input_xyz: Path | str,
    output_dir: Path | str | None = None,
    is_solvated: bool = False,
    num_threads: int = 16,
) -> str:
    """Optimize molecular geometry and sample conformers using CREST.

    This function performs two main steps:
    1. Optimizes the input geometry using xtb
    2. Runs CREST conformer sampling on the optimized structure

    Args:
        input_xyz: Path to input XYZ file.
        output_dir: Optional output directory (defaults to input file's directory).
        is_solvated: If True, run solvated calculations with water model.
        num_threads: Number of threads for CREST (default 16, use 8 for solvated).

    Returns:
        Path to the output directory.

    Raises:
        FileNotFoundError: If input file not found or xtb/crest not available.
        subprocess.CalledProcessError: If xtb or crest fails.
    """
    input_path = Path(input_xyz)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    # Set output directory
    if output_dir is None:
        output_dir = input_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

    # Store original directory
    original_dir = Path.cwd()

    try:
        os.chdir(output_dir)

        # Prepare filenames
        input_name = input_path.stem
        log_file = Path(f"{input_name}.log")
        optimized_xyz = Path(f"{input_name}1.xyz")

        # Step 1: Optimize geometry with xtb
        if is_solvated:
            opt_cmd = f"xtb {input_path.name} --ohess -P 1 --gfn 2 > {log_file}"
        else:
            opt_cmd = f"xtb {input_path.name} --opt -P 1 --gfn 2 > {log_file}"

        result = subprocess.run(opt_cmd, shell=True, check=False)
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, opt_cmd)

        # Extract final structure from log
        if not log_file.exists():
            raise FileNotFoundError(f"xtb did not create log file: {log_file}")

        extract_final_structure(log_file, optimized_xyz)

        # Step 2: Run CREST conformer sampling
        if is_solvated:
            crest_cmd = (
                f"crest {optimized_xyz.name} -gfn2 --alpb water -T {num_threads}"
            )
        else:
            crest_cmd = f"crest {optimized_xyz.name} -gfn2 -T {num_threads}"

        result = subprocess.run(crest_cmd, shell=True, check=False)
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, crest_cmd)

        return str(output_dir)

    finally:
        os.chdir(original_dir)


def extract_final_structure(log_file: Path | str, output_xyz: Path | str) -> None:
    """Extract final optimized structure from xtb log file.

    Searches for the "final structure" section in the xtb output
    and extracts 55 lines of coordinate data.

    Args:
        log_file: Path to xtb log file.
        output_xyz: Path to output XYZ file.

    Raises:
        FileNotFoundError: If log file not found.
        ValueError: If final structure not found in log.
    """
    log_file = Path(log_file)
    if not log_file.exists():
        raise FileNotFoundError(f"Log file not found: {log_file}")

    with open(log_file) as f:
        lines = f.readlines()

    # Find "final structure" section
    final_struct_idx = None
    for i, line in enumerate(lines):
        if "final structure" in line.lower():
            final_struct_idx = i
            break

    if final_struct_idx is None:
        raise ValueError("Could not find 'final structure' in log file")

    # Extract 55 lines after the "final structure" line (or until end of file)
    start_idx = final_struct_idx + 1
    end_idx = min(start_idx + 55, len(lines))
    structure_lines = lines[start_idx:end_idx]

    if not structure_lines:
        raise ValueError("Could not find structure data after 'final structure' marker")

    # Write to output file
    with open(output_xyz, "w") as f:
        f.writelines(structure_lines)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python crest_conformers.py <input.xyz> [--solvated]")
        sys.exit(1)

    input_file = sys.argv[1]
    is_solvated = "--solvated" in sys.argv

    num_threads = 8 if is_solvated else 16
    output = optimize_and_sample_conformers(input_file, is_solvated=is_solvated)
    print(f"Conformer sampling completed in: {output}")
