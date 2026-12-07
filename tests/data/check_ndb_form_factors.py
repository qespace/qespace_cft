"""Check the transcribed Neutron Data Booklet section 2.5 form-factor tables.

Run from the repository root with ``uv run python tests/data/check_ndb_form_factors.py``.

Reads the transcription ``ndb_form_factors.json`` next to this script, and the ITC
transcription ``itc_form_factors.json`` for the cross-check. It prints:

1. for every booklet <j0> entry, A + B + C + D, and every entry outside 1 ± 0.003;
2. for every series and table that both sources print: every coefficient that differs
   between them by more than half a unit of the less precise printed value; an ion
   the booklet prints twice (Nd2) is compared with the ITC row it agrees with best;
3. ions and tables that only one of the two sources prints;
4. for the rare earths of ``qespace_cft``: the booklet's <j0> and <j2> against
   ``_IONS``, and the booklet's <j0> to <j6> against v1's file
   ``qespace_cef/atoms-form-factors.txt``, beyond the rounding of the printed value.

5. for every <j4> and <j6> row of both books, the sum A + B + C + D (the s^2 coefficient
   of the fit), printed for each table where it lies outside the table's median
   plus or minus 5 times its median absolute deviation.

Differences in part 2 are labelled "reference: booklet" for the ten sign disputes
listed in ``ndb_form_factors.json`` (``reference_booklet``) and "reference: ITC" for the rest.

Helpers are imported from ``check_itc_form_factors.py`` in the same folder.
The comparison files are only read, never changed.
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

from check_itc_form_factors import (
    COEFFS,
    RARE_EARTHS,
    SUM_TOLERANCE,
    check_sums,
    coefficient_values,
    decimals,
    itc_rare_earth_key,
    load_ions,
    load_v1,
    to_float,
    v1_mismatches,
    within_rounding,
)

HERE = Path(__file__).resolve().parent
ROW = re.compile(r"^(.+?) \(row (\d+)\)$")


def report(line: str = "") -> None:
    """Print one line as ASCII: the typographic minus and plus-minus become '-' and '+/-'."""
    print(line.replace("−", "-").replace("±", "+/-"))


def base_key(key: str) -> str:
    """'Nd2 (row 2)' -> 'Nd2'; other keys are returned unchanged."""
    match = ROW.match(key)
    return match.group(1) if match else key


def row_number(key: str) -> int | None:
    match = ROW.match(key)
    return int(match.group(2)) if match else None


def rounding_limit(first: str, second: str) -> float:
    """Half a unit of the less precise of two printed values."""
    return 0.5 * 10 ** (-min(decimals(first), decimals(second))) + 1e-12


def differing(booklet: dict, itc: dict) -> list[tuple[str, str, str]]:
    """Coefficients (name, booklet text, ITC text) that differ beyond the rounding."""
    out = []
    for coeff in COEFFS:
        if coeff in booklet and coeff in itc:
            first, second = booklet[coeff], itc[coeff]
            if abs(to_float(first) - to_float(second)) > rounding_limit(first, second):
                out.append((coeff, first, second))
    return out


def best_row(keys: list[str], values: dict, reference: dict) -> str:
    """The booklet row (of several for one ion) that agrees best with the reference."""
    return min(keys, key=lambda k: len(differing(coefficient_values(values, k), reference)))


def check_sums_section(booklet: dict) -> None:
    report("== <j0> sums: A + B + C + D against 1 ± %g" % SUM_TOLERANCE)
    count, outside = check_sums(booklet)
    report(f"checked {count} <j0> entries, {len(outside)} outside")
    for series, table, ion, total in outside:
        report(f"  {series} table {table} {ion}: sum = {total:.4f}, off by {total - 1:+.4f}")


def check_against_itc(booklet: dict, itc: dict) -> None:
    report("\n== booklet against ITC 4.4.5, every series and table both print")
    booklet_cells = {
        (c["series"], c["table"], c["ion"], c["coefficient"]) for c in booklet["reference_booklet"]
    }
    compared = differs = 0
    for series, tables in booklet["series"].items():
        for table_key, btable in tables.items():
            itable = itc["series"].get(series, {}).get(table_key)
            label = f"{series} {table_key}"
            if itable is None:
                report(f"  {label}: printed only in the booklet ({btable['table']})")
                continue
            bkeys = list(btable["ions"])
            ikeys = list(itable["ions"])
            bases = {base_key(k) for k in bkeys}
            for ion in sorted(bases - set(ikeys)):
                report(f"  {label}: {ion} printed only in the booklet")
            for ion in sorted(set(ikeys) - bases):
                report(f"  {label}: {ion} printed only in ITC")
            for ion in ikeys:
                candidates = [k for k in bkeys if base_key(k) == ion]
                if not candidates:
                    continue
                reference = coefficient_values(itable, ion)
                chosen = best_row(candidates, btable, reference)
                values = coefficient_values(btable, chosen)
                compared += 1
                note = (
                    f" (booklet {chosen}, row {row_number(chosen)} of {len(candidates)})"
                    if len(candidates) > 1
                    else ""
                )
                for coeff, first, second in differing(values, reference):
                    differs += 1
                    source = (
                        "booklet" if (series, table_key, ion, coeff) in booklet_cells else "ITC"
                    )
                    report(
                        f"  {label} {ion} {coeff}: booklet {first}  ITC {second}"
                        f"  (limit {rounding_limit(first, second):g}){note}  reference: {source}"
                    )
    report(f"  compared {compared} ion rows; {differs} coefficients differ beyond the rounding")


def s2_sum(table: dict, ion: str) -> float:
    """A + B + C + D: the s^2 coefficient of the fit of a <j_l> row (l = 4 or 6)."""
    values = coefficient_values(table, ion)
    return sum(to_float(values[c]) for c in ("A", "B", "C", "D"))


def check_s2(booklet: dict, itc: dict) -> None:
    """Flag <j4> and <j6> rows whose s^2 sum is far from the rest of their table.

    The range is the table's median plus or minus 5 times its median absolute deviation
    (MAD), over all rows of the table, duplicated ions included.
    """
    report("\n== s2 sums A + B + C + D of the <j4> and <j6> rows: median +/- 5 MAD of each table")
    disputes = {(c["series"], c["table"], c["ion"]) for c in booklet["reference_booklet"]}
    for name, source in (("booklet", booklet), ("ITC", itc)):
        for series, tables in source["series"].items():
            for table_key in ("j4", "j6"):
                table = tables.get(table_key)
                if table is None:
                    continue
                sums = {ion: s2_sum(table, ion) for ion in table["ions"]}
                median = statistics.median(sums.values())
                mad = statistics.median(abs(v - median) for v in sums.values())
                outside = [(ion, v) for ion, v in sums.items() if abs(v - median) > 5 * mad]
                report(
                    f"  {name} {series} {table_key}: {len(sums)} rows, median {median:+.4f}, "
                    f"range +/-{5 * mad:.4f}, {len(outside)} outside"
                )
                for ion, value in outside:
                    tag = (
                        " (one of the ten sign disputes)"
                        if (series, table_key, ion) in disputes
                        else ""
                    )
                    report(f"    {ion}: sum {value:+.4f}, off by {value - median:+.4f}{tag}")


def check_rare_earths(booklet: dict) -> None:
    ions = load_ions()
    v1 = load_v1()
    rare = booklet["series"]["rare_earths"]

    report("\n== booklet rare earths against qespace_cft._IONS (<j0>, <j2>)")
    compared = differs = 0
    for element in RARE_EARTHS:
        for table_key in ("j0", "j2"):
            table = rare.get(table_key)
            key, note = itc_rare_earth_key(table, element) if table else (None, "")
            if key is None:
                report(f"  {element} {table_key}: not printed in the booklet")
                continue
            if element not in ions or table_key not in ions[element]:
                report(f"  {element} {table_key}: no entry in _IONS")
                continue
            if note:
                report(f"  {element} {table_key}: compared with booklet {key}{note}")
            row = ions[element][table_key]
            printed = coefficient_values(table, key)
            for coeff, value in zip(COEFFS, row):
                compared += 1
                if not within_rounding(printed[coeff], value):
                    differs += 1
                    report(
                        f"  {element} {table_key} {coeff}: booklet {key} {printed[coeff]}  _IONS {value}"
                    )
    report(f"  compared {compared} coefficients, {differs} differ beyond the printed rounding")

    report("\n== booklet rare earths against v1 (atoms-form-factors.txt), every charge state")
    compared = differs = 0
    for table_key in ("j0", "j2", "j4", "j6"):
        table = rare.get(table_key)
        if table is None:
            continue
        for element in RARE_EARTHS:
            pattern = re.compile(rf"^{element}\d( \(row \d+\))?$")
            for key in [k for k in table["ions"] if pattern.match(k)]:
                printed = coefficient_values(table, key)
                entries = v1.get((table_key, base_key(key)), [])
                if not entries:
                    report(f"  {key} {table_key}: not in v1")
                    continue
                row = row_number(key)
                if row is not None and row <= len(entries):
                    index = row - 1
                else:
                    index = min(
                        range(len(entries)), key=lambda i: v1_mismatches(printed, entries[i])
                    )
                entry = entries[index]
                occurrence = f" (v1 line {index + 1} of {len(entries)})" if len(entries) > 1 else ""
                for coeff in COEFFS:
                    if coeff not in entry:
                        continue
                    compared += 1
                    if not within_rounding(printed[coeff], to_float(entry[coeff])):
                        differs += 1
                        report(
                            f"  {key} {table_key} {coeff}: booklet {printed[coeff]}  v1 {entry[coeff]}{occurrence}"
                        )
    report(f"  compared {compared} coefficients, {differs} differ beyond the printed rounding")


def main() -> int:
    booklet = json.loads((HERE / "ndb_form_factors.json").read_text(encoding="utf-8"))
    itc = json.loads((HERE / "itc_form_factors.json").read_text(encoding="utf-8"))
    check_sums_section(booklet)
    check_against_itc(booklet, itc)
    check_s2(booklet, itc)
    check_rare_earths(booklet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
