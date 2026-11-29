"""
EverNote — Python-to-Prolog Bridge Verification Script (Task 3)
Demonstrates calling a declarative Prolog rule from Python.
"""

from pathlib import Path
import shutil
import subprocess


PROLOG_FILE = Path(__file__).resolve().parent.parent / "prolog" / "sample_rule.pl"


def query_prolog_access(asker: str, entry_id: str) -> bool:
    """Queries Prolog to determine whether `asker` is permitted to read `entry_id`."""
    # Method 1: PySwip library (primary embedded bridge)
    try:
        from pyswip import Prolog  # type: ignore

        prolog = Prolog()
        prolog.consult(PROLOG_FILE.as_posix())
        results = list(prolog.query(f"can_read({asker}, {entry_id})"))
        return len(results) > 0
    except Exception:
        pass

    # Method 2: Direct SWI-Prolog CLI subprocess fallback
    swipl_bin = shutil.which("swipl")
    if swipl_bin:
        goal = f"consult('{PROLOG_FILE.as_posix()}'), (can_read({asker}, {entry_id}) -> writeln(true) ; writeln(false)), halt."
        proc = subprocess.run([swipl_bin, "-q", "-g", goal], capture_output=True, text=True, check=False)
        return proc.stdout.strip().lower() == "true"

    raise RuntimeError(
        "SWI-Prolog runtime not found. Install SWI-Prolog (swipl) and run `pip install -r requirements.txt`."
    )


if __name__ == "__main__":
    print("=== EverNote Python -> Prolog Access Bridge Test ===")
    test_cases = [
        ("maria", "entry_01"),  # Allowed (family + frozen)
        ("maria", "entry_02"),  # Allowed (business + always)
        ("maria", "entry_03"),  # Denied  (no rule for private_diary -> deny-by-default)
        ("stranger", "entry_01"),  # Denied  (unregistered asker)
    ]

    for asker_name, target_entry in test_cases:
        allowed = query_prolog_access(asker_name, target_entry)
        verdict = "ALLOW" if allowed else "DENY"
        print(f"Asker: {asker_name:<10} | Entry: {target_entry:<10} -> {verdict}")