"""The g-tensor of a doublet, as the draft CONV-0017 defines it: a mock-up.

`g_tensor` below is written here from the public API (`Ion.Jxyz`,
`Ion.get_degeneracies`); the package has no g-tensor yet (AUDIT C7). It
returns G = g gᵀ with its principal values and axes, which do not depend on
the basis inside the doublet; g itself does. What it takes and returns, and
what it does with the Ion's field, are for the draft ADR-0014.

The script shows the analytic cases of CONV-0017, the basis invariance, and
G against two things the package already computes: the Zeeman splitting of
the doublet in a small field (CONV-0006) and the Curie part of the
susceptibility (CONV-0016).

Status: mock (g_tensor), runs. The parameter values are made up, to show the
cases, not a material (# approx).

Run: uv run python examples/g-tensor.py
"""

import numpy as np

import qespace_cft as cft

SIGMA = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])


def doublet_states(ion, level):
    """The positions of the two states of a level (CONV-0015) of one Hamiltonian."""
    levels = ion.get_degeneracies()
    if levels[level][1] != 2:
        raise ValueError(f"level {level} has {levels[level][1]} states, not 2")
    start = sum(n for _, n in levels[:level])
    return [start, start + 1]


def g_in_basis(gJ, J_doublet):
    """g_αβ = gJ Tr(P J_α σ_β), from the 2×2 blocks J_doublet, shape (3, 2, 2)."""
    return gJ * np.einsum("aij,bji->ab", J_doublet, SIGMA).real


def g_tensor(ion, level=0):
    """Mock: G = g gᵀ of a doublet level, its principal values and axes.

    Returns G (3, 3), the principal values ascending (3,) and the axes as
    columns (3, 3), in the local frame of CONV-0004. Dimensionless.
    """
    if np.any(ion.Bxyz != 0):
        raise ValueError("the g-tensor is defined at zero field (CONV-0017)")
    k = doublet_states(ion, level)
    g = g_in_basis(ion.ion_data.gJ, ion.Jxyz[..., k, :][..., :, k])
    G = g @ g.T
    lam, axes = np.linalg.eigh(G)
    return G, np.sqrt(np.clip(lam, 0, None)), axes


def make(name, indices, values, B=(0, 0, 0)):
    return cft.Ion(cft.IonData(name), cft.CrystalFieldParameters(indices, values), B)


def show(label, ion, level=0, expected=""):
    _, g, _ = g_tensor(ion, level)
    print(f"{label:<44} {np.array2string(g, precision=4, suppress_small=True):<28} {expected}")


print("== 1. Analytic cases of CONV-0017: principal values ==")
gJ = cft.IonData("Ce").gJ  # 6/7
show(
    "Ce, B20 = -1 meV: |±5/2>",
    make("Ce", [(2, 0)], [-1.0]),
    expected=f"(0, 0, 30/7 = {30 / 7:.4f})",
)
show(
    "Ce, B20 = +1 meV: |±1/2>",
    make("Ce", [(2, 0)], [1.0]),
    expected=f"(6/7, 18/7, 18/7) = ({gJ:.4f}, {3 * gJ:.4f}, {3 * gJ:.4f})",
)
show(
    "Ce cubic, B40 = 0.5, B44 = 2.5 meV: Γ7",
    make("Ce", [(4, 0), (4, 4)], [0.5, 2.5]),
    expected=f"isotropic 10/7 = {10 / 7:.4f}",
)
try:
    g_tensor(make("Ce", [(4, 0), (4, 4)], [-0.5, -2.5]))
except ValueError as err:
    print(f"{'Ce cubic, B40 = -0.5 meV: Γ8 ground':<44} ValueError: {err}")
pr_tet = make("Pr", [(2, 0), (4, 0), (4, 4)], [0.3, 0.01, 0.05])  # CONV-0011's example
show("Pr tetragonal, level 1 (non-Kramers)", pr_tet, level=1, expected="rank 1: Ising")
show(
    "Pr cubic, B40 = 0.05 meV, level 1: Γ3",
    make("Pr", [(4, 0), (4, 4)], [0.05, 0.25]),
    level=1,
    expected="0: non-magnetic",
)

print("\n== 2. A low-symmetry Ce doublet: g depends on the basis, G does not ==")
indices = [(2, 0), (2, 2), (2, -2), (4, 0), (4, 2), (4, 4), (4, -3)]
values = [0.35, -0.21, 0.12, 0.012, -0.008, 0.02, 0.006]  # meV, approx, made up
ce = make("Ce", indices, values)
G, g_principal, axes = g_tensor(ce)
print("levels (meV, states):", [(round(E, 3), n) for E, n in ce.get_degeneracies()])
print("principal values:", np.array2string(g_principal, precision=4))
print(
    "principal axes (columns, local frame):\n",
    np.array2string(axes, precision=3, suppress_small=True),
)
rng = np.random.default_rng(0)
U, _ = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
J0 = ce.Jxyz[:, :2, :2]
J1 = np.einsum("ji,ajk,kl->ail", U.conj(), J0, U)  # the same doublet, another basis
g0, g1 = g_in_basis(gJ, J0), g_in_basis(gJ, J1)
print(
    f"another basis: g changes by {np.abs(g1 - g0).max():.3f}, G by {np.abs(g1 @ g1.T - G).max():.1e}"
)

print("\n== 3. G against the Zeeman splitting in 1 mT (CONV-0006) ==")
mu_B = cft.constants.mu_B  # meV/T
print(f"{'field direction':<24} {'E1 - E0 (meV)':>14} {'μB √(BᵀGB) (meV)':>18} {'rel. diff':>10}")
for n in ([0, 0, 1], [1, 0, 0], [0, 1, 0], [1, 1, 1], axes[:, 2], axes[:, 0]):
    n = np.asarray(n, float) / np.linalg.norm(n)
    B = 1e-3 * n  # T
    E = make("Ce", indices, values, B).energies
    split, predicted = E[1] - E[0], mu_B * np.sqrt(B @ G @ B)
    label = np.array2string(n, precision=2, suppress_small=True)
    print(f"{label:<24} {split:>14.4e} {predicted:>18.4e} {abs(split - predicted) / split:>10.1e}")

print("\n== 4. G against the Curie part of the susceptibility (CONV-0016) ==")
k_B = cft.constants.k_B  # meV/K
T1, T2 = 0.5, 1.0  # K, far below the first excited level
Tchi1, Tchi2 = T1 * cft.susceptibility(ce, T1), T2 * cft.susceptibility(ce, T2)
curie = Tchi1 - (Tchi2 - Tchi1) / (T2 - T1) * T1  # T·χ = C + χ_vV T, at T → 0
expected = mu_B * G / (4 * k_B)  # μB/T · K
print("Curie constant from χ (μB K/T):\n", np.array2string(curie, precision=5, suppress_small=True))
print(
    f"μB G / (4 k_B): largest relative difference {np.abs(curie - expected).max() / np.abs(expected).max():.1e}"
)
