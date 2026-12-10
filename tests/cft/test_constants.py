"""Tests of ``qespace_cft.constants`` against CODATA 2022 and v1.

The reference values are written here from CODATA 2022, read from NIST
(https://physics.nist.gov/cuu/Constants/index.html, "Source: 2022 CODATA"),
not imported from the module under test. v1's results (v1 at 8d671d1, see ``_v1_frozen``) are read, frozen, from ``tests/data/v1_references.json``
through ``_v1_frozen``, which mirrors v1's API; nothing imports ``qespace_cef``.
"""

import math

import numpy as np
import pytest
from cft._v1_frozen import constants as v1

import qespace_cft as cft
from qespace_cft import constants as C

# CODATA 2022, SI units.
E_CHARGE = 1.602176634e-19  # C, exact (SI 2019)
PLANCK = 6.62607015e-34  # J s, exact (SI 2019)
LIGHT = 299792458.0  # m/s, exact (SI 2019)
BOLTZMANN = 1.380649e-23  # J/K, exact (SI 2019)
BOHR_MAGNETON = 9.2740100657e-24  # J/T, uncertainty 0.0000000029e-24
NEUTRON_MOMENT = -1.91304276  # mu_n / mu_N, uncertainty 0.00000045
ELECTRON_RADIUS = 2.8179403205e-15  # m, uncertainty 0.0000000013e-15
BARN = 1e-28  # m^2
AVOGADRO = 6.02214076e23  # mol^-1, exact (SI 2019)
VACUUM_PERMEABILITY = 1.25663706127e-6  # N A^-2, uncertainty 0.00000000020e-6
# CGS: 1 J = 1e7 erg and 1 T = 1e4 G, so muB in erg/G is 1e3 times muB in J/T.
BOHR_MAGNETON_CGS = BOHR_MAGNETON * 1e7 / 1e4  # erg/G
BOLTZMANN_CGS = BOLTZMANN * 1e7  # erg/K


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("mu_B", 1e3 * BOHR_MAGNETON / E_CHARGE),  # meV/T
        ("k_B", 1e3 * BOLTZMANN / E_CHARGE),  # meV/K
        ("invcm2meV", 1e3 * 100 * PLANCK * LIGHT / E_CHARGE),  # meV per cm^-1
        ("gamma_n", abs(NEUTRON_MOMENT)),
        ("r0", ELECTRON_RADIUS),  # m
        ("gamma_r0_sq", (NEUTRON_MOMENT * ELECTRON_RADIUS) ** 2 / BARN),  # barn
        ("N_A", AVOGADRO),  # mol^-1
        ("R", AVOGADRO * BOLTZMANN),  # J/(mol K)
        ("muBT2emumol", AVOGADRO * BOHR_MAGNETON_CGS / 1e4),  # emu/mol per muB/T per ion
        ("muBT2m3mol", VACUUM_PERMEABILITY * AVOGADRO * BOHR_MAGNETON),  # m^3/mol per muB/T
        ("muB2emumol", AVOGADRO * BOHR_MAGNETON_CGS),  # emu/mol per muB per ion
        ("muB2Am2mol", AVOGADRO * BOHR_MAGNETON),  # A m^2/mol per muB per ion
    ],
)
def test_constants_from_codata_2022(name, expected):
    """Each constant follows from CODATA 2022, to rounding."""
    assert getattr(C, name) == pytest.approx(expected, rel=1e-15, abs=0)


@pytest.mark.parametrize(
    ("name", "v1_name"),
    [
        ("mu_B", "uB"),
        ("k_B", "K2meV"),
        ("invcm2meV", "invcm2meV"),
        ("gamma_n", "gamma_n"),
        ("r0", "r0"),
        ("gamma_r0_sq", "gamma_r0_sq"),
    ],
)
def test_constants_equal_v1(name, v1_name):
    """Every constant equals v1's, bit for bit."""
    assert getattr(C, name) == getattr(v1, v1_name)


def test_molar_chi_si_and_cgs_differ_by_4pi_1e6():
    """ADR-0015: chi in m^3/mol is 4 pi 1e-6 times chi in emu/mol (cm^3/mol), to 1e-9;
    only to about 1.3e-10, since mu0 is CODATA 2022's measured value, not 4 pi 1e-7."""
    ratio = C.muBT2m3mol / C.muBT2emumol
    assert ratio == pytest.approx(4 * math.pi * 1e-6, rel=1e-9, abs=0)
    assert ratio != pytest.approx(4 * math.pi * 1e-6, rel=1e-11, abs=0)


def test_free_ion_curie_law_in_emu_per_mol():
    """ADR-0015, CONV-0003: the Curie law of a free Er3+ ion through susceptibility and
    muBT2emumol. chi T in emu K/mol = gJ^2 J(J+1) N_A muB^2 / (3 k_B), muB in erg/G and
    k_B in erg/K, about 0.125 mu_eff^2 (11.48 emu K/mol here)."""
    er = cft.IonData("Er")
    J, gJ = 15 / 2, 6 / 5  # Er3+, 4I15/2: Hund's rules and the Lande formula
    assert (er.J, er.gJ) == pytest.approx((J, gJ), rel=1e-15)
    free = cft.Ion(er, cft.CrystalFieldParameters([(2, 0)], [0.0]))
    temperature = 300.0  # K
    chi = cft.susceptibility(free, temperature)  # (3, 3), muB/T per ion
    curie = gJ**2 * J * (J + 1) * AVOGADRO * BOHR_MAGNETON_CGS**2 / (3 * BOLTZMANN_CGS)
    assert curie == pytest.approx(0.125 * gJ**2 * J * (J + 1), rel=1e-3)
    expected = curie / temperature * np.eye(3)  # emu/mol
    assert chi * C.muBT2emumol == pytest.approx(expected, rel=1e-12, abs=1e-12 * curie)


def test_public_names():
    """The public names of ADR-0013 and ADR-0015; the SI values are private (rule 9)."""
    assert C.__all__ == [
        "mu_B",
        "k_B",
        "invcm2meV",
        "gamma_n",
        "r0",
        "gamma_r0_sq",
        "N_A",
        "R",
        "muBT2emumol",
        "muBT2m3mol",
        "muB2emumol",
        "muB2Am2mol",
    ]
    assert all(
        name.startswith("_") or name in C.__all__ for name in vars(C) if not name.startswith("__")
    )
