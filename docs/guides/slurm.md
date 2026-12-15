# SLURM Job Scheduling

This guide explains how to use SLURM for large-scale conformer optimization.

## Overview

For large numbers of conformers, use SLURM to submit batch jobs. The package automates job creation.

## SLURM Template Files

Create two template files in your working directory:

### run.slurm - Gas-Phase Optimization

```bash
#!/bin/bash
#SBATCH --job-name=crest_run
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=01:00:00
#SBATCH --mem=4G

cd molecular_files/rdkit_conformers
python run.py START_IDX END_IDX 4
```

### sol_run.slurm - Solvated Optimization

```bash
#!/bin/bash
#SBATCH --job-name=crest_sol_run
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=02:00:00
#SBATCH --mem=8G

cd molecular_files/rdkit_conformers
python sol_run.py START_IDX END_IDX 4 true
```

## Placeholders

The package replaces these automatically:

- `START_IDX` - Starting conformer index
- `END_IDX` - Ending conformer index

Example with 1000 conformers and batch_size=500:
- First job: START_IDX=0, END_IDX=500
- Second job: START_IDX=500, END_IDX=1000

## Submitting Jobs

```python
from DrugDiscMDConformers.workflow import submit_slurm_jobs

# Submit jobs
submit_slurm_jobs(n_conformers=1000)

# Custom batch size
submit_slurm_jobs(n_conformers=1000, batch_size=250)
```

This creates `dirSlurms/` with SLURM scripts and submits them.

## Customizing SLURM Parameters

Edit the template files for your cluster:

```bash
#!/bin/bash
#SBATCH --job-name=crest_opt
#SBATCH --partition=gpu          # Different queue
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8        # More cores
#SBATCH --time=04:00:00          # Longer time
#SBATCH --mem=16G                # More memory
#SBATCH --account=my_account     # Billing account

cd molecular_files/rdkit_conformers
python run.py START_IDX END_IDX 8
```

## Monitoring Jobs

```bash
# View your jobs
squeue -u $USER

# Check job details
sacct --format="JobID,JobName,State,ExitCode" --user=$USER

# Cancel a job
scancel <job_id>
```

## Troubleshooting

### Jobs fail to submit

Check:
1. SLURM is available: `sinfo`
2. Template files exist and are readable
3. You're in the correct working directory

### Jobs fail during execution

Check job logs:

```bash
cat dirSlurms/slurm-*.out
```

Common issues:
- Python module not in PATH - add `module load python` to template
- RDKit/xtb not available - add `module load rdkit xtb` to template
- Insufficient memory - increase `--mem`
- Timeout - increase `--time`

## See Also

- [Quick Start Guide](../getting_started/quickstart.md)
- [SLURM Documentation](https://slurm.schedmd.com/documentation.html)
