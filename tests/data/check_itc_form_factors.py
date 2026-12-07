"""Check the transcribed ITC Vol. C section 4.4.5 form-factor tables.

Run from the repository root with ``uv run python tests/data/check_itc_form_factors.py``.

Reads the transcription ``itc_form_factors.json`` next to this script and prints:

1. for every <j0> entry, A + B + C + D, and every entry outside 1 ± 0.003;
2. for the rare earths of ``qespace_cft`` (Ce, Pr, Nd, Sm, Tb, Dy, Ho, Er, Tm, Yb):
   every coefficient that differs from ``qespace_cft.tables._IONS`` (the trivalent
   entry, or the divalent one where only 2+ is printed), beyond the rounding of the
   printed value;
3. for the same ions, every charge state printed against v1's file
   ``qespace_cef/atoms-form-factors.txt`` (the v1 line that agrees best, where v1
   repeats an ion), beyond the rounding of the printed value.

``_IONS`` is read from the source text with ``ast``; it is not imported. The
comparison files are only read, never changed.
"""

from __future__ import annotations

import ast
import json
import re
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


def load_v1() -> dict:
    """Return {(table, key): [ {coeff: value_text}, ... ]} from v1's file, keys like 'Ce2'.

    One list item per line of the file: v1 repeats some ions (e.g. Nd2 in <j4>).
    """
    entries: dict = {}
    head = re.compile(r"^\{F ([A-Za-z]+)(\d)\s+\d\}\s*(.*)$")
    token = re.compile(r"FFj(\d)([AaBbCcDd])=\s*(-?\d+\.\d+)")
    lines = (
        (ROOT / "qespace_cef" / "atoms-form-factors.txt").read_text(encoding="utf-8").splitlines()
    )
    for line in lines:
        m = head.match(line)
        if not m:
            continue
        key = m.group(1) + m.group(2)
        line_values: dict = {}
        table = None
        for t in token.finditer(m.group(3)):
            table = "j" + t.group(1)
            line_values[t.group(2)] = t.group(3)
        if table is not None:
            entries.setdefault((table, key), []).append(line_values)
    return entries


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


def itc_rare_earth_keys(table: dict, element: str) -> list[str]:
    """Every charge state of the element printed in the table, e.g. ['Nd2', 'Nd3']."""
    pattern = re.compile(rf"^{element}\d$")
    return [key for key in table["ions"] if pattern.match(key)]


def coefficient_values(table: dict, ion: str) -> dict:
    return dict(zip(table["columns"], table["ions"][ion]))


def v1_mismatches(printed: dict, entry: dict) -> int:
    """Number of coefficients of a v1 line that differ from the printed ITC values."""
    return sum(
        1
        for coeff in COEFFS
        if coeff in entry and not within_rounding(printed[coeff], to_float(entry[coeff]))
    )


def main() -> int:
    data = json.loads((HERE / "itc_form_factors.json").read_text(encoding="utf-8"))
    ions = load_ions()
    v1 = load_v1()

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

    report("\n== rare earths against v1 (atoms-form-factors.txt), every charge state printed")
    compared = differs = 0
    for element in RARE_EARTHS:
        for table_key in ("j0", "j2", "j4", "j6"):
            table = rare.get(table_key)
            if table is None:
                continue
            for key in itc_rare_earth_keys(table, element):
                printed = coefficient_values(table, key)
                v1_entries = v1.get((table_key, key), [])
                if not v1_entries:
                    report(f"  {key} {table_key}: not in v1")
                    continue
                index = min(
                    range(len(v1_entries)),
                    key=lambda i: v1_mismatches(printed, v1_entries[i]),
                )
                entry = v1_entries[index]
                occurrence = (
                    f" (v1 line {index + 1} of {len(v1_entries)})" if len(v1_entries) > 1 else ""
                )
                for coeff in COEFFS:
                    if coeff not in entry:
                        continue
                    compared += 1
                    text = printed[coeff]
                    if not within_rounding(text, to_float(entry[coeff])):
                        differs += 1
                        report(
                            f"  {key} {table_key} {coeff}: ITC {text}  v1 {entry[coeff]}{occurrence}"
                        )
    report(f"  compared {compared} coefficients, {differs} differ beyond the printed rounding")
    return 0


if __name__ == "__main__":
    sys.exit(main())
