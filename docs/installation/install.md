# Installation

## Prerequisites

- Python 3.9 or higher
- Git
- pip or conda

### Required External Tools

The package depends on these external tools:

- **RDKit** - Molecular structure handling and conformer generation
- **xtb** - Geometry optimization
- **CREST** - Conformer sampling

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
```

## Installing DrugDiscMDConformers

### From Source (Recommended)

```bash
# Clone the repository
git clone https://github.com/kumaranu/DrugDiscMDConformers.git
cd DrugDiscMDConformers

# Install in development mode
pip install -e .
```

### Development Installation

For development work, install with additional tools:

```bash
git clone https://github.com/kumaranu/DrugDiscMDConformers.git
cd DrugDiscMDConformers

# Install with dev dependencies (testing, linting)
pip install -e ".[dev]"
```

## Verifying Installation

Verify the package is installed:

```python
import DrugDiscMDConformers

print(DrugDiscMDConformers.__version__)
```

Verify external tools are available:

```bash
rdkit-config
xtb --version
crest --help
```

## Troubleshooting

### RDKit Installation Issues

If installing via pip fails, use conda:

```bash
conda install -c conda-forge rdkit
```

### xtb Not Found

Ensure xtb is in your PATH:

```bash
which xtb
```

If not found, reinstall via conda or add installation directory to PATH.

### CREST Not Found

Install via conda for easiest PATH handling:

```bash
conda install -c conda-forge crest
```

## Next Steps

After installation, check out the [Quick Start Guide](../getting_started/quickstart.md).
