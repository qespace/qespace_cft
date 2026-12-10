"""Tests of ``qespace_cft.observables`` (ADR-0011, ADR-0012): the thermal observables.

v1's results (v1 at 8d671d1, see ``_v1_frozen``) are read, frozen, from ``tests/data/v1_references.json``
through ``_v1_frozen``, which mirrors v1's API; nothing imports ``qespace_cef``.
The same quantities are also checked against independent codes, frozen:
``test_pycrystalfield_references.py`` and ``test_sunny_references.py``.
v1's Zeeman term
has the opposite sign of CONV-0006 (AUDIT P21), so v2 in a field B is
compared with v1 at -B.
"""

import warnings

import numpy as np
import pytest
from cft import _v1_frozen as v1
from cft._v1_frozen import boltzman_population as v1_population

import qespace_cft as cft
from qespace_cft.observables import _read_conditions
from qespace_cft.operators import pauli

# (ion, parameters in meV as {(l, m): value}), test values, as in test_ion.py
CASES = [
    ("Ce", {(2, 0): 0.5, (4, 0): 0.01, (4, 4): 0.1}),
    ("Pr", {(4, 0): 0.01, (4, 4): 0.05, (6, 0): 1e-4, (6, 4): -21e-4}),
    ("Ho", {(2, 0): 0.1, (2, 2): 0.05, (4, 0): 1e-3, (4, 3): 2e-3, (6, 6): 1e-5}),
    ("Yb", {(2, 0): 0.4, (4, 0): 0.02, (4, 3): 0.1}),
]
FIELDS = [(0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.3, -0.5, 2.0)]  # T
TEMPERATURES = [0.5, 2.0, 10.0, 300.0]  # K


def _label(l, m):  # noqa: E741
    return f"B{l}{m}" if m >= 0 else f"B{l}m{-m}"


def _ion(name, pars, Bxyz=(0.0, 0.0, 0.0), n_sets=None):
    """One set, or n_sets sets: the parameters scaled by 0.5 ... 1.5."""
    values = list(pars.values())
    if n_sets is not None:
        values = np.outer(np.linspace(0.5, 1.5, n_sets), values)
    return cft.Ion(cft.IonData(name), cft.CrystalFieldParameters(list(pars), values), Bxyz)


def _v1(name, pars, field):
    return v1.CEFion(
        v1.Ion(name), v1.CEFpars({_label(*lm): v for lm, v in pars.items()}), Hfield=list(field)
    )


# --- equal to v1 --------------------------------------------------------------------


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_equal_v1_in_each_field_and_temperature(name, pars):
    """3 fields as the Ion's rows, 4 temperatures as rows: each [N, M] equals v1's at -B.

    Tolerance config.rtol of the largest population (1): v1 uses its own k_B
    and v1's energies, equal to v2's to 1e-12 of their spread.
    """
    p = cft.boltzmann_population(_ion(name, pars, FIELDS), TEMPERATURES)
    dim = int(2 * v1.Ion(name).J + 1)
    assert p.shape == (len(FIELDS), len(TEMPERATURES), dim)
    for k, B in enumerate(FIELDS):
        old = _v1(name, pars, -np.asarray(B))
        for j, T in enumerate(TEMPERATURES):
            assert np.abs(p[k, j] - v1_population(old.energies, T)).max() <= cft.config.rtol


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_sums_to_one_and_follows_the_energies(name, pars):
    """N = 5 sets, M = 4 temperatures: sums to 1 along the states, falls with the energy."""
    ion = _ion(name, pars, n_sets=5)
    p = cft.boltzmann_population(ion, TEMPERATURES)
    assert np.allclose(p.sum(axis=-1), 1.0, rtol=0, atol=cft.config.rtol)
    assert np.all(np.diff(p, axis=-1) <= cft.config.rtol)  # energies ascending
    assert np.all(p >= 0)


def test_limits_of_temperature():
    """Ce3+ in a field, no degeneracy: T -> 0 fills the ground state; T -> inf all states equally."""
    ion = _ion(*CASES[0], (0.0, 0.0, 1.0))
    cold, hot = cft.boltzmann_population(ion, [1e-3, 1e12])
    assert cold[0] == pytest.approx(1.0, abs=1e-12) and hot == pytest.approx(np.full(6, 1 / 6))


def test_degenerate_states_share_the_population():
    """Kramers doublets in zero field: both states of a level have the same population."""
    p = cft.boltzmann_population(_ion(*CASES[0]), 10.0)
    assert np.allclose(p[0::2], p[1::2], rtol=0, atol=1e-12)


# --- shapes (ADR-0011, rule 4) -------------------------------------------------------------


def test_shapes_follow_the_form_of_the_input():
    """[N] + [M] + (2J+1,), Ho3+ (17 states): the axes follow the form, not the length."""
    name, pars = CASES[2]
    one, sets = _ion(name, pars), _ion(name, pars, n_sets=50)
    fields = _ion(name, pars, np.outer(np.linspace(0, 5, 30), [0.0, 0.0, 1.0]))
    T_rows = np.linspace(1, 300, 20)
    assert cft.boltzmann_population(one, 10.0).shape == (17,)
    assert cft.boltzmann_population(one, T_rows).shape == (20, 17)
    assert cft.boltzmann_population(one, [10.0]).shape == (1, 17)  # a list of one: a row axis
    assert cft.boltzmann_population(sets, 10.0).shape == (50, 17)
    assert cft.boltzmann_population(sets, T_rows).shape == (50, 20, 17)
    assert cft.boltzmann_population(fields, T_rows).shape == (30, 20, 17)
    assert cft.boltzmann_population(_ion(name, pars, [(0, 0, 1)]), 10.0).shape == (1, 17)


def test_rows_equal_single_calls():
    ion = _ion(*CASES[0], n_sets=2)
    p = cft.boltzmann_population(ion, TEMPERATURES)
    for j, T in enumerate(TEMPERATURES):
        assert np.array_equal(p[:, j], cft.boltzmann_population(ion, T))


def test_n_and_m_of_equal_length_are_not_paired():
    """N = M = 3 gives (3, 3, 2J+1), not (3, 2J+1): rows of a condition never pair with the axis N."""
    p = cft.boltzmann_population(_ion(*CASES[0], n_sets=3), [2.0, 5.0, 10.0])
    assert p.shape == (3, 3, 6)


# --- errors (ADR-0011, rule 5) -------------------------------------------------------------


@pytest.mark.parametrize(
    "temperature",
    [[[1.0, 2.0]], np.ones((2, 2)), np.nan, [1.0, np.inf], 0.0, -1.0, [5.0, 0.0], []],
)
def test_bad_temperature_raises(temperature):
    """Not one value or (M,), not finite, or not positive."""
    with pytest.raises(ValueError):
        cft.boltzmann_population(_ion(*CASES[0]), temperature)


def test_ion_must_be_an_ion():
    with pytest.raises(TypeError):
        cft.boltzmann_population("Ce", 10.0)


@pytest.mark.parametrize(("value", "core"), [(np.zeros(0), ()), (np.zeros((0, 3)), (3,)), ([], ())])
def test_a_condition_without_rows_raises(value, core):
    """No rows (length 0) is an error, not an empty result (ADR-0011, rule 5)."""
    with pytest.raises(ValueError, match="no rows"):
        _read_conditions(condition=(value, core))


def test_conditions_of_different_row_lengths_raise():
    """ADR-0011, rule 3: 3 temperature rows against 200 Q rows raise, never pair silently.

    boltzmann_population has one condition, so the rule is tested on the reader every
    observable uses.
    """
    with pytest.raises(ValueError, match="same length"):
        _read_conditions(temperature=([2.0, 5.0, 10.0], ()), Q=(np.zeros((200, 3)), (3,)))
    _, M, read = _read_conditions(temperature=(np.ones(200), ()), Q=(np.zeros((200, 3)), (3,)))
    assert M == 200 and read == {"temperature": "200 rows", "Q": "200 rows"}
    _, M, read = _read_conditions(temperature=(10.0, ()), Q=((0.0, 0.0, 1.0), (3,)))
    assert M is None and read == {"temperature": "one value", "Q": "one value"}


# --- thermodynamics (ADR-0012, CONV-0003, CONV-0014) ---------------------------------------

# CODATA 2022 (NIST): k_B = 1.380649e-23 J/K exact, e = 1.602176634e-19 C exact,
# mu_B = 9.2740100657(29)e-24 J/T.
K_B = 1e3 * 1.380649e-23 / 1.602176634e-19  # meV/K
MU_B = 1e3 * 9.2740100657e-24 / 1.602176634e-19  # meV/T
NAMES = ["partition_function", "internal_energy", "free_energy", "entropy", "heat_capacity"]


def _thermo_close(a, b, scale):
    """Equal to 1e-12 of the scale (CLAUDE.md 5.6)."""
    return np.abs(np.asarray(a) - np.asarray(b)).max() <= 1e-12 * scale


def test_thermodynamics_is_a_named_tuple():
    t = cft.thermodynamics(_ion(*CASES[0]), 10.0)
    assert list(t._fields) == NAMES and type(t).__name__ == "Thermodynamics"
    assert t.entropy is t[3] and all(np.shape(x) == () for x in t)


@pytest.mark.parametrize("T", [0.5, 2.0, 10.0, 20.0])  # K
def test_two_level_limit(T):
    """Ce3+, B20 = 10 meV and 0.5 T: up to 20 K the ground doublet, split by the field,
    is a two-level system; the next doublet is 60 meV up, its weight checked below and
    allowed for in the tolerance. Schottky: S = ln(1 + e^-x) + x / (1 + e^x),
    C = x^2 e^x / (1 + e^x)^2, U = E_0 + Delta / (1 + e^x), x = Delta / k_B T."""
    ion = _ion("Ce", {(2, 0): 10.0}, (0.0, 0.0, 0.5))
    E = ion.energies
    delta, kT = E[1] - E[0], K_B * T
    assert np.exp(-(E[2] - E[0]) / kT) < 1e-5  # the third state is out of the game
    t = cft.thermodynamics(ion, T)
    x = delta / kT
    tolerance = 1e-12 + 10 * np.exp(-(E[2] - E[0]) / kT)  # the left-out states
    assert abs(t.entropy - (np.log1p(np.exp(-x)) + x / (1 + np.exp(x)))) <= tolerance
    assert abs(t.heat_capacity - x**2 * np.exp(x) / (1 + np.exp(x)) ** 2) <= tolerance
    U = E[0] + delta / (1 + np.exp(x))
    assert abs(t.internal_energy - U) <= tolerance * np.ptp(E)


@pytest.mark.parametrize("B", [0.0, 0.5, 5.0])  # T
@pytest.mark.parametrize("name", ["Ce", "Ho"])
def test_free_ion_limit(name, B):
    """The free ion in B along z: energies gJ muB B m, m = -J ... J (CONV-0006); Z, U, F,
    S and C from those energies written out here, to 1e-12."""
    ion = _ion(name, {}, (0.0, 0.0, B))
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    E = gJ * MU_B * B * np.arange(-J, J + 1)  # meV
    T = np.array([0.5, 5.0, 50.0, 500.0])
    kT = K_B * T[:, None]
    w = np.exp(-E / kT)
    Z = w.sum(-1)
    p = w / Z[:, None]
    U = (p * E).sum(-1)
    C = (p * (E - U[:, None]) ** 2).sum(-1) / (K_B * T) ** 2
    t = cft.thermodynamics(ion, T)
    assert np.allclose(t.partition_function, Z, rtol=1e-12, atol=0)
    assert _thermo_close(t.internal_energy, U, max(np.ptp(E), 1.0))
    assert _thermo_close(t.free_energy, -K_B * T * np.log(Z), max(np.ptp(E), 1.0) + K_B * T.max())
    assert _thermo_close(t.entropy, (U + K_B * T * np.log(Z)) / (K_B * T), np.log(2 * J + 1))
    assert _thermo_close(t.heat_capacity, C, 1.0)
    if B == 0.0:
        assert np.allclose(t.entropy, np.log(2 * J + 1), rtol=1e-12) and np.all(
            t.heat_capacity == 0
        )


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_entropy_from_the_ground_level_to_all_states(name, pars):
    """S -> ln g of the ground level (CONV-0015) as T -> 0, -> ln(2J+1) as T -> inf, in k_B."""
    ion = _ion(name, pars)
    g = ion.get_degeneracies()[0][1]
    S_cold, S_hot = cft.thermodynamics(ion, [1e-2, 1e9]).entropy
    assert S_cold == pytest.approx(np.log(g), abs=1e-9)
    assert S_hot == pytest.approx(np.log(2 * ion.ion_data.J + 1), abs=1e-9)


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_free_energy_is_U_minus_TS(name, pars, Bxyz):
    t = cft.thermodynamics(_ion(name, pars, Bxyz), TEMPERATURES)
    kT = K_B * np.asarray(TEMPERATURES)
    assert _thermo_close(
        t.free_energy, t.internal_energy - kT * t.entropy, np.abs(t.free_energy).max()
    )


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_b00_moves_U_and_F_not_S_and_C(name, pars):
    """CONV-0014: B00 shifts U and F by B00; S, C and the populations do not change."""
    B00 = 2.5  # meV
    t0 = cft.thermodynamics(_ion(name, pars), TEMPERATURES)
    t1 = cft.thermodynamics(_ion(name, {**pars, (0, 0): B00}), TEMPERATURES)
    assert np.allclose(t1.internal_energy - t0.internal_energy, B00, rtol=0, atol=1e-12)
    assert np.allclose(t1.free_energy - t0.free_energy, B00, rtol=0, atol=1e-12)
    assert np.allclose(t1.entropy, t0.entropy, rtol=0, atol=1e-12)
    assert np.allclose(t1.heat_capacity, t0.heat_capacity, rtol=0, atol=1e-12)


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_thermodynamics_equal_v1_at_minus_B(name, pars):
    """3 fields as rows, 4 temperatures as rows: each of the five equals v1's at -B, to
    config.rtol of its scale (v1 has its own k_B; P21 for the field)."""
    t = cft.thermodynamics(_ion(name, pars, FIELDS), TEMPERATURES)
    for k, B in enumerate(FIELDS):
        old = v1.thermodynamics(_v1(name, pars, -np.asarray(B)), np.asarray(TEMPERATURES))
        for name_, a, b in zip(NAMES, [x[k] for x in t], old):
            scale = np.abs(b).max() if name_ != "partition_function" else 1.0
            assert np.all(np.abs(a - b) <= cft.config.rtol * np.maximum(np.abs(b), scale)), name_


def test_thermodynamics_finite_for_a_large_spread_at_low_temperature():
    """Ho3+ with B20 = 10 meV, spread ~ 2 eV, at 0.1 K: U, F, S and C finite; Z leaves the
    float range (it is exp(+10^5)), as the docstring says."""
    ion = _ion("Ho", {(2, 0): 10.0})
    t = cft.thermodynamics(ion, [0.1, 1.0, 300.0])
    for x in t[1:]:
        assert np.all(np.isfinite(x))
    g = ion.get_degeneracies()[0][1]  # the singlet |0> for B20 > 0
    assert t.entropy[0] == pytest.approx(np.log(g), abs=1e-12)
    assert np.isinf(t.partition_function[0]) and np.isfinite(t.partition_function[2])


def test_thermodynamics_shapes():
    """[N] + [M] + (): ADR-0011, rule 4, for each of the five."""
    name, pars = CASES[2]
    cases = [
        (_ion(name, pars), 10.0, ()),
        (_ion(name, pars), [10.0], (1,)),
        (_ion(name, pars), np.linspace(1, 300, 20), (20,)),
        (_ion(name, pars, n_sets=50), 10.0, (50,)),
        (_ion(name, pars, n_sets=50), np.linspace(1, 300, 20), (50, 20)),
        (_ion(name, pars, np.zeros((30, 3))), np.linspace(1, 300, 20), (30, 20)),
    ]
    for ion, T, shape in cases:
        assert all(np.shape(x) == shape for x in cft.thermodynamics(ion, T))


@pytest.mark.parametrize("temperature", [0.0, -1.0, np.nan, [[1.0]], []])
def test_thermodynamics_bad_temperature_raises(temperature):
    with pytest.raises(ValueError):
        cft.thermodynamics(_ion(*CASES[0]), temperature)
    with pytest.raises(TypeError):
        cft.thermodynamics("Ce", 10.0)


# --- magnetization (CONV-0006) ------------------------------------------------------------


def _brillouin(J, x):
    """B_J(x) = (2J+1)/2J coth((2J+1)x/2J) - 1/2J coth(x/2J), written out here."""
    a, b = (2 * J + 1) / (2 * J), 1 / (2 * J)
    return a / np.tanh(a * x) - b / np.tanh(b * x)


@pytest.mark.parametrize("name", ["Ce", "Ho", "Yb"])
@pytest.mark.parametrize("B", [0.1, 1.0, 10.0])  # T
def test_conv_0006_free_ion_gives_the_brillouin_function(name, B):
    """Free ion, B along z: M_z = +gJ J B_J(gJ muB J B / k_B T) along B, M_x = M_y = 0.

    To 1e-12 against the sum over m of -gJ m p_m, the states m of energy gJ muB B m; to
    1e-8 against the closed form of B_J, which loses digits to cancellation at small x."""
    ion = _ion(name, {}, (0.0, 0.0, B))
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    T = np.array([0.5, 2.0, 10.0, 100.0])
    Mxyz = cft.magnetization(ion, T)
    m = np.arange(-J, J + 1)
    w = np.exp(-gJ * MU_B * B * m / (K_B * T[:, None]))
    by_sum = -gJ * (m * w).sum(-1) / w.sum(-1)
    assert np.allclose(Mxyz[:, 2], by_sum, rtol=1e-12, atol=0)
    expected = gJ * J * _brillouin(J, gJ * MU_B * J * B / (K_B * T))
    assert np.allclose(Mxyz[:, 2], expected, rtol=1e-8, atol=0)
    assert np.all(np.abs(Mxyz[:, :2]) <= 1e-12 * gJ * J)


@pytest.mark.parametrize(("name", "pars"), CASES[:3])
def test_conv_0006_magnetization_along_a_large_field(name, pars):
    """At 1 K, M along B approaches gJ J (muB) as the field grows, and turns towards B."""
    direction = np.array([0.3, -0.5, 1.0]) / np.linalg.norm([0.3, -0.5, 1.0])
    fields = np.outer([10.0, 100.0, 1e3, 1e4, 1e5], direction)  # T; cubic Pr needs 1e5 T
    M = cft.magnetization(_ion(name, pars, fields), 1.0)
    target = cft.IonData(name).gJ * cft.IonData(name).J
    along = M @ direction
    deviation = np.abs(along - target) / target
    assert np.all(np.diff(deviation) < 0) and deviation[-1] < 1e-4 and along[0] > 0
    # Near saturation (from 1e3 T on here) the part across B falls as the crystal field
    # over the Zeeman energy, tenfold per decade of field.
    across = np.linalg.norm(M - np.outer(along, direction), axis=-1) / target
    assert np.all(across[3:] < 0.2 * across[2:-1]) and across[-1] < 2e-3


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_magnetization_equals_minus_v1_at_minus_B(name, pars):
    """3 fields as rows, 4 temperatures as rows: M = -(v1's at -B), to config.rtol of gJ J.

    v1's moment is +gJ <J> and its Zeeman term has the other sign (AUDIT P21)."""
    fields = [(0.0, 0.0, 0.1), (0.3, -0.5, 2.0), (5.0, 0.0, 0.0)]  # T
    ion = _ion(name, pars, fields)
    M = cft.magnetization(ion, TEMPERATURES)
    scale = ion.ion_data.gJ * ion.ion_data.J
    for k, B in enumerate(fields):
        for j, T in enumerate(TEMPERATURES):
            old = v1.magnetization(_v1(name, pars, (0.0, 0.0, 0.0)), T, -np.asarray(B))
            assert np.abs(M[k, j] + np.array(old)).max() <= cft.config.rtol * scale


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0), (0.0, 4.0, 0.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_magnetization_is_minus_dF_dB(name, pars, Bxyz):
    """muB M = -dF/dB by a central difference over 6 fields made with with_field (h = 1e-4 T)."""
    ion = _ion(name, pars, Bxyz)
    h = 1e-4  # T
    steps = np.vstack([np.eye(3) * h, -np.eye(3) * h])
    T = [2.0, 20.0]  # K
    F = cft.thermodynamics(ion.with_field(np.asarray(Bxyz) + steps), T).free_energy  # (6, 2)
    dF_dB = (F[:3] - F[3:]) / (2 * h)  # (3, 2): d/dB_b at each T, meV/T
    M = cft.magnetization(ion, T)  # (2, 3)
    scale = ion.ion_data.gJ * ion.ion_data.J
    assert np.allclose(MU_B * M, -dF_dB.T, rtol=0, atol=1e-6 * MU_B * scale)


def test_magnetization_shapes():
    """[N] + [M] + (3,) (ADR-0011, rules 4 and 6)."""
    name, pars = CASES[2]
    cases = [
        (_ion(name, pars), 10.0, (3,)),
        (_ion(name, pars), [10.0], (1, 3)),
        (_ion(name, pars, n_sets=50), np.linspace(1, 300, 20), (50, 20, 3)),
        (_ion(name, pars, np.zeros((30, 3))), 10.0, (30, 3)),
        (_ion(name, pars, np.zeros((30, 3))), np.linspace(1, 300, 20), (30, 20, 3)),
    ]
    for ion, T, shape in cases:
        assert cft.magnetization(ion, T).shape == shape


def test_magnetization_zero_at_zero_field():
    """Time reversal: no moment at B = 0, for a Kramers and a non-Kramers ion."""
    for name, pars in CASES:
        M = cft.magnetization(_ion(name, pars), TEMPERATURES)
        assert np.abs(M).max() <= 1e-12


@pytest.mark.parametrize("temperature", [0.0, -1.0, np.nan, [[1.0]], []])
def test_magnetization_bad_temperature_raises(temperature):
    with pytest.raises(ValueError):
        cft.magnetization(_ion(*CASES[0]), temperature)
    with pytest.raises(TypeError):
        cft.magnetization("Ce", 10.0)


# --- susceptibility (CONV-0016) ---------------------------------------------------------

TETRAGONAL = ("Yb", {(2, 0): 0.4, (4, 0): 0.02, (4, 4): 0.1, (6, 0): 1e-4, (6, 4): 2e-4})  # meV


def _chi_close(a, b, rtol):
    """Equal to rtol of the largest element of b (CLAUDE.md 5.6)."""
    return np.abs(np.asarray(a) - np.asarray(b)).max() <= rtol * np.abs(b).max()


def _chi_by_difference(ion, T, h=1e-4):
    """dM_a/dB_b by a central difference over 6 fields made with with_field, h in T: (.., 3, 3)."""
    steps = np.vstack([np.eye(3) * h, -np.eye(3) * h])
    M = cft.magnetization(ion.with_field(ion.Bxyz + steps), T)  # (6,) + [M] + (3,)
    return np.moveaxis((M[:3] - M[3:]) / (2 * h), 0, -1)  # [M] + (3 [moment], 3 [field])


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0016_at_zero_field_equals_v1(name, pars):
    """B = 0: CONV-0016, equal to v1's susceptibility, to 1e-12 of the largest element."""
    T = np.array([1.0, 5.0, 50.0, 300.0])
    chi = cft.susceptibility(_ion(name, pars), T)
    old = v1.susceptibility(_v1(name, pars, (0.0, 0.0, 0.0)), T)
    assert chi.shape == (4, 3, 3) and _chi_close(chi, old, 1e-12)


@pytest.mark.parametrize("name", ["Ce", "Ho", "Yb"])
def test_conv_0016_free_ion_at_zero_field_is_curie(name):
    """CONV-0016 at B = 0: chi = delta_ab gJ^2 muB J(J+1) / 3 k_B T for H_CEF = 0, B = 0."""
    ion = _ion(name, {})
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    T = np.array([0.5, 5.0, 300.0])
    curie = gJ**2 * MU_B * J * (J + 1) / (3 * K_B * T)
    expected = curie[:, None, None] * np.eye(3)
    assert _chi_close(cft.susceptibility(ion, T), expected, 1e-12)


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0016_high_temperature_approaches_curie(name, pars):
    """CONV-0016 at B = 0: Tr chi / 3 -> the free-ion Curie law as T grows; 1e-3 at 3000 K here."""
    ion = _ion(name, pars)
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    T = np.array([30.0, 300.0, 3000.0])
    powder = np.trace(cft.susceptibility(ion, T), axis1=-2, axis2=-1) / 3
    curie = gJ**2 * MU_B * J * (J + 1) / (3 * K_B * T)
    deviation = np.abs(powder / curie - 1)
    assert np.all(np.diff(deviation) < 0) and deviation[-1] < 1e-3


@pytest.mark.parametrize("B", [0.5, 2.0, 10.0])  # T
@pytest.mark.parametrize("name", ["Ce", "Ho", "Yb"])
def test_conv_0016_free_ion_in_a_field(name, B):
    """H_CEF = 0, B along +z: chi_zz = dM_z/dB of the Brillouin magnetisation, and
    chi_xx = chi_yy = M_z / B; the rest zero.

    chi_zz to 1e-12 against gJ^2 muB Var(m) / k_B T (the states m commute with H) and to
    1e-8 against the derivative of the closed form of B_J."""
    ion = _ion(name, {}, (0.0, 0.0, B))
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    T = np.array([0.5, 2.0, 10.0, 100.0])
    chi = cft.susceptibility(ion, T)
    m = np.arange(-J, J + 1)
    w = np.exp(-gJ * MU_B * B * m / (K_B * T[:, None]))
    p = w / w.sum(-1, keepdims=True)
    variance = (p * (m - (p * m).sum(-1, keepdims=True)) ** 2).sum(-1)  # no cancellation
    assert np.allclose(chi[:, 2, 2], gJ**2 * MU_B * variance / (K_B * T), rtol=1e-12, atol=0)
    x = gJ * MU_B * J * B / (K_B * T)
    a, b = (2 * J + 1) / (2 * J), 1 / (2 * J)
    dB_J = -(a**2) / np.sinh(a * x) ** 2 + b**2 / np.sinh(b * x) ** 2
    assert np.allclose(chi[:, 2, 2], gJ * J * dB_J * gJ * MU_B * J / (K_B * T), rtol=1e-8, atol=0)
    M_z = cft.magnetization(ion, T)[:, 2]
    assert np.allclose(chi[:, 0, 0], M_z / B, rtol=1e-12, atol=0)
    assert np.allclose(chi[:, 1, 1], M_z / B, rtol=1e-12, atol=0)
    off = chi[:, [0, 0, 1, 1, 2, 2], [1, 2, 0, 2, 0, 1]]
    assert np.abs(off).max() <= 1e-12 * np.abs(chi).max()


@pytest.mark.parametrize(
    "Bxyz", [(0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.3, -0.5, 2.0), (3.0, 1.0, 0.0)]
)
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0016_formula_equals_the_difference_of_magnetization(name, pars, Bxyz):
    """chi = dM/dB: the formula and the central difference of magnetization (CONV-0006) with
    with_field, h = 1e-4 T, agree to 1e-6 of the largest element, at B = 0 and in a field.

    In a field the term -<J_a><J_b>/k_B T matters: without it the two disagree by far more
    than the tolerance, so this checks the term (CONV-0016)."""
    ion = _ion(name, pars, Bxyz)
    T = np.array([1.0, 5.0, 50.0])
    chi = cft.susceptibility(ion, T)
    by_difference = _chi_by_difference(ion, T)
    assert _chi_close(chi, by_difference, 1e-6)
    if any(Bxyz):
        gJ = ion.ion_data.gJ
        mean_J = -cft.magnetization(ion, T) / gJ  # <J> = -M / gJ (CONV-0006)
        term = gJ**2 * MU_B * mean_J[:, :, None] * mean_J[:, None, :] / (K_B * T[:, None, None])
        assert not _chi_close(chi + term, by_difference, 1e-3)


@pytest.mark.parametrize("Bxyz", FIELDS + [(5.0, 0.0, 0.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0016_symmetric_and_positive_semi_definite(name, pars, Bxyz):
    chi = cft.susceptibility(_ion(name, pars, Bxyz), TEMPERATURES)
    assert np.array_equal(chi, np.swapaxes(chi, -1, -2)) or _chi_close(
        chi, np.swapaxes(chi, -1, -2), 1e-14
    )
    assert np.linalg.eigvalsh(chi).min() >= -1e-12 * np.abs(chi).max()


@pytest.mark.parametrize(
    ("name", "pars"), [CASES[0], CASES[3], ("Er", {(2, 0): -0.02, (4, 3): 3e-4})]
)
def test_conv_0016_unchanged_by_a_rotation_inside_a_level(name, pars):
    """Kramers doublets at B = 0: a field of 1e-13 T along x, y or z leaves the levels
    degenerate (CONV-0015) but turns the eigensolver's basis inside them; chi does not
    change, to 1e-9 of its largest element."""
    ion = _ion(name, pars)
    T = np.array([1.0, 10.0])
    chi = cft.susceptibility(ion, T)
    turned = ion.with_field(1e-13 * np.eye(3))
    assert [d for _, d in ion.get_degeneracies()] == [2] * (len(ion.energies) // 2)
    for k in range(3):
        assert [d for _, d in turned.get_degeneracies(index=k)] == [2] * (len(ion.energies) // 2)
    # the bases differ, the level projectors don't
    U, V = ion.eigenvectors, turned.eigenvectors
    assert any(np.abs(V[k] - U).max() > 1e-3 for k in range(3))
    assert _chi_close(cft.susceptibility(turned, T), np.broadcast_to(chi, (3, 2, 3, 3)), 1e-9)


@pytest.mark.parametrize("Bz", [0.0, 1.0, 7.0])  # T, along the fourfold axis
def test_conv_0016_tetragonal_field_along_the_fourfold_axis(Bz):
    """B20, B40, B44, B60, B64 (D4h, z the fourfold axis), B along z: chi_xx = chi_yy and
    chi_xy = chi_xz = chi_yz = 0."""
    chi = cft.susceptibility(_ion(*TETRAGONAL, (0.0, 0.0, Bz)), TEMPERATURES)
    scale = np.abs(chi).max()
    assert np.abs(chi[:, 0, 0] - chi[:, 1, 1]).max() <= 1e-12 * scale
    assert np.abs(chi[:, [0, 0, 1], [1, 2, 2]]).max() <= 1e-12 * scale


def test_susceptibility_shapes():
    """[N] + [M] + (3, 3) (ADR-0011, rules 4 and 6), as ADR-0011's table for Ho3+, smaller."""
    name, pars = CASES[2]
    T30 = np.linspace(2, 300, 30)
    cases = [
        (_ion(name, pars), 10.0, (3, 3)),
        (_ion(name, pars), [10.0], (1, 3, 3)),
        (_ion(name, pars, n_sets=50), T30, (50, 30, 3, 3)),
        (_ion(name, pars, n_sets=5), 10.0, (5, 3, 3)),
        (_ion(name, pars, np.zeros((30, 3))), 10.0, (30, 3, 3)),
    ]
    for ion, T, shape in cases:
        assert cft.susceptibility(ion, T).shape == shape


def test_susceptibility_rows_equal_single_calls():
    """N fields and M temperatures as rows give what one field and one temperature give."""
    ion = _ion(*CASES[2], FIELDS)
    chi = cft.susceptibility(ion, TEMPERATURES)
    for k, B in enumerate(FIELDS):
        for j, T in enumerate(TEMPERATURES):
            one = cft.susceptibility(_ion(*CASES[2], B), T)
            assert _chi_close(chi[k, j], one, 1e-12)


@pytest.mark.parametrize("temperature", [0.0, -1.0, np.nan, [[1.0]], []])
def test_susceptibility_bad_temperature_raises(temperature):
    with pytest.raises(ValueError):
        cft.susceptibility(_ion(*CASES[0]), temperature)
    with pytest.raises(TypeError):
        cft.susceptibility("Ce", 10.0)


@pytest.mark.parametrize("name", ["Ce", "Ho"])
def test_conv_0016_no_cancellation_deep_in_the_ground_state(name):
    """Free ion at 10 T and 0.05 ... 0.5 K: chi_zz ~ e^-(Delta/k_B T), down to 1e-40 of its
    Curie terms, still to 1e-9 of gJ^2 muB Var(m) / k_B T and positive. The Curie terms
    n = m and the term in <J> are summed as one covariance; subtracted apart, they would
    leave rounding of 1e-16 of <J_z>^2 / k_B T."""
    B = 10.0  # T
    ion = _ion(name, {}, (0.0, 0.0, B))
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    T = np.array([0.05, 0.1, 0.2, 0.5])
    chi_zz = cft.susceptibility(ion, T)[:, 2, 2]
    m = np.arange(-J, J + 1)
    w = np.exp(-gJ * MU_B * B * (m + J) / (K_B * T[:, None]))  # from the ground state
    p = w / w.sum(-1, keepdims=True)
    variance = (p * (m - (p * m).sum(-1, keepdims=True)) ** 2).sum(-1)
    assert variance[0] < 1e-40 * J**2
    assert np.all(chi_zz > 0)
    assert np.allclose(chi_zz, gJ**2 * MU_B * variance / (K_B * T), rtol=1e-9, atol=0)


def test_thermal_rows_adds_the_axis_m_before_the_core():
    """_Thermal.rows: [N] + core -> [N] + [1] + core with rows of temperature, else unchanged."""
    from qespace_cft.observables import _thermal

    ion = _ion(*CASES[0], n_sets=4)
    x = np.zeros((4, 6, 6, 3, 3))  # [N] + a core of 4 axes
    one = _thermal(ion, 10.0, "test")
    rows = _thermal(ion, [1.0, 2.0], "test")
    assert one.rows(x, core=4) is x
    assert rows.rows(x, core=4).shape == (4, 1, 6, 6, 3, 3)
    assert rows.rows(np.zeros(4), core=0).shape == (4, 1)
    assert rows.rows(np.zeros((6, 3)), core=2).shape == (1, 6, 3)  # no axis N


# --- the weights W_nm of CONV-0016: _pair_weights --------------------------------------------


@pytest.mark.parametrize("x", [1e-5, 1e-2, 1.0, 50.0])  # the gap in units of k_B T
def test_pair_weights_of_a_two_level_system(x):
    """Ce3+ with B20 = -10 meV: the ground doublet |+-5/2> split by B along z by 5 gJ muB B,
    the next state > 50 meV up at every field here. At 10 K its two states 0, 1 are a two-level system; their
    van Vleck weight W_01 = W_10 = (p_0 - p_1) / Delta, written out here as
    p_0 (1 - e^-x) / Delta, by its series for small x; W_00 = W_11 = 0 (in _fluctuation)."""
    from qespace_cft.observables import _pair_weights, _thermal

    T = 10.0  # K
    kT = K_B * T
    gJ = cft.IonData("Ce").gJ
    B = x * kT / (5 * gJ * MU_B)  # T
    ion = _ion("Ce", {(2, 0): -10.0}, (0.0, 0.0, B))
    E = ion.energies
    delta = E[1] - E[0]
    assert delta == pytest.approx(x * kT, rel=1e-6) and E[2] - E[1] > 50.0
    W = _pair_weights(ion, _thermal(ion, T, "test"))
    w = np.exp(-(E - E[0]) / kT)
    p = w / w.sum()
    if x < 1e-3:
        expected = p[0] / kT * (1 - x / 2 + x**2 / 6)  # (1 - e^-x) / x to x^3 ~ 1e-15
    else:
        expected = (p[0] - p[1]) / delta
    assert W[0, 1] == pytest.approx(expected, rel=1e-12) and W[1, 0] == W[0, 1]
    assert W[0, 0] == 0.0 and W[1, 1] == 0.0
    if x <= 1e-2:  # continuous into the Curie weight as the gap closes
        assert W[0, 1] == pytest.approx(p[0] / kT, rel=x)
    if x == 50.0:  # far above k_B T: p_1 ~ e^-50, so W_01 = p_0 / Delta
        assert W[0, 1] == pytest.approx(p[0] / delta, rel=1e-12)


def test_pair_weights_curie_inside_a_level():
    """Ce3+, B20 = -10 meV, B = 0: three Kramers doublets (CONV-0015). Inside each, W = p_n / k_B T
    for n != m and 0 for n = m; between them the van Vleck weight; W symmetric."""
    from qespace_cft.observables import _pair_weights, _thermal

    T = np.array([5.0, 300.0])  # K, as rows
    ion = _ion("Ce", {(2, 0): -10.0})
    E = ion.energies
    W = _pair_weights(ion, _thermal(ion, T, "test"))
    assert W.shape == (2, 6, 6)
    for j, kT in enumerate(K_B * T):
        w = np.exp(-(E - E[0]) / kT)
        p = w / w.sum()
        for n in range(6):
            for m in range(6):
                if n == m:
                    expected = 0.0
                elif n // 2 == m // 2:  # one doublet
                    expected = p[n] / kT
                else:
                    expected = (p[n] - p[m]) / (E[m] - E[n])
                assert W[j, n, m] == pytest.approx(expected, rel=1e-12, abs=1e-300)
        assert np.array_equal(W[j], W[j].T)


# --- scattering_weights (CONV-0007, CONV-0014) --------------------------------------------


def _level_blocks(E):
    """Slices of the levels of ascending E (CONV-0015, by the package's own rule)."""
    from qespace_cft.ion import _levels

    return _levels(E)


def _summed_by_levels(W, E):
    """W [i, f, a, b] summed over the states of each pair of levels: (L, L, 3, 3)."""
    blocks = _level_blocks(E)
    return np.array([[W[si, sf].sum(axis=(0, 1)) for sf in blocks] for si in blocks])


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0007_detailed_balance(name, pars, Bxyz):
    """W_fi^ab = e^(-eps_if / k_B T) W_if^ba, eps_if = E_f - E_i, for every pair (CONV-0007)."""
    ion = _ion(name, pars, Bxyz)
    T = np.array([2.0, 50.0])
    W = cft.scattering_weights(ion, T)  # (2, 2J+1, 2J+1, 3, 3)
    eps = ion.excitation_energies
    for j, kT in enumerate(K_B * T):
        swapped = np.swapaxes(W[j], 0, 1)  # [i, f, a, b] holds W[f, i, a, b] = W_fi^ab
        expected = np.exp(-eps / kT)[:, :, None, None] * np.swapaxes(W[j], 2, 3)
        assert np.abs(swapped - expected).max() <= 1e-12 * np.abs(W[j]).max()


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0), (0.0, 30.0, 0.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0007_sum_rule(name, pars, Bxyz):
    """sum_if sum_a W_if^aa = J(J+1) at every temperature and field (CONV-0007, CONV-0014)."""
    ion = _ion(name, pars, Bxyz)
    J = ion.ion_data.J
    W = cft.scattering_weights(ion, TEMPERATURES)
    total = np.einsum("tifaa->t", W)
    assert np.allclose(total, J * (J + 1), rtol=1e-12, atol=0)


@pytest.mark.parametrize(("name", "pars"), CASES)
def test_scattering_weights_hermitian_and_positive_in_alpha_beta(name, pars):
    W = cft.scattering_weights(_ion(name, pars, (0.3, -0.5, 2.0)), 10.0)
    assert np.array_equal(W, np.conj(np.swapaxes(W, -1, -2)))
    assert np.linalg.eigvalsh(W).min() >= -1e-12 * np.abs(W).max()


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_scattering_weights_equal_v1_at_minus_B(name, pars, Bxyz):
    """Equal to v1's scattering_function at -B (P21), its entries k = (i, f) reshaped to
    [i, f, a, b], summed over each pair of levels (single entries inside a level depend on
    the basis, CONV-0014); to 1e-10 of the largest weight. The energies equal v1's too."""
    ion = _ion(name, pars, Bxyz)
    dim = len(ion.energies)
    for T in [2.0, 50.0]:
        eps_v1, W_v1 = v1.scattering_function(_v1(name, pars, -np.asarray(Bxyz)), T)
        W_v1 = W_v1.reshape(dim, dim, 3, 3)
        assert np.allclose(
            eps_v1.reshape(dim, dim),
            ion.excitation_energies,
            rtol=0,
            atol=1e-12 * max(np.ptp(ion.energies), 1.0),
        )
        W = cft.scattering_weights(ion, T)
        mine, theirs = _summed_by_levels(W, ion.energies), _summed_by_levels(W_v1, ion.energies)
        assert np.abs(mine - theirs).max() <= 1e-10 * np.abs(W).max()


def test_scattering_weights_summed_unchanged_by_a_rotation_inside_a_level():
    """Kramers doublets at B = 0 and a field of 1e-13 T, which turns the basis inside them:
    the summed weights of each pair of levels are unchanged, to 1e-9 (CONV-0014)."""
    ion = _ion(*CASES[0])
    turned = ion.with_field((1e-13, 0.0, 0.0))
    assert np.abs(turned.eigenvectors - ion.eigenvectors).max() > 1e-3  # the basis turned
    a = _summed_by_levels(cft.scattering_weights(ion, 5.0), ion.energies)
    b = _summed_by_levels(cft.scattering_weights(turned, 5.0), ion.energies)
    assert np.abs(a - b).max() <= 1e-9 * np.abs(a).max()


def test_susceptibility_uses_the_real_part_of_the_scattering_products():
    """_pair_products is the real part of the one product of matrix elements."""
    from qespace_cft.observables import _matrix_element_products, _pair_products

    ion = _ion(*CASES[2], FIELDS)
    assert np.array_equal(_pair_products(ion), _matrix_element_products(ion).real)


def test_scattering_weights_shapes():
    """[N] + [M] + (2J+1, 2J+1, 3, 3) (ADR-0011, rules 4 and 6), Ho3+ (17 states)."""
    name, pars = CASES[2]
    cases = [
        (_ion(name, pars), 5.0, (17, 17, 3, 3)),
        (_ion(name, pars), [5.0], (1, 17, 17, 3, 3)),
        (_ion(name, pars, n_sets=4), [5.0, 10.0, 20.0], (4, 3, 17, 17, 3, 3)),
        (_ion(name, pars, np.zeros((6, 3))), 5.0, (6, 17, 17, 3, 3)),
    ]
    for ion, T, shape in cases:
        W = cft.scattering_weights(ion, T)
        assert W.shape == shape and W.dtype == complex


@pytest.mark.parametrize("temperature", [0.0, np.nan, [[1.0]], []])
def test_scattering_weights_bad_temperature_raises(temperature):
    with pytest.raises(ValueError):
        cft.scattering_weights(_ion(*CASES[0]), temperature)
    with pytest.raises(TypeError):
        cft.scattering_weights("Ce", 10.0)


# --- cross_section_crystal (CONV-0007) -------------------------------------------------------

Q_ROWS = [(1.0, 0.0, 0.0), (0.3, -1.2, 2.0), (0.0, 0.0, 4.0)]  # 1/A, local frame
E_INCIDENT = 30.0  # meV, test value


def _blocks_summed(w, E):
    """w [i, f] summed over each pair of levels of E (CONV-0015): (L, L); NaN kept."""
    blocks = _level_blocks(E)
    return np.array([[w[si, sf].sum() for sf in blocks] for si in blocks])


def _f2_change_from_v1(name, Qnorm):
    """F^2 ours / F^2 v1's at |Q| (1/A): 1, except for Ce, whose <j0>, <j2> are Ce3+'s
    (Lisher and Forsyth), v1's Ce2+'s (AUDIT P13). Both from the same dipole formula,
    <j0> + (2 - gJ)/gJ <j2>, s = |Q|/4 pi; the cross sections carry F^2 as a factor."""
    if name != "Ce":
        return 1.0
    s2 = (Qnorm / (4 * np.pi)) ** 2
    gJ = cft.IonData(name).gJ

    def F(coefficients):
        def j(A, a, B, b, C, c, D):
            return A * np.exp(-a * s2) + B * np.exp(-b * s2) + C * np.exp(-c * s2) + D

        return j(*coefficients["j0"]) + (2 - gJ) / gJ * s2 * j(*coefficients["j2"])

    ours = cft.IonData(name).form_factor_coefficients
    return (F(ours) / F(v1.Ion(name).mffCoefficients)) ** 2


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_cross_section_crystal_equals_v1_at_minus_B(name, pars, Bxyz):
    """3 rows of temperature and Q, paired; E_incident 30 and 3 meV, u2 0.01 A^2: equal to
    v1's at -B (P21), reshaped to [i, f] and summed over each pair of levels, to 1e-10 of the
    largest weight; NaN at the same pairs. Ce's v1 weights times the change of F^2 (AUDIT P13:
    +0.12 %, +1.70 %, +7.21 % at the three |Q| 1, 2.35, 4 1/A)."""
    ion = _ion(name, pars, Bxyz)
    dim = len(ion.energies)
    T = [2.0, 10.0, 50.0]
    for E_incident in [30.0, 3.0]:
        w = cft.cross_section_crystal(ion, T, Q_ROWS, E_incident, u2=0.01)
        assert w.shape == (3, dim, dim)
        for k in range(3):
            _, old = v1.cross_section_crystal(
                _v1(name, pars, -np.asarray(Bxyz)), T[k], Q_ROWS[k], E_incident, u2=0.01
            )
            old = old.reshape(dim, dim) * _f2_change_from_v1(name, np.linalg.norm(Q_ROWS[k]))
            assert np.array_equal(np.isnan(w[k]), np.isnan(old))
            mine, theirs = _blocks_summed(w[k], ion.energies), _blocks_summed(old, ion.energies)
            finite = np.isfinite(theirs)
            assert np.array_equal(finite, np.isfinite(mine))
            scale = np.nanmax(np.abs(old))
            assert np.abs(mine[finite] - theirs[finite]).max() <= 1e-10 * scale


@pytest.mark.parametrize("axis", [0, 1, 2])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0007_projector_along_an_axis(name, pars, axis):
    """Q along axis c: the full projector (delta_ab - Q_a Q_b) gives the sum of the two
    diagonal weights W^aa, a != c, times the prefactor of CONV-0007 written out here."""
    ion = _ion(name, pars, (0.3, -0.5, 2.0))
    Qnorm, T, u2 = 2.5, 10.0, 0.02  # 1/A, K, A^2
    Q = np.zeros(3)
    Q[axis] = Qnorm
    w = cft.cross_section_crystal(ion, T, Q, E_INCIDENT, u2)
    W = cft.scattering_weights(ion, T)
    others = [a for a in range(3) if a != axis]
    diagonal = (W[..., others[0], others[0]] + W[..., others[1], others[1]]).real
    data = ion.ion_data
    ratio = 1 - ion.excitation_energies / E_INCIDENT
    kf_ki = np.sqrt(np.where(ratio >= 0, ratio, np.nan))
    prefactor = (
        cft.constants.gamma_r0_sq
        * (data.gJ / 2 * data.form_factor(Qnorm)) ** 2
        * np.exp(-(Qnorm**2) * u2 / 3)
    )
    expected = prefactor * kf_ki * diagonal
    assert np.array_equal(np.isnan(w), np.isnan(expected))
    finite = np.isfinite(w)
    assert np.allclose(w[finite], expected[finite], rtol=1e-12, atol=1e-12 * np.nanmax(w))


def test_cross_section_crystal_rows_are_paired():
    """Row k of temperature and of Qxyz is data point k (ADR-0011, rule 3): equal to the
    single calls; one value of temperature with rows of Q repeats it."""
    ion = _ion(*CASES[0], n_sets=2)
    T = [2.0, 10.0, 50.0]
    w = cft.cross_section_crystal(ion, T, Q_ROWS, E_INCIDENT)
    assert w.shape == (2, 3, 6, 6)
    for k in range(3):
        one = cft.cross_section_crystal(ion, T[k], Q_ROWS[k], E_INCIDENT)
        assert np.allclose(w[:, k], one, rtol=1e-14, atol=0, equal_nan=True)
    w_T = cft.cross_section_crystal(ion, 10.0, Q_ROWS, E_INCIDENT)
    for k in range(3):
        one = cft.cross_section_crystal(ion, 10.0, Q_ROWS[k], E_INCIDENT)
        assert np.allclose(w_T[:, k], one, rtol=1e-14, atol=0, equal_nan=True)
    w_Q = cft.cross_section_crystal(ion, T, Q_ROWS[1], E_INCIDENT)
    assert w_Q.shape == (2, 3, 6, 6)


def test_cross_section_crystal_shapes():
    """ADR-0011's table: 200 rows of each for Ho3+ give (200, 17, 17); one each (17, 17)."""
    ion = _ion(*CASES[2])
    T = np.linspace(2, 20, 200)
    Q = np.outer(np.linspace(0.5, 3, 200), [0.0, 0.6, 0.8])
    assert cft.cross_section_crystal(ion, T, Q, E_INCIDENT).shape == (200, 17, 17)
    assert cft.cross_section_crystal(ion, 5.0, (0, 0, 1), E_INCIDENT).shape == (17, 17)
    assert cft.cross_section_crystal(ion, [5.0], (0, 0, 1), E_INCIDENT).shape == (1, 17, 17)


def test_cross_section_crystal_nan_beyond_the_incident_energy_without_warning():
    """Q133, as v1: NaN where E_f - E_i > E_incident, and no warning."""
    ion = _ion(*CASES[0])  # Ce3+, excitations up to ~ 8 meV
    E_incident = 3.0  # meV
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        w = cft.cross_section_crystal(ion, 10.0, (0, 0, 1), E_incident)
    assert np.array_equal(np.isnan(w), ion.excitation_energies > E_incident)
    assert np.isnan(w).any() and np.isfinite(w).any()


@pytest.mark.parametrize(
    ("temperature", "Qxyz"),
    [
        ([2.0, 5.0, 10.0], np.ones((5, 3))),
        (10.0, np.zeros((0, 3))),
        (10.0, (0.0, 0.0, 0.0)),
        (10.0, [[1.0, 0.0, 0.0], [0.0, 0.0, 0.0]]),
        (10.0, (1.0, 0.0)),
        (10.0, (np.nan, 0.0, 1.0)),
        (10.0, np.ones((2, 2, 3))),
        (0.0, (0.0, 0.0, 1.0)),
    ],
)
def test_cross_section_crystal_bad_conditions_raise(temperature, Qxyz):
    """Rows of different lengths, no rows, Q zero or not (3,)/(M, 3), not finite; T <= 0."""
    with pytest.raises(ValueError):
        cft.cross_section_crystal(_ion(*CASES[0]), temperature, Qxyz, E_INCIDENT)


@pytest.mark.parametrize(
    ("E_incident", "u2"),
    [
        ([30.0, 40.0], 0.0),
        (30.0, [0.0, 0.01]),
        (0.0, 0.0),
        (-5.0, 0.0),
        (np.inf, 0.0),
        (30.0, -0.1),
    ],
)
def test_cross_section_crystal_bad_settings_raise(E_incident, u2):
    """A setting is one value (ADR-0011, rule 1, Q134): rows raise; E_incident > 0, u2 >= 0."""
    with pytest.raises(ValueError):
        cft.cross_section_crystal(_ion(*CASES[0]), 10.0, (0, 0, 1), E_incident, u2)


# --- cross_section_powder (CONV-0007) --------------------------------------------------------


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_cross_section_powder_equals_v1_at_minus_B(name, pars, Bxyz):
    """3 paired rows of temperature and |Q|, E_incident 30 and 3 meV, u2 0.01 A^2: equal to
    v1's at -B, summed over each pair of levels, to 1e-10 of the largest weight; NaN alike.
    Ce's v1 weights times the change of F^2 (AUDIT P13: +0.05 %, +0.59 %, +7.21 % at |Q| 0.5,
    1.7, 4 1/A)."""
    ion = _ion(name, pars, Bxyz)
    dim = len(ion.energies)
    T, Qnorm = [2.0, 10.0, 50.0], [0.5, 1.7, 4.0]
    for E_incident in [30.0, 3.0]:
        w = cft.cross_section_powder(ion, T, Qnorm, E_incident, u2=0.01)
        assert w.shape == (3, dim, dim)
        for k in range(3):
            _, old = v1.cross_section_powder(
                _v1(name, pars, -np.asarray(Bxyz)), T[k], Qnorm[k], E_incident, u2=0.01
            )
            old = old.reshape(dim, dim) * _f2_change_from_v1(name, Qnorm[k])
            assert np.array_equal(np.isnan(w[k]), np.isnan(old))
            mine, theirs = _blocks_summed(w[k], ion.energies), _blocks_summed(old, ion.energies)
            finite = np.isfinite(theirs)
            scale = np.nanmax(np.abs(old))
            assert np.abs(mine[finite] - theirs[finite]).max() <= 1e-10 * scale


def _icosahedron():
    """The 12 vertices of an icosahedron, unit vectors: their sum of q_a q_b is 4 delta_ab."""
    g = (1 + 5**0.5) / 2
    v = [(0, s1, s2 * g) for s1 in (1, -1) for s2 in (1, -1)]
    v = v + [(b, c, a) for a, b, c in v] + [(c, a, b) for a, b, c in v]
    v = np.array(v, dtype=float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 0.0), (0.3, -0.5, 2.0)])
@pytest.mark.parametrize(("name", "pars"), CASES)
def test_conv_0007_powder_is_the_crystal_averaged_over_directions(name, pars, Bxyz):
    """The powder equals cross_section_crystal averaged over the 12 directions of an
    icosahedron, whose second moment is isotropic: <Q_a Q_b> = delta_ab / 3 exactly."""
    directions = _icosahedron()
    assert np.allclose(directions.T @ directions / 12, np.eye(3) / 3, rtol=0, atol=1e-15)
    ion = _ion(name, pars, Bxyz)
    Qnorm, T = 1.7, 10.0
    crystal = cft.cross_section_crystal(ion, T, Qnorm * directions, E_INCIDENT, 0.01)
    powder = cft.cross_section_powder(ion, T, Qnorm, E_INCIDENT, 0.01)
    average = crystal.mean(axis=0)
    assert np.array_equal(np.isnan(average), np.isnan(powder))
    finite = np.isfinite(powder)
    assert np.allclose(average[finite], powder[finite], rtol=0, atol=1e-12 * np.nanmax(powder))


def test_cross_section_powder_shapes_and_rows():
    """ADR-0011: (17, 17) for one each, (M, 17, 17) for rows; 3 temperatures against 5 |Q|
    raise (the table's example); a single |Q| of zero is allowed (F(0) = 1)."""
    ion = _ion(*CASES[2])
    assert cft.cross_section_powder(ion, 5.0, 1.0, E_INCIDENT).shape == (17, 17)
    assert cft.cross_section_powder(ion, [2.0, 5.0], 1.0, E_INCIDENT).shape == (2, 17, 17)
    assert cft.cross_section_powder(ion, 5.0, [0.0, 1.0, 2.0], E_INCIDENT).shape == (3, 17, 17)
    with pytest.raises(ValueError, match="same length"):
        cft.cross_section_powder(ion, [2.0, 5.0, 10.0], np.linspace(0.5, 3, 5), E_INCIDENT)


@pytest.mark.parametrize(
    ("temperature", "Qnorm", "E_incident", "u2"),
    [
        (10.0, -1.0, 30.0, 0.0),
        (10.0, [1.0, np.nan], 30.0, 0.0),
        (10.0, [], 30.0, 0.0),
        (10.0, [[1.0]], 30.0, 0.0),
        (10.0, 1.0, [30.0], 0.0),
        (10.0, 1.0, 30.0, [0.0]),
        (-1.0, 1.0, 30.0, 0.0),
    ],
)
def test_cross_section_powder_bad_input_raises(temperature, Qnorm, E_incident, u2):
    with pytest.raises(ValueError):
        cft.cross_section_powder(_ion(*CASES[0]), temperature, Qnorm, E_incident, u2)


# --- the g-tensor of a doublet (CONV-0017, ADR-0014) -----------------------------------------

GJ_CE = 6 / 7  # Lande: L = 3, S = 1/2, J = 5/2
GJ_PR = 4 / 5  # Lande: L = 5, S = 1, J = 4
# Low-symmetry Kramers sets (meV, test values), no symmetry axis; first gaps 6.4 and 9.7 meV.
LOW_CE = ("Ce", {(2, 0): 1.05, (2, 2): -0.63, (2, -2): 0.36, (4, 0): 0.036, (4, 2): -0.024,
                 (4, 4): 0.06, (4, -3): 0.018})  # fmt: skip
LOW_YB = ("Yb", {(2, 0): 0.4, (2, 1): -0.15, (2, -2): 0.1, (4, 0): 0.02, (4, 3): 0.1,
                 (4, -1): -0.03, (6, 0): 1e-4, (6, -5): 2e-4})  # fmt: skip
PR_TETRAGONAL = ("Pr", {(2, 0): 0.3, (4, 0): 0.01, (4, 4): 0.05})  # CONV-0011's example


def _doublet_block(ion, level=0):
    """<n|J_a|m> of the two states of a doublet level, (3, 2, 2), from ion.Jxyz (no axis N)."""
    degeneracies = [d for _, d in ion.get_degeneracies()]
    assert degeneracies[level] == 2
    k = sum(degeneracies[:level]) + np.arange(2)
    return ion.Jxyz[:, k][:, :, k]


def _random_unitary(seed):
    """A random 2x2 unitary: QR of a complex Gaussian matrix (seed fixed)."""
    rng = np.random.default_rng(seed)
    U, _ = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
    return U


def _assert_principal(result, expected_values, rtol=1e-12):
    """g_i^2 against the expected g_i^2, to rtol of the largest (sqrt would amplify rounding)."""
    expected = np.asarray(expected_values, dtype=float) ** 2
    assert np.abs(result.principal_values**2 - expected).max() <= rtol * expected.max()


def test_g_tensor_is_a_named_tuple():
    """ADR-0014: GTensor of G, principal_values, principal_axes."""
    r = cft.g_tensor(_ion("Ce", {(2, 0): 1.0}))
    assert type(r).__name__ == "GTensor"
    assert list(r._fields) == ["G", "principal_values", "principal_axes"]
    assert r.G is r[0]


@pytest.mark.parametrize("B20", [-1.0, 1.0])  # meV
def test_conv_0017_ce_pure_m_doublets(B20):
    """Ce3+, B20 alone: the ground doublet is |+-5/2> for B20 < 0 and |+-1/2> for B20 > 0.
    |+-m>, |m| > 1/2: g_par = 2 gJ |m|, g_perp = 0 -> (0, 0, 30/7). |+-1/2>: g_par = gJ,
    g_perp = gJ (J + 1/2) -> (6/7, 18/7, 18/7). The axis of g_par is z, to 1e-12."""
    r = cft.g_tensor(_ion("Ce", {(2, 0): B20}))
    if B20 < 0:
        _assert_principal(r, [0.0, 0.0, 2 * GJ_CE * 5 / 2])
        axis = r.principal_axes[:, 2]
    else:
        _assert_principal(r, [GJ_CE, GJ_CE * 3, GJ_CE * 3])
        axis = r.principal_axes[:, 0]
    assert np.abs(axis - [0.0, 0.0, 1.0]).max() <= 1e-12


def test_conv_0017_ce_cubic_gamma7_is_isotropic():
    """Ce3+ cubic, B40 = 0.5, B44 = 5 B40 meV: the ground level is Gamma7,
    sqrt(1/6)|+-5/2> - sqrt(5/6)|-+3/2>; g = 2 gJ |<J_z>| = 2 gJ |5/12 - 15/12| = 10/7,
    isotropic: G = (10/7)^2 times the identity, to 1e-12."""
    r = cft.g_tensor(_ion("Ce", {(4, 0): 0.5, (4, 4): 2.5}))
    g = 2 * GJ_CE * abs(1 / 6 * 5 / 2 - 5 / 6 * 3 / 2)
    assert np.abs(r.G - g**2 * np.eye(3)).max() <= 1e-12 * g**2
    _assert_principal(r, [g, g, g])


def test_conv_0017_ce_cubic_gamma8_has_no_g_tensor():
    """Ce3+ cubic, B40 = -0.5, B44 = 5 B40 meV: the ground level is the Gamma8 quartet."""
    ion = _ion("Ce", {(4, 0): -0.5, (4, 4): -2.5})
    assert ion.get_degeneracies()[0][1] == 4
    with pytest.raises(ValueError, match="level 0 has 4 states"):
        cft.g_tensor(ion)


@pytest.mark.parametrize(("name", "pars"), [LOW_CE, LOW_YB])
def test_conv_0017_g_unchanged_by_a_unitary_inside_the_doublet(name, pars):
    """A random U in U(2) turns the doublet's basis: g = gJ Tr(P J_a sigma_b), with sigma =
    operators.pauli, changes; g g^T does not, and equals g_tensor's G (computed in its trace
    form), to 1e-12 of its largest element. The trace form 2 gJ^2 Tr(P J_a P J_b) of the
    turned block equals g g^T too (CONV-0017: Tr(s_c s_d) = 2 delta_cd)."""
    ion = _ion(name, pars)
    gJ = ion.ion_data.gJ
    G = cft.g_tensor(ion).G
    J = _doublet_block(ion)
    g0 = gJ * np.einsum("aij,bji->ab", J, pauli).real
    for seed in range(3):
        U = _random_unitary(seed)
        turned = np.einsum("ji,ajk,kl->ail", U.conj(), J, U)
        g1 = gJ * np.einsum("aij,bji->ab", turned, pauli).real
        assert np.abs(g1 - g0).max() > 0.1 * np.abs(g0).max()  # g is not a result
        assert np.abs(g1 @ g1.T - G).max() <= 1e-12 * np.abs(G).max()
        traced = 2 * gJ**2 * np.einsum("aij,bji->ab", turned, turned).real
        assert np.abs(traced - g1 @ g1.T).max() <= 1e-12 * np.abs(G).max()


@pytest.mark.parametrize(("name", "pars"), [LOW_CE, LOW_YB])
def test_adr_0014_principal_axes(name, pars):
    """principal_axes orthonormal columns, G a_i = g_i^2 a_i, values ascending and >= 0, each
    column's largest component positive; the columns are those of numpy.linalg.eigh of G up
    to that sign (the values differ here, so each axis is fixed up to sign). To 1e-12."""
    r = cft.g_tensor(_ion(name, pars))
    a, g = r.principal_axes, r.principal_values
    assert np.array_equal(r.G, r.G.T)
    assert np.abs(a.T @ a - np.eye(3)).max() <= 1e-12
    assert np.abs(r.G @ a - a * g**2).max() <= 1e-12 * np.abs(r.G).max()
    assert np.all(g >= 0) and np.all(np.diff(g) > 0)
    largest = a[np.argmax(np.abs(a), axis=0), np.arange(3)]
    assert np.all(largest > 0)
    _, eigh_axes = np.linalg.eigh(r.G)
    assert np.abs(np.abs(np.sum(eigh_axes * a, axis=0)) - 1).max() <= 1e-12


def test_adr_0014_sign_rule_of_equal_components():
    """Ce3+, B20 = 1, B2-2 = 0.3 meV: O_2^-2 ~ J_x J_y + J_y J_x turns the principal axes in
    the xy plane by 45 degrees, to (1, 1, 0)/sqrt 2 and (1, -1, 0)/sqrt 2, whose largest
    components are equal in size: the first is made positive (ADR-0014, config.rtol)."""
    r = cft.g_tensor(_ion("Ce", {(2, 0): 1.0, (2, -2): 0.3}))
    s = 1 / np.sqrt(2)
    expected = [[0.0, 0.0, 1.0], [s, s, 0.0], [s, -s, 0.0]]
    found = [list(column) for column in r.principal_axes.T]
    for e in expected:
        assert any(np.abs(np.subtract(f, e)).max() <= 1e-12 for f in found), (e, found)


@pytest.mark.parametrize(("name", "pars"), [LOW_CE, LOW_YB])
def test_conv_0017_splitting_in_a_small_field(name, pars):
    """|B| = 1 mT along x, y, z, (1, 1, 1) and each principal axis: the doublet splits by
    muB sqrt(B^T G B) (CONV-0006, CONV-0017). For a Kramers doublet the second-order shifts
    are equal (an operator even under time reversal is constant on the doublet), so the
    relative error is third order, about (gJ J muB |B| / gap)^2 = 3e-10 or less here, plus
    rounding of 1e-15 meV in a splitting of 1e-4 meV; tolerance 10 times that."""
    ion = _ion(name, pars)
    r = cft.g_tensor(ion)
    J, gJ = ion.ion_data.J, ion.ion_data.gJ
    gap = ion.get_degeneracies()[1][0] - ion.get_degeneracies()[0][0]
    B = 1e-3  # T
    directions = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]] + list(r.principal_axes.T)
    directions = np.array(directions, dtype=float)
    fields = B * directions / np.linalg.norm(directions, axis=-1, keepdims=True)
    E = ion.with_field(fields).energies  # (7, 2J+1)
    split = E[:, 1] - E[:, 0]
    predicted = MU_B * np.sqrt(np.einsum("ka,ab,kb->k", fields, r.G, fields))
    tolerance = 10 * ((gJ * J * MU_B * B / gap) ** 2 + 1e-15 / split.min())
    assert np.abs(split / predicted - 1).max() <= tolerance


@pytest.mark.parametrize(("name", "pars"), [LOW_CE, LOW_YB])
def test_conv_0017_curie_constant_of_the_susceptibility(name, pars):
    """At 0.5 and 1 K only the doublet is populated (excited weight below e^-(gap/k_B T),
    1e-32 or less): T chi = C + chi_vV T, so C = T1 chi1 - (T2 chi2 - T1 chi1) T1 / (T2 - T1)
    equals muB G / (4 k_B) in muB K / T (CONV-0016, CONV-0017), to 1e-12 of its largest."""
    ion = _ion(name, pars)
    G = cft.g_tensor(ion).G
    T1, T2 = 0.5, 1.0  # K
    chi1, chi2 = cft.susceptibility(ion, [T1, T2])
    curie = T1 * chi1 - (T2 * chi2 - T1 * chi1) * T1 / (T2 - T1)
    expected = MU_B * G / (4 * K_B)
    gap = ion.get_degeneracies()[1][0] - ion.get_degeneracies()[0][0]
    assert np.exp(-gap / (K_B * T2)) < 1e-32
    assert np.abs(curie - expected).max() <= 1e-12 * np.abs(expected).max()


def test_conv_0017_non_kramers_ising_doublet():
    """Pr3+, tetragonal B20 = 0.3, B40 = 0.01, B44 = 0.05 meV, level 1, a doublet of an
    integer-J ion: G of rank 1 along z (g_perp = 0), g_par = 2 gJ a with +-a the eigenvalues
    of the 2x2 block of J_z (J_x, J_y vanish on it). Zero to 1e-12 of (2 gJ J)^2."""
    ion = _ion(*PR_TETRAGONAL)
    r = cft.g_tensor(ion, level=1)
    J = _doublet_block(ion, level=1)
    scale = (2 * GJ_PR * 4) ** 2
    assert np.abs(J[:2]).max() <= 1e-12 * 4
    a = np.linalg.eigvalsh(J[2]).max()
    assert a > 0.5
    _assert_principal(r, [0.0, 0.0, 2 * GJ_PR * a])
    assert np.abs(r.principal_values[:2] ** 2).max() <= 1e-12 * scale
    assert np.abs(r.principal_axes[:, 2] - [0.0, 0.0, 1.0]).max() <= 1e-12


def test_conv_0017_non_kramers_cubic_gamma3_is_non_magnetic():
    """Pr3+ cubic, B40 = 0.05, B44 = 5 B40 meV: level 1 is the Gamma3 doublet, in which J has
    no matrix elements: G = 0, to 1e-12 of (2 gJ J)^2."""
    ion = _ion("Pr", {(4, 0): 0.05, (4, 4): 0.25})
    assert [d for _, d in ion.get_degeneracies()][:2] == [3, 2]
    r = cft.g_tensor(ion, level=1)
    assert np.abs(r.G).max() <= 1e-12 * (2 * GJ_PR * 4) ** 2


def test_conv_0017_a_singlet_has_no_g_tensor():
    """Level 0 of the tetragonal Pr3+ is a singlet."""
    with pytest.raises(ValueError, match="level 0 has 1 state,"):
        cft.g_tensor(_ion(*PR_TETRAGONAL), level=0)


def test_adr_0014_shapes():
    """[N] + (3, 3), [N] + (3,), [N] + (3, 3): no axis N, N = 5 sets, N = 1 set, N = 4 fields
    of zero; each row equal to the single Ion's, to 1e-12."""
    name, pars = LOW_CE
    single = cft.g_tensor(_ion(name, pars))
    cases = [
        (_ion(name, pars), ()),
        (_ion(name, pars, n_sets=5), (5,)),
        (cft.Ion(cft.IonData(name), cft.CrystalFieldParameters(list(pars), [list(pars.values())])),
         (1,)),
        (_ion(name, pars, np.zeros((4, 3))), (4,)),
    ]  # fmt: skip
    for ion, axis in cases:
        r = cft.g_tensor(ion)
        assert r.G.shape == axis + (3, 3)
        assert r.principal_values.shape == axis + (3,)
        assert r.principal_axes.shape == axis + (3, 3)
    sets = _ion(name, pars, n_sets=5)
    r = cft.g_tensor(sets)
    for k, scale in enumerate(np.linspace(0.5, 1.5, 5)):
        one = cft.g_tensor(_ion(name, {lm: scale * v for lm, v in pars.items()}))
        for a, b in zip(r, one):
            assert np.abs(a[k] - b).max() <= 1e-12 * np.abs(b).max()
    for a, b in zip(cft.g_tensor(cases[3][0]), single):
        assert np.abs(a - b).max() <= 1e-12 * np.abs(b).max()


@pytest.mark.parametrize("Bxyz", [(0.0, 0.0, 1e-3), [(0.0, 0.0, 0.0), (0.0, 1e-9, 0.0)]])
def test_adr_0014_a_field_raises(Bxyz):
    """A field other than zero, also in one row of N, raises; with_field((0, 0, 0)) is the
    way back. The message names the first row with a field."""
    ion = _ion("Ce", {(2, 0): 1.0}, Bxyz)
    match = "row 1" if np.ndim(Bxyz) == 2 else "field"
    with pytest.raises(ValueError, match=match):
        cft.g_tensor(ion)
    assert cft.g_tensor(ion.with_field((0, 0, 0))).G.shape == (3, 3)


def test_adr_0014_odd_rank_raises_unless_zero():
    """A parameter of odd rank with a value other than zero raises, naming it and the first
    such row; with the value zero in every row it is accepted."""
    with pytest.warns(UserWarning, match="odd rank"):
        p = cft.CrystalFieldParameters([(2, 0), (3, 1)], [[1.0, 0.0], [1.0, 0.1], [1.0, 0.2]])
    ion = cft.Ion(cft.IonData("Ce"), p)
    with pytest.raises(ValueError, match=r"\(3, 1\).*row 1"):
        cft.g_tensor(ion)
    zero = cft.Ion(cft.IonData("Ce"), p.with_values([1.0, 0.0]))  # |+-1/2>, as B20 alone
    _assert_principal(cft.g_tensor(zero), [GJ_CE, 3 * GJ_CE, 3 * GJ_CE])


def test_adr_0014_a_level_not_a_doublet_names_the_first_row():
    """Pr3+ tetragonal with B20 of both signs: level 1 is a doublet for B20 = 0.3 meV, and
    the message names the first row where it is not, with its number of states."""
    name, pars = PR_TETRAGONAL
    values = [list(pars.values()), [-0.3, 0.01, 0.05], [-0.3, 0.01, 0.05]]
    ion = cft.Ion(cft.IonData(name), cft.CrystalFieldParameters(list(pars), values))
    n = [d for _, d in ion.get_degeneracies(index=1)][1]
    assert n != 2
    with pytest.raises(ValueError, match=f"level 1 has {n} state.* in row 1 "):
        cft.g_tensor(ion, level=1)


@pytest.mark.parametrize(
    ("level", "match"),
    [(7, "level 7 has 0 states"), (-1, "level -1 has 0 states"), (1.0, "integer"),
     (True, "integer"), ("0", "integer"), (None, "integer")],
)  # fmt: skip
def test_adr_0014_a_bad_level_raises(level, match):
    """Tetragonal Pr3+ has 7 levels, 0 ... 6: level 7 and level -1 have no states and fail
    the doublet check; a level that is not an integer raises (ADR-0014)."""
    with pytest.raises(ValueError, match=match):
        cft.g_tensor(_ion(*PR_TETRAGONAL), level=level)


def test_g_tensor_ion_must_be_an_ion():
    with pytest.raises(TypeError):
        cft.g_tensor("Ce")


def test_adr_0014_logs_once_per_call(monkeypatch, caplog):
    """One DEBUG line per call, naming the axis N and the level (ADR-0009)."""
    ion = _ion(*PR_TETRAGONAL, n_sets=3)
    ion.Jxyz
    monkeypatch.setattr(cft.config, "log_level", "DEBUG")
    with caplog.at_level("DEBUG", logger="qespace_cft"):
        cft.g_tensor(ion, level=1)
    messages = [r.getMessage() for r in caplog.records if r.name == "qespace_cft.observables"]
    assert messages == ["g_tensor: 3 Hamiltonians; level 1"]
