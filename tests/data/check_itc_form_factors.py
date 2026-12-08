"""Check the transcribed ITC Vol. C section 4.4.5 form-factor tables.

Run from the repository root with ``uv run python tests/data/check_itc_form_factors.py``.

Reads the transcription ``itc_form_factors.json`` next to this script and prints:

1. for every <j0> entry, A + B + C + D, and every entry outside 1 ± 0.003;
2. for the rare earths of ``qespace_cft`` (Ce, Pr, Nd, Sm, Tb, Dy, Ho, Er, Tm, Yb):
   every coefficient that differs from ``qespace_cft.tables._IONS`` (the trivalent
   entry, or the divalent one where only 2+ is printed), beyond the rounding of the
   printed value.

``_IONS`` is read from the source text with ``ast``; it is not imported. The
comparison files are only read, never changed.

Up to commit 63a0fe6 the script also compared every charge state printed for these
ions with v1's file ``qespace_cef/atoms-form-factors.txt``, removed with v1 (Q165).
Its result there: of 476 coefficients, 5 differ beyond the printed rounding, the
sign of <j6> A of Nd3+, Sm2+, Er2+, Tm2+ and Tm3+ (ITC positive, v1 negative).
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUM_TOLERANCE = 0.003
RARE_EARTHS = ["Ce", "Pr", "Nd", "Sm", "Tb", "Dy", "Ho", "Er", "Tm", "Yb"]
COEFFS = ["A", "a", "B", "b", "C", "c", "D"]


def report(line: str = "") -> None:
    """Print one line as ASCII: the typographic minus and plus-minus become '-' and '+/-'."""
    print(line.replace("−", "-").replace("±", "+/-"))


def to_float(text: str) -> float:
    return float(text.replace("−", "-"))


def decimals(text: str) -> int:
    return len(text.split(".")[1]) if "." in text else 0


def within_rounding(printed: str, value: float) -> bool:
    """True when ``value`` rounds to the printed string."""
    half_unit = 0.5 * 10 ** (-decimals(printed))
    return abs(to_float(printed) - value) <= half_unit + 1e-12


def load_ions() -> dict:
    tree = ast.parse((ROOT / "qespace_cft" / "tables.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "_IONS" for t in node.targets
        ):
            return ast.literal_eval(node.value)
    raise SystemExit("_IONS not found in qespace_cft/tables.py")


def check_sums(data: dict) -> tuple[int, list]:
    outside = []
    count = 0
    for series, tables in data["series"].items():
        table = tables.get("j0")
        if table is None:
            continue
        for ion, row in table["ions"].items():
            count += 1
            values = dict(zip(table["columns"], row))
            total = sum(to_float(values[c]) for c in ("A", "B", "C", "D"))
            if abs(total - 1.0) > SUM_TOLERANCE:
                outside.append((series, table["table"], ion, total))
    return count, outside


def itc_rare_earth_key(table: dict, element: str) -> tuple[str | None, str]:
    """The trivalent key of the element, or its divalent key when no 3+ is printed."""
    for charge, note in (("3", ""), ("2", " (3+ not printed; 2+ used)")):
        if f"{element}{charge}" in table["ions"]:
            return f"{element}{charge}", note
    return None, ""


def coefficient_values(table: dict, ion: str) -> dict:
    return dict(zip(table["columns"], table["ions"][ion]))


def main() -> int:
    data = json.loads((HERE / "itc_form_factors.json").read_text(encoding="utf-8"))
    ions = load_ions()

    report("== <j0> sums: A + B + C + D against 1 ± %g" % SUM_TOLERANCE)
    count, outside = check_sums(data)
    report(f"checked {count} <j0> entries, {len(outside)} outside")
    for series, table, ion, total in outside:
        report(f"  {series} table {table} {ion}: sum = {total:.4f}, off by {total - 1:+.4f}")

    rare = data["series"].get("rare_earths", {})
    report("\n== rare earths against qespace_cft._IONS (trivalent entries, j0 and j2)")
    compared = differs = 0
    for element in RARE_EARTHS:
        if element == "Pr" and "Pr3" not in rare.get("j0", {}).get("ions", {}):
            report("  Pr: not printed in the ITC rare-earth tables")
            continue
        for table_key in ("j0", "j2"):
            table = rare.get(table_key)
            if table is None:
                continue
            key, note = itc_rare_earth_key(table, element)
            if key is None:
                report(f"  {element} {table_key}: not printed")
                continue
            if element in ions and table_key in ions[element]:
                if note:
                    report(f"  {element} {table_key}: compared with ITC {key}{note}")
                row = ions[element][table_key]
                printed = coefficient_values(table, key)
                for coeff, value in zip(COEFFS, row):
                    compared += 1
                    text = printed[coeff]
                    if not within_rounding(text, value):
                        differs += 1
                        report(
                            f"  {element} {table_key} {coeff}: ITC {key} {text}  _IONS {value}{note}"
                        )
            else:
                report(f"  {element} {table_key}: no entry in _IONS")
    report(f"  compared {compared} coefficients, {differs} differ beyond the printed rounding")
    return 0


if __name__ == "__main__":
    sys.exit(main())
