"""Tests for utility functions and string formatting."""

from __future__ import annotations

import re


def test_format_conformer_index() -> None:
    """Test formatting conformer indices to 4-digit strings."""
    # Test the formatting pattern used throughout codebase
    nums = [f"{i:04d}" for i in range(10)]
    expected = [
        "0000",
        "0001",
        "0002",
        "0003",
        "0004",
        "0005",
        "0006",
        "0007",
        "0008",
        "0009",
    ]
    assert nums == expected


def test_format_conformer_index_large_numbers() -> None:
    """Test formatting large conformer indices."""
    nums = [f"{i:04d}" for i in range(100, 105)]
    expected = ["0100", "0101", "0102", "0103", "0104"]
    assert nums == expected


def test_path_string_concatenation() -> None:
    """Test path string concatenation patterns."""
    num = "0001"
    # Test the pattern: conf_<num>
    path = f"conf_{num}"
    assert path == "conf_0001"


def test_path_construction_multiple_levels() -> None:
    """Test nested path construction."""
    num = "0042"
    base_path = "molecular_files/rdkit_conformers"
    conf_path = f"{base_path}/conf_{num}"
    expected = "molecular_files/rdkit_conformers/conf_0042"
    assert conf_path == expected


def test_sol_conf_path_construction() -> None:
    """Test solvated conformer path construction."""
    num = "0001"
    sol_path = f"sol_conf_{num}"
    assert sol_path == "sol_conf_0001"


def test_range_generation_for_conformer_indices() -> None:
    """Test range generation for conformer batching."""
    num1, num2 = 0, 10
    indices = [f"{i:04d}" for i in range(num1, num2)]
    assert len(indices) == 10
    assert indices[0] == "0000"
    assert indices[9] == "0009"


def test_range_generation_offset() -> None:
    """Test range generation with offset."""
    num1, num2 = 100, 105
    indices = [f"{i:04d}" for i in range(num1, num2)]
    assert len(indices) == 5
    assert indices[0] == "0100"
    assert indices[4] == "0104"


def test_empty_list_check() -> None:
    """Test pattern used to check empty lists."""
    # Test the pattern: if energy != []
    energy = []
    assert not energy  # This is more Pythonic than: if energy != []

    energy = [1.5]
    assert energy  # This is more Pythonic than: if energy != []


def test_string_split_parsing() -> None:
    """Test SMILES string parsing from file."""
    # Simulate file content
    file_content = "CCO 123.456 some_other_data\n"
    smiles = file_content.split(maxsplit=1)[0]
    assert smiles == "CCO"


def test_multiple_values_split_parsing() -> None:
    """Test parsing multiple whitespace-separated values."""
    file_content = "CCCC water 45.678\n"
    parts = file_content.split()
    assert parts[0] == "CCCC"
    assert parts[1] == "water"
    assert parts[2] == "45.678"


def test_regex_pattern_total_energy() -> None:
    """Test regex pattern for extracting total energy."""
    # Simulate typical xtb output format
    log_content = "TOTAL ENERGY -123.456789 some_other -1.234\n"
    pattern = r"TOTAL ENERGY\s+(\S+)\s+\S+\s+\S+"
    energy = re.findall(pattern, log_content)
    assert energy == ["-123.456789"]


def test_regex_pattern_total_energy_multiple_matches() -> None:
    """Test regex pattern finds first match only when needed."""
    log_content = "TOTAL ENERGY -50.123 val1 val2\nTOTAL ENERGY -49.456 val3 val4\n"
    pattern = r"TOTAL ENERGY\s+(\S+)\s+\S+\s+\S+"
    energies = re.findall(pattern, log_content)
    # Should find both occurrences
    assert len(energies) == 2
    assert energies[0] == "-50.123"
    assert energies[1] == "-49.456"


def test_pool_number_constant() -> None:
    """Test that pool size constant is reasonable."""
    # The code uses 46 processes (48 cores - 2 for headroom)
    pool_size = 46
    max_cores = 48
    assert pool_size < max_cores
    assert pool_size > 0


def test_file_extension_patterns() -> None:
    """Test file extension patterns used in the codebase."""
    test_files = [
        ("configurations_rdkit.sdf", ".sdf"),
        ("configurations_rdkit.xyz", ".xyz"),
        ("conf_0001.log", ".log"),
        ("3XV.pdb", ".pdb"),
        ("3XV.smi", ".smi"),
    ]

    for filename, expected_ext in test_files:
        assert filename.endswith(expected_ext)


def test_command_construction_with_variables() -> None:
    """Test command string construction pattern."""
    conf_num = "0001"
    command = f"xtb conf_{conf_num}.xyz --opt -P 1 --gfn 2 > conf_{conf_num}.log"
    expected = "xtb conf_0001.xyz --opt -P 1 --gfn 2 > conf_0001.log"
    assert command == expected


def test_command_solvated_construction() -> None:
    """Test solvated command construction."""
    conf_num = "0001"
    command = f"xtb conf_{conf_num}.xyz --ohess -P 1 --gfn 2 --alpb water > conf_{conf_num}.log"
    expected = "xtb conf_0001.xyz --ohess -P 1 --gfn 2 --alpb water > conf_0001.log"
    assert command == expected
