"""Main script for processing protein-ligand complexes and generating conformers.

This script fetches PDB data, separates protein/ligand structures, converts
the ligand to SMILES format, and generates molecular conformers using RDKit.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import confgen_rdkit
from openbabel import openbabel
from pymol import cmd

logger = logging.getLogger(__name__)


def process_protein_ligand(
    protein_code: str,
    ligand_code: str,
    output_sdf: str,
    num_conformers: int,
) -> None:
    """Process protein-ligand complex and generate conformers.

    This function performs the following steps:
    1. Fetches PDB data for the protein using PyMOL
    2. Separates protein and ligand structures
    3. Converts ligand to SMILES format
    4. Generates molecular conformers using RDKit
    5. Converts conformers to XYZ format for xtb calculations

    Args:
        protein_code: PDB code for the protein (e.g., "4x61").
        ligand_code: 3-letter residue code for the ligand (e.g., "3XV").
        output_sdf: Output filename for conformers (e.g., "configurations_rdkit.sdf").
        num_conformers: Number of conformers to generate.

    Raises:
        FileNotFoundError: If intermediate files cannot be created.
        ValueError: If SMILES extraction fails.
        IOError: If file operations fail.
    """
    if num_conformers < 1:
        raise ValueError("num_conformers must be at least 1")

    pdb_file = f"{protein_code}_clean.pdb"
    ligand_pdb = f"{ligand_code}.pdb"
    ligand_pdb_h = f"{ligand_code}_H.pdb"
    ligand_smi = f"{ligand_code}.smi"

    try:
        logger.info("Fetching protein structure: %s", protein_code)
        cmd.fetch(protein_code)

        logger.info("Extracting protein and ligand structures")
        cmd.select(name="Prot", selection="polymer.protein")
        cmd.select(name="Lig", selection=f"resn {ligand_code}")
        cmd.save(filename=pdb_file, format="pdb", selection="Prot")
        cmd.save(filename=ligand_pdb, format="pdb", selection="Lig")
        cmd.delete("all")

        logger.info("Adding hydrogens to ligand")
        cmd.load(ligand_pdb, "ligandFile")
        cmd.h_add()
        cmd.save(ligand_pdb_h)
        cmd.delete("all")

        logger.info("Converting ligand to SMILES format")
        conv = openbabel.OBConversion()
        conv.OpenInAndOutFiles(ligand_pdb, ligand_smi)
        conv.SetInAndOutFormats("pdb", "smi")
        conv.Convert()
        conv.CloseOutFile()

        logger.info("Converting ligand to XYZ format")
        conv = openbabel.OBConversion()
        conv.OpenInAndOutFiles(ligand_pdb_h, f"{ligand_code}_H.xyz")
        conv.SetInAndOutFormats("pdb", "xyz")
        conv.Convert()
        conv.CloseOutFile()

        logger.info("Generating conformers")
        smi_file = Path(ligand_smi)
        if not smi_file.exists():
            raise FileNotFoundError(f"SMILES file not created: {ligand_smi}")

        with smi_file.open() as f:
            smiles = f.readlines()
            if not smiles:
                raise ValueError(f"Empty SMILES file: {ligand_smi}")
            smiles = smiles[0].split()[0]

        confgen_rdkit.confgen(smiles, output_sdf, num_conformers, mmTheory="MMFF94s")

        logger.info("Converting conformers to XYZ format")
        conv = openbabel.OBConversion()
        conv.OpenInAndOutFiles(output_sdf, output_sdf.replace(".sdf", ".xyz"))
        conv.SetInAndOutFormats("sdf", "xyz")
        conv.Convert()
        conv.CloseOutFile()

        logger.info("Conformer generation completed successfully")

    except Exception as e:
        logger.error("Error during conformer generation: %s", str(e))
        raise


def main() -> None:
    """Main entry point for the script."""
    if len(sys.argv) < 4:
        logger.error(
            "Usage: python main.py <protein_code> <output_sdf> <num_conformers> "
            "[ligand_code]"
        )
        logger.error("Example: python main.py 4x61 configurations_rdkit.sdf 1000 3XV")
        sys.exit(1)

    try:
        protein_code = sys.argv[1]
        output_sdf = sys.argv[2]
        num_conformers = int(sys.argv[3])
        ligand_code = sys.argv[4] if len(sys.argv) > 4 else "3XV"

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )

        process_protein_ligand(protein_code, ligand_code, output_sdf, num_conformers)

    except (IndexError, ValueError) as e:
        logger.error("Error: Invalid arguments - %s", e)
        sys.exit(1)
    except Exception as e:
        logger.error("Error: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
