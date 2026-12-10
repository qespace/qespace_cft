# Roadmap

Ideas for features, written for people. Nothing here is decided or planned:
an idea becomes work when it moves into [`PLAN.md`](PLAN.md), and a rule only
when it becomes an ADR or a CONV in [`decisions/`](decisions/). Known
problems and open decisions are in [`AUDIT.md`](AUDIT.md); what v2 holds
today is in [`README.md`](README.md), the map from v1 in the migration guide,
[`docs/source/migration.rst`](docs/source/migration.rst).

## Symbolic calculations

The maintainer's trials of diagonalising the Hamiltonian with sympy leave
the repository with v1 (Q168, superseding Q151): they live on in the
history at `v1.3.1` (`qespace_cef/symbolic/`). A subpackage
`qespace_cft.symbolic`, built on `qespace_cft`'s operators with tests of
its own and sympy as an optional extra, is an idea, to be researched with
Q163:

- The Hamiltonian in terms of the parameters B_lm, in the conventions of
  CONV-0001 and CONV-0005; its agreement with `qespace_cft` shown by tests,
  not by shared code.
- Eigenvalues only, which sympy finds fast; the blocks a q-fold axis leaves
  (see Symmetry) keep the eigenvectors tractable for larger J.
- Reducing an overdetermined set: parameters assumed small set to zero,
  for start values of a fit; the physical bounds on the parameters.

## Waiting for a decision

Features whose physics isn't decided yet (AUDIT.md, section 2):

- **A mean field:** `magnetization_exchange` and a mean-field χ, in ADR-0013's
  register but not in v2; they need a CONV for the molecular field (AUDIT
  D3). The NdPd5Al2 and NdRhIn5 examples show what they would reproduce.
  `examples/ErB2/ErB2_paper.py` (79b412e) solves it by damped fixed-point
  iteration, B_mf = λM/(gJ²μB) written by hand; timed by the advisor
  (2026-12-10, scratch runs):
  - It is slow near Tc: each step shrinks the error by λχ₀/(gJ²μB) → 1, so
    a single temperature takes 63 steps at 2 K and 4048 at 13.98 K
    (Tc = 14.09 K), and all rows are recomputed until the slowest has
    converged: 1500 temperatures took 263 s, about 44 ms a step.
  - It stops silently at its step limit, unconverged: just below Tc, M is
    off by 8·10⁻⁴ μB, which reaches C and S at the transition.
  - Newton's method on M − f(B_ext + cM) = 0, c = λ/(gJ²μB), with the
    Jacobian I − cχ from `susceptibility` in the field (CONV-0016) and only
    unconverged rows iterated, solved 300 temperatures below Tc in 12 steps
    and 0.17 s (69 s by the script), residual 3·10⁻¹⁴ μB.
  - M(H) needs no loop: M on a grid of effective fields in one call, then
    H_ext = B_eff − cM, gives every branch, the metastable and unstable ones
    of a first-order transition too, to pick from by F (M_a at 2 K: 0.25 s
    for 6001 points, 8·10⁻⁷ μB from the loop).
  - Also: start from the neighbouring solution; reduce the unknowns by
    symmetry (one along a, two for c with in-plane order at B66 = 0); C from
    dM/dT = (I − cχ)⁻¹ ∂M/∂T rather than `np.gradient`, which gives the jump
    at Tc exactly.
  - In the package: Newton with the analytic Jacobian, convergence per row
    with a tolerance from `config`, a warning when a row does not converge
    (ADR-0009), B_eff, M and F with λ⟨J⟩²/2 returned, the cached H_CEF and
    J reused instead of a new `Ion` each step. Not numba, a GPU or scipy:
    with a few steps the batched (2J+1)² `eigh` is cheap.
- **The g-tensor** of the ground doublet, as G or its principal values and
  axes; non-Kramers doublets too (C7; v1's P4, P17).

## Fitting

`examples/fit_cef.py` does the first two items below as a script, on the
v2 API; as part of the package:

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
- Pseudospins above ½: the g-tensor of triplets (S̃ = 1) and of the Γ8
  quartet (S̃ = 3/2, with its third-rank Zeeman term), after Chibotaru and
  Ungur (2012, `REFERENCES.md`); CONV-0017 covers doublets only.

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
(`tests/crosscheck/`). Still to compare:

- McPhase and Mantid CrystalField, the same way: each disagreement recorded
  as a strict `xfail` with the reason until the maintainer decides which
  side is right, the codes in a dependency group or installed by hand, never
  in the core.
- The single-crystal cross section at finite temperature, which Sunny's
  spin-wave theory doesn't give.
- The published compounds of `examples/` against PyCrystalField and Sunny,
  not only against the papers.

## Documentation online

The Sphinx pages on GitHub Pages, `https://qespace.github.io/qespace_cft/`
(the repository is public, Q185): a GitHub Actions workflow builds `docs/`
with `-W` and publishes it; the maintainer switches Pages to "GitHub
Actions" once. Not the wiki: it doesn't run Sphinx, so the API pages
from the docstrings would be lost. Open: the docs of `main` or of the
latest tag (Q186).

## How the work is done

Set aside on 2026-11-30 until after 2.0 (Q132), open now: ways to keep helper
functions reused as the package grows.

- A "Shared helpers" table in `ARCHITECTURE.md`: what each private helper
  computes and which CONV it implements.
- A line in `CLAUDE.md` 5: a convention or formula is computed in one
  function, which every use calls.
- An item in the review: new code re-implements no shared helper.
- The plan of a branch names the helpers it must use.
