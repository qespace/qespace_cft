# qespace_cft against PyCrystalField: findings

What the comparison of `qespace_cft` with PyCrystalField found: how far the
two codes agree, where their conventions differ, and the bugs found in
PyCrystalField. The tests are in this folder; how they map one code onto the
other is in `_pcf.py`, whose numbered differences section 3 follows.

## 1. What was compared, and on what

| | |
|---|---|
| qespace_cef | commit `93ee625` (branch `test/crosscheck-pycrystalfield`, merged into `main` as `22dcffa`); `qespace_cft/` there is unchanged from `8e1a538` |
| PyCrystalField | `asche1/PyCrystalField` at `de5abbfbb70e53c60dd758c4ee1a3246663c8460`, through the dependency group `crosscheck` (package metadata 2.3.11; its banner says 2.4.1) |
| Environment | Windows, Python 3.14.2, numpy 2.5.5, scipy 1.18.1, numba 0.68.1, PyYAML 6.0.4 |
| Live tests | `uv run --group crosscheck pytest -m crosscheck`: 208 passed in about 10 s; `uv run nox -s crosscheck`: passed in 17 s |
| Default suite | 1777 passed, 20 xfailed, with and without the group. It includes `tests/cft/test_pycrystalfield_references.py` (20 tests), which checks `qespace_cft` against `tests/data/pycrystalfield_references.json` (102 kB, written by `write_references.py`, bit-identical when written twice) without importing PyCrystalField |

The cases: the ten ions of `IonData` (Ce, Pr, Nd, Sm, Tb, Dy, Ho, Er, Tm,
Yb); random parameter sets with a fixed seed (`_pcf.random_sets`) of all 39
(l, m) both codes implement (l = 1 to 4 and 6, the sine type included); zero
field and fields along x, y, z and an oblique direction; 1 to 300 K.

## 2. How far they agree

The largest deviation over the cases of the tests, after the mappings of
section 3, relative to the scale of the quantity:

| Quantity | Largest deviation | Tolerance of the test |
|---|---|---|
| Stevens operators O_l^m, J = 1/2 ... 8, every (l, m) of both | below 1e-13 | 1e-13 |
| Hamiltonian, with and without a field | below 1e-15 | 1e-14 |
| energies, relative to their spread | 2.3e-15 | `config.rtol` (1e-10) |
| level projectors (CONV-0015) | 1.3e-12 | 1e-8 |
| ln Z | 4.9e-14 | 1e-12 |
| heat capacity | 4.6e-14 | 1e-12 |
| magnetisation | 3.0e-13 | 1e-12 |
| χ along the field: PyCrystalField's five-point dM/dB against the formula of the draft CONV-0016 | 1.3e-9 | 1e-8 |
| powder χ in 1 T, the same | 4.3e-11 | 1e-8 |
| perturbative powder χ at B = 0 (CONV-0013), non-Kramers ions, even ranks | 2.2e-14 | 1e-12 |
| transition intensities, summed over each pair of levels (real Hamiltonians) | 1.0e-13 | 1e-12 |
| powder spectrum as δ-peaks: k_f/k_i and the 2/3 of the powder | below 1e-12 | 1e-12 |
| form factor F², nine ions, \|Q\| = 0 to 12 Å⁻¹ | 1.3e-15 | 1e-14 |

χ is the only quantity at 1e-9: PyCrystalField differentiates numerically
(step 1e-3 T), so the deviation is the error of its difference. Its
agreement in a field checks the term −⟨J_α⟩⟨J_β⟩/k_BT of the draft
CONV-0016 independently of the formula.

## 3. Convention differences

None of these is an error of either code; each is a choice, mapped in
`_pcf.py`, not tolerated. The numbers are those of `_pcf.py`.

1. **Basis order (CONV-0005).** Ours is m = J, J−1, ..., −J; PyCrystalField's
   `Operator` has `m = np.arange(-J, J + 1)`. Matrices are compared with the
   basis reversed (`_pcf.to_ours`). Then every operator of both codes is
   equal, the sine type (m < 0) included. Compared without the reversal, the
   arrays of the operators with l + m odd look like the opposite sign; v1's
   `ARCHITECTURE.md` and the strict `xfail` in `tests/test_cefmatrices.py`
   said that sign of the copy in `tests/reference/` (AUDIT D7). The copy and
   that test were removed with v1; they can be read at commit 63a0fe6.
2. **O_0^0 (CONV-0001, CONV-0014).** Ours is the identity, so B00 shifts every
   energy; PyCrystalField's `StevensOp(J, 0, 0)` is the zero matrix. B00 is
   not given to PyCrystalField.
3. **Rank 5.** `StevensOp` implements l = 1, 2, 3, 4, 6; ours also l = 5.
4. **Zero of energy (CONV-0014).** `eigenvalues` are shifted to the ground
   state; `eigenvaluesNoNorm` are the eigenvalues as written, which are ours.
5. **Constants (CONV-0003).** PyCrystalField writes its own: μB =
   5.7883818012e-2 meV/T; k_B = 8.6173303e-2 meV/K in `magnetization`,
   `susceptibility`, `partition_func` and `Cp_from_CEF`, and k_B =
   8.61733e-2 meV/K in `transitionIntensity` and the spectra. Ours are
   CODATA 2022; the relative differences are 1e-9 to 4e-7. Fields and
   temperatures are mapped to the same Zeeman energy and the same k_BT.
6. **The moment (CONV-0006).** Both write the Zeeman term +gJ μB J·B, but
   `magnetization` returns +gJ⟨J⟩, the moment of the other sign convention;
   ours is −gJ⟨J⟩. Its M and its numerical susceptibility are minus ours.
7. **Neutron intensities (CONV-0007).** `transitionIntensity(i, j, T)` is
   p_i Σ_α |⟨i|J_α|j⟩|², without (γr₀)², (gJ/2)², the 2/3 of the powder or
   the form factor. The spectra put k_f/k_i on it at the energy of the grid,
   and skip initial states with p_i ≤ 10⁻³. (Its use of the real part of the
   eigenvectors is bug 2.)
8. **Form factor.** `RE_FormFactor` returns F², not F; its coefficients and
   its j₂ factor equal ours. (The sign of its Debye–Waller factor is bug 5.)
9. **Heat capacity.** `Cp_from_CEF` is in J/(K mol), with R = 8.31432
   J/(K mol) written in it; ours is in k_B per ion.
10. **Eigensolver.** See bug 1: the tests use PyCrystalField's
    `diagonalize(old=True)`.
11. **Perturbative susceptibility.** `susceptibilityPert` is CONV-0013's
    formula, the powder average at zero field, without the term in ⟨J⟩ of
    the draft CONV-0016. With parameters of odd rank ⟨J⟩ ≠ 0 at B = 0, and
    it differs from ours by gJ² μB |⟨J⟩|²/(3 k_BT), to 1e-10; with even ranks
    they agree. (Its failure for degenerate levels is bug 3.)
12. **Ce³⁺ form factor.** See bug 4.
13. **No single-crystal cross section.** Every neutron spectrum of `CFLevels`
    sums over the three components of J, without the projector of a Q
    direction, so `cross_section_crystal` has no independent check (AUDIT
    T2, P23).

## 4. Bugs found in PyCrystalField

Each is pinned by a test here that fails once PyCrystalField fixes it, so
that the comparison can then be widened. Line numbers are those of
`PyCrystalField/PyCrystalField.py` at `de5abbf`.

### Bug 1: conjugated eigenvectors of a complex Hamiltonian

`CFLevels.diagonalize()` (lines 374–393) uses by default
`scipy.linalg.eig_banded(bands, lower=True)` on the bands built by
`_findbands` (lines 414–427). With `lower=True`, `eig_banded` expects band i
to hold the i-th **lower** diagonal, the elements H[j + i, j]. `_findbands`
fills it with `matrix.diagonal(i)`, the i-th **upper** diagonal, H[j, j + i].
For a Hermitian H, H[j, j + i] = conj(H[j + i, j]), so the solver
diagonalises conj(H) = Hᵀ: the same eigenvalues, but the complex conjugates
of the eigenvectors.

For a real Hamiltonian (cosine-type parameters only, a field in the x–z
plane) this changes nothing. For a complex one (sine-type parameters, or a
field with a y component) the eigenvalues are right and the eigenvectors
wrong. For Ho³⁺ with B₂⁰, B₂⁻², B₄³, B₆⁻⁵, the eigenvectors of
`diagonalize()` miss H U = U E by order 1 of the spread of the energies;
their conjugates satisfy it to 10⁻¹³. `diagonalize(old=True)`, which calls
`scipy.linalg.eigh` on H, is right, and the tests use it.

Affected: `eigenvectors`, `printEigenvectors`, `printLaTexEigenvectors`,
`gsExpectation` and whatever a user computes from the eigenvectors (wave
functions, ⟨J⟩ of a level). Not affected: the energies; `magnetization`,
which diagonalises H itself with `eigh`; the transition intensities and
`susceptibilityPert`, which use |⟨i|J_α|j⟩|², unchanged when both kets are
conjugated.

Fix: build band i from `matrix.diagonal(-i)`, or pass the upper bands with
`lower=False`.

Test: `test_pcf_levels.py::test_banded_eigenvectors_of_pycrystalfield_are_conjugated`.

### Bug 2: intensities from the real part of complex eigenvectors

`transitionIntensity` (line 438) and every neutron spectrum of `CFLevels`
(lines 447–645: `neutronSpectrum`, `neutronSpectrum_customLineshape`,
`normalizedNeutronSpectrum`, `normalizedNeutronSpectrum_customLineshape`,
and through them `neutronSpectrum2D` and `normalizedNeutronSpectrum2D`)
take `self.eigenvectors.real` and compute ⟨i|J_α|j⟩ from it with real
matrices (`opttransition`). For complex eigenvectors the imaginary part is
dropped, and the kets are neither the eigenstates nor normalised. For Ho³⁺
with sine-type parameters, the sum of all intensities misses the sum rule
J(J+1) (CONV-0007) by more than 10 %, and the intensities summed over a pair
of levels are off by up to 90 % of the largest; ours keep the sum rule to
10⁻¹². For real Hamiltonians the intensities equal ours to 10⁻¹³.

Affected: every Hamiltonian with complex eigenvectors, that is with
sine-type parameters or a field with a y component.

Fix: keep the complex kets and compute |⟨i|J_α|j⟩|² with the complex
matrices, e.g. `abs(np.conj(ket_i) @ J_a @ ket_j)**2`.

Test: `test_pcf_neutron.py::test_transition_intensities_of_a_complex_hamiltonian_break_the_sum_rule`.

### Bug 3: the perturbative susceptibility of degenerate levels

`susceptibilityPert` (lines 818–853) takes for every pair i ≠ j the van Vleck
quotient (p_j − p_i)/(E_i − E_j), and the Curie term p_i/k_BT for i = j
only. For two states of one degenerate level, every Kramers doublet at zero
field, the quotient is 0/0:

- NaN at every temperature where the two energies are bit-equal (Er³⁺ and
  Yb³⁺ in the tests);
- a finite but wrong value where they differ by rounding, from the
  cancellation of p_j − p_i (Ce³⁺, Sm³⁺, Dy³⁺; up to 11 % for Sm³⁺ at 300 K).

The limit of the quotient as the gap closes is p_i/k_BT, the Curie term of
the pair, which CONV-0013 takes for E_m = E_n.

Affected: every Kramers ion at zero field, and any accidental degeneracy.

Fix: count pairs within a tolerance of degeneracy as Curie terms, or write
the quotient as p_i (1 − e^{−(E_j − E_i)/k_BT})/(E_j − E_i) with `expm1`,
which stays accurate as the gap closes (as `qespace_cft` does).

Test: `test_pcf_thermal.py::test_perturbative_susceptibility_fails_for_kramers_ions`.

### Bug 4: no form factor for Ce³⁺

`pcf_lib/RE_formfactors.pck`, the table `RE_FormFactor` reads, has Ce²⁺ but no
Ce³⁺, for both ⟨j₀⟩ and ⟨j₂⟩. `importRE_FF('Ce3+')` then returns empty lists
of coefficients, and `RE_FormFactor(Q, 'Ce3+')` raises `IndexError`; so does
`neutronSpectrum2D` for Ce³⁺. The ions are matched with
`line.split(' \t')[0] in ion`, a substring test, which could match a wrong
entry if the table grew.

Fix: add the coefficients of Ce³⁺ (the ILL table the file cites has them);
match the name exactly.

Test: `test_pcf_neutron.py::test_form_factor_of_ce3_is_missing`.

### Bug 5: a Debye–Waller factor that grows with Q

`neutronSpectrum2D` and `normalizedNeutronSpectrum2D` (lines 585 and 594, and
the LS version at line 1656) scale by
`np.exp(1./3. * Qarray**2 * DebyeWaller**2)`, that is e^{+Q²u²/3}, growing
with Q. The Debye–Waller factor is e^{−Q²⟨u²⟩/3} (CONV-0007). `DebyeWaller`
is squared inside, so it is the rms displacement u, which the docstrings
don't say.

Fix: the minus sign, and the unit and meaning of `DebyeWaller` (u in Å) in
the docstrings.

Test: `test_pcf_neutron.py::test_debye_waller_factor_of_the_2d_spectrum_has_the_other_sign`.

### Smaller problems

- **Undeclared dependency.** `pcf_lib/PhononCEFlib.py` imports `yaml`, which
  PyCrystalField doesn't declare, so it doesn't import as installed (the
  former AUDIT A18). The group `crosscheck` adds PyYAML.
- **Version.** The package metadata says 2.3.11, the banner 2.4.1.
- **Output and warnings on import.** It prints a banner on import, and Python
  3.14 warns about invalid escape sequences in its docstrings (`\s`, `\c`;
  e.g. lines 1697, 1705, 1873).
- **Truncated spectra.** The spectra skip initial states with p_i ≤ 10⁻³, so
  they miss weak transitions from thermally populated levels.
- **Constants.** μB and k_B are from older CODATA sets, and k_B is written
  twice with different values (difference 5).

## 5. What this means for qespace_cft

- No bug of `qespace_cft` was found: every difference is a convention
  (section 3) or a bug of PyCrystalField (section 4).
- The draft CONV-0016 has an independent numerical check in a field, its
  term in ⟨J⟩ included; with parameters of odd rank the term stays at B = 0,
  as the draft now says.
- `cross_section_crystal` still has no independent check (AUDIT T2, P23).
- Where PyCrystalField is wrong (complex eigenvectors, Kramers ions in
  `susceptibilityPert`, Ce³⁺), the comparison is restricted, and each
  restriction is pinned by a test that fails once PyCrystalField is fixed.
- Not checked: numpy 1; the published compounds against PyCrystalField
  beyond `examples/`; PyCrystalField's LS-coupling classes (`LS_CFLevels`),
  point-charge model and fits, which `qespace_cft` doesn't have.
