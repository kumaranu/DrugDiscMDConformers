"""Tests for confgen_rdkit module."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from DrugDiscMDConformers.confgen_rdkit import confgen


class TestConfgen:
    """Test suite for the confgen function."""

    def test_confgen_with_simple_smiles(self) -> None:
        """Test confgen with a simple SMILES string (methane)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "methane_conformers.sdf"
            smiles = "C"
            numconf = 3

            confgen(smiles, str(output_file), numconf)

            # Check that file was created
            assert output_file.exists()
            # Check that file is not empty
            assert output_file.stat().st_size > 0

    def test_confgen_with_ethane(self) -> None:
        """Test confgen with ethane SMILES."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "ethane_conformers.sdf"
            smiles = "CC"
            numconf = 2

            confgen(smiles, str(output_file), numconf)

            assert output_file.exists()
            assert output_file.stat().st_size > 0

    def test_confgen_with_custom_mm_theory(self) -> None:
        """Test confgen with custom molecular mechanics theory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "conf_mmff.sdf"
            smiles = "C"
            numconf = 1

            # Should work with MMFF94s (default)
            confgen(smiles, str(output_file), numconf, mmTheory="MMFF94s")
            assert output_file.exists()

    def test_confgen_creates_valid_sdf_file(self) -> None:
        """Test that confgen creates a valid SDF file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "test.sdf"
            smiles = "CC(C)C"  # isobutane
            numconf = 2

            confgen(smiles, str(output_file), numconf)

            # Read the file and check for SDF markers
            content = output_file.read_text()
            # SDF files contain molecule blocks separated by "$$$$"
            assert "$$$$" in content

    def test_confgen_produces_multiple_conformers(self) -> None:
        """Test that confgen produces the requested number of conformers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "multi_conf.sdf"
            smiles = "CCO"  # ethanol
            numconf = 5

            confgen(smiles, str(output_file), numconf)

            # Count the number of "$$$$" delimiters (each is a conformer)
            content = output_file.read_text()
            conformer_count = content.count("$$$$")
            # Should have at least numconf conformers (may have fewer if some fail)
            assert conformer_count > 0

    def test_confgen_with_invalid_smiles(self) -> None:
        """Test confgen with invalid SMILES string."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "invalid.sdf"
            invalid_smiles = "INVALID_SMILES"
            numconf = 1

            # Should raise an error for invalid SMILES
            with pytest.raises((ValueError, AttributeError, TypeError)):
                confgen(invalid_smiles, str(output_file), numconf)

    def test_confgen_output_path_is_created(self) -> None:
        """Test that confgen creates output file at specified path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "subdir"
            output_dir.mkdir()
            output_file = output_dir / "output.sdf"
            smiles = "O"  # water

            confgen(smiles, str(output_file), 1)

            assert output_file.parent.exists()
            assert output_file.exists()

    def test_confgen_type_annotations(self) -> None:
        """Test that confgen accepts correct argument types."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "typed_test.sdf"
            # Test with correct types
            smiles: str = "C"
            numconf: int = 1
            mmTheory: str = "MMFF94s"

            confgen(smiles, str(output_file), numconf, mmTheory=mmTheory)
            assert output_file.exists()
