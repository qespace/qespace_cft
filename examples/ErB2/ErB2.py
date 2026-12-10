"""ErB2: the minimal crystal-field model of Er3+ and the observables that follow.

Goal: define the CEF problem of Er3+ on the 1a site of P6/mmm (D6h) with
the four Stevens terms B20, B40, B60, B66 (B66 = 0 in the minimal model),
and derive its level scheme, g-tensors, ordered moment and excitations in
the ferromagnetic state, M(H) along a and c, χ(T) with Curie–Weiss fits,
the Schottky heat capacity and entropy, and the INS intensity of the
thermally activated transition.

Reference: the maintainer's unpublished write-up of the ErB2 CEF model
(sections C and D); every number it states is printed next to ours
("claim"). # OPEN: how to cite it here (Q203).

Packages: qespace_cft, numpy, matplotlib (dev group).
    uv run python examples/ErB2/ErB2.py

Status: runs. Single-ion results from the package; the molecular field
−λ⟨J⟩·J is written here, around `Ion.with_field` and `magnetization`,
as an effective field (# WISH: a mean field in the package, PLAN Next).

CONVs: CONV-0001 (Stevens operators), CONV-0003 (units), CONV-0004 (local
frame, z along c), CONV-0005 (basis), CONV-0006 (Zeeman term), CONV-0011
(basis inside a level), CONV-0014 (energies), CONV-0015 (levels),
CONV-0016 (χ), draft CONV-0017 (g-tensor).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import qespace_cft as cft

HERE = Path(__file__).parent
mu_B, k_B = cft.constants.mu_B, cft.constants.k_B  # meV/T, meV/K (CODATA, the package)

# The minimal model of the write-up, meV, Stevens notation (CONV-0001).
PARAMETERS = {(2, 0): 0.040, (4, 0): -1.82e-4, (6, 0): 3.61e-6, (6, 6): 0.0}
LAMBDA = 0.048  # meV, isotropic exchange in −λ⟨J⟩·J, fixed in the write-up by Tc = 14 K
T_LOW = 0.5  # K, "the ordered state" (# approx: the write-up gives no temperature)
T_MH = 2.0  # K, M(H) (# approx: no temperature given)
CW_RANGE = (100.0, 300.0)  # K, Curie–Weiss fits; # OPEN: the write-up uses "the ranges of Ref. [1]"

ER = cft.IonData("Er")
GJ = ER.gJ
ION = cft.Ion(ER, cft.CrystalFieldParameters(list(PARAMETERS), list(PARAMETERS.values())))


def claim(label, ours, text):
    print(f"  {label:<46} {ours:<26} claim: {text}")


# --- 1. Levels, |M|, g-tensors ---------------------------------------------------------------


def levels(ion):
    """Energies (meV, from the ground level), degeneracies and |M| of each level (B66 = 0:
    pure |±M>, J_z diagonal in the basis of CONV-0011)."""
    E = ion.energies - ion.energies[0]
    M = np.abs(np.diag(ion.Jxyz[2]).real)
    out, k = [], 0
    for energy, n in ion.get_degeneracies():
        out.append((energy - ion.energies[0], n, M[k]))
        k += n
    return out, E, M


def axial_g(level):
    """g_perp and g_par of a level, from G of CONV-0017: z (c) is a principal axis, as for
    every D6h doublet, so g_par = √G_zz and g_perp = √G_xx."""
    G = cft.g_tensor(ION, level=level).G
    return np.sqrt(G[0, 0]), np.sqrt(G[2, 2])


def level_scheme():
    print("1. Levels at zero field (B66 = 0)")
    table, _, _ = levels(ION)
    for k, (E, n, M) in enumerate(table):
        g_perp, g_par = axial_g(k)
        print(
            f"  level {k}: {E:7.3f} meV  n = {n}  |±{int(2 * M)}/2>"
            f"  g_perp = {g_perp:6.3f}  g_par = {g_par:6.3f}  (2 gJ |M| = {2 * GJ * M:5.2f})"
        )
    claim(
        "levels |±1/2>, |±3/2>, |±13/2>", f"{table[1][0]:.2f}, {table[2][0]:.2f} meV", "0, 3.4, 6.0"
    )
    rest = [f"{int(2 * M)}/2" for _, _, M in table[3:]]
    claim("then", ", ".join(rest), "5/2, 11/2, 7/2, 15/2, 9/2")
    claim("their range", f"{table[3][0]:.2f} ... {table[-1][0]:.2f} meV", "8.5 ... 13.4 meV")
    claim("ground g_perp, g_par", "{:.3f}, {:.3f}".format(*axial_g(0)), "9.6, 1.2")
    claim("|±13/2> g_par", f"{axial_g(2)[1]:.3f}", "15.6 (7.8 μB)")
    Jp = ION.Jxyz[0] + 1j * ION.Jxyz[1]  # <i|J+|f>, eigenbasis
    claim("|<3/2|J+|1/2>|²", f"{np.abs(Jp[2:4, 0:2]).max() ** 2:.3f}", "63")
    return table


# --- 2. The molecular field -------------------------------------------------------------------
# −λ⟨J⟩·J = gJ μB B_mf·J (CONV-0006) with ⟨J⟩ = −M/gJ, M in μB per ion: B_mf = λ M/(gJ² μB),
# parallel to M for λ > 0 in either sign convention of the Zeeman term.


def mean_field(B_ext, T, M_start, lam=LAMBDA, steps=2000, tol=1e-10):
    """Self-consistent M (μB per ion, rows of B_ext (N, 3) in T) at temperature T (K).

    Returns M (N, 3), the Ion in the total field, and the mean-field free energy (meV),
    F = −k_B T ln Z_eff + λ⟨J⟩²/2.
    """
    B_ext = np.atleast_2d(np.asarray(B_ext, dtype=float))
    M = np.broadcast_to(np.asarray(M_start, dtype=float), B_ext.shape).copy()
    for _ in range(steps):
        ion = ION.with_field(B_ext + lam * M / (GJ**2 * mu_B))
        new = cft.magnetization(ion, T)
        if np.abs(new - M).max() < tol:
            break
        M = 0.5 * M + 0.5 * new
    E = ion.energies
    E0 = E[..., :1]
    F = E0[..., 0] - k_B * T * np.log(np.exp(-(E - E0) / (k_B * T)).sum(axis=-1))
    return new, ion, F + lam * np.sum((new / GJ) ** 2, axis=-1) / 2


def transition_temperature(lam=LAMBDA, axis=0):
    """Tc (K) from λ χ0(Tc)/(gJ² μB) = 1, χ0 the single-ion χ (μB/T) along the axis."""
    lo, hi = 1.0, 100.0
    for _ in range(60):
        T = (lo * hi) ** 0.5
        chi = cft.susceptibility(ION, T)[axis, axis]
        lo, hi = (T, hi) if lam * chi / (GJ**2 * mu_B) > 1 else (lo, T)
    return T


def exchange_for(Tc, axis=0):
    """The λ (meV) giving the transition temperature Tc (K)."""
    return GJ**2 * mu_B / cft.susceptibility(ION, Tc)[axis, axis]


def ordered_state():
    print("2. Ferromagnetic state (mean field, isotropic λ)")
    Tc = transition_temperature()
    claim("Tc for λ = 0.048 meV", f"{Tc:.2f} K", "14 K (λ fixed by it)")
    claim("λ for Tc = 14 K", f"{exchange_for(14.0):.4f} meV", "0.048 meV")
    M, ion, _ = mean_field([0, 0, 0], T_LOW, [5.0, 0, 0])
    E = ion.energies[0] - ion.energies[0, 0]
    claim(f"ordered moment at {T_LOW} K", f"{np.linalg.norm(M):.2f} μB", "6.7 μB (exp. 6.3)")
    claim("ground doublet split", f"{E[1]:.3f} meV", "1.95 meV")
    claim("transitions to the |±3/2> states", f"{E[2]:.2f}, {E[3]:.2f} meV", "4.74, 4.92 meV")
    return Tc


# --- 3. M(H) ----------------------------------------------------------------------------------


def magnetization_curves(H):
    """M (μB) along a and c at T_MH, mean field and single ion; along c the solution of lower
    free energy of the in-plane and the c-polarised one."""
    along_a = np.stack([H, 0 * H, 0 * H], axis=-1)
    along_c = np.stack([0 * H, 0 * H, H], axis=-1)
    Ma = mean_field(along_a, T_MH, [5.0, 0, 0])[0][:, 0]
    M_ip, _, F_ip = mean_field(along_c, T_MH, [5.0, 0, 0.1])
    M_cp, _, F_cp = mean_field(along_c, T_MH, [0, 0, 7.0])
    Mc = np.where(F_cp < F_ip, M_cp[:, 2], M_ip[:, 2])
    single_a = cft.magnetization(ION.with_field(along_a), T_MH)[:, 0]
    single_c = cft.magnetization(ION.with_field(along_c), T_MH)[:, 2]
    return Ma, Mc, single_a, single_c, F_cp < F_ip


def field_curves():
    print(f"3. M(H) at {T_MH} K (mean field)")
    H = np.linspace(0.0, 30.0, 601)
    Ma, Mc, sa, sc, polarised = magnetization_curves(H)
    k = int(np.argmax(polarised))
    claim("transition along c", f"{H[k - 1]:.2f} ... {H[k]:.2f} T", "12.75 T (exp. ≈ 12 T)")
    claim(
        "M_c just below / above",
        f"{Mc[k - 1]:.2f} / {Mc[k]:.2f} μB",
        "0.35 / 7.8 μB (exp. 8.1–8.3)",
    )
    claim("M_a at 30 T", f"{Ma[-1]:.2f} μB", "10 % above the measured")
    Hc_single = 6.0 / (GJ * mu_B * 6)  # gJ μB (M − 1/2) H = E_13/2 − E_1/2, the write-up's rule
    claim(
        "single-ion crossing, |13/2> at 6.0 meV", f"{Hc_single:.2f} T", "(rule (iii), no exchange)"
    )
    return H, Ma, Mc, sa, sc


# --- 4. χ(T), C(T), S(T) ----------------------------------------------------------------------


def thermal_curves(Tc):
    print("4. χ(T), heat capacity, entropy (paramagnetic, mean field above Tc)")
    T = np.linspace(Tc + 1.0, 300.0, 600)
    chi0 = cft.susceptibility(ION, T)  # (M, 3, 3), μB/T per ion
    chi = {
        a: chi0[:, k, k] / (1 - LAMBDA * chi0[:, k, k] / (GJ**2 * mu_B))
        for a, k in (("ab", 0), ("c", 2))
    }
    fit = (T >= CW_RANGE[0]) & (T <= CW_RANGE[1])
    for axis, claimed in (("ab", "+21.5 K"), ("c", "−30.8 K")):
        slope, intercept = np.polyfit(T[fit], 1 / chi[axis][fit], 1)
        mu_eff = np.sqrt(3 * k_B / (mu_B * slope))  # C = μ_eff² μB/(3 k_B) in μB/T·K
        claim(
            f"Θ_{axis}, μ_eff ({CW_RANGE[0]:.0f}–{CW_RANGE[1]:.0f} K)",
            f"{-intercept / slope:+.1f} K, {mu_eff:.2f} μB",
            f"{claimed}, free ion {GJ * np.sqrt(7.5 * 8.5):.2f} μB",
        )
    claim("maximum of χ_c", f"{T[np.argmax(chi['c'])]:.1f} K", "52 K (exp. T_x ≈ 50 K)")
    Tt = np.linspace(1.0, 150.0, 1491)
    thermo = cft.thermodynamics(ION, Tt)
    claim("Schottky maximum", f"{Tt[np.argmax(thermo.heat_capacity)]:.1f} K", "31 K (exp. ≈ 30 K)")
    S_Tc = cft.thermodynamics(ION, Tc).entropy / np.log(2)
    claim("entropy at Tc", f"{S_Tc:.3f} R ln 2", "1.38 R ln 2 (exp. 1.3)")
    return T, chi, Tt, thermo


# --- 5. INS -----------------------------------------------------------------------------------


def neutron_intensities(T=18.0):
    """Powder intensities Σ_α p_i |<i|J_α|f>|² summed over the states of two levels."""
    print(f"5. INS at {T} K (powder, Σ_α p_i |<i|J_α|f>|², no form factor or k_f/k_i)")
    _, E, M = levels(ION)
    w = np.einsum("ifaa->if", cft.scattering_weights(ION, T)).real

    def between(m_i, m_f):
        i, f = np.isclose(M, m_i), np.isclose(M, m_f)
        return w[np.ix_(i, f)].sum(), E[f][0] - E[i][0]

    I1, E1 = between(0.5, 1.5)
    I2, E2 = between(1.5, 2.5)
    claim("|±3/2> -> |±5/2>", f"{E2:.2f} meV, {I2 / I1:.1%} of E1", "5.1 meV, about 10 % of E1")
    claim("E1 = |±1/2> -> |±3/2>", f"{E1:.2f} meV", "3.4 meV")


def figure(table, field, thermal):
    H, Ma, Mc, sa, sc = field
    T, chi, Tt, thermo = thermal
    fig, ax = plt.subplots(2, 2, figsize=(10, 8))
    previous = -1.0
    for E, _, M in table:
        ax[0, 0].hlines(E, 0, 1)
        x = 1.35 if E - previous < 0.4 else 1.05  # side by side where two levels nearly meet
        ax[0, 0].text(x, E, f"|±{int(2 * M)}/2>", va="center")
        previous = E
    ax[0, 0].set(xlim=(0, 1.6), xticks=[], ylabel="E (meV)", title="levels, B66 = 0")
    ax[0, 1].plot(H, Ma, label="a, mean field")
    ax[0, 1].plot(H, Mc, label="c, mean field")
    ax[0, 1].plot(H, sa, "--", label="a, single ion")
    ax[0, 1].plot(H, sc, "--", label="c, single ion")
    ax[0, 1].set(xlabel="μ0H (T)", ylabel="M (μB/Er)", title=f"M(H), {T_MH} K")
    ax[0, 1].legend()
    for axis, x in chi.items():
        ax[1, 0].plot(T, 1 / x, label=f"1/χ_{axis}")
    ax[1, 0].set(xlabel="T (K)", ylabel="1/χ (T/μB)", title="mean field above Tc")
    ax[1, 0].legend()
    ax[1, 1].plot(Tt, thermo.heat_capacity, label="C (k_B)")
    ax[1, 1].plot(Tt, thermo.entropy / np.log(2), label="S (k_B ln 2)")
    ax[1, 1].set(xlabel="T (K)", title="single ion, zero field")
    ax[1, 1].legend()
    fig.tight_layout()
    fig.savefig(HERE / "ErB2-qespace_cft.png", dpi=120)


if __name__ == "__main__":
    table = level_scheme()
    Tc = ordered_state()
    field = field_curves()
    thermal = thermal_curves(Tc)
    neutron_intensities()
    figure(table, field, thermal)
