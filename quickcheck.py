"""Offline entry point for the two preprints. Python 3.9+, no installations."""
import hashlib
import subprocess
import sys
from ast import literal_eval
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOUR = ROOT / "four-terminal"


def verify(base, manifest):
    """Check the original paper, code and certificate files in each edition."""
    rows = (base / manifest).read_text(encoding="utf-8").splitlines()
    seen = set()
    for row in rows:
        digest, name = row.split("  ", 1)
        file = (base / name).resolve()
        if file in seen or base not in file.parents:
            raise ValueError(f"Invalid entry in {manifest}: {name}")
        seen.add(file)
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed file: {file.relative_to(ROOT)}")
    if len(seen) != 40:
        raise ValueError(f"Expected 40 distinct files in {manifest}")
    print(f"OK  {(base / manifest).relative_to(ROOT)} ({len(seen)} files)", flush=True)


def table_example():
    """Compute the one-copy sign directly from the recorded 15 weights."""
    # Four-terminal paper, Eq. (2). Equal digits denote the same component.
    order = "0000 0003 0020 0022 0023 0100 0101 0103 0110 0111 0113 0120 0121 0122 0123"
    log = (FOUR / "checks/expected/powers.log").read_text(encoding="utf-8")
    lines = [s for s in log.splitlines() if s.startswith("V [")]
    if len(lines) != 1:
        raise ValueError("Expected one V weight vector in powers.log")
    weights = literal_eval(lines[0][2:])
    if len(weights) != 15 or not all(type(w) is int and w > 0 for w in weights):
        raise ValueError("Expected 15 positive integer weights for V")
    cells = [0] * 4
    for (a, b, c, d), mass in zip(order.split(), weights):
        cells[2 * (a == b) + (c == d)] += mass
    neither, only_y, only_x, both = cells
    cov = Fraction(both * neither - only_x * only_y, sum(cells) ** 2)
    if cells != [48, 119, 119, 211] or cov != Fraction(-4033, 247009):
        raise ValueError(f"Unexpected V example: {cells}, {cov}")
    print(f"OK  Abstract V, one copy: cells {cells}, covariance {cov}")


def main():
    if sys.version_info < (3, 9):
        sys.exit("Use Python 3.9 or newer.")
    verify(ROOT, "checks/forests-v2.sha256")
    verify(FOUR, "SHA256SUMS")
    for name in ("partition.py", "path_limit.py"):
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "checks" / name)],
                       cwd=ROOT, check=True)
    table_example()
    print("Quick checks passed. Full enumerations, parallel powers and Lean were not run.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, SyntaxError, subprocess.CalledProcessError) as error:
        sys.exit(f"Check failed: {error}")
