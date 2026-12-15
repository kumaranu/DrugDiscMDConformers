from __future__ import annotations

import os
import re
import sys
from pathlib import Path

###########################################################################
#                                                                         #
# This script extracts the energies for the non solvated xtb calculations #
#                                                                         #
###########################################################################


os.chdir("molecular_files")
os.chdir("rdkit_conformers")
nums = [f"{i:04d}" for i in range(int(sys.argv[1]))]
for num in nums:
    os.chdir(f"conf_{num}")
    with Path(f"conf_{num}.log").open() as f:
        inf = f.read()
    energy = re.findall(r"TOTAL ENERGY\s+(\S+)\s+\S+\s+\S+", inf)
    if energy:
        print(num, energy[0])  # noqa: T201
    os.chdir("../../../")
os.chdir("../../../")
os.chdir("../../../")
