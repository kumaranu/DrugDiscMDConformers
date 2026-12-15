# DrugDiscMDConformers

A Python package for generating and optimizing molecular conformers using SMILES for drug discovery applications.

## Overview

**DrugDiscMDConformers** is a toolkit for molecular conformer generation, optimization, and analysis. It combines RDKit for initial conformer generation with xtb and CREST for geometry optimization and conformer sampling.

## Key Features

- **SMILES-based Conformer Generation** - Generate multiple 3D conformers from SMILES strings
- **Geometry Optimization** - Optimize conformers using xtb with gas-phase and solvated models
- **Conformer Sampling** - Explore conformational space using CREST
- **Batch Processing** - Efficient SLURM-based job submission for large calculations
- **Energy Extraction** - Automated energy extraction and conformer ranking

## Quick Start

1. **Install dependencies** (see [Installation](installation/install.md))

2. **Prepare input** - Create a SMILES file:
```
CC(=O)Oc1ccccc1C(=O)O
```

3. **Generate conformers**:
```python
from DrugDiscMDConformers.workflow import main_workflow

main_workflow(protein_code="DRUG1", conformers_file="drug.smi", n_conformers=50)
```

## Documentation

- [Installation Guide](installation/install.md) - Setup and dependencies
- [Quick Start](getting_started/quickstart.md) - Basic usage and examples
- [SLURM Guide](guides/slurm.md) - Large-scale batch job processing
- [Contributing](contributing.md) - How to contribute
- [License](license.md) - MIT License

## Workflow

1. Generate multiple 3D conformers from SMILES
2. Organize files into molecular_files directory structure
3. Optimize each conformer using xtb
4. Calculate energies (solvated and gas-phase)
5. Rank conformers by energy

## License

This project is licensed under the MIT License - see [LICENSE](../LICENSE.md) for details.

## Author

**Anup Kumar** - [GitHub](https://github.com/kumaranu)
