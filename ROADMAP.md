# Roadmap

Ideas for features, written for people. Nothing here is decided or planned:
an idea becomes work when it moves into [`PLAN.md`](PLAN.md), and a rule only
when it becomes an ADR or a CONV in [`decisions/`](decisions/). Known
problems and open decisions are in [`AUDIT.md`](AUDIT.md); what v2 holds
today is its section 1, the map from v1 [`NAMING.md`](NAMING.md).

## Version 2.0: the new name

Decided in ADR-0010: at 2.0 `qespace_cef` is removed and the package, the
distribution and the repository become `qespace_cft` (crystal field
theory). It isn't announced to users yet: `README.md` still describes v1
only (AUDIT D1), and `CHANGELOG.md` says that `qespace_cef` is removed at
2.0 but not that the distribution and repository are renamed.

- A 2.0 entry in `CHANGELOG.md` that says it first: the new name, `import
  qespace_cft as cft`, and that v1 scripts fail at the first call.
- `README.md` rewritten for v2, with the new name in its title and install
  line.
- The migration guide, from `NAMING.md`.
- 1.3.1, the last v1 release, whose import warns of its known bugs (`BUGS.md`) and that the package moves to
  `qespace_cft`, so v1 users hear it before 2.0 (decided, Q153; PLAN.md).

## Symbolic calculations

The maintainer's experiments in `qespace_cef/symbolic/` diagonalise the
Hamiltonian with sympy; untested, not part of the API, `sympy` in the
dependency group `symbolic`. Decided (Q151): they move into a subpackage
`qespace_cft.symbolic` at 2.0, uncoupled from the rest of the package
(nothing imports it, `import qespace_cft` doesn't load it or sympy), and
stay experimental there. As an API of its own later:

- The Hamiltonian in terms of the parameters B_lm, in the conventions of
  CONV-0001 and CONV-0005; its agreement with `qespace_cft` shown by tests,
  not by shared code.
- Eigenvalues only, which sympy finds fast; the blocks a q-fold axis leaves
  (see Symmetry) keep the eigenvectors tractable for larger J.
- Reducing an overdetermined set: parameters assumed small set to zero,
  for start values of a fit; the physical bounds on the parameters.

## Waiting for a decision

Features whose physics isn't decided yet (AUDIT.md, section 4):

- **A mean field:** `magnetization_exchange` and a mean-field χ, in ADR-0013's
  register but not in v2; they need a CONV for the molecular field (AUDIT
  D3). The NdPd5Al2 and NdRhIn5 examples show what they would reproduce.
- **The g-tensor** of the ground doublet, as G or its principal values and
  axes; non-Kramers doublets too (C7; v1's P4, P17).
- **χ in a field** is in the code as the draft CONV-0016; it is accepted
  after the maintainer's check of Eq. (2.1.18).

## Fitting

Sketched in `examples/fit_cef_mock.py`, written on v1-era objects and no
longer running (AUDIT A17).

- One `model(values)` for every data set (peak energies and intensities,
  χ(T), M(H)), built on `CrystalFieldParameters.with_values` and parameter
  sets as rows (ADR-0010, ADR-0011), so the same function serves one set
  and a whole grid.
- A scan over a parameter grid for start values, then a local fit (e.g.
  with lmfit, an optional extra, not a dependency of the core).
- Constraints between parameters, e.g. cubic `B44 = 5 B40`.
- An analytic Jacobian: `∂E_n/∂B_lm = <n|O_lm|n>` (Hellmann–Feynman) from the
  same eigensystem; the derivatives of χ and M need more work.
- Whole spectra with a resolution function instead of peak lists.
- Several sites or ions in one fit.
- Memory for large grids: J in the eigenbasis is `[N] + (3, 2J+1, 2J+1)`,
  about 140 MB per 10⁴ Hamiltonians at J = 8, and N × M results grow with
  both; work in chunks where it matters.

## Neutron spectra

- A spectrum on an energy grid, built from the cross-section weights and a
  line shape, which CONV-0014 leaves to the user today (AUDIT D6); every
  example writes its own Gaussian.
- `k_f/k_i` at the grid energy instead of at each excitation: exact for a
  broadened line, where the factor varies across it. It would move
  `E_incident` to the spectrum and needs a draft CONV superseding CONV-0007
  and CONV-0014.
- Fixed-E_f kinematics (triple-axis, indirect geometry),
  `k_f/k_i = √(E_f/(E_f + ħω))`; needs a CONV superseding CONV-0007.
- A table of the CONV-0007 formula against the functions, showing which
  factor each applies itself: the cross sections, their shared kernel,
  `scattering_weights`.

## Physics

- Intermediate coupling: the full fⁿ basis, J-mixing (Sm³⁺, Eu³⁺). Today the
  basis is the ground J multiplet (CONV-0005).
- Other notations (`Alm`, `Llm`, Wybourne `Dlm`, ...) through the keyword
  `notation`, converted with McPhase's Tables 5 and 6 (CONV-0001); today
  `'stevens'` only (ADR-0012).
- Rotation of the parameters between the crystal frame and the local frame
  (CONV-0004).
- Stevens operators generated from one closed formula, with the hand-written
  table kept as a test fixture (AUDIT A6).
- The ion table derived for the Hund's-rule ground multiplet: L, S, J and
  gJ from the number of 4f electrons, the Stevens factors α, β, γ as exact
  fractions by Racah algebra (Stevens 1952), with the stored table, checked
  against Hutchings Table VI, kept as a test (Q162). Form factors and
  `<r^l>` come from atomic radial wavefunctions and stay transcribed data.
- Unit conversions for comparing with measurements: N_A, μ₀, SI and emu
  values of μB and k_B (AUDIT D2), which every example now carries itself.

## Symmetry

- Point-group support: the allowed parameters of a site and the relations
  between them (cubic `B44 = 5 B40`, ...), in the setting of CONV-0004
  (AUDIT A7, H6). Derived, not tabulated: each rank-l block of Stevens
  operators averaged over the site's operations, an improper one acting as
  its rotation (J is axial). This works in any orientation; the point-group
  table, checked against McPhase Table 7, stays as a test (Q162). Whether
  the derivation takes bare 3×3 matrices, and where it lives, is to be
  researched with the symbolic calculations and the other packages (Q163).
- Exact degeneracies by construction. A q-fold axis along z couples only m
  and m ± q, so H splits into blocks that are diagonalised separately. For a
  Kramers ion, the partner of |a⟩ is Θ|a⟩, built by time reversal, so the
  doublets are exactly paired, not paired up to rounding (CONV-0015,
  CONV-0011).
- Levels labelled by the irreducible representations of the site group
  (Γ6, Γ7, Γ8, ...), computed with the rotations `exp(−iθ n̂·J)` of the
  group's operations on the multiplet; half-integer J needs the double
  group, and time reversal gives the Kramers pairing.
  - A level is degenerate because its irrep is, not because two energies
    agree within a tolerance; only accidental degeneracies still need
    CONV-0015.
  - The partner functions of each irrep, with a standard phase
    convention, give the basis inside a level for Kramers and non-Kramers
    ions alike. This replaces CONV-0011, which leaves the degenerate
    levels of integer-J ions unpaired until then.
  - Selection rules: transitions that vanish by symmetry come out exactly
    zero, not numerically small.

## Crystal structure and point charges

- Take a `Crystal` from `qespace_crystallography`: the lattice, the site of
  the magnetic ion and its neighbours. It gives the site symmetry (above),
  the local frame and its rotation from the crystal frame (methods in the
  CONV-0004 draft at `d19e90e`), and fields and Q in crystal coordinates;
  the examples now convert hkl to Q themselves. Whether `qespace_cft` may
  depend on `qespace_crystallography` is a question for the suite's layer
  rules.
- Point-charge model: the parameters from the charges of the neighbours,
  `A_lm ∝ Σ_j q_j Z_lm(r̂_j) / r_j^(l+1)`, then `B_lm = A_lm <r^l> θ_l` and
  the other types of CONV-0001 (Table 5). It needs the radial integrals
  `<r^l>` and, if used, shielding factors, each with its source, and it gives
  starting values for a fit rather than final parameters.

## Validation against reference codes

Done: PyCrystalField (levels, thermodynamics, M, χ, powder spectra) and Sunny
(the single-crystal cross section at T → 0), live and as frozen references
(AUDIT.md, section 1). Still to compare:

- McPhase and Mantid CrystalField, the same way: each disagreement recorded
  as a strict `xfail` with the reason until the maintainer decides which
  side is right, the codes in a dependency group or installed by hand, never
  in the core.
- The single-crystal cross section at finite temperature, which Sunny's
  spin-wave theory doesn't give.
- The published compounds of `examples/` against PyCrystalField and Sunny,
  not only against the papers.

## How the work is done

Set aside on 2026-11-30 until the grand audit (Q132): ways to keep helper
functions reused as the package grows.

- A "Shared helpers" table in `ARCHITECTURE.md`: what each private helper
  computes and which CONV it implements.
- A line in `CLAUDE.md` 5: a convention or formula is computed in one
  function, which every use calls.
- An item in the review: new code re-implements no shared helper.
- The plan of a branch names the helpers it must use.
