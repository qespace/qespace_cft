"""ErB2: figures 1-5 of arXiv:2504.20149v2 from the minimal CEF + mean-field model.

Goal: the model of the maintainer's write-up (B20, B40, B60, B66 = 0; isotropic
exchange λ) against the measured zero-field ac susceptibility (Fig. 1), the
magnetic specific heat and entropy (Figs. 2, 3) and M(H) at 2 K and 4.2 K
(Figs. 4, 5), with the paper's demagnetisation factors and Curie-Weiss fit
ranges; then a scan of B66 with B40, B60 refitted to keep the level scheme.

Packages: qespace_cft, numpy, matplotlib (dev group).
    PYTHONIOENCODING=utf-8 uv run python examples/ErB2/ErB2_paper.py

Status: runs. The mean field is written here (# WISH: a mean field in the
package, PLAN Next). Measured values are read off the figures (# approx) or
quoted from the paper's text, as marked.

CONVs: CONV-0001, CONV-0003, CONV-0004 (z along c, x along a), CONV-0006,
CONV-0014, CONV-0015, CONV-0016, draft CONV-0017.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import qespace_cft as cft

HERE = Path(__file__).parent
mu_B, k_B = cft.constants.mu_B, cft.constants.k_B  # meV/T, meV/K

# SI constants, CODATA 2022 (# WISH: in cft.constants, AUDIT D2).
MU0 = 1.25663706127e-6  # T m/A
MU_B_SI = 9.2740100657e-24  # J/T
N_A = 6.02214076e23  # 1/mol, exact
R = N_A * 1.380649e-23  # J/(mol K), exact
# ErB2, AlB2 type: a, c in Å (# approx: literature values, not given in the paper).
A_LAT, C_LAT = 3.275, 3.785
V_FU = np.sqrt(3) / 2 * A_LAT**2 * C_LAT * 1e-30  # m³ per formula unit
CHI_SI = MU0 * MU_B_SI / V_FU  # SI volume χ per (μB/T per Er)
MU0_M = MU0 * MU_B_SI / V_FU  # μ0 M in T per μB/f.u.
N_S2 = 0.33  # demagnetisation factor of sample S2 (paper, Methods): χ(T) at H = 0 and M(H)

GJ = cft.IonData("Er").gJ
LAMBDA = 0.048  # meV, the write-up's λ in −λ⟨J⟩·J
B20, B40, B60 = 0.040, -1.82e-4, 3.61e-6  # meV, the write-up's minimal model


def make_ion(b66=0.0, b40=B40, b60=B60):
    idx = [(2, 0), (4, 0), (6, 0), (6, 6)]
    return cft.Ion(cft.IonData("Er"), cft.CrystalFieldParameters(idx, [B20, b40, b60, b66]))


# --- the mean field ------------------------------------------------------------------------------
# −λ⟨J⟩·J = gJ μB B_mf·J (CONV-0006) with ⟨J⟩ = −M/gJ: B_mf = λ M/(gJ² μB), M in μB per Er.


def mean_field(ion0, lam, B_ext, T, M_start, steps=6000, tol=1e-11):
    """Self-consistent M (μB/Er) for rows of B_ext (N, 3) in T and T (N,) in K.

    Returns M (N, 3), the energies (N, 2J+1) in meV of H_CEF + Zeeman(B_ext + B_mf), and the
    mean-field free energy F = −k_B T ln Z + λ⟨J⟩²/2 and internal energy U = Σ p E + λ⟨J⟩²/2,
    both per Er (meV); the λ⟨J⟩²/2 term removes the double counting of the exchange energy.
    """
    B_ext = np.atleast_2d(np.asarray(B_ext, float))
    T = np.broadcast_to(np.asarray(T, float), B_ext.shape[:1])
    M = np.broadcast_to(np.asarray(M_start, float), B_ext.shape).copy()
    for _ in range(steps):
        ion = ion0.with_field(B_ext + lam * M / (GJ**2 * mu_B))
        E = ion.energies - ion.energies[:, :1]
        p = np.exp(-E / (k_B * T[:, None]))
        p /= p.sum(axis=1, keepdims=True)
        new = np.einsum("nk,nka->na", p, ion.magnetic_moment)
        if np.abs(new - M).max() < tol:
            break
        M = 0.6 * M + 0.4 * new
    Z = np.exp(-E / (k_B * T[:, None])).sum(axis=1)
    J2 = np.sum((new / GJ) ** 2, axis=1)
    F = ion.energies[:, 0] - k_B * T * np.log(Z) + lam * J2 / 2
    U = np.einsum("nk,nk->n", p, ion.energies) + lam * J2 / 2
    return new, ion.energies, F, U


def chi_zero_field(ion0, lam, T, Tc):
    """Intrinsic χ_aa, χ_cc (μB/T per Er) at H = 0: paramagnetic above Tc; below Tc χ_cc of the
    in-plane ordered state (transverse, RPA in the mean field) and χ_aa infinite (soft domains in
    an isotropic plane), returned as inf."""
    chi_a, chi_c = np.empty_like(T), np.empty_like(T)
    para = T > Tc
    x0 = cft.susceptibility(ion0, T[para])
    lp = lam / (GJ**2 * mu_B)
    chi_a[para] = x0[:, 0, 0] / (1 - lp * x0[:, 0, 0])
    chi_c[para] = x0[:, 2, 2] / (1 - lp * x0[:, 2, 2])
    Tl = T[~para]
    M, _, _, _ = mean_field(ion0, lam, np.zeros((Tl.size, 3)), Tl, [6.0, 0, 0])
    for k, (t, m) in enumerate(zip(Tl, M)):
        xs = cft.susceptibility(ion0.with_field(lp * m), t)[2, 2]
        chi_c[np.flatnonzero(~para)[k]] = xs / (1 - lp * xs)
    chi_a[~para] = np.inf
    return chi_a, chi_c


def transition_temperature(ion0, lam):
    lo, hi = 1.0, 100.0
    for _ in range(60):
        T = (lo * hi) ** 0.5
        chi = cft.susceptibility(ion0, T)
        x = max(chi[0, 0], chi[1, 1])
        lo, hi = (T, hi) if lam * x / (GJ**2 * mu_B) > 1 else (lo, T)
    return T


def exchange_for(ion0, Tc=14.0):
    chi = cft.susceptibility(ion0, Tc)
    return GJ**2 * mu_B / max(chi[0, 0], chi[1, 1])


def curie_weiss(T, chi, lo, hi):
    """Θ (K) and μ_eff (μB) of a straight line through 1/χ, χ in μB/T per Er."""
    s = (T >= lo) & (T <= hi)
    slope, icpt = np.polyfit(T[s], 1 / chi[s], 1)
    return -icpt / slope, np.sqrt(3 * k_B / (mu_B * slope))


def curie_weiss_si(T, chi_si, lo, hi):
    """The same through the SI volume χ: Θ (K), μ_eff (μB)."""
    s = (T >= lo) & (T <= hi)
    slope, icpt = np.polyfit(T[s], 1 / chi_si[s], 1)
    C = 1 / slope  # K
    return -icpt / slope, np.sqrt(3 * 1.380649e-23 * C * V_FU / MU0) / MU_B_SI


def MH(ion0, lam, H, T, direction):
    """M along the field (μB/Er) vs internal field H (T), mean field; along c the solution of
    lower F of the in-plane ordered one and the c-polarised one."""
    n = np.asarray(direction, float) / np.linalg.norm(direction)
    B = H[:, None] * n
    if n[2] > 0.9:
        M1, _, F1, _ = mean_field(ion0, lam, B, T, [6.0, 0, 0.1])
        M2, _, F2, _ = mean_field(ion0, lam, B, T, [0, 0, 7.0])
        return np.where(F2 < F1, M2[:, 2], M1[:, 2])
    M, _, _, _ = mean_field(ion0, lam, B, T, 6.0 * n)
    return M @ n


def external(H_int, M, N):
    """Applied field μ0H_ext = μ0H_int + N μ0M (T), M in μB/f.u."""
    return H_int + N * MU0_M * M


def report(label, ours, measured):
    print(f"  {label:<44} {ours:<24} paper: {measured}")


# --- figures ----------------------------------------------------------------------------------------


def figures(ion0, lam):
    Tc = transition_temperature(ion0, lam)
    print(f"Model: B66 = 0, λ = {lam} meV, Tc = {Tc:.2f} K; V_fu = {V_FU * 1e30:.2f} Å³ (# approx)")
    fig, ax = plt.subplots(2, 3, figsize=(15, 9))

    # Fig. 1: χ_ac(T) at H = 0
    print("Fig. 1, χ_ac(T), H = 0 (SI volume χ; N = 0.33 of S2)")
    T = np.concatenate([np.linspace(2, Tc - 0.05, 40), np.linspace(Tc + 0.05, 300, 600)])
    ca, cc = chi_zero_field(ion0, lam, T, Tc)
    ca_int, cc_int = CHI_SI * ca, CHI_SI * cc
    ca_ext = np.where(np.isinf(ca_int), 1 / N_S2, ca_int / (1 + N_S2 * ca_int))
    cc_ext = cc_int / (1 + N_S2 * cc_int)
    para = T > Tc
    for lab, x, (lo, hi), paper in (
        ("a", ca, (50, 250), "Θ = 19.0 K, μ_eff = 9.13 μB (50-250 K)"),
        ("c", cc, (100, 250), "Θ = −29.8 K, μ_eff = 9.64 μB (100-250 K)"),
    ):
        th, mu = curie_weiss(T[para], x[para], lo, hi)
        th_e, mu_e = curie_weiss_si(T[para], (ca_ext if lab == "a" else cc_ext)[para], lo, hi)
        report(f"CW {lab}, intrinsic χ", f"Θ = {th:+.1f} K, {mu:.2f} μB", paper)
        report(f"CW {lab}, χ_ext (N = 0.33)", f"Θ = {th_e:+.1f} K, {mu_e:.2f} μB", "(as measured)")
    report("T_x, maximum of χ_c", f"{T[para][np.argmax(cc[para])]:.1f} K", "≈ 50 K")
    report(
        "χ_ext,c at 2 K / its maximum",
        f"{cc_ext[0]:.3f} / {cc_ext[para].max():.3f}",
        "≈ 0.018 / 0.07 (read off)",
    )
    report("χ_ext,a below Tc (soft domains)", f"1/N = {1 / N_S2:.2f}", "≈ 2.4-3.0 (read off)")
    report(
        "χ_ext,a at 300 K",
        f"{ca_ext[-1]:.4f} (1/χ = {1 / ca_ext[-1]:.0f})",
        "1/χ ≈ 48 (read off Fig. 1c)",
    )
    a = ax[0, 0]
    a.loglog(T[para], ca_ext[para], "b", label="a, χ_ext")
    a.loglog(T[~para], ca_ext[~para], "b:")
    a.loglog(T, cc_ext, "r", label="c, χ_ext")
    a.loglog(T[para], ca_int[para], "c--", label="a, χ_int")
    a.loglog(T, cc_int, "m--", label="c, χ_int")
    a.set(
        xlabel="T (K)", ylabel="χ (SI)", title=f"Fig. 1: χ(T), H = 0, N = {N_S2}", ylim=(1e-2, 1e3)
    )
    a.legend(fontsize=8)

    # Figs. 2, 3: C_mag(T), S_mag(T)
    print("Figs. 2, 3, magnetic specific heat and entropy, H = 0")
    Tt = np.concatenate([np.linspace(1.0, Tc - 0.02, 300), np.linspace(Tc + 0.02, 300, 1200)])
    M, _, F, U = mean_field(
        ion0, lam, np.zeros((Tt.size, 3)), Tt, np.where(Tt[:, None] < Tc, [6.0, 0, 0], [0, 0, 0])
    )
    S = (U - F) / Tt / k_B  # k_B per Er
    # dU/dT on each side of Tc separately: U has a kink at Tc, C a jump (mean field)
    below = Tt < Tc
    C = np.concatenate([np.gradient(U[s], Tt[s], edge_order=2) for s in (below, ~below)]) / k_B
    report(
        "C_mag just below / above Tc",
        f"{R * C[below][-1]:.1f} / {R * C[~below][0]:.1f} J/(mol K)",
        "peak ≈ 17 / ≈ 7 (read off Fig. 2b)",
    )
    above = Tt > Tc + 2
    k = np.argmax(np.where(above, C, 0))
    report(
        "Schottky maximum",
        f"{Tt[k]:.1f} K, {R * C[k]:.1f} J/(mol K)",
        "≈ 30 K, ≈ 8.8 J/(mol K) (read off)",
    )
    for t0 in (100, 200, 270):
        report(f"C_mag at {t0} K", f"{R * np.interp(t0, Tt, C):.2f} J/(mol K)", "≈ 2 (read off)")
    report(
        "S_mag at Tc", f"{np.interp(Tc - 0.02, Tt, S) / np.log(2):.2f} R ln 2", "1.3 R ln 2 (text)"
    )
    report(
        "S_mag at 270 K",
        f"{np.interp(270, Tt, S) / np.log(2):.2f} R ln 2",
        "≈ 3.85 R ln 2 (read off Fig. 3a), → 4",
    )
    a = ax[0, 1]
    a.plot(Tt, R * C, "b", label="C_mag (J/mol K)")
    a.plot(Tt, S / np.log(2) * 5, "k", label="S_mag (R ln 2) × 5")
    a.set(xlabel="T (K)", title="Figs. 2b, 3: C_mag, S_mag, H = 0", xlim=(0, 300), ylim=(0, 25))
    a.legend(fontsize=8)
    a = ax[0, 2]
    a.plot(Tt, R * C / Tt, "b", label="C_mag/T (J/mol K²)")
    a.plot(Tt, S / np.log(2) / 2, "k", label="S_mag (R ln 2) / 2")
    a.set(xlabel="T (K)", title="Fig. 3b", xlim=(0, 35), ylim=(0, 1.6))
    a.legend(fontsize=8)

    # Fig. 4: M(H), 2 K
    print(
        "Fig. 4, M(H) at 2 K (N = 0.33 of S2; demag shift μ0N M = %.3f T per μB)" % (N_S2 * MU0_M)
    )
    H = np.linspace(0.0, 14.0, 281)
    Ma = MH(ion0, lam, H, 2.0, [1, 0, 0])
    Mb = MH(ion0, lam, H, 2.0, [np.cos(np.pi / 6), np.sin(np.pi / 6), 0])
    Mc = MH(ion0, lam, H, 2.0, [0, 0, 1])
    Ha_ext = np.concatenate([[0.0], external(H[1:], Ma[1:], N_S2)])
    Ma_ext = np.concatenate([[0.0], Ma[1:]])
    k = int(np.argmax(Mc > 4))
    report("M_a(0+), single domain", f"{Ma[1]:.2f} μB", "≈ 6.2 at H_int → 0 (read off Fig. 4b)")
    report("in-plane kink of M(H_ext)", f"{external(H[1], Ma[1], N_S2):.2f} T", "≈ 0.8 T (text)")
    report("M_a at 14 T", f"{Ma[-1]:.2f} μB", "7.5 μB (text)")
    report("M_a - M_a* at 14 T (B66 = 0)", f"{Ma[-1] - Mb[-1]:.1e} μB", "track each other")
    report("c transition, H_int", f"{H[k - 1]:.2f}-{H[k]:.2f} T", "≈ 12 T, slightly below H_ext")
    report(
        "c transition, H_ext",
        f"{external(H[k - 1], Mc[k - 1], N_S2):.2f}-{external(H[k], Mc[k], N_S2):.2f} T",
        "≈ 12-12.6 T (read off Fig. 4c)",
    )
    report("M_c below / above", f"{Mc[k - 1]:.2f} / {Mc[k]:.2f} μB", "< 1 up to 11 T / 8.1 at 14 T")
    a = ax[1, 0]
    a.plot(H, Ma, "b", label="a, H_int")
    a.plot(Ha_ext, Ma_ext, "c", label="a, H_ext")
    a.plot(H, Mc, "darkred", label="c, H_int")
    a.plot(external(H, Mc, N_S2), Mc, "r", label="c, H_ext")
    a.set(
        xlabel="μ0H (T)", ylabel="M (μB/f.u.)", title="Fig. 4: M(H), 2 K", xlim=(0, 14), ylim=(0, 9)
    )
    a.legend(fontsize=8)

    # Fig. 5: M(H), 4.2 K, to 30 T, applied field
    print("Fig. 5, M(H) at 4.2 K to 30 T (applied field, N = 0.33)")
    H = np.linspace(0.0, 30.0, 301)
    Ma = MH(ion0, lam, H, 4.2, [1, 0, 0])
    Mc = MH(ion0, lam, H, 4.2, [0, 0, 1])
    report("M_a at 30 T", f"{Ma[-1]:.2f} μB", "7.8 μB (text)")
    report("M_c at 30 T", f"{Mc[-1]:.2f} μB", "8.3 μB (text), flat above 15 T")
    report("dM_c/dH, 20-30 T", f"{(Mc[-1] - Mc[200]) / 10:.4f} μB/T", "≈ 0 (read off)")
    report("dM_a/dH, 20-30 T", f"{(Ma[-1] - Ma[200]) / 10:.4f} μB/T", "≈ 0.02 (read off)")
    a = ax[1, 1]
    a.plot(
        np.concatenate([[0], external(H[1:], Ma[1:], N_S2)]),
        np.concatenate([[0], Ma[1:]]),
        "b",
        label="easy plane",
    )
    a.plot(external(H, Mc, N_S2), Mc, "r", label="c")
    a.set(
        xlabel="μ0H_ext (T)",
        ylabel="M (μB/f.u.)",
        title="Fig. 5: M(H), 4.2 K",
        xlim=(0, 30),
        ylim=(0, 9),
    )
    a.legend(fontsize=8)
    return fig, ax


# --- B66 ----------------------------------------------------------------------------------------------


def composition(ion, level_states):
    """|M| weights of the first state of a level (basis |J>..|-J>, CONV-0005)."""
    v = ion.eigenvectors[:, level_states[0]]
    m = 7.5 - np.arange(16)
    return {
        f"{int(2 * mm)}/2": round(float(abs(c) ** 2), 4)
        for mm, c in zip(m, v)
        if abs(c) ** 2 > 1e-4
    }


def dominant_M(ion):
    """|M| dominant in each eigenstate (|J_z| weight)."""
    w = np.abs(ion.eigenvectors) ** 2
    return np.abs(7.5 - np.arange(16))[np.argmax(w, axis=0)]


def refit(b66, E32=3.4, E132=6.0):
    """B40, B60 keeping the levels with dominant |3/2> and |13/2> at E32, E132 (meV)."""
    x = np.array([B40, B60])

    def levels_at(x):
        ion = make_ion(b66, *x)
        E = ion.energies - ion.energies[0]
        dm = dominant_M(ion)
        return np.array([E[dm == 1.5].min(), E[dm == 6.5].min()]), ion

    for _ in range(50):
        f, ion = levels_at(x)
        r = f - [E32, E132]
        if np.abs(r).max() < 1e-9:
            break
        Jm = np.empty((2, 2))
        for j, h in enumerate((1e-7, 1e-9)):
            dx = np.zeros(2)
            dx[j] = h
            Jm[:, j] = (levels_at(x + dx)[0] - f) / h
        x = x - np.linalg.solve(Jm, r)
    return x, ion


def b66_scan(values):
    print(
        "\nB66 scan: B40, B60 refitted to keep |3/2> at 3.4 and |13/2> at 6.0 meV; λ refitted to Tc = 14 K"
    )
    rows = []
    for b66 in values:
        (b40, b60), ion = refit(b66)
        lam = exchange_for(ion)
        E = ion.energies - ion.energies[0]
        dm = dominant_M(ion)
        w = np.einsum(
            "ifaa->if", cft.scattering_weights(ion, 18.0)
        ).real  # powder Σ_α p_i|<i|J_α|f>|²
        lev = ion.get_degeneracies()
        start = np.cumsum([0] + [n for _, n in lev])
        intensity = {}
        for k in range(1, len(lev)):
            intensity[k] = w[start[0] : start[1], start[k] : start[k + 1]].sum()
        k32 = next(k for k in intensity if dm[start[k]] == 1.5)
        others = {
            k: intensity[k] / intensity[k32] for k in intensity if k != k32 and E[start[k]] < 12.0
        }
        kmax = max(others, key=others.get)
        g = cft.g_tensor(ion).principal_values
        M0, Ek, _, _ = mean_field(ion, lam, np.zeros((1, 3)), np.array([0.5]), [6.0, 0, 0])
        Ma30 = MH(ion, lam, np.array([30.0]), 4.2, [1, 0, 0])[0]
        Mc30 = MH(ion, lam, np.array([30.0]), 4.2, [0, 0, 1])[0]
        H = np.linspace(10, 16, 121)
        Mc = MH(ion, lam, H, 2.0, [0, 0, 1])
        Hc = H[np.argmax(Mc > 4)]
        Ma14 = MH(ion, lam, np.array([14.0]), 2.0, [1, 0, 0])[0]
        Mb14 = MH(ion, lam, np.array([14.0]), 2.0, [np.cos(np.pi / 6), np.sin(np.pi / 6), 0])[0]
        e1 = Ek[0] - Ek[0, 0]
        rows.append(
            (
                b66,
                b40,
                b60,
                lam,
                composition(ion, [0, 1]),
                g,
                others[kmax],
                E[start[kmax]],
                np.linalg.norm(M0),
                e1[2],
                e1[3],
                Ma14 - Mb14,
                Ma30,
                Mc30,
                Hc,
            )
        )
        print(
            f"  B66 = {b66:8.1e}: B40 = {b40:.4e}, B60 = {b60:.4e}, λ = {lam:.4f} meV;"
            f" ground {composition(ion, [0, 1])}; g = {', '.join(f'{x:.2f}' for x in g)}"
        )
        print(
            f"     strongest INS line besides E1 (< 12 meV): {others[kmax]:.1%} of E1 at {E[start[kmax]]:.2f} meV;"
            f" M_ord(0.5 K) = {np.linalg.norm(M0):.2f} μB; E1* = {e1[2]:.2f}, {e1[3]:.2f} meV;"
            f" M_a - M_a*(14 T, 2 K) = {Ma14 - Mb14:+.3f} μB;"
            f" M_a(30 T) = {Ma30:.2f}, M_c(30 T) = {Mc30:.2f} μB (4.2 K); H_c,int = {Hc:.2f} T"
        )
    print(
        "  paper / write-up: M_ord 6.3 μB, E1* 4.5-4.8 meV, M_a ≈ M_a* (Fig. 4a), M_a(30 T) 7.8, M_c(30 T) 8.3 μB, H_c ≈ 12 T;"
    )
    print("  INS: one line, E1, up to 12 meV")
    return rows


if __name__ == "__main__":
    ion0 = make_ion()
    fig, ax = figures(ion0, LAMBDA)
    rows = b66_scan([0.0, 2e-6, 5e-6, 1e-5, 2e-5, 4e-5])
    a = ax[1, 2]
    b = np.array([r[0] for r in rows]) * 1e6
    a.plot(b, [r[12] for r in rows], "bo-", label="M_a(30 T, 4.2 K)")
    a.plot(b, [r[13] for r in rows], "ro-", label="M_c(30 T, 4.2 K)")
    a.plot(b, [r[8] for r in rows], "co-", label="M_ord(0.5 K)")
    a.axhline(7.8, color="b", ls=":")
    a.axhline(8.3, color="r", ls=":")
    a.axhline(6.3, color="c", ls=":")
    a.set(xlabel="B66 (10⁻⁶ meV)", ylabel="M (μB)", title="B66 scan (dotted: measured)")
    a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "ErB2-paper-figs.png", dpi=110)
    print(f"\nsaved {HERE / 'ErB2-paper-figs.png'}")
