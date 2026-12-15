# DrugDiscMDConformers

A Python package for generating molecular conformers using SMILES for drug discovery applications.

## Overview

**DrugDiscMDConformers** is a comprehensive toolkit for molecular conformer generation and optimization, designed to streamline drug discovery workflows. It combines RDKit for conformer generation with xtb and CREST for geometry optimization and conformer sampling.

### Key Features

- **SMILES-based Conformer Generation**: Generate multiple conformers from SMILES strings using RDKit
- **Geometry Optimization**: Optimize conformers using xtb with both gas-phase and solvated models
- **Conformer Sampling**: Use CREST to explore conformational space
- **Batch Processing**: Efficient SLURM-based job submission for large-scale calculations
- **Energy Extraction**: Automated energy extraction and conformer ranking

## Quick Start

```bash
# Install the package
pip install DrugDiscMDConformers

# Generate conformers from a SMILES file
python -m DrugDiscMDConformers.main <protein_code>
```

## Workflow

1. **Conformer Generation** - Create multiple 3D conformers from SMILES
2. **File Organization** - Organize conformers into molecular_files structure
3. **Geometry Optimization** - Optimize each conformer using xtb
4. **Energy Calculations** - Calculate energies for solvated and gas-phase structures
5. **Conformer Ranking** - Sort conformers by energy and extract top conformations

## Documentation

- [Installation Guide](installation/install.md) - Setup and dependencies
- [Getting Started](getting_started/quickstart.md) - Basic usage examples
- [API Reference](reference/) - Complete API documentation
- [Contributing](contributing.md) - How to contribute to the project
- [License](license.md) - License information
- [Changelog](changelog.md) - Version history

## Citation

If you use this package in your research, please cite:

```bibtex
@software{drugedmolconformers,
  title={DrugDiscMDConformers},
  author={Kumar, Anup},
  url={https://github.com/kumaranu/DrugDiscMDConformers},
  year={2024}
}
```

## License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE.md) file for details.

## Author

**Anup Kumar** - [GitHub](https://github.com/kumaranu)
