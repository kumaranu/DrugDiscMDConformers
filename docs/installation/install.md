# Installation

## Requirements

- Python 3.9 or higher
- pip or conda

### External Dependencies

The package uses several external tools that must be installed separately:

- **RDKit**: For molecular structure handling and conformer generation
- **xtb**: For geometry optimization (xTB method)
- **CREST**: For conformer sampling and exploration
- **SLURM** (optional): For large-scale job scheduling

## Installation Steps

### 1. Install via pip

```bash
pip install DrugDiscMDConformers
```

### 2. Install via conda

```bash
conda install -c conda-forge drugedmolconformers
```

### 3. Install from Source

```bash
git clone https://github.com/kumaranu/DrugDiscMDConformers.git
cd DrugDiscMDConformers
pip install -e .
```

## Installing External Dependencies

### RDKit

```bash
# Using conda (recommended)
conda install -c conda-forge rdkit

# Using pip
pip install rdkit
```

### xtb

```bash
# Using conda (recommended)
conda install -c conda-forge xtb

# Using apt (Ubuntu/Debian)
sudo apt-get install xtb
```

### CREST

```bash
# Using conda (recommended)
conda install -c conda-forge crest

# Build from source
git clone https://github.com/crest-lab/crest.git
cd crest
./build.sh
```

## Verifying Installation

To verify that the package is correctly installed:

```python
import DrugDiscMDConformers

print(DrugDiscMDConformers.__version__)
```

To verify external dependencies are available:

```bash
rdkit-config
xtb --version
crest --help
```

## Development Installation

For development, install with additional dependencies:

```bash
git clone https://github.com/kumaranu/DrugDiscMDConformers.git
cd DrugDiscMDConformers
pip install -e ".[dev]"
```

This includes testing and documentation tools.

## Troubleshooting

### RDKit Installation Issues

If you encounter issues with RDKit, try using conda:

```bash
conda install -c conda-forge rdkit
```

### xtb Not Found

Make sure xtb is in your PATH:

```bash
which xtb
```

If not found, add the installation directory to your PATH or install via conda/apt.

### CREST Not Found

Similar to xtb, ensure CREST is in your PATH. Using conda is the easiest way to handle PATH issues:

```bash
conda install -c conda-forge crest
```

## Next Steps

After installation, check out the [Quick Start Guide](../getting_started/quickstart.md) to get started with the package.
