# Quick Start Guide

Get started with DrugDiscMDConformers in just a few steps.

## Basic Usage

### 1. Prepare Your Input

Create a SMILES file with one SMILES string per line:

```
smiles_string drug_name
CC(=O)Oc1ccccc1C(=O)O aspirin
```

Save this as `DRUG_CODE.smi` (e.g., `ASPIRIN.smi`).

### 2. Run Conformer Generation

```python
from DrugDiscMDConformers.workflow import main_workflow

# Generate conformers for a drug
main_workflow(protein_code="ASPIRIN", conformers_file="ASPIRIN.smi", n_conformers=50)
```

Or from the command line:

```bash
python -m DrugDiscMDConformers.workflow ASPIRIN ASPIRIN.smi 50
```

### 3. Access Generated Files

The workflow creates the following directory structure:

```
molecular_files/
├── rdkit_conformers/
│   ├── conf_0001/
│   │   ├── conf_0001.xyz
│   │   └── conf_0001.log
│   ├── conf_0002/
│   │   └── ...
│   └── ...
├── all_energies.txt
├── sorted_energies.txt
├── all_energies_sol.txt
└── sorted_sol_energies.txt
```

## Advanced Usage

### Generate Conformers with Custom Parameters

```python
from DrugDiscMDConformers.confgen_rdkit import confgen

# Generate conformers with specific settings
conformers = confgen(
    smiles="CC(=O)Oc1ccccc1C(=O)O", name="aspirin", num_conformers=100, num_threads=4
)
```

### Optimize Conformers with CREST

```python
from DrugDiscMDConformers.crest_conformers import optimize_and_sample_conformers

# Optimize and sample conformers
output_dir = optimize_and_sample_conformers(
    input_xyz="conf_0001.xyz", is_solvated=False, num_threads=4
)
```

### Extract Energies

```python
from DrugDiscMDConformers.getEnergy import get_energy

# Extract energies from optimization logs
energies = get_energy(n_conformers=50, is_solvated=False)
print(energies)
```

## Working with SLURM

For large-scale calculations, submit jobs using SLURM:

```python
from DrugDiscMDConformers.workflow import submit_slurm_jobs

# Submit SLURM batch jobs
submit_slurm_jobs(n_conformers=1000, batch_size=500)
```

You'll need to provide template files:
- `run.slurm` - Template for gas-phase calculations
- `sol_run.slurm` - Template for solvated calculations

See the [SLURM Guide](../guides/slurm.md) for details.

## Example Workflow

Here's a complete example:

```python
from DrugDiscMDConformers.workflow import (
    main_workflow,
    submit_slurm_jobs,
    extract_and_sort_energies,
)

# Step 1: Generate conformers
main_workflow(protein_code="DRUG1", conformers_file="DRUG1.smi", n_conformers=500)

# Step 2: Submit SLURM jobs for optimization
submit_slurm_jobs(n_conformers=500)

# Step 3: Extract and sort energies
extract_and_sort_energies(n_conformers=500)

print("Workflow complete! Check sorted_energies.txt for results.")
```

## Next Steps

- Read the [Full API Reference](../reference/index.md) for all available functions
- Check out the [Configuration Guide](../guides/configuration.md)
- For large-scale runs, see the [SLURM Guide](../guides/slurm.md)
- Contribute to the project on [GitHub](https://github.com/kumaranu/DrugDiscMDConformers)
