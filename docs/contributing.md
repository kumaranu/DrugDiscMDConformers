# Contributing

We welcome contributions to DrugDiscMDConformers! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/DrugDiscMDConformers.git
   cd DrugDiscMDConformers
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bugfixes:
git checkout -b fix/your-bug-fix
```

### 2. Make Changes

- Write clear, documented code
- Follow PEP 8 style guidelines
- Add docstrings to functions and classes
- Add type hints where applicable

### 3. Add Tests

Write tests for new functionality:

```bash
# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=src/DrugDiscMDConformers tests/

# Run specific test file
python -m pytest tests/test_integration.py
```

### 4. Check Code Quality

```bash
# Format code
ruff format src/ tests/

# Lint code
ruff check src/ tests/

# Type checking (optional)
mypy src/
```

### 5. Update Documentation

- Update relevant docs in `docs/`
- Update docstrings in code
- Update CHANGELOG.md

### 6. Commit and Push

```bash
git add .
git commit -m "feat: add your feature"
git push origin feature/your-feature-name
```

### 7. Submit a Pull Request

- Push your branch to GitHub
- Open a Pull Request with a clear description
- Reference any related issues
- Wait for review and CI checks

## Code Standards

### Python Style

We follow PEP 8 and use Ruff for formatting:

```python
# Good docstring
def optimize_conformer(input_xyz: Path, output_dir: Path | None = None) -> str:
    """Optimize molecular geometry.

    Args:
        input_xyz: Path to input XYZ file.
        output_dir: Optional output directory. Defaults to input file's directory.

    Returns:
        Path to output directory.

    Raises:
        FileNotFoundError: If input file not found.
        subprocess.CalledProcessError: If optimization fails.
    """
```

### Type Hints

Use type hints for all functions:

```python
from pathlib import Path


def process_file(path: Path, num_conformers: int) -> dict[str, float]:
    """Process a file and return results."""
    ...
```

### Testing

Write tests for all new features:

```python
def test_optimize_conformer_success():
    """Test successful conformer optimization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Setup
        input_file = Path(tmpdir) / "test.xyz"
        input_file.write_text("test data")

        # Test
        output = optimize_conformer(input_file)

        # Verify
        assert output.exists()
```

## Commit Messages

Use clear, descriptive commit messages:

```
# Good
feat: add CREST conformer sampling
fix: resolve energy extraction bug
docs: update installation guide
chore: update dependencies

# Less clear
update code
fix bug
various changes
```

## Pull Request Guidelines

- Keep PRs focused and reasonably sized
- Update related documentation
- Ensure all tests pass
- Address code review comments promptly
- Squash commits before merging (if requested)

## Reporting Issues

When reporting issues:

1. Check existing issues first
2. Provide a clear description
3. Include system information:
   ```bash
   python --version
   pip show rdkit xtb crest
   ```
4. Provide minimal code to reproduce the issue
5. Include error messages and tracebacks

## Code of Conduct

This project adheres to the [Code of Conduct](../about/conduct.md).
Please be respectful and professional in all interactions.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

- Open an issue on GitHub
- Check existing discussions
- Contact the maintainers

Thank you for contributing!
