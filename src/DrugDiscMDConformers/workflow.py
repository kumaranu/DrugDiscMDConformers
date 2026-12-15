"""Main workflow module for processing molecular conformers.

This module orchestrates the entire workflow for generating, optimizing,
and analyzing molecular conformers using RDKit, xtb, and CREST tools.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .confgen_rdkit import confgen
from .getEnergy import get_energy
from .getEnergy_sol import get_energy_sol


def run_command(cmd: str, check: bool = True) -> int:
    """Execute a shell command.

    Args:
        cmd: Command string to execute.
        check: Whether to raise exception on non-zero exit code.

    Returns:
        Exit code of the command.

    Raises:
        subprocess.CalledProcessError: If check=True and command fails.
    """
    result = subprocess.run(cmd, shell=True, check=False)
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, cmd)
    return result.returncode


def activate_conda_env() -> None:
    """Note on conda environment activation.

    In subprocess, conda activate needs special handling.
    This documentation marks where environment switching would occur.
    Actual activation typically happens in the shell script environment.
    """


def main_workflow(
    protein_code: str,
    conformers_file: str = "configurations_rdkit.sdf",
    n_conformers: int = 10000,
) -> None:
    """Run the complete molecular conformer workflow.

    This function coordinates the following steps:
    1. Generate conformers using RDKit
    2. Organize files into molecular_files directory structure
    3. Split conformers into individual directories
    4. Submit SLURM jobs for energy calculations
    5. Extract and sort energies from calculations

    Args:
        protein_code: PDB code of the protein (e.g., "4x61").
        conformers_file: Name of the conformers file to generate.
        n_conformers: Number of conformers to generate.

    Raises:
        FileNotFoundError: If required files are not found.
        subprocess.CalledProcessError: If any subprocess fails.
    """
    # Step 1: Activate conda environment and generate conformers
    # Using direct Python function instead of subprocess
    # First need to read SMILES from file
    smiles_file = Path(f"{protein_code.upper()}.smi")
    if not smiles_file.exists():
        raise FileNotFoundError(f"SMILES file not found: {smiles_file}")

    with open(smiles_file) as f:
        smiles = f.read().strip().split()[0]  # Get first token as SMILES

    confgen(smiles, conformers_file, n_conformers, mmTheory="MMFF94s")

    # Step 2: Organize files into molecular_files directory structure
    mol_files_dir = Path("molecular_files")
    mol_files_dir.mkdir(exist_ok=True)

    # Move files to molecular_files directory
    files_to_move = [
        (f"{protein_code.upper()}.smi", mol_files_dir / f"{protein_code.upper()}.smi"),
        (
            f"{protein_code}_clean.pdb",
            mol_files_dir / f"{protein_code}_clean.pdb",
        ),
        ("configurations_rdkit.xyz", mol_files_dir / "configurations_rdkit.xyz"),
        ("configurations_rdkit.sdf", mol_files_dir / "configurations_rdkit.sdf"),
    ]

    for src, dst in files_to_move:
        src_path = Path(src)
        if src_path.exists():
            shutil.move(str(src_path), str(dst))

    # Step 3: Create rdkit_conformers directory and split conformers
    rdkit_dir = mol_files_dir / "rdkit_conformers"
    rdkit_dir.mkdir(exist_ok=True)

    split_conformers(
        mol_files_dir / "configurations_rdkit.sdf",
        mol_files_dir / "configurations_rdkit.xyz",
        rdkit_dir,
        n_conformers,
    )

    # Step 4: Submit SLURM jobs (if available)
    try:
        submit_slurm_jobs(n_conformers)
    except FileNotFoundError:
        print("Warning: SLURM not available, skipping job submission")

    # Step 5: Extract and sort energies
    extract_and_sort_energies(n_conformers)


def split_conformers(
    sdf_file: Path,
    xyz_file: Path,
    output_dir: Path,
    n_conformers: int,
) -> None:
    """Split conformers file into individual directories.

    Args:
        sdf_file: Path to the SDF conformers file.
        xyz_file: Path to the XYZ conformers file.
        output_dir: Output directory for conformer directories.
        n_conformers: Number of conformers.

    Raises:
        ValueError: If SDF file format is invalid.
    """
    if not sdf_file.exists():
        raise FileNotFoundError(f"SDF file not found: {sdf_file}")

    if not xyz_file.exists():
        raise FileNotFoundError(f"XYZ file not found: {xyz_file}")

    # Read the SDF file to get number of atoms
    with open(sdf_file) as f:
        lines = f.readlines()
        if len(lines) < 4:
            raise ValueError("SDF file format invalid: too few lines")

        # Line 4 contains atom and bond counts
        counts_line = lines[3].split()
        if not counts_line:
            raise ValueError("SDF file format invalid: cannot parse atom count")

        try:
            n_atoms = int(counts_line[0])
        except (ValueError, IndexError) as e:
            raise ValueError(f"SDF file format invalid: {e}")

    n_atoms_plus_two = n_atoms + 2

    # Split XYZ file
    split_xyz_file(xyz_file, n_atoms_plus_two, n_conformers, output_dir)

    # Create directory structure for each conformer
    for i in range(n_conformers):
        conf_num = f"{i:04d}"

        # Create regular conformer directory
        conf_dir = output_dir / f"conf_{conf_num}"
        conf_dir.mkdir(exist_ok=True)
        xyz_path = output_dir / f"conf_{conf_num}.xyz"
        if xyz_path.exists():
            shutil.move(str(xyz_path), str(conf_dir / f"conf_{conf_num}.xyz"))

        # Create solvated conformer directory
        sol_conf_dir = output_dir / f"sol_conf_{conf_num}"
        sol_conf_dir.mkdir(exist_ok=True)
        xyz_path = conf_dir / f"conf_{conf_num}.xyz"
        if xyz_path.exists():
            shutil.copy(str(xyz_path), str(sol_conf_dir / f"conf_{conf_num}.xyz"))


def split_xyz_file(
    xyz_file: Path,
    lines_per_file: int,
    n_conformers: int,
    output_dir: Path,
) -> None:
    """Split XYZ file into individual conformer files.

    Args:
        xyz_file: Path to the XYZ file.
        lines_per_file: Number of lines per conformer.
        n_conformers: Number of conformers.
        output_dir: Output directory for split files.
    """
    with open(xyz_file) as f:
        lines = f.readlines()

    for i in range(n_conformers):
        start_idx = i * lines_per_file
        end_idx = (i + 1) * lines_per_file

        if start_idx >= len(lines):
            break

        conformer_lines = lines[start_idx : min(end_idx, len(lines))]
        output_file = output_dir / f"conf_{i:04d}.xyz"

        with open(output_file, "w") as f:
            f.writelines(conformer_lines)


def submit_slurm_jobs(n_conformers: int) -> None:
    """Submit SLURM jobs for conformer optimizations.

    This function creates batch jobs for energy calculations using
    the SLURM job scheduler. Jobs are submitted in batches of 500
    conformers each.

    Args:
        n_conformers: Total number of conformers to process.

    Raises:
        FileNotFoundError: If SLURM job template files not found.
        subprocess.CalledProcessError: If sbatch command fails.
    """
    slurm_dir = Path("dirSlurms")
    if slurm_dir.exists():
        shutil.rmtree(slurm_dir)
    slurm_dir.mkdir()

    run_template = Path("run.slurm")
    sol_run_template = Path("sol_run.slurm")

    if not run_template.exists() or not sol_run_template.exists():
        raise FileNotFoundError("SLURM template files not found")

    i = 0
    j = 500
    while j <= n_conformers:
        # Create regular run SLURM job
        run_job_file = slurm_dir / f"run{i}.slurm"
        with open(run_template) as f:
            content = f.read()
        content = content.replace("XX", str(i)).replace("YY", str(j))
        with open(run_job_file, "w") as f:
            f.write(content)

        # Create solvated run SLURM job
        sol_run_job_file = slurm_dir / f"sol_run{i}.slurm"
        with open(sol_run_template) as f:
            content = f.read()
        content = content.replace("XX", str(i)).replace("YY", str(j))
        with open(sol_run_job_file, "w") as f:
            f.write(content)

        # Submit jobs (if sbatch is available)
        try:
            os.chdir(slurm_dir)
            run_command(f"sbatch run{i}.slurm", check=False)
            run_command(f"sbatch sol_run{i}.slurm", check=False)
            os.chdir("..")
        except Exception as e:
            print(f"Warning: Could not submit SLURM jobs: {e}")

        i = j
        j += 500


def extract_and_sort_energies(n_conformers: int) -> None:
    """Extract and sort energies from optimization calculations.

    Args:
        n_conformers: Number of conformers to process.
    """
    mol_files_dir = Path("molecular_files")
    os.chdir(mol_files_dir)

    # Extract energies from regular conformers
    energies = get_energy(n_conformers)
    with open("all_energies.txt", "w") as f:
        for line in energies:
            f.write(line + "\n")

    # Sort by energy (second column, reverse order)
    with open("all_energies.txt") as f:
        lines = f.readlines()
    sorted_lines = sorted(lines, key=lambda x: float(x.split()[1]), reverse=True)
    with open("sorted_energies.txt", "w") as f:
        f.writelines(sorted_lines)

    # Extract energies from solvated conformers
    energies_sol = get_energy_sol(n_conformers)
    with open("all_energies_sol.txt", "w") as f:
        for line in energies_sol:
            f.write(line + "\n")

    # Sort by energy
    with open("all_energies_sol.txt") as f:
        lines = f.readlines()
    sorted_lines = sorted(lines, key=lambda x: float(x.split()[1]), reverse=True)
    with open("sorted_sol_energies.txt", "w") as f:
        f.writelines(sorted_lines)

    os.chdir("..")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python -m workflow <protein_code> [conformers_file] [n_conformers]"
        )
        sys.exit(1)

    protein_code = sys.argv[1]
    conformers_file = sys.argv[2] if len(sys.argv) > 2 else "configurations_rdkit.sdf"
    n_conformers = int(sys.argv[3]) if len(sys.argv) > 3 else 10000

    main_workflow(protein_code, conformers_file, n_conformers)
