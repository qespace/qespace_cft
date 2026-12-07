"""Tests of ``qespace_cft.CrystalFieldParameters`` (a table of sets, ADR-0010) and ``allowed``.

v1's results (v1 at 8d671d1, see ``_v1_frozen``) are read, frozen, from ``tests/data/v1_references.json``
through ``_v1_frozen``, which mirrors v1's API; nothing imports ``qespace_cef``.
"""

import warnings

import numpy as np
import pytest
from cft import _v1_frozen as v1

import qespace_cft as cft
from qespace_cft import tables
from qespace_cft.parameters import allowed

# Every even-rank (l, m), with test values in the given units.
EVEN_LM = [(l, m) for l in (0, 2, 4, 6) for m in range(-l, l + 1)]  # noqa: E741
TEST_VALUES = [0.37 * (k + 1) * (-1) ** k / 10 ** (lm[0] // 2) for k, lm in enumerate(EVEN_LM)]


def _v1_label(l, m):  # noqa: E741
    return f"B{l}{m}" if m >= 0 else f"B{l}m{-m}"


def _v1_values(values, units):
    """One set of values in meV through v1's CEFpars, in the order of EVEN_LM."""
    old = v1.CEFpars({_v1_label(*lm): v for lm, v in zip(EVEN_LM, values)}, units=units)
    return [old.Bpars[_v1_label(*lm)] for lm in EVEN_LM]


@pytest.mark.parametrize("units", ["meV", "K", "invcm"])
def test_one_set_equals_v1(units):
    """All 28 even-rank parameters of one set, in meV, K or cm^-1, stored in meV as v1's CEFpars, bit for bit."""
    p = cft.CrystalFieldParameters(EVEN_LM, TEST_VALUES, units=units)
    assert p.indices == tuple(EVEN_LM) and p.values.shape == (28,)
    assert p.values.tolist() == _v1_values(TEST_VALUES, units)


@pytest.mark.parametrize("units", ["meV", "K", "invcm"])
def test_n_sets_equal_v1(units):
    """N = 5 sets as rows: each row equals v1's CEFpars of that set, bit for bit."""
    rows = np.array(TEST_VALUES) * np.linspace(0.5, 1.5, 5)[:, None]
    p = cft.CrystalFieldParameters(EVEN_LM, rows, units=units)
    assert p.values.shape == (5, 28)
    for n in range(5):
        assert p.values[n].tolist() == _v1_values(rows[n], units)


def test_set_axis_follows_the_form_not_the_length():
    """(K,) gives no set axis, (1, K) a set axis of length 1 (ADR-0011, rule 4)."""
    assert cft.CrystalFieldParameters([(2, 0), (4, 0)], [1.0, 0.1]).values.shape == (2,)
    assert cft.CrystalFieldParameters([(2, 0), (4, 0)], [[1.0, 0.1]]).values.shape == (1, 2)
    assert cft.CrystalFieldParameters([], []).values.shape == (0,)


def test_with_values_keeps_the_indices():
    p = cft.CrystalFieldParameters([(2, 0)], [1.0], units="K", point_group="4mm")
    q = p.with_values([[0.5], [0.7]])
    assert q.indices == p.indices and q.point_group == "C4v" and q.notation == "stevens"
    assert q.values.tolist() == [[0.5], [0.7]] and not hasattr(q, "units")
    assert np.array_equal(p.with_values(p.values).values, p.values)  # values in meV round-trip


def test_with_values_does_not_warn_again():
    """The indices are checked once: an odd rank warns when built, not in with_values."""
    with pytest.warns(UserWarning):
        p = cft.CrystalFieldParameters([(1, 0)], [0.1])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        p.with_values([0.2])


@pytest.mark.parametrize(
    "values", [[1.0, 2.0, 3.0], [[1.0]], np.ones((2, 2, 2)), 1.0, [1.0, np.nan], np.ones((0, 2))]
)
def test_with_values_checks_the_values(values):
    p = cft.CrystalFieldParameters([(2, 0), (4, 0)], [1.0, 0.1])
    with pytest.raises(ValueError):
        p.with_values(values)


def test_stored_values_do_not_follow_the_input():
    """The caller's array is copied: changing it later changes nothing."""
    given = np.array([1.0, 2.0])
    p = cft.CrystalFieldParameters([(2, 0), (4, 0)], given)
    given[0] = 99.0
    assert p.values.tolist() == [1.0, 2.0]


@pytest.mark.parametrize("attribute", ["indices", "values", "notation", "point_group", "new"])
def test_attributes_cannot_be_assigned_or_deleted(attribute):
    """CrystalFieldParameters is immutable (ADR-0010)."""
    p = cft.CrystalFieldParameters([(2, 0)], [1.0])
    with pytest.raises(AttributeError):
        setattr(p, attribute, 1.0)
    with pytest.raises(AttributeError):
        delattr(p, attribute)


def test_values_cannot_be_written():
    p = cft.CrystalFieldParameters([(2, 0), (4, 0)], [[1.0, 0.1], [2.0, 0.2]])
    with pytest.raises(ValueError):
        p.values[0, 0] = 0.0
    assert p.values.tolist() == [[1.0, 0.1], [2.0, 0.2]]


@pytest.mark.parametrize("notation", ["wybourne", "Stevens", "Lea"])
def test_other_notations_are_not_implemented(notation):
    """Stevens only (ADR-0012)."""
    with pytest.raises(NotImplementedError):
        cft.CrystalFieldParameters([(2, 0)], [1.0], notation=notation)


@pytest.mark.parametrize(
    ("indices", "values"),
    [
        (["B20"], [1.0]),
        ([(2,)], [1.0]),
        ([(2, 0, 0)], [1.0]),
        ([(2.0, 0)], [1.0]),
        ([(True, 0)], [1.0]),
        ([(7, 0)], [1.0]),
        ([(2, 3)], [1.0]),
        ([(2, -3)], [1.0]),
        ([(2, 0), (2, 0)], [1.0, 2.0]),
        ([(2, 0)], [np.nan]),
        ([(2, 0)], [[1.0], [np.inf]]),
        ([(2, 0)], [1.0, 2.0]),
        ([(2, 0), (4, 0)], [[1.0], [2.0]]),
        ([(2, 0)], 1.0),
        ([(2, 0)], np.ones((2, 2, 1))),
        ([(2, 0)], np.ones((0, 1))),
        ([], np.ones((0, 0))),
    ],
)
def test_bad_indices_and_values_raise(indices, values):
    """An index that isn't two integers, has no operator or repeats; values not finite or not (K,), (N, K)."""
    with pytest.raises(ValueError):
        cft.CrystalFieldParameters(indices, values)


@pytest.mark.parametrize(
    ("units", "point_group"), [("eV", "C1"), ("cm-1", "C1"), ("meV", "Ih"), ("meV", "D5")]
)
def test_unknown_units_or_point_group_raise(units, point_group):
    with pytest.raises(ValueError):
        cft.CrystalFieldParameters([(2, 0)], [1.0], units=units, point_group=point_group)


@pytest.mark.parametrize("lm", [(1, 0), (3, -2), (5, 5)])
def test_odd_rank_warns(lm):
    """Odd ranks are accepted with a UserWarning, as v1 (Q12)."""
    with pytest.warns(UserWarning, match="odd rank"):
        p = cft.CrystalFieldParameters([lm], [0.1])
    assert p.values.tolist() == [0.1]


def test_even_rank_does_not_warn():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        cft.CrystalFieldParameters(EVEN_LM, TEST_VALUES)


def _every_point_group_name():
    names = set()
    for row in tables._POINT_GROUPS:
        names |= set(row)
    return sorted(names - {"-1", "Ci"}, key=str)  # v1 doesn't know Ci (AUDIT H6)


@pytest.mark.parametrize("name", _every_point_group_name())
def test_allowed_and_point_group_equal_v1(name):
    """For every name v1 knows: allowed() equals v1's allowed_Bpars as (l, m), and the stored
    point group v1's; for C2, Cs, C2h without v1's m = +-3 (AUDIT H6, on purpose)."""
    expected = [
        (int(b[1]), -int(b[3:]) if b[2] == "m" else int(b[2:]))
        for b in v1.CEFpars.allowed_Bpars(name)
    ]
    if tables._point_group(name) in ("C2", "Cs", "C2h"):  # by any of their names
        expected = [lm for lm in expected if abs(lm[1]) != 3]
    assert allowed(name) == expected
    p = cft.CrystalFieldParameters([(2, 0)], [1.0], point_group=name)
    assert p.point_group == v1.CEFpars({"B20": 1.0}, pointGroup=name).symmetry["Sch"]


def test_allowed_c2_even_m_and_ci_known():
    """AUDIT H6, after McPhase's Table 7: C2, Cs, C2h only even m; Ci known, ranks 2, 4, 6."""
    for group in ("C2", "Cs", "C2h"):
        assert all(m % 2 == 0 for _, m in allowed(group))
    assert allowed("-1") == allowed("Ci")
    assert sorted(allowed("Ci")) == [(r, m) for r in (2, 4, 6) for m in range(-r, r + 1)]
    p = cft.CrystalFieldParameters([(2, 0)], [1.0], point_group="-1")
    assert p.point_group == "Ci"


def test_allowed_rejects_unknown_point_group():
    with pytest.raises(ValueError):
        allowed("D5")
