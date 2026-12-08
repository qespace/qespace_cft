"""Tests of ``qespace_cft.IonData``: every ion equal to v1's ``Ion``, immutability.

v1's results (v1 at 8d671d1, see ``_v1_frozen``) are read, frozen, from ``tests/data/v1_references.json``
through ``_v1_frozen``, which mirrors v1's API; nothing imports ``qespace_cef``.
"""

from fractions import Fraction

import numpy as np
import pytest
from cft import _v1_frozen as v1

import qespace_cft as cft

IONS = ["Ce", "Pr", "Nd", "Sm", "Tb", "Dy", "Ho", "Er", "Tm", "Yb"]
QNORM = np.linspace(0.0, 12.0, 1201)  # 1/A, step 0.01
# AUDIT P14: Nd alpha and the gamma of Tb, Ho, Er; v1's values and Hutchings', Solid State
# Physics 16, 227 (1964), doi:10.1016/S0081-1947(08)60517-2, Table VI, which ours follow.
V1_STEVENS = {
    ("Nd", "alpha"): (0.0064279155188, Fraction(-7, 3**2 * 11**2)),
    ("Tb", "gamma"): (1.1212132424e-06, Fraction(-1, 3**4 * 7 * 11**2 * 13)),
    ("Ho", "gamma"): (-9.9515968263e-08, Fraction(-5, 3**3 * 7 * 11**2 * 13**2)),
    ("Er", "gamma"): (2.6909117818e-05, Fraction(2**3, 3**3 * 7 * 11**2 * 13**2)),
}


@pytest.mark.parametrize("name", IONS)
def test_ion_data_equals_v1(name):
    """J, gJ, alpha, beta, gamma and the coefficients equal v1's Ion, bit for bit; the four
    Stevens factors of V1_STEVENS are Hutchings' (AUDIT P14); Ce's
    coefficients are Ce3+'s, not v1's Ce2+ (AUDIT P13; test_tables checks both)."""
    ion, old = cft.IonData(name), v1.Ion(name)
    assert ion.name == name
    assert (ion.J, ion.gJ) == (old.J, old.gJ)
    for factor, before in (("alpha", old.Alpha), ("beta", old.Beta), ("gamma", old.Gamma)):
        if (name, factor) in V1_STEVENS:  # AUDIT P14: v1's old value, ours Hutchings'
            v1_value, hutchings = V1_STEVENS[name, factor]
            assert before == v1_value
            assert getattr(ion, factor) == pytest.approx(float(hutchings), rel=1e-10, abs=0)
        else:
            assert getattr(ion, factor) == before
    for key in ("j0", "j2"):
        same = ion.form_factor_coefficients[key].tolist() == old.mffCoefficients[key]
        assert same is (name != "Ce")


@pytest.mark.parametrize("name", [n for n in IONS if n != "Ce"])
def test_form_factor_equals_v1(name):
    """F(|Q|) equals v1's mff bit for bit on |Q| = 0 ... 12 1/A (1201 points), and for a scalar."""
    ion, old = cft.IonData(name), v1.Ion(name)
    assert np.array_equal(ion.form_factor(QNORM), old.mff(QNORM))
    assert ion.form_factor(1.5) == old.mff(1.5)


def _dipole(j0, j2, gJ, Qnorm):
    """<j0> + (2 - gJ)/gJ <j2>, each coefficient row (A, a, B, b, C, c, D), s = |Q|/4 pi."""
    s2 = (np.asarray(Qnorm) / (4 * np.pi)) ** 2

    def j(A, a, B, b, C, c, D):
        return A * np.exp(-a * s2) + B * np.exp(-b * s2) + C * np.exp(-c * s2) + D

    return j(*j0) + (2 - gJ) / gJ * s2 * j(*j2)


def test_form_factor_of_ce_is_lisher_forsyth_and_its_change_from_v1():
    """Ce: F(|Q|) is Lisher and Forsyth's Ce3+ (doi:10.1107/S0567739471001219, Tables 1
    and 2; A exp(-a s^2) + B exp(-b s^2) + C, times s^2 for <j2>), not v1's Ce2+ (AUDIT P13).
    The change of F^2 from v1 on 0 ... 12 1/A: +0.04 % at 0, +3.2 % at 2.9, +25.7 % at 12,
    at most 0.0326 in absolute terms (at 4.37 1/A)."""
    ion, old = cft.IonData("Ce"), v1.Ion("Ce")
    expected = _dipole(
        (0.2291, 18.18, 0.7897, 5.807, 0, 0, -0.0191),
        (2.1284, 8.9174, 1.1229, 2.8371, 0, 0, 0.01108),
        6 / 7,
        QNORM,
    )
    assert np.allclose(ion.form_factor(QNORM), expected, rtol=1e-14, atol=0)
    new, before = ion.form_factor(QNORM) ** 2, old.mff(QNORM) ** 2
    change = new / before - 1
    assert change[0] == pytest.approx(0.0004, abs=0.00005)
    assert change[290] == pytest.approx(0.0322, abs=0.0001)  # |Q| = 2.9 1/A
    assert change[-1] == pytest.approx(0.2566, abs=0.0001)
    assert np.abs(new - before).max() == pytest.approx(0.0326, abs=0.0001)
    assert QNORM[np.abs(new - before).argmax()] == pytest.approx(4.37)


def test_form_factor_keeps_the_shape():
    assert cft.IonData("Ho").form_factor(np.ones((2, 3))).shape == (2, 3)


@pytest.mark.parametrize("Qnorm", [-1.0, np.nan, [1.0, np.inf]])
def test_form_factor_rejects_negative_or_non_finite(Qnorm):
    with pytest.raises(ValueError):
        cft.IonData("Ce").form_factor(Qnorm)


@pytest.mark.parametrize("name", ["Gd", "Eu", "Ce3+", ""])
def test_unknown_ion_raises_value_error(name):
    with pytest.raises(ValueError):
        cft.IonData(name)


@pytest.mark.parametrize(
    "attribute", ["name", "J", "gJ", "alpha", "beta", "gamma", "form_factor_coefficients", "new"]
)
def test_attributes_cannot_be_assigned_or_deleted(attribute):
    """IonData is immutable (ADR-0012)."""
    ion = cft.IonData("Ce")
    with pytest.raises(AttributeError):
        setattr(ion, attribute, 1.0)
    with pytest.raises(AttributeError):
        delattr(ion, attribute)


@pytest.mark.parametrize("key", ["j0", "j2"])
def test_form_factor_coefficients_are_read_only(key):
    """The coefficient arrays are read-only, and the mapping cannot be changed (ADR-0012)."""
    ion = cft.IonData("Ce")
    with pytest.raises(ValueError):
        ion.form_factor_coefficients[key][0] = 0.0
    with pytest.raises(TypeError):
        ion.form_factor_coefficients[key] = np.zeros(7)
    assert ion.form_factor_coefficients[key][0] == {"j0": 0.2291, "j2": 2.1284}[key]  # Ce3+ A
