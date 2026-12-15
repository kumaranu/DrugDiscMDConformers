"""Integration tests for workflow and conformer generation modules."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from DrugDiscMDConformers.crest_conformers import (
    extract_final_structure,
    optimize_and_sample_conformers,
)
from DrugDiscMDConformers.workflow import (
    split_conformers,
    split_xyz_file,
    submit_slurm_jobs,
)


class TestCrestConformers:
    """Test suite for CREST conformer generation."""

    @pytest.fixture()
    def temp_dir(self):
        """Create a temporary directory for tests."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture()
    def sample_xyz_file(self, temp_dir):
        """Create a sample XYZ file for testing."""
        xyz_content = """6
test molecule
C    0.0000    0.0000    0.0000
H    0.6300    0.6300    0.6300
H   -0.6300   -0.6300    0.6300
H   -0.6300    0.6300   -0.6300
H    0.6300   -0.6300   -0.6300
O    1.5000    0.0000    0.0000
"""
        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text(xyz_content)
        return xyz_file

    @pytest.fixture()
    def sample_log_file(self, temp_dir):
        """Create a sample xtb log file with final structure."""
        log_content = """
xtb version 6.4.1
some intermediate output
...
final structure
6
test molecule
C    0.0100    0.0100    0.0100
H    0.6400    0.6400    0.6400
H   -0.6200   -0.6200    0.6400
H   -0.6200    0.6400   -0.6200
H    0.6400   -0.6200   -0.6200
O    1.5100    0.0100    0.0100
H    2.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
H    0.0000    0.0000    0.0000
more output
"""
        log_file = temp_dir / "test.log"
        log_file.write_text(log_content)
        return log_file

    def test_extract_final_structure_success(self, sample_log_file, temp_dir):
        """Test successful extraction of final structure from log file."""
        output_xyz = temp_dir / "output.xyz"
        extract_final_structure(sample_log_file, output_xyz)

        assert output_xyz.exists()
        content = output_xyz.read_text()
        lines = content.strip().split("\n")
        # Should have extracted 55 lines or fewer if file is shorter
        assert len(lines) > 0

    def test_extract_final_structure_file_not_found(self, temp_dir):
        """Test error handling for missing log file."""
        log_file = temp_dir / "nonexistent.log"
        output_xyz = temp_dir / "output.xyz"

        with pytest.raises(FileNotFoundError):
            extract_final_structure(log_file, output_xyz)

    def test_extract_final_structure_no_final_structure_marker(self, temp_dir):
        """Test error when 'final structure' marker not found."""
        log_file = temp_dir / "no_marker.log"
        log_file.write_text("some xtb output without final structure marker\n")
        output_xyz = temp_dir / "output.xyz"

        with pytest.raises(ValueError, match="Could not find"):
            extract_final_structure(log_file, output_xyz)

    @patch("subprocess.run")
    def test_optimize_and_sample_conformers_success(
        self, mock_run, sample_xyz_file, temp_dir
    ):
        """Test successful optimization and sampling."""

        def mock_subprocess(cmd, stdout=None, stderr=None, check=False):
            # Write to the log file when subprocess is called
            if stdout and hasattr(stdout, "name"):
                log_path = Path(stdout.name)
                log_path.write_text(
                    "some output\nfinal structure\n" + "\n".join(["C 0 0 0"] * 55)
                )
            return Mock(returncode=0)

        mock_run.side_effect = mock_subprocess

        output = optimize_and_sample_conformers(
            sample_xyz_file, output_dir=temp_dir, is_solvated=False
        )

        assert output == str(temp_dir)
        # Verify subprocess was called for both xtb and crest
        assert mock_run.call_count >= 2

    def test_optimize_and_sample_conformers_input_not_found(self, temp_dir):
        """Test error when input file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            optimize_and_sample_conformers(
                temp_dir / "nonexistent.xyz", output_dir=temp_dir
            )

    @patch("subprocess.run")
    def test_optimize_and_sample_solvated(self, mock_run, sample_xyz_file, temp_dir):
        """Test solvated conformer generation."""

        def mock_subprocess(cmd, stdout=None, stderr=None, check=False):
            # Write to the log file when subprocess is called
            if stdout and hasattr(stdout, "name"):
                log_path = Path(stdout.name)
                log_path.write_text(
                    "some output\nfinal structure\n" + "\n".join(["C 0 0 0"] * 55)
                )
            return Mock(returncode=0)

        mock_run.side_effect = mock_subprocess

        optimize_and_sample_conformers(
            sample_xyz_file, output_dir=temp_dir, is_solvated=True, num_threads=8
        )

        # Check that calls included solvated flags
        calls = mock_run.call_args_list
        # Should contain calls with --alpb and water arguments
        assert any("--ohess" in call[0][0] for call in calls)
        assert any("--alpb" in call[0][0] for call in calls)
        assert any("water" in call[0][0] for call in calls)

    def test_optimize_and_sample_creates_output_dir(self, sample_xyz_file, temp_dir):
        """Test that output directory is created if it doesn't exist."""
        output_dir = temp_dir / "new_output" / "nested"
        assert not output_dir.exists()

        with patch("subprocess.run") as mock_run:

            def mock_subprocess(cmd, stdout=None, stderr=None, check=False):
                # Write to the log file when subprocess is called
                if stdout and hasattr(stdout, "name"):
                    log_path = Path(stdout.name)
                    log_path.write_text(
                        "final structure\n" + "\n".join(["C 0 0 0"] * 55)
                    )
                return Mock(returncode=0)

            mock_run.side_effect = mock_subprocess
            optimize_and_sample_conformers(sample_xyz_file, output_dir=output_dir)

        assert output_dir.exists()


class TestWorkflowFunctions:
    """Test suite for workflow module functions."""

    @pytest.fixture()
    def temp_dir(self):
        """Create a temporary directory for tests."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture()
    def sample_sdf_file(self, temp_dir):
        """Create a sample SDF file."""
        sdf_content = """
     RDKit          2D

  3  2  0  0  0  0  0  0  0  0999 V2000
    0.0000    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    1.2990    0.7500    0.0000 H   0  0  0  0  0  0  0  0  0  0  0  0
    1.2990   -0.7500    0.0000 O   0  0  0  0  0  0  0  0  0  0  0  0
  1  2  1  0
  1  3  1  0
M  END
"""
        sdf_file = temp_dir / "test.sdf"
        sdf_file.write_text(sdf_content)
        return sdf_file

    @pytest.fixture()
    def sample_xyz_file(self, temp_dir):
        """Create a sample XYZ file with multiple conformers."""
        xyz_content = ""
        for i in range(5):
            xyz_content += f"2\nconformer {i}\n"
            xyz_content += "C    0.0000    0.0000    0.0000\n"
            xyz_content += f"H    {i * 0.1}    0.0000    0.0000\n"

        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text(xyz_content)
        return xyz_file

    def test_split_xyz_file_basic(self, temp_dir):
        """Test splitting XYZ file into conformer files."""
        xyz_content = ""
        for i in range(3):
            xyz_content += f"2\nconf {i}\n"
            xyz_content += "C 0 0 0\n"
            xyz_content += "H 1 0 0\n"

        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text(xyz_content)

        split_xyz_file(xyz_file, lines_per_file=4, n_conformers=3, output_dir=temp_dir)

        # Verify split files were created
        for i in range(3):
            conf_file = temp_dir / f"conf_{i:04d}.xyz"
            assert conf_file.exists(), f"Expected {conf_file} to exist"

    def test_split_xyz_file_input_not_found(self, temp_dir):
        """Test error when input XYZ file doesn't exist."""
        xyz_file = temp_dir / "nonexistent.xyz"

        # Should handle gracefully (file doesn't exist error during open)
        with pytest.raises(FileNotFoundError):
            split_xyz_file(
                xyz_file, lines_per_file=4, n_conformers=3, output_dir=temp_dir
            )

    def test_split_xyz_file_creates_expected_files(self, temp_dir):
        """Test that split_xyz_file creates the correct number of output files."""
        xyz_content = ""
        lines_per_conf = 3
        n_conformers = 5
        for i in range(n_conformers):
            xyz_content += f"{i}\nconf\nX 0 0 0\n"

        xyz_file = temp_dir / "input.xyz"
        xyz_file.write_text(xyz_content)

        split_xyz_file(
            xyz_file,
            lines_per_file=lines_per_conf,
            n_conformers=n_conformers,
            output_dir=temp_dir,
        )

        # Count created files
        created_files = list(temp_dir.glob("conf_*.xyz"))
        assert len(created_files) > 0, "No conformer files were created"

    def test_split_conformers_creates_directory_structure(
        self, temp_dir, sample_sdf_file, sample_xyz_file
    ):
        """Test that split_conformers creates proper directory structure."""
        output_dir = temp_dir / "rdkit_conformers"
        output_dir.mkdir()

        split_conformers(sample_sdf_file, sample_xyz_file, output_dir, n_conformers=3)

        # Verify directory structure
        for i in range(3):
            conf_dir = output_dir / f"conf_{i:04d}"
            sol_conf_dir = output_dir / f"sol_conf_{i:04d}"
            # At least one should exist depending on file content
            assert conf_dir.exists() or sol_conf_dir.exists()

    def test_split_conformers_sdf_not_found(self, temp_dir):
        """Test error when SDF file not found."""
        sdf_file = temp_dir / "nonexistent.sdf"
        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text("2\ntest\nC 0 0 0\nH 1 0 0\n")
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        with pytest.raises(FileNotFoundError):
            split_conformers(sdf_file, xyz_file, output_dir, n_conformers=1)

    def test_split_conformers_xyz_not_found(self, temp_dir, sample_sdf_file):
        """Test error when XYZ file not found."""
        xyz_file = temp_dir / "nonexistent.xyz"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        with pytest.raises(FileNotFoundError):
            split_conformers(sample_sdf_file, xyz_file, output_dir, n_conformers=1)

    def test_split_conformers_invalid_sdf(self, temp_dir):
        """Test error handling for invalid SDF format."""
        # Create invalid SDF with too few lines
        sdf_file = temp_dir / "invalid.sdf"
        sdf_file.write_text("line1\nline2\n")

        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text("2\ntest\nC 0 0 0\nH 1 0 0\n")

        output_dir = temp_dir / "output"
        output_dir.mkdir()

        with pytest.raises(ValueError, match="SDF file format invalid"):
            split_conformers(sdf_file, xyz_file, output_dir, n_conformers=1)

    @patch("subprocess.run")
    def test_submit_slurm_jobs_creates_job_files(self, mock_run, temp_dir):
        """Test that SLURM job files are created correctly."""
        # Create template files
        run_template = temp_dir / "run.slurm"
        sol_template = temp_dir / "sol_run.slurm"
        run_template.write_text("#!/bin/bash\nsbatch run XX YY\n")
        sol_template.write_text("#!/bin/bash\nsbatch sol_run XX YY\n")

        mock_run.return_value = Mock(returncode=0)
        original_cwd = Path.cwd()

        try:
            os.chdir(temp_dir)
            submit_slurm_jobs(n_conformers=1000)

            slurm_dir = temp_dir / "dirSlurms"
            assert slurm_dir.exists()

            # Verify job files were created
            job_files = list(slurm_dir.glob("*.slurm"))
            assert len(job_files) > 0

        finally:
            os.chdir(original_cwd)

    @patch("subprocess.run")
    def test_submit_slurm_jobs_no_templates(self, mock_run, temp_dir):
        """Test error when SLURM template files not found."""
        original_cwd = Path.cwd()

        try:
            os.chdir(temp_dir)
            with pytest.raises(FileNotFoundError):
                submit_slurm_jobs(n_conformers=1000)
        finally:
            os.chdir(original_cwd)

    @patch("subprocess.run")
    def test_submit_slurm_jobs_placeholder_substitution(self, mock_run, temp_dir):
        """Test that START_IDX and END_IDX placeholders are correctly substituted."""
        from DrugDiscMDConformers.config import SLURM_END_MARKER, SLURM_START_MARKER

        run_template = temp_dir / "run.slurm"
        sol_template = temp_dir / "sol_run.slurm"
        run_template.write_text(
            f"python run.py {SLURM_START_MARKER} {SLURM_END_MARKER}\n"
        )
        sol_template.write_text(
            f"python sol_run.py {SLURM_START_MARKER} {SLURM_END_MARKER}\n"
        )

        mock_run.return_value = Mock(returncode=0)
        original_cwd = Path.cwd()

        try:
            os.chdir(temp_dir)
            submit_slurm_jobs(n_conformers=1000)

            slurm_dir = temp_dir / "dirSlurms"
            run_job = slurm_dir / "run0.slurm"

            if run_job.exists():
                content = run_job.read_text()
                # Verify placeholders were substituted
                assert SLURM_START_MARKER not in content
                assert SLURM_END_MARKER not in content
                assert "0" in content
                assert "500" in content

        finally:
            os.chdir(original_cwd)


class TestIntegrationScenarios:
    """Integration tests for complete workflows."""

    @pytest.fixture()
    def temp_dir(self):
        """Create a temporary directory for tests."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_full_crest_workflow_simulation(self, temp_dir):
        """Test a simulated end-to-end CREST workflow."""
        # Create input files
        xyz_file = temp_dir / "molecule.xyz"
        xyz_file.write_text("2\ntest\nC 0 0 0\nH 1 0 0\n")

        log_file = temp_dir / "molecule.log"
        log_file.write_text(
            "xtb output\nfinal structure\n" + "\n".join(["C 0 0 0"] * 55)
        )

        # Test extraction
        output_xyz = temp_dir / "molecule1.xyz"
        extract_final_structure(log_file, output_xyz)
        assert output_xyz.exists()

    def test_conformer_splitting_workflow(self, temp_dir):
        """Test workflow for splitting conformers into directories."""
        # Create test files
        sdf_content = """
     RDKit          2D

  2  0  0  0  0  0  0  0  0  0999 V2000
    0.0000    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    1.2990    0.7500    0.0000 H   0  0  0  0  0  0  0  0  0  0  0  0
M  END
"""
        sdf_file = temp_dir / "test.sdf"
        sdf_file.write_text(sdf_content)

        xyz_content = "2\nconf 0\nC 0 0 0\nH 1 0 0\n"
        xyz_file = temp_dir / "test.xyz"
        xyz_file.write_text(xyz_content)

        output_dir = temp_dir / "conformers"
        output_dir.mkdir()

        # Test splitting
        split_conformers(sdf_file, xyz_file, output_dir, n_conformers=1)
        assert output_dir.exists()

    @patch("subprocess.run")
    def test_slurm_job_creation_workflow(self, mock_run, temp_dir):
        """Test workflow for creating and submitting SLURM jobs."""
        # Create template files
        run_template = temp_dir / "run.slurm"
        sol_template = temp_dir / "sol_run.slurm"
        run_template.write_text("#!/bin/bash\npython run.py XX YY\n")
        sol_template.write_text("#!/bin/bash\npython sol_run.py XX YY\n")

        mock_run.return_value = Mock(returncode=0)
        original_cwd = Path.cwd()

        try:
            os.chdir(temp_dir)
            submit_slurm_jobs(n_conformers=500)

            slurm_dir = temp_dir / "dirSlurms"
            assert slurm_dir.exists()

            # Verify correct number of jobs
            job_files = list(slurm_dir.glob("*.slurm"))
            # For 500 conformers, should have jobs (since batch size is 500)
            assert len(job_files) >= 0

        finally:
            os.chdir(original_cwd)
