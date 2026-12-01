# qespace_cft against Sunny: findings

What the comparison of `qespace_cft` with Sunny found: whether Sunny can treat
one isolated ion, how far the two codes agree, and where their conventions
differ. The scripts are in this folder (`README.md`); the frozen results and
the test of the default suite follow in `tests/data/sunny_references.json`
and `tests/cft/test_sunny_references.py`.

## 1. What was compared, and on what

| | |
|---|---|
| qespace_cef | branch `test/crosscheck-sunny`, cut from `main` at `58cb59a`; `qespace_cft/` unchanged from `8e1a538` |
| Sunny | 0.9.2 (git tree `571446db`), Julia 1.12.4, the environment `qespace/crosscheck/sunny/` installed by hand; `Manifest.toml` sha256 `30022e59315b79accc4d5ac82f62de3dae06ab000527a9841dfb8197c93471f6` |
| Runs | through `run.cmd` (the server) and `run-cold.cmd` (a fresh process); the numbers below from `run-cold.cmd`, whose JSON is bit-identical to the server's |
| Times | a server run of a script with `using Sunny`: 0.8 s; the same cold: 7.0 s. `stevens_operators.jl` cold 18 s; `isolated_ion.jl` cold 2 min 13 s, on the server 5 s once compiled (43 s the first time) |
| Clean slate | `clean_slate_set.jl` sets `x = 1`; `clean_slate_check.jl`, next on the same server, prints `isdefined(x) = false`: each script runs in a module of its own |

**Sunny treats one isolated ion.** One site in a P1 cell, no exchange, SU(N)
mode with N = 2J + 1, the crystal field as an onsite coupling
(`set_onsite_coupling!`), the field by `set_field!`. `minimize_energy!` (from a
random state of the system's own seeded generator) finds the single-ion ground
state; linear spin-wave theory (`SpinWaveTheory`, `intensities_bands`) then
gives the N − 1 excitations from it, with their correlations. For an isolated
ion this is exact: one boson is one excited single-ion state.

The cases (`isolated_ion.jl`), test values: Ce³⁺ with B₂⁰ = 0.5 meV in 1 T
along z; Pr³⁺ with eight parameters of low symmetry, three of the sine type
(B₂⁻¹, B₄⁻³, B₆⁻⁵), at zero field and in (0.3, −0.5, 2.0) T; Yb³⁺ (Kramers) with
B₂⁰, B₄³, B₄⁻³, B₆⁻⁶ in (1, 0.5, 2) T; the single-crystal intensity at five Q:
(1, 0, 0), (0, 1, 0), (0, 0, 1), (0.3, −1.2, 2.0), (2, 2, 0.5) Å⁻¹. And the
Stevens operators for J = 1/2 … 8 (`stevens_operators.jl`).

## 2. How far they agree

After the mappings of section 3, relative to the scale of the quantity:

| Quantity | Largest deviation | Note |
|---|---|---|
| Stevens operators O_k^q, k = 1 … 6 (rank 5 and the sine type included), J = 1/2 … 8 | 7.6e-16 | the same basis, no mapping |
| ground-state energy, relative to the spread | 1.1e-16 | Sunny's `energy_per_site` after `minimize_energy!` |
| excitation energies E_m − E_0, relative to the spread | 1.1e-9 | the regularisation of Sunny's spin-wave theory (difference 6); 1.1e-13 with `regularization = 1e-12` |
| spin correlations ⟨0\|J_α\|m⟩⟨m\|J_β\|0⟩, summed over each level | 8.6e-11 | relative to the largest |
| **single-crystal intensity** (δ − Q̂Q̂) at five Q, each level, against `cross_section_crystal` | **2.5e-11** | without form factor; Ce, Pr (B = 0 and B ≠ 0), Yb |
| the same with form factors, Pr³⁺ and Yb³⁺ | 3.2e-11 | Sunny's `j2_weight = :free_ion` |
| the same with form factors, Ce³⁺ | 3.0e-2 | our Ce³⁺ table holds Ce²⁺ coefficients (AUDIT P13); see 4 |

The single-crystal cross section of `qespace_cft`, its projector δ − Q̂Q̂ with
Q in the local frame (CONV-0004, CONV-0007), agrees with an independent code
for the first time (AUDIT T2), at zero temperature.

## 3. Convention differences

None of these is an error of either code; each is named and mapped in the
scripts and in `tests/cft/test_sunny_references.py`.

1. **Basis (CONV-0005).** The same: Sunny's `spin_matrices` have
   S_z = diag(s, s − 1, …, −s), S_x, S_y with the signs of ours. No mapping.
2. **Stevens operators (CONV-0001).** The same, after Rudowicz, J. Phys. C 18,
   1415 (1985), for every k = 1 … 6 and q = k … −k, rank 5 and the sine type
   (q < 0) included. Sunny's O_0^0 is the identity, as ours, but held as a
   `UniformScaling`: `stevens_matrices(J)[0, 0]` can't be indexed into a matrix.
3. **Zeeman term (CONV-0006).** The same sign: Sunny's `set_field!` adds
   +μ_B B·(g S), so its spins anti-align with the field as ours. The field is
   given as μ_B B in meV (`units.T`).
4. **Constants (CONV-0003).** Sunny's μ_B = 1/17.275985474052367519 meV/T
   (CODATA 2018), 1.4e-9 relative above ours (CODATA 2022); k_B equal. The
   field is mapped to the same Zeeman energy.
5. **Energies (CONV-0014).** `energy_per_site` is the ground-state energy as
   written, ours unshifted; the excitations are E_m − E_0 from the ground
   state.
6. **Regularisation.** `SpinWaveTheory(sys; measure, regularization=1e-8)`
   adds 1e-8 to the diagonal of its dynamical matrix
   (`SpinWaveTheory/HamiltonianSUN.jl`): the excitation energies shift by
   about 1e-8 meV. The reference data keep Sunny's default; the tolerance of
   the energies is set by it.
7. **Intensities (CONV-0007).** Sunny's structure factor of a transition 0 → m
   is ⟨0|μ_α|m⟩⟨m|μ_β|0⟩ with μ = g S (`apply_g = true`, the default), a
   δ-peak per band, no (γr₀)², no k_f/k_i, no Debye–Waller factor; `ssf_perp`
   contracts it with δ − Q̂Q̂, the projector of CONV-0007. So
   w₀ₘ = (γr₀)² (k_f/k_i) (F²/4) · `ssf_perp`, our gJ²/4 being Sunny's g².
   With `apply_g = false` it is our W₀ₘ^{αβ} = ⟨0|J_α|m⟩⟨m|J_β|0⟩.
8. **Temperature.** Sunny's spin-wave theory starts from the ground state: its
   intensities are those of T = 0 (its `kT` only adds a Bose factor to the
   bands). Ours at T → 0 (here 10⁻³ K) are compared; the thermal populations
   of excited levels are not. A degenerate ground level (a Kramers doublet at
   B = 0) is represented by one state of it, not averaged, so the cases have
   a non-degenerate ground state.
9. **Frame of Q (CONV-0004).** Sunny's Q is in reciprocal lattice units of
   the crystal, its spins in the global Cartesian frame. A cubic P1 cell of
   edge 2π Å makes the reciprocal vectors 1 Å⁻¹ along x, y, z, so Q in
   reciprocal lattice units is Q in Å⁻¹ in the frame of the spin operators,
   our local frame.
10. **Symmetry.** Sunny infers the symmetry of the crystal and raises
    "Symmetry-violating anisotropy" for an onsite coupling that the site
    symmetry forbids (`System/OnsiteCoupling.jl`). The cell is declared P1
    (`Crystal(..., 1)`), so any parameter set is allowed.
11. **Form factor.** `FormFactor(label)` is ⟨j₀⟩ alone (`j2_weight = 0`); with
    `j2_weight = :free_ion` it adds (2 − gJ)/gJ ⟨j₂⟩, our dipole form factor.
    Sunny squares it into the intensity.

## 4. What looks like a problem of qespace_cft

- **The Ce³⁺ form factor (AUDIT P13, known).** Our table for Ce holds the Ce²⁺
  coefficients; Sunny has Ce³⁺. F² differs by 0.1 % at 1 Å⁻¹ and 3 % at
  2.9 Å⁻¹ (ours 0.6422, Sunny 0.6623). For Pr³⁺ and Yb³⁺ the two F² are equal.
  The test of the default suite records it as a strict `xfail` naming P13.

No bug of Sunny was found.

## 5. Findings on the environment

- **`@__DIR__` on the server.** Through `run.cmd`, `@__DIR__` is the folder the
  client was called from and `@__FILE__` is `"string"` (DaemonMode runs the
  script's text); only `run-cold.cmd` sees the script's place. The rule of
  `crosscheck/sunny/README.md` that a script "finds its files from
  `@__DIR__`" holds cold only. Proposal: say so there; scripts that read or
  write files run cold.
- **`client.jl` and `serve.jl`** still name `run.ps1` in their comments.

## 6. Not compared

Finite temperatures (populations of excited levels); a degenerate ground
level; the powder average of Sunny (`powder_average`); Sunny's classical
dynamics (`SampledCorrelations`), which is not the quantum single ion.
