# Configuration

This guide explains how to configure DrugDiscMDConformers for your use case.

## Configuration File

The package uses a central configuration module at `src/DrugDiscMDConformers/config.py`.

### Key Configuration Parameters

```python
# Conformer generation
DEFAULT_NUM_CONFORMERS = 50  # Number of conformers to generate
DEFAULT_CONFORMERS_FILE = "conformers.sdf"

# Directory structure
MOLECULAR_FILES_DIR = "molecular_files"
RDKIT_CONFORMERS_DIR = "rdkit_conformers"
SLURM_DIR = "dirSlurms"

# Optimization
CREST_THREADS_DEFAULT = 4  # Threads for gas-phase CREST
CREST_THREADS_SOLVATED = 8  # Threads for solvated CREST
DEFAULT_NUM_PROCESSES = 4  # Parallel processes

# SLURM job scheduling
SLURM_BATCH_SIZE = 500  # Conformers per SLURM job
SLURM_START_MARKER = "START_IDX"  # Placeholder for start index
SLURM_END_MARKER = "END_IDX"  # Placeholder for end index
```

## Modifying Configuration

### Via Environment Variables

Set environment variables to override defaults:

```bash
export MOLECULAR_FILES_DIR="/custom/path"
export DEFAULT_NUM_CONFORMERS=100
export CREST_THREADS_DEFAULT=8
python -m DrugDiscMDConformers.workflow DRUG1 drug1.smi 100
```

### Via Python

Modify configuration in your Python scripts:

```python
from DrugDiscMDConformers import config

# Override defaults
config.DEFAULT_NUM_CONFORMERS = 100
config.CREST_THREADS_DEFAULT = 8
config.SLURM_BATCH_SIZE = 250

from DrugDiscMDConformers.workflow import main_workflow

main_workflow("DRUG1", n_conformers=100)
```

## Common Configuration Scenarios

### Local Machine (Low Resources)

```python
config.DEFAULT_NUM_CONFORMERS = 20
config.CREST_THREADS_DEFAULT = 2
config.DEFAULT_NUM_PROCESSES = 2
config.SLURM_BATCH_SIZE = 100
```

### Workstation (Medium Resources)

```python
config.DEFAULT_NUM_CONFORMERS = 50
config.CREST_THREADS_DEFAULT = 4
config.DEFAULT_NUM_PROCESSES = 4
config.SLURM_BATCH_SIZE = 250
```

### Cluster (High Resources)

```python
config.DEFAULT_NUM_CONFORMERS = 500
config.CREST_THREADS_DEFAULT = 16
config.DEFAULT_NUM_PROCESSES = 8
config.SLURM_BATCH_SIZE = 1000
```

## Directory Structure

The package organizes files as follows:

```
<working_directory>/
├── DRUG_CODE.smi                 # Input SMILES file
├── molecular_files/              # Main output directory
│   ├── rdkit_conformers/         # Generated conformers
│   │   ├── conf_0001/
│   │   ├── conf_0002/
│   │   └── ...
│   ├── all_energies.txt          # Extracted energies
│   ├── sorted_energies.txt       # Sorted by energy
│   ├── all_energies_sol.txt      # Solvated energies
│   └── sorted_sol_energies.txt   # Sorted solvated
├── dirSlurms/                    # SLURM job files (if using SLURM)
│   ├── run0.slurm
│   ├── run1.slurm
│   ├── sol_run0.slurm
│   └── ...
├── run.slurm                     # SLURM template (required for SLURM)
└── sol_run.slurm                 # SLURM template (required for SLURM)
```

## Performance Tuning

### Memory Usage

- Increase `CREST_THREADS_DEFAULT` for faster CREST runs (more memory)
- Decrease for memory-constrained systems
- Typical memory per thread: 1-2 GB

### CPU Usage

- `DEFAULT_NUM_PROCESSES`: Parallel process workers
- Match to available CPU cores
- Higher values faster but more resource-intensive

### Disk Space

Each conformer occupies approximately 10-50 KB depending on molecule size.

For 1000 conformers:
- Gas-phase only: ~10-50 MB
- With solvated calculations: ~20-100 MB

## See Also

- [SLURM Guide](slurm.md)
- [Quick Start](../getting_started/quickstart.md)
- [API Reference](../reference/index.md)
