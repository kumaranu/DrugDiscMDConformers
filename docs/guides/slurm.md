# SLURM Job Scheduling

This guide explains how to use SLURM for large-scale conformer optimization.

## Overview

For large numbers of conformers, you can use SLURM to submit batch jobs across a computing cluster. The package automates job creation and submission.

## SLURM Template Files

You need two template files in your working directory:

### run.slurm - Gas-Phase Optimization

```bash
#!/bin/bash
#SBATCH --job-name=crest_run
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=01:00:00
#SBATCH --mem=4G

# Gas-phase optimization template
# START_IDX and END_IDX are automatically replaced with batch numbers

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

# Solvated optimization template
# START_IDX and END_IDX are automatically replaced with batch numbers

cd molecular_files/rdkit_conformers
python sol_run.py START_IDX END_IDX 4 true
```

## Placeholders

The package automatically replaces these placeholders in your templates:

- `START_IDX` - Starting conformer index for the batch
- `END_IDX` - Ending conformer index for the batch

For example, if you have 1000 conformers with batch_size=500:
- First job: START_IDX=0, END_IDX=500
- Second job: START_IDX=500, END_IDX=1000

## Submitting Jobs

```python
from DrugDiscMDConformers.workflow import submit_slurm_jobs

# Submit jobs with default batch size (500)
submit_slurm_jobs(n_conformers=1000)

# Submit jobs with custom batch size
submit_slurm_jobs(n_conformers=1000, batch_size=250)
```

This creates a `dirSlurms/` directory with generated SLURM scripts and submits them.

## Customizing SLURM Parameters

Edit the template files to adjust:

- `--time`: Wall-clock time limit
- `--mem`: Memory requirements
- `--cpus-per-task`: Number of CPU cores
- `--partition`: Target partition/queue
- `--account`: Billing account
- `--dependency`: Job dependencies

Example for a high-memory queue:

```bash
#!/bin/bash
#SBATCH --job-name=crest_opt
#SBATCH --partition=highpri
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH --mem=16G
#SBATCH --account=my_account

cd molecular_files/rdkit_conformers
python run.py START_IDX END_IDX 8
```

## Monitoring Jobs

Use SLURM commands to monitor your jobs:

```bash
# View all your jobs
squeue -u $USER

# View specific job details
sinfo
sacct --format="JobID,JobName,State,ExitCode" --user=$USER

# Cancel a job
scancel <job_id>
```

## Troubleshooting

### Jobs Not Submitting

Check that:
1. SLURM is available: `sinfo`
2. Template files exist and are readable
3. You're in the correct working directory
4. Quota/account is set correctly

### Jobs Failing

Check job logs in `dirSlurms/`:

```bash
cat dirSlurms/slurm-*.out
```

Common issues:
- Python module not in PATH - add `module load python` to template
- RDKit/xtb not available - use conda/module load
- Insufficient memory - increase `--mem`
- Timeout - increase `--time`

## See Also

- [Configuration Guide](configuration.md)
- [Quick Start Guide](../getting_started/quickstart.md)
- [SLURM Documentation](https://slurm.schedmd.com/documentation.html)
