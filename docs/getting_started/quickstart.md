# Quick Start Guide

Get started with DrugDiscMDConformers quickly.

## Basic Usage

### 1. Prepare Input

Create a SMILES file (`drug.smi`):

```
CC(=O)Oc1ccccc1C(=O)O
```

### 2. Generate Conformers

```python
from DrugDiscMDConformers.workflow import main_workflow

# Generate conformers
main_workflow(protein_code="DRUG1", conformers_file="drug.smi", n_conformers=50)
```

Or from command line:

```bash
python -m DrugDiscMDConformers.workflow DRUG1 drug.smi 50
```

### 3. Access Results

Generated files are in `molecular_files/`:

```
molecular_files/
├── rdkit_conformers/
│   ├── conf_0001/
│   │   └── conf_0001.xyz
│   ├── conf_0002/
│   │   └── conf_0002.xyz
│   └── ...
├── all_energies.txt
└── sorted_energies.txt
```

## Advanced Usage

### Optimize with CREST

```python
from DrugDiscMDConformers.crest_conformers import optimize_and_sample_conformers

output_dir = optimize_and_sample_conformers(
    input_xyz="conf_0001.xyz", is_solvated=False, num_threads=4
)
```

### Extract Energies

```python
from DrugDiscMDConformers.getEnergy import get_energy

energies = get_energy(n_conformers=50, is_solvated=False)
print(energies)
```

## Batch Processing

For large numbers of conformers, use SLURM job scheduling.

See the [SLURM Guide](../guides/slurm.md) for details.

## Example Workflow

```python
from DrugDiscMDConformers.workflow import (
    main_workflow,
    submit_slurm_jobs,
    extract_and_sort_energies,
)

# Step 1: Generate conformers
main_workflow("DRUG1", "drug.smi", n_conformers=500)

# Step 2: Submit SLURM jobs (optional)
submit_slurm_jobs(n_conformers=500)

# Step 3: Extract energies
extract_and_sort_energies(n_conformers=500)
```

## Next Steps

- Read [Installation Guide](../installation/install.md) for setup
- Check [SLURM Guide](../guides/slurm.md) for batch processing
- Explore the [API Reference](../reference/) for all functions
