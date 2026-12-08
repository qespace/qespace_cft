# From v1 to v2: names and what changed

Every public name of v1 (`qespace_cef`) and what it is in v2
(`qespace_cft`, `import qespace_cft as cft`), with the changes of
behaviour a v1 script meets: the base of the migration guide of 2.0
(`docs/source/migration.rst`). This file tracks; it is not a rule (ADR-0004). The
naming rules and the register of v2's names are ADR-0013; what each
quantity is, its unit and sign, the CONVs.

Both sides were read by introspection (`__all__`, `inspect.signature`,
instance `vars`) on `main` at `bd310fc`. The naming audit of 2026-11-22/23
that led to ADR-0006 and then ADR-0013 is in the history (`git show
bd310fc:NAMING.md`). `qespace_cef/symbolic/` and private names are left out.

## The changes a v1 script meets first

1. **One object for the solved ion, built once.** `CEFion(ion, cfp,
   Hfield)` with `diagonalize()` becomes `cft.Ion(ion_data, parameters,
   Bxyz)`: immutable, everything computed on first access, nothing to call
   (ADR-0010). A field is a new `Ion`: `ion.with_field(Bxyz)`.
2. **Rows instead of loops.** Parameter values `(N, K)` or fields `(N, 3)`
   give N Hamiltonians at once, never both; temperatures and Q as rows
   `(M,)`; results `[N] + [M] + core`, the core ending in the quantity
   (ADR-0011).
3. **The sign of the moment.** v1's moment is +gJ⟨J⟩ with the Zeeman term
   −gJ μB J·B; v2 follows CONV-0006, −gJ⟨J⟩ and +gJ μB J·B. Energies, M
   along B, χ and cross sections are the same; ⟨J⟩ and the eigenvectors in
   a field are their time-reversed partners: v2 at B equals v1 at −B
   (AUDIT P21).
4. **Eigenvectors as columns.** v1 returns kets as rows; v2's
   `eigenvectors[..., :, n]` is the n-th ket (CONV-0002). The square shape
   hides the change.
5. **Excitations as pairs.** v1's spectra return flat energies and
   weights; v2's return weights only, `[..., i, f]` the excitation i → f,
   their energies `ion.excitation_energies` (CONV-0014, ADR-0012).
6. **Parameters by (l, m).** `{'B20': 1.0, 'B4m3': 0.1}` becomes
   `CrystalFieldParameters([(2, 0), (4, -3)], [1.0, 0.1])`; values are
   stored in meV, whatever `units` they were given in.
7. **χ in a field.** v1's `susceptibility` is the zero-field χ whatever
   field the ion has; v2's is dM/dB at the ion's field (CONV-0016,
   AUDIT P22). At B = 0 they agree for a crystal field without odd ranks.

## Objects and modules

| v1 | v2 | Note |
|---|---|---|
| module `ion` | `ion_data` | |
| module `cefpars` | `parameters` | |
| module `cefion` | `ion` | |
| module `cefmatrices` | `operators` | |
| module `data_containers` | `tables` (private) | |
| modules `observables`, `constants`, `config` | the same names | |
| `from .x import *`; `np`, `C`, `ArrayLike` leaked | `__all__` in every module, explicit imports | ADR-0013, rule 10 |
| `Ion(ion_name)` | `IonData(name)` | the free ion |
| `CEFpars(Bdict, units, pointGroup)` | `CrystalFieldParameters(indices, values, notation='stevens', units='meV', point_group='C1')` | one set `(K,)` or N sets `(N, K)`; `with_values(values)` |
| `CEFion(ion, cfp, Hfield, diagonalize=True)` | `Ion(ion_data, parameters, Bxyz=(0, 0, 0))` | immutable; `with_field(Bxyz)` |
| `StevensBase(J)`, `.O4m3()`, `['4m3']`, `implementedOps` | `StevensOperators(J)`, `ops[4, -3]`, `ops.stack(indices)` | one instance per J; an index it doesn't implement raises `ValueError` |

## The free ion: `Ion` → `IonData`

| v1 | v2 | Note |
|---|---|---|
| `name` | `name` | not in ADR-0013's register (section "Open") |
| `J` | `J` | the quantum number |
| `J2p1` | – | no name for 2J + 1 (ADR-0013, rule 7) |
| `gJ` | `gJ` | |
| `Alpha`, `Beta`, `Gamma` | `alpha`, `beta`, `gamma` | |
| `mff(Q)` | `form_factor(Qnorm)` | |
| `mffCoefficients` | `form_factor_coefficients` | read-only |

## Parameters: `CEFpars` → `CrystalFieldParameters`

| v1 | v2 | Note |
|---|---|---|
| `Bdict` (argument), `Bpars` (attribute), keys `'B20'`, `'B4m3'` | `indices` `[(2, 0), (4, -3)]` and `values` | m < 0 the sine type (CONV-0001) |
| Stevens only | `notation='stevens'` | another notation raises `NotImplementedError` (ADR-0012) |
| `units` | `units` (argument only) | values stored in meV; no attribute |
| `pointGroup`, `symmetry` | `point_group` | stored, not used (AUDIT A7) |
| `allowed_Bpars(pointGroupName)` → `['B20', ...]` | `parameters.allowed(point_group)` → `[(2, 0), ...]` | a module function; its table has AUDIT H6 |

## The solved ion: `CEFion` → `Ion`

| v1 | v2 | Note |
|---|---|---|
| `ion`, `cfp` | `ion_data`, `parameters` | |
| `Hfield` | `Bxyz` | B in T (CONV-0006); `(3,)` or `(N, 3)` |
| – | `values` | the parameter values of each row |
| `Jval` | `ion_data.J` | |
| `diagonalize(Eimag_precision)` | – | nothing to call (ADR-0010) |
| `hamiltonian` | `hamiltonian` | `[N] + (2J+1, 2J+1)` |
| `energies` | `energies` | unshifted (CONV-0014) |
| `excitation_energies`, E_n − E_0 | – | in `summary`; the name is now E_f − E_i |
| first return of the spectra, E_f − E_i | `excitation_energies` | `[..., i, f]` (CONV-0014) |
| `eigenvectors`, kets as rows | `eigenvectors`, kets as columns | CONV-0002 |
| `Jx`, `Jy`, `Jz`, `J` (free-ion basis before `diagonalize`, eigenbasis after) | `Jxyz` | the eigenbasis, `(3, 2J+1, 2J+1)` (ADR-0011, rule 8) |
| `magnetic_moment`, +gJ⟨J⟩ | `magnetic_moment`, −gJ⟨J⟩ | the sign of CONV-0006 |
| `freeionkets` | `basis_labels` | |
| `get_degeneracies()` | `get_degeneracies(index=None)` | `index` along N (ADR-0013) |
| `summary(evecs=True, precision=3)` | `summary(index=None, show_eigenvectors=True, precision=3)` | prints the row's values and field first |

## Operators: `cefmatrices` → `operators`

| v1 | v2 | Note |
|---|---|---|
| `J_x`, `J_y`, `J_z` | the same | CONV-0005 |
| `J_plus`, `J_minus` | `J_p`, `J_m` | |
| `StevensBase(J).O4m3()` | `StevensOperators(J)[4, -3]` | read-only |

## Observables

All take the `Ion` first, as `ion`, then `temperature` (one value or rows),
then the other conditions and settings (ADR-0011, ADR-0012); every one is
taken at the `Ion`'s field.

| v1 | v2 | Note |
|---|---|---|
| `boltzman_population(energies, temperature)` | `boltzmann_population(ion, temperature)` | |
| `thermodynamics(cefion, T)` → `(Z, U, F, S, Cv)` | `thermodynamics(ion, temperature)` → named tuple `partition_function`, `internal_energy`, `free_energy`, `entropy`, `heat_capacity` | meV and k_B per ion (CONV-0003) |
| `magnetization(cefion, temperature, Hfield)` → tuple of 3 | `magnetization(ion, temperature)` → `[N] + [M] + (3,)` | the field is the `Ion`'s |
| `magnetization_exchange(…, lam, precision, max_iterations)` | – | not in v2 yet: needs a CONV for the mean field (AUDIT D3) |
| `susceptibility(cefion, temperatures, method='perturbation')` | `susceptibility(ion, temperature)` → `[N] + [M] + (3, 3)` | no `method`; dM/dB at the ion's field (change 7) |
| `scattering_function(cefion, temperature)` → `(energies, weights)` | `scattering_weights(ion, temperature)` → `[N] + [M] + (2J+1, 2J+1, 3, 3)` | weights only (change 5) |
| `cross_section_crystal(cefion, temperature, Q, Ei, u2)` | `cross_section_crystal(ion, temperature, Qxyz, E_incident, u2)` | `[N] + [M] + (2J+1, 2J+1)`; NaN out of reach (ADR-0012) |
| `cross_section_powder(cefion, temperature, Qnorm, Ei, u2)` | `cross_section_powder(ion, temperature, Qnorm, E_incident, u2)` | as above |
| `gtensor(cefion)` | – | not in v2 yet: waits for its convention (AUDIT C7) |

## Constants and config

| v1 | v2 | Note |
|---|---|---|
| `uB` (meV/T) | `mu_B` | |
| `uB_SI` (J/T) | – | private |
| `K2meV` | `k_B` (meV/K) | |
| `meV2K` | – | `1 / k_B` |
| `invcm2meV`, `gamma_n`, `r0`, `gamma_r0_sq` | the same | |
| `config.rtol`, `config.E_floor` | the same | CONV-0015 |
| – | `config.log_level` | ADR-0009 |

## Open

- `IonData.name` is public in the code but not in ADR-0013's register
  (rule: a public name enters the register by an ADR). Add it with the
  next ADR that changes the register, or make it private.
- ADR-0013's register names `magnetization_exchange` and, later,
  `g_tensor`, which v2 doesn't have yet (AUDIT D3, C7).
