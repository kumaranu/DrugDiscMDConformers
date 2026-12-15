"""Configuration constants for the conformer generation workflow.

This module contains configurable parameters for molecular conformer
generation, optimization, and processing. Users can modify these values
to match their hardware capabilities and computational needs.
"""

# Parallel processing configuration
from __future__ import annotations

DEFAULT_NUM_PROCESSES = 46  # Default process count for parallel optimization
DEFAULT_XTB_THREADS = 2  # Threads per xtb process

# CREST conformer sampling configuration
CREST_THREADS_DEFAULT = 16  # Default threads for CREST (gas phase)
CREST_THREADS_SOLVATED = 8  # Threads for solvated CREST (more memory intensive)

# Batch processing configuration
SLURM_BATCH_SIZE = 500  # Number of conformers per SLURM batch job
SLURM_START_MARKER = "START_IDX"  # Placeholder for start index in SLURM templates
SLURM_END_MARKER = "END_IDX"  # Placeholder for end index in SLURM templates

# File naming and paths
MOLECULAR_FILES_DIR = "molecular_files"
RDKIT_CONFORMERS_DIR = "rdkit_conformers"
SLURM_DIR = "dirSlurms"

# Default molecular parameters
DEFAULT_CONFORMERS_FILE = "configurations_rdkit.sdf"
DEFAULT_NUM_CONFORMERS = 10000
DEFAULT_LIGAND_CODE = "3XV"

# Conformer generation parameters
MMFF_THEORY = "MMFF94s"  # Molecular mechanics force field for conformer generation

# xtb calculation parameters
XTB_OPT_LEVEL = "2"  # GFN level (1 or 2)
