"""RDKit-based conformer generation module."""

from __future__ import annotations

from rdkit import Chem
from rdkit.Chem import AllChem, rdDistGeom

from .config import MMFF_THEORY


def confgen(
    smiles: str, outputFile: str, numconf: int, mmTheory: str | None = None
) -> None:
    """Generate molecular conformers from SMILES string.

    This function generates multiple conformers for a molecule using RDKit's
    conformer generation and optimization capabilities.

    Args:
        smiles: SMILES string for the molecule.
        outputFile: Path to output file for conformers (SDF format).
        numconf: Number of conformers to generate. Must be >= 1.
        mmTheory: Molecular mechanics theory to use. Defaults to MMFF_THEORY.

    Raises:
        ValueError: If SMILES is invalid or numconf < 1.
        IOError: If output file cannot be written.

    Returns:
        None. Writes conformers to outputFile.
    """
    if mmTheory is None:
        mmTheory = MMFF_THEORY

    # Input validation
    if not isinstance(smiles, str) or not smiles.strip():
        raise ValueError("SMILES must be a non-empty string")

    if not isinstance(numconf, int) or numconf < 1:
        raise ValueError("numconf must be an integer >= 1")

    if not isinstance(outputFile, str) or not outputFile.strip():
        raise ValueError("outputFile must be a non-empty string")

    # Convert SMILES to molecule
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES string: {smiles}")

    # Add hydrogens
    mol = Chem.AddHs(mol)

    # Generate conformers
    cids = rdDistGeom.EmbedMultipleConfs(mol, numconf)
    if not cids:
        raise ValueError(f"Failed to generate conformers for SMILES: {smiles}")

    # Get MMFF properties and optimize
    props = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant=mmTheory)
    if props is None:
        raise ValueError(f"Could not assign {mmTheory} properties to molecule")

    AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=0, mmffVariant=mmTheory)

    # Write to file
    try:
        w = Chem.SDWriter(outputFile)
        for cid in cids:
            w.write(mol, confId=cid)
        w.close()
    except OSError as e:
        raise OSError(f"Failed to write conformers to {outputFile}: {e}") from e
