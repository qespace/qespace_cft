"""Physical constants and unit conversions of qespace_cft (CONV-0003).

All values are CODATA 2022: P. J. Mohr, D. B. Newell, B. N. Taylor, and
E. Tiesinga, "CODATA recommended values of the fundamental physical
constants: 2022", Rev. Mod. Phys. 97, 025002 (2025),
doi:10.1103/RevModPhys.97.025002; companion article J. Phys. Chem. Ref.
Data 54, 033105 (2025). Values at
https://physics.nist.gov/cuu/Constants/index.html, read on 2026-11-21.

A physical constant is named after itself, a unit conversion after its units
(ADR-0013, rule 9). The SI values are private; the public names are in the
units of the package (meV, K, T, barn), or convert a result from them to
molar lab units, per mole of magnetic ions (ADR-0015): a result per ion
times one of them is in lab units. A compound with two magnetic ions per
formula unit multiplies by 2 itself.

>>> import qespace_cft as cft
>>> chi = 0.01  # μB/T per ion
>>> round(chi * cft.constants.muBT2emumol, 6)  # emu/mol
0.005585
"""

__all__ = [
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

# CODATA 2022, SI units.
_e = 1.602176634e-19  # C, elementary charge, exact (SI 2019)
_h = 6.62607015e-34  # J s, Planck constant, exact (SI 2019)
_c = 299792458.0  # m/s, speed of light in vacuum, exact (SI 2019)
_k = 1.380649e-23  # J/K, Boltzmann constant, exact (SI 2019)
_mu_B = 9.2740100657e-24  # J/T, Bohr magneton, standard uncertainty 0.0000000029e-24
_N_A = 6.02214076e23  # mol^-1, Avogadro constant, exact (SI 2019)
_mu_0 = 1.25663706127e-6  # N A^-2, vacuum permeability, measured, uncertainty 0.00000000020e-6

mu_B = 1e3 * _mu_B / _e
"""Bohr magneton in meV/T."""

k_B = 1e3 * _k / _e
"""Boltzmann constant in meV/K."""

invcm2meV = 1e3 * 100 * _h * _c / _e
"""Energy of 1 cm⁻¹ in meV, h c."""

gamma_n = 1.91304276
"""``|μ_n / μ_N|``, the neutron's magnetic moment in nuclear magnetons, a magnitude
(CODATA 2022: −1.913 042 76(45))."""

r0 = 2.8179403205e-15
"""Classical electron radius in m (CODATA 2022: 2.817 940 3205(13) × 10⁻¹⁵)."""

gamma_r0_sq = (gamma_n * r0) ** 2 / 1e-28
"""(γ r₀)² in barn, the prefactor of the magnetic cross section (CONV-0007), 0.2906."""

N_A = _N_A
"""Avogadro constant in mol⁻¹, 6.022 140 76 × 10²³, exact (SI 2019)."""

R = _N_A * _k
"""Molar gas constant N_A k_B in J/(mol K), 8.314 462 618...: the heat capacity
and the entropy in k_B per ion, times ``R``, are in J/(mol K) per mole of
magnetic ions."""

muBT2emumol = _N_A * 1e3 * _mu_B / 1e4
"""χ in μB/T per ion to emu/mol (CGS, cm³/mol, per mole of magnetic ions),
N_A μB / (10⁴ G/T) with μB in erg/G, 0.558 494.

``muBT2m3mol / muBT2emumol`` is 4π × 10⁻⁶ m³/cm³ only to 1.3 × 10⁻¹⁰: μ0 is
CODATA 2022's measured value, not 4π × 10⁻⁷ N A⁻²."""

muBT2m3mol = _mu_0 * _N_A * _mu_B
"""χ in μB/T per ion to m³/mol (SI, per mole of magnetic ions), μ0 N_A μB,
7.018 242 × 10⁻⁶, with μ0 CODATA 2022's measured value
(1.256 637 061 27(20) × 10⁻⁶ N A⁻²)."""

muB2emumol = _N_A * 1e3 * _mu_B
"""The moment in μB per ion to emu/mol (CGS, erg/(G mol), per mole of magnetic
ions), N_A μB with μB in erg/G, 5584.94."""

muB2Am2mol = _N_A * _mu_B
"""The moment in μB per ion to A m²/mol (SI, per mole of magnetic ions), N_A μB
with μB in J/T, 5.584 94."""
