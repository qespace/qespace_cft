# Known bugs of qespace_cef 1.3

`qespace_cef` 1.3.x (1.3.0 and 1.3.1, which adds only this file and a
warning on import) has the bugs below. None is fixed in 1.3.x: the fixes
change results and reach users with `qespace_cft` 2.0, the successor of
this package (`import qespace_cft as cft`).

Every bug here was shown on 1.3.0 itself, and every size was measured
there against an independent calculation. The IDs are those of the
project's audit (`AUDIT.md`, `AUDIT_GPT.md` on `main`). Unless said
otherwise, the example ion is Ce³⁺ with `B20=0.5, B40=0.01, B44=0.1` meV
in zero field.

## Susceptibility

`observables.susceptibility(cefion, temperatures, Hfield_direction, method)`

- **The van Vleck term is half as large as it should be** (P1). Only the
  pairs with E_m > E_n are counted, not both orders. With
  `method='perturbation'` along z, χ is 3.2 %, 10.1 % and 15.2 % too low
  at 5, 20 and 100 K.
- **The field direction is projected wrongly** (P2). The perturbation
  method uses Σ_α n_α |J_α|² instead of |n·J|². Off the axes this is
  wrong: χ(110)/χ(100) comes out √2 = 1.414 for the example ion, which is
  tetragonal, so the ratio must be 1.
- **The magnetization method returns |M|/ε, not M·n/ε** (P10). The two
  differ whenever M is not parallel to the field. Example: Ce³⁺ with
  `B20=0.5, B22=0.4, B40=0.01, B44=0.1` meV, n = (1, 1, 1)/√3, 10 K: 20 %
  too high.
- **An ion solved in a field gives the wrong zero-field χ** (H1). The
  perturbation method uses the ion's field-split levels. Example: free Ce³⁺
  solved at 10 T along z, 2 K: χ_zz = 1.485 instead of the Curie value
  0.720 μB/T. The magnetization method gives 0.720.
- **Units.** The perturbation method returns g_J² ⟨…⟩/meV, i.e. μB²/meV.
  Multiply by `constants.uB` to get μB/T, the unit of the magnetization
  method.
- **It prints** (A12). `method='perturbation'` prints the matrix of
  transition energies (12 lines for Ce³⁺) on every call.

*Workaround:* χ along a unit vector n at temperature T is
`np.dot(magnetization(cefion0, T, 1e-5 * n), n) / 1e-5`, in μB/T, with
`cefion0` solved in zero field. This avoids all of the above.

*2.0:* `qespace_cft.susceptibility` returns the tensor χ_αβ in μB/T, both
orders counted, at the ion's own field (CONV-0016). The v1 fixes on `main`
are e185d44 (P1), 16bb966 (P2, P10), 6b64087 (A12) and a823eaf (H1).

## Thermodynamics

`observables.thermodynamics(cefion, T)`

- **Units are mixed** (P3). F = −T ln Z is in K while U stays in meV.
  As a result:

  | T (K) | S returned (k_B) | S correct (k_B) |
  |---|---|---|
  | 10 | 1.054 | 1.293 |
  | 20 | 1.203 | 1.374 |
  | 40 | 1.325 | 1.494 |

  Cv is too small by a factor meV2K² = 134.7 (0.00126 instead of 0.170
  k_B at 10 K).
- **Only after `diagonalize(shiftToZero=False)`** (not the default):
  - S then changes with the energy zero. Adding `B00 = 1` meV moves S at
    10 K from 4.855 to 3.794 (H2).
  - At low T, Z overflows. Ce³⁺ with `B20=1`, 0.1 K gives `Z = inf` and
    U, S, Cv `nan` (H3).

*Workaround:* keep the default shift to zero. From the returned Z and U
(meV), recompute:
- S = ln Z + U·meV2K/T, in k_B;
- Cv = Cv_returned · meV2K², in k_B;
- F = F_returned / meV2K, in meV.

*2.0:* `qespace_cft.thermodynamics` gives U and F in meV, S and C in k_B,
independent of the energy zero and finite at low T (6967b72: P3, H2, H3).

## g-tensor

`observables.gtensor(cefion)`

- **Any level of two or more states is accepted** (H4). The function then
  uses states 0 and 1. For free Ce³⁺ (one sixfold level) it returns
  diag(1.917, −1.917, 4.286). The guard is an `assert`, which `python -O`
  removes.
- **The result depends on the basis inside the ground doublet** (P4,
  P17). The formula takes |⟨0|J_z|0⟩|, so even g gᵀ is not basis
  independent. Example: Ce³⁺, `B20=1` meV, which must give principal
  values g_J, 3 g_J, 3 g_J = 0.857, 2.571, 2.571:

  | Ground-doublet basis | Principal values |
  |---|---|
  | zero field | correct |
  | after a field of 10⁻¹³ T along (0.3, −0.7, 0.2) | 0.596, 1.676, 3.286 |
  | random rotations of the same doublet | smallest value 0.06 to 0.85 |

*Workaround:* check that the ground level is a doublet. Then take the
basis-independent G = g gᵀ, with
G_αβ = 2 g_J² Σ_{a,b ∈ {0,1}} ⟨a|J_α|b⟩⟨b|J_β|a⟩ (from
`cefion.J[:, :2, :2]`). Its eigenvalues are the squared principal g
values.

*2.0:* `qespace_cft` has no g-tensor yet. It comes with its own
convention (AUDIT C7), after 2.0. The v1 fix of the guard on `main` is
3ec1395 (H4); P4 and P17 stay open.

## CEFion

- **A second `diagonalize()` rotates J again** (P5). The operators are
  already in the eigenbasis. Ce³⁺ in a field (0.3, 0, 1) T: the magnetic
  moments change by up to 2.58 μB. *Workaround:* build a new `CEFion`
  instead.
- **`diagonalize(sortWithE=False)` raises `IndexError`** (P6).
  *Workaround:* keep the default.
- **`get_degeneracies(precision)` ignores `precision` and truncates** (P7).
  - It always uses 5 decimals.
  - It truncates E·10⁵ to an integer, so a level can be split by rounding
    noise. Example: Ce³⁺ with `B20=0.3, B22=0.9` meV has three doublets
    (0, 7.2, 10.8 meV) but is reported as four levels: 0 (×2), 7.19999
    (×1), 7.2 (×1), 10.79999 (×2). On a grid of 1500 decimal parameter
    sets for five ions, 73 got the wrong number of levels.
  - *Workaround:* group `cefion.energies` yourself with a tolerance.

*2.0:* `qespace_cft.Ion` is immutable and solved once (a978c2c: P5;
735433e and c94cb46: P6). `get_degeneracies` groups by the tolerance of CONV-0015
(5174f86: P7).

## Neutron spectral weight

`observables.spectral_weight(cefion, temperature, Q, scheme, Ei, B_iso)`

- **The single-crystal weight leaves out the cross terms** (P9). It uses
  Σ_α (1 − Q̂_α²)|J_α|² instead of Σ_αβ (δ_αβ − Q̂_αQ̂_β)⟨i|J_α|f⟩⟨f|J_β|i⟩.
  Example: Ce³⁺ with `B20=0.5, B22=0.4, B2m1=0.3, B40=0.01, B44=0.1` meV,
  10 K:

  | Q | Summed weight | Single transitions |
  |---|---|---|
  | (1, 1, 1) | −7.2 % | off by up to 37 % |
  | (0.3, −1.2, 2) | +10.5 % | off by up to a factor 4.8 |

  On the axes and for a powder it is right.
- **An array of temperatures is paired with the states** (M3). It is not
  a scan: six temperatures for Ce³⁺ return one 6 × 6 result that equals
  none of the six single-temperature results.
- **A non-finite Q** gives NaN weights without an error (M6).

*Workaround:* one temperature per call. For a single crystal, build the
weight from `cefion.J` with the full projector above.

*2.0:* `qespace_cft.cross_section_crystal` uses the full projector
(3cea955: P9), takes rows of temperature (ADR-0011) and validates Q
(8b27788: M6).

## Mean field

`observables.magnetization_exchange(cefion, temperature, Hfield, lam, precision)`

- **There is no iteration limit** (P11). If the mean field doesn't
  converge, it loops forever. Example: Ce³⁺, `B20=-1` meV, 2 K, field
  (0, 0, 0.1) T, `lam=-50`: still running after 20 s.
  *Workaround:* iterate `magnetization` yourself, with a limit.

*2.0:* `qespace_cft` has no mean field yet (planned after 2.0). The v1 fix
on `main` is 62f8243 (P11).

## Data

- **The form factor of Ce is Ce²⁺'s** (P13), used by `Ion('Ce').mff` and
  `spectral_weight`. F² against Ce³⁺ from Lisher and Forsyth, Acta Cryst.
  A 27, 545 (1971), doi:10.1107/S0567739471001219:

  | \|Q\| (Å⁻¹) | 0 | 1 | 2 | 2.9 | 4 | 6 | 12 |
  |---|---|---|---|---|---|---|---|
  | Ce³⁺ F² higher by | 0.04 % | 0.12 % | 1.0 % | 3.2 % | 7.2 % | 11.9 % | 25.7 % |

  The largest absolute change of F² is 0.033, at 4.37 Å⁻¹.

  *Workaround:* set the coefficients of an `Ion('Ce')` instance:
  `mffCoefficients = {'j0': [0.2291, 18.18, 0.7897, 5.807, 0, 0, -0.0191],
  'j2': [2.1284, 8.9174, 1.1229, 2.8371, 0, 0, 0.01108]}`.

- **Four Stevens factors are wrong** (P14), `Ion(name).Alpha`, `.Gamma`.
  Compared with Hutchings, Solid State Physics 16, 227 (1964),
  doi:10.1016/S0081-1947(08)60517-2, Table VI:

  | Factor | 1.3.0 | Hutchings |
  |---|---|---|
  | Nd α | +6.4279e-3 | −7/(3²·11²) = −6.4279e-3 |
  | Tb γ | +1.1212e-6 | −1/(3⁴·7·11²·13) = −1.1212e-6 |
  | Ho γ | −9.9516e-8 | −5/(3³·7·11²·13²) = −1.2937e-6 (13 times larger) |
  | Er γ | +2.6909e-5 | 2³/(3³·7·11²·13²) = 2.0699e-6 (13 times smaller) |

  Nothing in 1.3.x computes with these factors. Only what you compute from
  them is affected, such as a conversion from another parameter
  convention.

- **The constants mix CODATA years** (P15).
  - `K2meV · meV2K − 1 = −3.7·10⁻⁶`: the two aren't reciprocal.
  - Against CODATA 2022: `K2meV` −3.9·10⁻⁶, `uB` −4.8·10⁻⁷, `1/meV2K`
    −1.6·10⁻⁷ relative.
  - Parameters given in K are converted with `K2meV`, so all energies from
    them are 3.9·10⁻⁶ too low, relative.

- **The point-group table is wrong for the monoclinic groups, and Ci is
  missing** (H6). `CEFpars.allowed_Bpars('C2')` (also `'Cs'`, `'C2h'`)
  lists B43, B4m3, B63 and B6m3. The monoclinic groups forbid m = ±3 (McPhase
  manual, Table 7). `pointGroup='Ci'` or `'-1'` raises `NameError`.
  *Workaround:* leave out the m = ±3 parameters for C2, Cs and C2h. Use
  `'C1'` for Ci with even ranks only.

*2.0:* `qespace_cft` cites its sources and has these right: e54fc51
(P13), 0c8d89b (P14), 50d6eaa (P15), 545e237 and 295c5f5 (H6).

## Inputs taken without a check

These are reinterpreted silently instead of rejected (M6):

| Input | What 1.3.x does |
|---|---|
| `CEFion(..., Hfield=[1])` | the same Hamiltonian as `Hfield=[1, 1, 1]` |
| `CEFpars({'B20': 1, 'O20': 1})` | the same Hamiltonian as `{'B20': 2}` |
| `J_z(0.75)`, `J_plus(0.75)` | accepted; [J_z, J_+] = J_+ fails by 0.61 |
| `boltzman_population(E, 0)` | all NaN |

*2.0:* `qespace_cft` validates its inputs at the public boundary and raises
`ValueError` (8b27788: M6).

## Small things

- `str(Ion('Ce'))` prints `J = 2` for J = 5/2 (P8), and `J = 7` for Dy's
  15/2. *Workaround:* read `Ion.J`.

*2.0:* `qespace_cft.IonData` prints as `IonData('Ce')`, with J in
`IonData.J`. The v1 fix on `main` is 47d5e54 (P8).
