"""Tests of ``qespace_cft.tables``, the private lookups: every entry equal to v1's.

v1's results (v1 at 8d671d1, see ``_v1_frozen``) are read, frozen, from ``tests/data/v1_references.json``
through ``_v1_frozen``, which mirrors v1's API; nothing imports ``qespace_cef``.
"""

import json
import pathlib
from fractions import Fraction as F

import pytest
from cft import _v1_frozen as v1
from cft._v1_frozen import CEFpars, point_group_synonyms

from qespace_cft import tables

IONS = ["Ce", "Pr", "Nd", "Sm", "Tb", "Dy", "Ho", "Er", "Tm", "Yb"]


def _lm(label):
    """v1's 'B4m3' -> (4, -3)."""
    return (int(label[1]), -int(label[3:]) if label[2] == "m" else int(label[2:]))


@pytest.mark.parametrize("name", IONS)
def test_ion_entries_equal_v1(name):
    """J, gJ, alpha, beta, gamma and the <j0>, <j2> coefficients equal v1's, bit for bit."""
    entry, ion = tables._ion(name), v1.Ion(name)
    assert entry["name"] == name
    assert (entry["J"], entry["gJ"]) == (ion.J, ion.gJ)
    assert (entry["alpha"], entry["beta"], entry["gamma"]) == (ion.Alpha, ion.Beta, ion.Gamma)
    assert list(entry["j0"]) == ion.mffCoefficients["j0"]
    assert list(entry["j2"]) == ion.mffCoefficients["j2"]


def test_ion_table_has_v1s_ions():
    assert list(tables._IONS) == IONS


@pytest.mark.parametrize("name", ["ce", "CE", "Ce"])
def test_ion_name_case_insensitive(name):
    assert tables._ion(name)["name"] == "Ce"


@pytest.mark.parametrize("name", ["Gd", "Eu", "", None])
def test_unknown_ion_raises(name):
    with pytest.raises(ValueError):
        tables._ion(name)


def test_point_group_rows_equal_v1():
    """The 31 rows (HM, Schoenflies, lattice, id) equal v1's, in v1's order."""
    v1_rows = [tuple(row) for i in range(11) for row in point_group_synonyms(i).tolist()]
    assert list(tables._POINT_GROUPS) == v1_rows


def _every_point_group_name():
    names = set()
    for hm, sch, lattice, pid in tables._POINT_GROUPS:
        names |= {hm, sch, lattice, pid}
    return sorted(names, key=str)


@pytest.mark.parametrize("name", _every_point_group_name())
def test_point_group_lookup_equals_v1(name):
    """Every symbol, lattice name and id gives v1's first match (CEFpars keeps the first)."""
    assert tables._point_group(name) == point_group_synonyms(name)[0]["Sch"]


@pytest.mark.parametrize("name", ["Ci", "-1", "D5", 11, True, None])
def test_unknown_point_group_raises(name):
    """Unknown names raise ValueError (Ci is missing from v1's table, AUDIT_GPT H6)."""
    with pytest.raises(ValueError):
        tables._point_group(name)


@pytest.mark.parametrize("sch", [row[1] for row in tables._POINT_GROUPS])
def test_allowed_parameters_equal_v1(sch):
    """The allowed (l, m) of every point group equal v1's allowed_Bpars, in v1's order."""
    assert list(tables._ALLOWED[sch]) == [_lm(b) for b in CEFpars.allowed_Bpars(sch)]


# --- the sources of the ion table (AUDIT P14) ----------------------------------------------

DATA = pathlib.Path(__file__).parents[1] / "data"
ITC = json.loads((DATA / "itc_form_factors.json").read_text(encoding="utf-8"))
NDB = json.loads((DATA / "ndb_form_factors.json").read_text(encoding="utf-8"))
# The 4f electrons of each trivalent ion: 4f^n.
N_4F = {
    "Ce": 1,
    "Pr": 2,
    "Nd": 3,
    "Sm": 5,
    "Tb": 8,
    "Dy": 9,
    "Ho": 10,
    "Er": 11,
    "Tm": 12,
    "Yb": 13,
}


def _hund(n):
    """S, L, J of the ground multiplet of 4f^n by Hund's rules: S and then L the largest the
    Pauli principle allows, J = |L - S| for a shell less than half full, L + S for more."""
    m_l = [3, 2, 1, 0, -1, -2, -3]
    S = (n if n <= 7 else 14 - n) / 2
    L = abs(sum(m_l[: n if n <= 7 else n - 7]))
    return S, L, abs(L - S) if n < 7 else L + S


@pytest.mark.parametrize("name", IONS)
def test_J_and_gJ_from_hunds_rules_and_lande(name):
    """J from Hund's rules for 4f^n; gJ = 3/2 + (S(S+1) - L(L+1)) / 2J(J+1) (Landé)."""
    S, L, J = _hund(N_4F[name])
    entry = tables._ion(name)
    assert entry["J"] == J
    lande = 1.5 + (S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1))
    assert entry["gJ"] == pytest.approx(lande, rel=1e-15)


# Stevens' multiplicative factors as M. T. Hutchings prints them, Solid State Physics 16,
# 227 (1964), doi:10.1016/S0081-1947(08)60517-2, Table VI, p. 252: exact fractions.
HUTCHINGS = {
    "Ce": {"gJ": F(6, 7), "alpha": F(-2, 5 * 7), "beta": F(2, 9 * 5 * 7), "gamma": F(0)},
    "Pr": {
        "gJ": F(4, 5),
        "alpha": F(-4 * 13, 9 * 25 * 11),
        "beta": F(-4, 9 * 5 * 121),
        "gamma": F(16 * 17, 81 * 5 * 7 * 121 * 13),
    },
    "Nd": {
        "gJ": F(8, 11),
        "alpha": F(-7, 9 * 121),
        "beta": F(-8 * 17, 27 * 1331 * 13),
        "gamma": F(-5 * 17 * 19, 27 * 7 * 1331 * 169),
    },
    "Sm": {
        "gJ": F(2, 7),
        "alpha": F(13, 9 * 5 * 7),
        "beta": F(2 * 13, 27 * 5 * 7 * 11),
        "gamma": F(0),
    },
    "Tb": {
        "gJ": F(3, 2),
        "alpha": F(-1, 9 * 11),
        "beta": F(2, 27 * 5 * 121),
        "gamma": F(-1, 81 * 7 * 121 * 13),
    },
    "Dy": {
        "gJ": F(4, 3),
        "alpha": F(-2, 9 * 5 * 7),
        "beta": F(-8, 27 * 5 * 7 * 11 * 13),
        "gamma": F(4, 27 * 7 * 121 * 169),
    },
    "Ho": {
        "gJ": F(5, 4),
        "alpha": F(-1, 2 * 9 * 25),
        "beta": F(-1, 2 * 3 * 5 * 7 * 11 * 13),
        "gamma": F(-5, 27 * 7 * 121 * 169),
    },
    "Er": {
        "gJ": F(6, 5),
        "alpha": F(4, 9 * 25 * 7),
        "beta": F(2, 9 * 5 * 7 * 11 * 13),
        "gamma": F(8, 27 * 7 * 121 * 169),
    },
    "Tm": {
        "gJ": F(7, 6),
        "alpha": F(1, 9 * 11),
        "beta": F(8, 81 * 5 * 121),
        "gamma": F(-5, 81 * 7 * 121 * 13),
    },
    "Yb": {
        "gJ": F(8, 7),
        "alpha": F(2, 9 * 7),
        "beta": F(-2, 3 * 5 * 7 * 11),
        "gamma": F(4, 27 * 7 * 11 * 13),
    },
}
# The values of _IONS that disagree with Table VI (AUDIT P14), kept as they are for the
# maintainer to decide; each a strict xfail with the numbers.
DISAGREE = {
    ("Nd", "alpha"): "sign: _IONS +0.0064279, Hutchings -7/(3^2 11^2) = -0.0064279",
    ("Tb", "gamma"): "sign: _IONS +1.1212e-6, Hutchings -1/(3^4 7 11^2 13) = -1.1212e-6",
    ("Ho", "gamma"): "_IONS -9.9516e-8, Hutchings -5/(3^3 7 11^2 13^2) = -1.2937e-6, 13 times it",
    ("Er", "gamma"): "_IONS 2.6909e-5, Hutchings 2^3/(3^3 7 11^2 13^2) = 2.0699e-6, 1/13 of it",
}


def _stevens_cases():
    for name in IONS:
        for factor in ("gJ", "alpha", "beta", "gamma"):
            reason = DISAGREE.get((name, factor))
            marks = (
                [pytest.mark.xfail(strict=True, reason=f"AUDIT P14, {reason}")] if reason else []
            )
            yield pytest.param(name, factor, marks=marks, id=f"{name}-{factor}")


@pytest.mark.parametrize(("name", "factor"), list(_stevens_cases()))
def test_stevens_factors_equal_hutchings_table_vi(name, factor):
    """gJ, alpha, beta, gamma equal Hutchings' Table VI to 1e-10 of the value (the decimals
    of _IONS have 11 significant digits)."""
    expected = float(HUTCHINGS[name][factor])
    assert tables._ion(name)[factor] == pytest.approx(expected, rel=1e-10, abs=0)


def _printed(text):
    """A printed coefficient as a float, and half a unit of its last printed digit."""
    digits = len(text.split(".")[1]) if "." in text else 0
    return float(text.replace("−", "-")), 0.5 * 10.0**-digits


def _source_row(name, form):
    """An ion's printed <j0> or <j2> row and where it is from: ITC 2006, Vol. C, section
    4.4.5 (P. J. Brown) for the trivalent ions it prints; the Neutron Data Booklet, section
    2.5, for Pr3+, which ITC lacks; for Ce the divalent row (AUDIT P13: neither prints Ce3+).
    For <j0> and <j2> of these ions the two books agree (the notes of both files)."""
    key = "Ce2" if name == "Ce" else f"{name}3"
    for book, data in (("ITC", ITC), ("NDB", NDB)):
        ions = data["series"]["rare_earths"][form]["ions"]
        if key in ions:
            return book, key, ions[key][:7]
    raise KeyError(key)


@pytest.mark.parametrize("form", ["j0", "j2"])
@pytest.mark.parametrize("name", IONS)
def test_form_factor_coefficients_are_the_printed_ones(name, form):
    """(A, a, B, b, C, c, D) of <j0> and <j2> equal the transcribed table to its printed
    digits (tests/data/itc_form_factors.json, ndb_form_factors.json); and the booklet's
    four-decimal print exactly."""
    book, key, row = _source_row(name, form)
    ours = tables._ion(name)[form]
    for value, text in zip(ours, row):
        printed, half_unit = _printed(text)
        assert abs(value - printed) <= half_unit + 1e-12, (book, key, text, value)
    booklet = NDB["series"]["rare_earths"][form]["ions"][key][:7]
    assert list(ours) == [_printed(text)[0] for text in booklet]
