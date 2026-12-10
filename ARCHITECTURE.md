# Architecture of qespace_cft

How the package is built today. Known problems are in
[`AUDIT.md`](AUDIT.md), the next step in [`PLAN.md`](PLAN.md); this file
describes the code as it is and is updated with every change that moves a
module, a name or a convention (CLAUDE.md, section 7).

The distribution, `qespace_cft`, holds one package, v2,
`qespace_cft/` (ADR-0010), described in the last section. v1, the package
`qespace_cef`, is removed; it is 1.3.1, at the tag `v1.3.1`.

## Dependencies

Runtime: `numpy>=1.26` only, tested with numpy 1.26.0, 2.0.2 and the newest
on Python 3.12–3.14 (`noxfile.py`, see `DEV.md`). Dependency groups (not
published): `dev` with `pytest`, `ruff`, `nox`, `sphinx`, `furo`.
Build: `uv_build`.

## Tests

```
tests/
  reference/
    mcphase.py          Stevens operators from the formulas and table in
                        CONV-0001 (even l), with its own J matrices
  cft/                  the tests of qespace_cft, see below
  crosscheck/           qespace_cft against PyCrystalField, opt-in, see below
  data/                 frozen references, see below
```

`pyproject.toml` puts `tests/` on the path, so the tests import the
reference as `reference.mcphase`, and runs pytest with
`--import-mode=importlib`. A known problem from AUDIT.md is a strict `xfail`
that names its ID; it fails (XPASS) once the problem is fixed, and the fix
removes the marker. A test of a CONV names its ID (`test_conv_0001_*`); a
reference code that disagrees with an accepted CONV is a strict `xfail`
naming the CONV. The expected values come from formulas in the tests, not
from the code under test.

## Documentation

`docs/` is a Sphinx project: `index.rst`, one page per part of the public
API in `source/` (autodoc, the docstrings not copied) and the migration
guide from v1, `source/migration.rst`, built with `uv run python docs/build.py` into
`docs/_build/html`. The docstrings are in NumPy style (napoleon), with units
and array shapes. Their examples are doctests, run with
`uv run pytest --doctest-modules qespace_cft`
(not part of the default `pytest` run). Known problems are marked in the
code as `# AUDIT Pn:` and in Warnings sections of the docstrings; the
findings themselves are in [`AUDIT.md`](AUDIT.md).

`docs/` documents the implementation; the decisions are kept apart in
`decisions/`, as ADR-0004 says, and are not part of the Sphinx build.

## qespace_cft

The package (ADR-0010), used as `import qespace_cft as cft`, with the
names of ADR-0013 and the layout of ADR-0011: the operators, the inputs,
the `Ion` in its crystal field and a field, and the thermal and neutron
observables, each at the `Ion`'s field (ADR-0012). The parameter values or
the field may have rows (ADR-0010), one of the two, which give the `Ion` an
axis N: every array of an `Ion` is `[N] + core`, every observable's result
`[N] + [M] + core`, M the rows of its conditions (ADR-0011). The values
equal v1's, checked by the tests, but for the changes the tests name below
and the Zeeman sign of CONV-0006 (AUDIT P21): v2 at B equals v1 at −B.

| Module | Contents | Depends on |
|---|---|---|
| `__init__.py` | Imports `config`, `constants`, `operators`, `parameters`, the classes `IonData`, `CrystalFieldParameters`, `Ion`, `StevensOperators` and the functions `boltzmann_population`, `thermodynamics`, `magnetization`, `susceptibility`, `scattering_weights`, `cross_section_crystal`, `cross_section_powder` and `g_tensor` explicitly and lists them in `__all__`; `__version__` read from the distribution, `qespace_cft` | all below |
| `constants.py` | CODATA 2022, cited: `mu_B` (meV/T), `k_B` (meV/K), `invcm2meV`, `gamma_n`, `r0` (m), `gamma_r0_sq` ((γr₀)² in barn); per mole of magnetic ions (ADR-0015), `N_A` (mol⁻¹), `R` (J/(mol K)) and the factors from the package's units to molar lab units, `muBT2emumol` and `muBT2m3mol` (χ), `muB2emumol` and `muB2Am2mol` (the moment); the SI values, μ0 among them, private (ADR-0013, rule 9) | – |
| `config.py` | `rtol = 1e-10` and `E_floor = 1` meV of CONV-0015, and `log_level = None` (which messages leave the package: `None` none, a level name or number that level and above), read at call time | – |
| `_logging.py` | Private (ADR-0009): `get_logger(name)` gives each module its logger with the gate, a filter reading `config.log_level` at every message (`ValueError` for an invalid value); the package's handler on the `qespace_cft` logger (at `DEBUG`), printing `module \| level \| message` on the current stderr only while the root logger has no handler, so it steps back once the user or pytest has configured logging | `config` |
| `operators.py` | `J_x`, `J_y`, `J_z`, `J_p`, `J_m` (CONV-0005); `pauli`, σ_x, σ_y, σ_z as a read-only (3, 2, 2) complex array equal to 2 J_a(½) (ADR-0014), described in the module docstring, as Sphinx mocks numpy and skips the array; and `StevensOperators(J)`, one instance per J (ADR-0010): `J`; `ops[l, m]`, O_lm for l = 0 ... 6, m = −l ... l, m < 0 the sine type (CONV-0001), from a private table of one function per (l, m), built once, read-only; `stack(indices)`, (K, 2J+1, 2J+1) complex, built once per tuple of indices, read-only; `ValueError` for any other index (a list, a number, (7, 0)) or a J that is not a non-negative multiple of ½ | numpy |
| `tables.py` | Private (ADR-0013): `_IONS` (J, gJ, Stevens factors, form-factor coefficients of the ten ions, each with its source: Hutchings 1964, ITC 2006 and the Neutron Data Booklet 2003, Lisher and Forsyth 1971 for Ce3+; P13, P14), `_POINT_GROUPS` (v1's 31 rows and Ci), `_ALLOWED` (allowed (l, m) per Schoenflies symbol, from Table 7 of the McPhase manual; H6), `_ion(name)`, `_point_group(name)` | – |
| `ion_data.py` | `IonData(name)` (v1 `Ion`): `name`, `J`, `gJ`, `alpha`, `beta`, `gamma`, `form_factor_coefficients` (read-only), `form_factor(Qnorm)` (dipole, v1's formula); immutable; `ValueError` for an unknown ion | `tables`, numpy |
| `parameters.py` | `CrystalFieldParameters(indices, values, notation='stevens', units='meV', point_group='C1')` (v1 `CEFpars`), `units` the unit of the given values, stored in meV (no `units` attribute, ADR-0013), a table of sets (ADR-0010): `indices`, K distinct `(l, m)` checked once (an odd rank warns); `values`, one set `(K,)` or N sets `(N, K)`, read-only, in meV; `notation`; `point_group` (Schoenflies); `with_values(values)`, the same indices with new values in meV; immutable. `allowed(point_group)`, the allowed (l, m). Logs once per table (`DEBUG`) | `_logging`, `constants`, `operators`, `tables`, numpy |
| `ion.py` | `Ion(ion_data, parameters, Bxyz=(0, 0, 0))` (v1 `CEFion`), the field in T `(3,)` or `(N, 3)`, immutable (ADR-0010); at most one of values and field has rows, which give the axis N, both → `ValueError`, as are rows of length 0; `values` (K,) or (N, K) and `Bxyz` (3,) or (N, 3), the input given once a read-only view repeated along N; `repr` names the input with the rows and their count; `with_field(Bxyz)`, a new `Ion` of the same inputs in another field, through the constructor's check (`_checked_field`); each array `[N] + core`, computed on first access, cached, read-only: `hamiltonian` [N] + (2J+1, 2J+1), Σ B_lm O_lm, one BLAS product of the values with `StevensOperators(J).stack`, plus the Zeeman term gJ μB J·B for each field (CONV-0006); `energies`, `eigenvectors` (kets as columns, CONV-0002), from one batched `eigh` of H minus its mean; `excitation_energies` [..., i, f] = E_f − E_i (CONV-0014); `Jxyz` = U† J U, built only when read; `magnetic_moment` −gJ⟨n\|J\|n⟩; `basis_labels`; `get_degeneracies(index)` and `summary(index, ...)` for one Hamiltonian, grouped by the private `_level_index` (the level of each state, [N] + (2J+1,), CONV-0015), which `susceptibility` uses too; `summary` led by the row's values and field, `index` required whenever the axis N is there (CONV-0015, CONV-0011, ADR-0011, ADR-0013). `DEBUG` once per first computation, counting the axis N; the first solve timed | `_logging`, `config`, `constants`, `ion_data`, `operators`, `parameters`, numpy |
| `observables.py` | The observables, functions of an `Ion` and conditions (ADR-0012). `_read_conditions`, the rule of ADR-0011: each condition one value or rows, all rows of one length, else `ValueError`. `boltzmann_population(ion, temperature)`: temperature in K, one value or `(M,)`, finite and positive; the population of each state, [N] + [M] + (2J+1,), memory N × M × (2J+1). `thermodynamics(ion, temperature)`: a named tuple `Thermodynamics` of `partition_function`, `internal_energy` (meV), `free_energy` (meV), `entropy` (k_B), `heat_capacity` (k_B), each [N] + [M], from the energies above the ground state, so all but Z stay finite (Z may be `inf`). `magnetization(ion, temperature)`: Σ p_n μ_n in μB, [N] + [M] + (3,) (CONV-0006). `susceptibility(ion, temperature)`: dM/dB in μB/T, [N] + [M] + (3, 3), the formula of CONV-0016 from three private helpers: `_pair_weights` (W_nm: Curie for n ≠ m of one level, van Vleck with `expm1`), `_pair_products` (Re⟨n\|J_α\|m⟩⟨m\|J_β\|n⟩, [N] + (2J+1, 2J+1, 3, 3)), contracted by one `einsum`, and `_fluctuation` (the Curie terms n = m and the term in ⟨J⟩ as one covariance). The thermal functions share `_thermal` (checks, populations, the log line), and its `rows(x, core)` adds the axis M to an Ion array; `_thermal` reads the other conditions of a call with the temperature, a single temperature repeated over the rows. `scattering_weights(ion, temperature)`: p_i⟨i\|J_α\|f⟩⟨f\|J_β\|i⟩, complex, [N] + [M] + (2J+1, 2J+1, 3, 3), `[..., i, f, α, β]` the excitation i → f, its energies `ion.excitation_energies` (CONV-0007, CONV-0014); the products of matrix elements come from one private function, `_matrix_element_products`, whose real part is `_pair_products`. `cross_section_crystal(ion, temperature, Qxyz, E_incident, u2=0)` and `cross_section_powder(ion, temperature, Qnorm, E_incident, u2=0)`: barn sr⁻¹ per ion, [N] + [M] + (2J+1, 2J+1); conditions temperature and `Qxyz` (Å⁻¹, local frame) or `Qnorm`, paired by rows; settings `E_incident` (meV) and `u2` (Å²), one value each (`_setting`); NaN without a warning where E_f − E_i > `E_incident`, as v1; one kernel, `_cross_section`, for a projector (δ − Q̂Q̂, or ⅔δ for the powder). `DEBUG` once per call: the axis N, rows, how each condition was read; not timed. `g_tensor(ion, level=0)`: the g-tensor of a doublet at zero field (CONV-0017, ADR-0014), a named tuple `GTensor` of `G` [N] + (3, 3), `principal_values` [N] + (3,) ascending and `principal_axes` [N] + (3, 3) as columns, each turned so that its largest component is positive (of components equal within `config.rtol`, the first; `_largest_positive`); the level a setting, its position among the levels of `_level_index` (CONV-0015); G = 2 gJ² Tr(P J_α P J_β), the trace form of CONV-0017, with P J P as `ion.Jxyz` times the level's mask, needing no basis of the doublet; `ValueError` for a field, parameters of odd rank with values, a `level` that is not an integer, or a level that is not a doublet (out of range or negative: no states), naming the first such row (`_first_row`); `DEBUG` once per call | `_logging`, `config`, `constants`, `ion`, numpy |

Each module lists its public names in `__all__` (ADR-0013, rule 10).

```
tests/cft/
  _v1_frozen.py         v1's results, frozen: mirrors the parts of v1's API
                        the tests use (Ion, CEFpars, CEFion, the
                        observables, cefmatrices, config, constants,
                        point_group_synonyms) and reads every value from
                        tests/data/v1_references.json; imports no v1
  test_init.py          the version is the distribution's; __all__, g_tensor
                        in it, the molar conversions in constants'; no
                        import of qespace_cef and no import * in
                        qespace_cft; no file of tests/cft imports qespace_cef
  test_constants.py     each constant against CODATA 2022 written in the
                        test, and equal to v1's; the SI and CGS molar χ
                        factors against 4π × 10⁻⁶; the Curie law of free
                        Er3+ in emu K/mol; only public names public
  test_config.py        the defaults of CONV-0015, equal to v1's
  test_operators.py     the J matrices (CONV-0005, ported from v1), the
                        Stevens operators against McPhase (CONV-0001,
                        ported), Hermiticity; J and every operator equal to
                        v1's bit for bit for J = 1/2 ... 8; ValueError for
                        a bad J or (l, m); StevensOperators one per J,
                        read-only, each stack built once, shared by Ions;
                        pauli: sigma_a sigma_b = delta_ab + i eps_abc
                        sigma_c, Hermitian, traceless, 2 J_a(1/2), read-only
  test_tables.py        every ion entry, point-group row and allowed list
                        equal to v1's, except Ce's form factor (P13), four
                        Stevens factors (P14), the monoclinic groups and Ci
                        (H6); the lookups by any name as v1's; each value
                        against its source: J, gJ by Hund's rules and
                        Landé, the Stevens factors against Hutchings, the
                        form factors against tests/data/ and Lisher and
                        Forsyth, the allowed (l, m) against McPhase's
                        Table 7
  test_ion_data.py      every ion and its form factor (|Q| = 0 ... 12 1/A)
                        equal to v1's bit for bit, Ce's against Lisher and
                        Forsyth with its change from v1; immutability;
                        errors
  test_parameters.py    one set and N sets in meV equal to v1's CEFpars from
                        meV, K and cm^-1; (K,) and (1, K); with_values;
                        immutability; each error and the odd-rank warning;
                        allowed() equal to v1's for every point-group name
                        but C2; C2 even m and Ci known (H6)
  test_ion.py           H, energies, level projectors, level moments and
                        degeneracies equal to v1's, one set, N sets and N
                        fields (v1 at −B, P21), each row equal to the
                        single Ion; H the sum over the operators to rtol;
                        the axis N by form, rows of both an error; index;
                        CONV-0006 and CONV-0014 in a field (E_0, ⟨J_z⟩ =
                        −J, Hellmann–Feynman, the moment in a large field);
                        with_field bit for bit equal to a new Ion, checked
                        as the constructor, the stack shared;
                        CONV-0002, CONV-0014, CONV-0015, CONV-0011 (printed
                        basis equal to v1's, states in their level);
                        immutability, read-only, cached, Jxyz built only
                        when read (by memory)
  test_observables.py   boltzmann_population equal to v1's at −B (P21), N
                        fields and M temperatures; sums to 1; limits in T;
                        the shapes [N] + [M] + core, N and M not paired;
                        the errors of rule 5; rows of different lengths
                        (ADR-0011); thermodynamics: two-level and free-ion
                        limits, S from ln g to ln(2J+1), F = U − TS, B00,
                        equal to v1's at −B, finite for a large spread;
                        magnetization: Brillouin, a large field, −(v1's at
                        −B), μB M = −∂F/∂B; susceptibility: the tests of
                        CONV-0016 (test_conv_0016_*), v1's at B = 0, the
                        difference of magnetization in a field; shapes;
                        scattering_weights: detailed balance, the sum rule,
                        Hermitian, v1's at −B summed over pairs of levels;
                        the cross sections: v1's at −B, the projector along
                        an axis, the powder as the crystal averaged over
                        directions, rows paired, settings one value, NaN
                        above E_incident without a warning; g_tensor: the
                        tests of CONV-0017 (test_conv_0017_*: Ce3+ |+-5/2>,
                        |+-1/2>, Gamma7, Gamma8; G under a random unitary
                        against g g^T from operators.pauli; the splitting
                        in 1 mT;
                        the Curie constant of susceptibility; Pr3+ Ising,
                        Gamma3, singlet), and of ADR-0014 (test_adr_0014_*:
                        the principal axes and their sign rule, shapes,
                        errors naming the first row, the log line)
  test_logging.py       ADR-0009: log_level None lets no
                        message out (stderr, caplog, a user's handler); a
                        level name or number lets that level and above
                        through; a change acts at the next message; an
                        invalid value raises; our handler prints without
                        root handlers and steps back with them (a user's
                        basicConfig: one line per message; pytest); Ion's
                        three messages once each, nothing on a second
                        access; the parameters' message per table, one
                        line per call of each thermal observable; warnings still
                        shown
  test_pycrystalfield_references.py
                        qespace_cft against tests/data/, without
                        PyCrystalField: energies, level projectors, M, χ
                        along the field, the perturbative powder χ, the
                        transition intensities, mapped as in
                        tests/crosscheck/pycrystalfield/_pcf.py
  test_sunny_references.py
                        qespace_cft against tests/data/, without Julia:
                        ground energy, excitations, spin correlations and
                        the single-crystal cross section at five Q
                        (AUDIT T2), with form factors, Ce3+'s included
                        (P13); Sunny's conventions mapped in its docstring
```

"Equal to v1's" above means equal to v1 at commit 8d671d1, frozen in
`tests/data/v1_references.json` and read through `_v1_frozen.py`; its
writer, `tests/write_v1_references.py`, runs at commit 63a0fe6. The tests
keep the mappings to v1's conventions (v1 at −B, kets as rows, +gJ⟨J⟩).

`tests/crosscheck/` and `tests/data/` mirror no module. The crosscheck tests
compare `qespace_cft` with PyCrystalField, an independent code (the
dependency group `crosscheck`, pinned in `pyproject.toml`); each file starts
with `pytest.importorskip("PyCrystalField")` and carries the marker
`crosscheck`, deselected by default.

```
tests/crosscheck/pycrystalfield/
  AUDIT_PCF.md          the findings: agreement, convention differences,
                        the bugs of PyCrystalField
  _pcf.py               the one helper: PyCrystalField's CFLevels from our
                        ion and parameters, its basis, energies and
                        constants mapped to ours, and every convention
                        difference found, numbered, with the CONV it
                        touches and PyCrystalField's definition
  test_pcf_hamiltonian.py
                        J matrices and every O_l^m both implement (ranks
                        1-4 and 6, sine type included), the Hamiltonian;
                        B00 and rank 5 named; the constants mapped
  test_pcf_levels.py    the ten ions, random sets (seed fixed): energies
                        and level projectors at zero field and in fields;
                        Kramers doublets; PyCrystalField's banded solver
                        conjugating complex eigenvectors pinned
  test_pcf_thermal.py   partition function and heat capacity; M (its sign
                        the other); χ along the field and its powder
                        average (five-point dM/dB) against CONV-0016;
                        the perturbative χ at zero field (CONV-0016
                        at B = 0), its failure for Kramers ions and the
                        term in ⟨J⟩ of odd ranks
  test_pcf_neutron.py   transition intensities (real Hamiltonians), the
                        powder spectrum with k_f/k_i and 2/3, the form
                        factor; its real-part intensities, the missing
                        Ce3+ form factor, the sign of its Debye-Waller
                        factor and the lack of a single-crystal cross
                        section pinned
  test_pcf_g_tensor.py  G = g g^T of gtensor() for Ce3+ (B20, Gamma7) and
                        random sets of Ce3+ and Yb3+; its abs() of g_zz a
                        strict xfail where it changes G, and pinned
  write_references.py   writes tests/data/pycrystalfield_references.json,
                        with the group; run only when the pin changes
tests/crosscheck/sunny/
  README.md             how the scripts run (crosscheck/sunny/run.cmd and
                        run-cold.cmd at the qespace root), the clean slate
  AUDIT_SUNNY.md        the findings: Sunny on one isolated ion, the
                        agreement, every convention difference
  *.jl                  Julia scripts, read by neither pytest nor ruff: the
                        clean-slate check, Sunny's Stevens operators,
                        isolated_ion.jl (the comparison, as JSON) and
                        write_references.jl (cold only)
tests/data/
  pycrystalfield_references.json
                        PyCrystalField's results for four ions (its
                        commit, constants, parameters and units inside),
                        about 100 kB
  sunny_references.json Sunny's results for four isolated ions (its
                        version, the hash of its Manifest.toml, the
                        parameters, fields, Q and units inside), 25 kB
  v1_references.json    v1's results for the tests of tests/cft (1681),
                        v1 at commit 8d671d1, not the release 1.3.0 (its
                        version string, commit and conventions inside), keyed by what was asked and the sha256 of
                        its arguments; large arrays as zlib-compressed
                        bytes, bit for bit; 946 kB
```
