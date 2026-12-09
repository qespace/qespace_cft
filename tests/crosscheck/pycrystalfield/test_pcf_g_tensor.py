"""The g-tensor of a doublet against PyCrystalField (CONV-0017, ADR-0014).

PyCrystalField's ``CFLevels.gtensor()`` returns a g of the ground doublet in
the basis its banded solver gives; only G = g g^T is compared, which is the
same in both sign conventions of CONV-0006 and in every basis of the doublet
(CONV-0017). Its abs() of g_zz in that basis is difference 14 of ``_pcf``,
its J_y^T difference 15. Opt-in: ``uv run --group crosscheck pytest -m crosscheck``.
"""

import pytest

pytest.importorskip("PyCrystalField")

import numpy as np  # noqa: E402
from crosscheck.pycrystalfield import _pcf  # noqa: E402

import qespace_cft as cft  # noqa: E402

pytestmark = pytest.mark.crosscheck

SETS = _pcf.random_sets(4, _pcf.EVEN_LM)  # low symmetry, complex H: sine types included
ABS_XFAIL = pytest.mark.xfail(
    strict=True,
    reason="PyCrystalField's gtensor() takes abs() of g_zz in its own eigenbasis, where "
    "<v_0|J_z|v_0> < 0 here: its g g^T is not the G of CONV-0017 (_pcf difference 14)",
)

# (id, ion, indices, values in meV, the sign of <v_0|J_z|v_0> in PyCrystalField's basis at
# PCF_COMMIT, found by a run on 2026-12-10, and whether z is an axis of symmetry). Ce3+ B20
# alone and the cubic Gamma7 of CONV-0017; four random sets of every even (l, m) for Ce3+
# and Yb3+ (seed of _pcf), with no symmetry axis.
CASES = [
    ("Ce-B20-neg", "Ce", [(2, 0)], [-1.0], -1, True),
    ("Ce-B20-pos", "Ce", [(2, 0)], [1.0], -1, True),
    ("Ce-Gamma7", "Ce", [(4, 0), (4, 4)], [0.5, 2.5], 1, True),
] + [
    (f"{name}-random{k}", name, _pcf.EVEN_LM, list(SETS[name][k]), sign, False)
    for name, signs in [("Ce", [1, -1, -1, -1]), ("Yb", [-1, 1, 1, -1])]
    for k, sign in enumerate(signs)
]
WRONG = [case for case in CASES if case[4] < 0 and not case[5]]  # difference 14 acts


def _ours(name, indices, values):
    """Our G at zero field, level 0 (ADR-0014)."""
    ion = cft.Ion(cft.IonData(name), cft.CrystalFieldParameters(indices, values))
    return cft.g_tensor(ion).G


def _close(a, b):
    """Within 1e-9 of the largest element: PyCrystalField rounds its eigenvectors and matrix
    elements to 10 decimals (difference 14)."""
    return np.abs(a - b).max() <= 1e-9 * np.abs(b).max()


@pytest.mark.parametrize(
    ("name", "indices", "values", "sign", "axial"),
    [
        pytest.param(*case[1:], id=case[0], marks=ABS_XFAIL if case in WRONG else ())
        for case in CASES
    ],
)
def test_conv_0017_G_equals_g_gT_of_pycrystalfield(name, indices, values, sign, axial):
    """G = g g^T of PyCrystalField's gtensor() equals ours, to 1e-9. The sign of
    <v_0|J_z|v_0> is checked first, so a case cannot change group unnoticed. The abs() of
    g_zz changes G by -2 g_zz (g_xz, g_yz) in G_xz, G_yz: nothing where z is an axis of
    symmetry, as PyCrystalField's g has g_xz = g_yz = 0 there (checked)."""
    g, jz00 = _pcf.g_tensor(name, indices, values)
    assert np.sign(jz00) == sign
    if axial:
        assert np.abs(g[:2, 2]).max() <= 1e-12 * np.abs(g).max()
    assert _close(g @ g.T, _ours(name, indices, values))


@pytest.mark.parametrize(
    ("name", "indices", "values"),
    [pytest.param(*case[1:4], id=case[0]) for case in WRONG],
)
def test_pycrystalfield_g_zz_sign_is_the_whole_difference(name, indices, values):
    """Pins difference 14: where <v_0|J_z|v_0> < 0 and z is no axis of symmetry,
    PyCrystalField's g with the sign of g[2, 2] turned back gives our G, to 1e-9, and
    without that its G is off by more than 1 % of the largest element."""
    g, jz00 = _pcf.g_tensor(name, indices, values)
    assert jz00 < 0
    G = _ours(name, indices, values)
    assert np.abs(g @ g.T - G).max() > 1e-2 * np.abs(G).max()
    g[2, 2] = -g[2, 2]
    assert _close(g @ g.T, G)
