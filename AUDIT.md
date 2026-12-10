# Audit of qespace_cft

The open findings and open decisions after 2.0.0 (the tag `v2.0.0`,
`0c527f4`). The grand audit before 2.0, with what v2 held, the
reproducibility of the published examples and v1's audit item by item, is
in the history (`git show v2.0.0:AUDIT.md`); the code and `CHANGELOG.md`
still cite settled IDs from it (P13, P14, P21, H6), and the independent
review of v1 is `git show v2.0.0:AUDIT_GPT.md`. This file tracks; it is not
a rule (ADR-0004). It cites the rules by ID; the step being worked on is in
[`PLAN.md`](PLAN.md), ideas in [`ROADMAP.md`](ROADMAP.md). Remove an item
when its change lands; IDs are never reused, new ones continue the old
series.

Severity: **bug** = wrong result, run; **rule** = breaks a rule (CLAUDE.md,
an ADR or a CONV); **docs** = the documentation is missing or wrong;
**data** = a value without its source; **open** = not explained yet;
**suggestion** = no rule broken.

Importance: **soon** = before new features; **later** = when its feature or
decision comes.

## 1. Open findings

### 1.1 Physics and data

| ID | Importance | Severity | Where | Finding | Proposal |
|---|---|---|---|---|
| P4, P17 | later (C7) | bug (v1) | v1 `observables.gtensor` | g depends on the basis inside the ground doublet, and the `abs()` of P17 makes even g gᵀ wrong in a general basis; v2 has no g-tensor | The g-tensor of v2 with its convention (C7), as G or principal values |
| P23 | later | open | CePdAl3, Fig. 9(f) | The 7.05 meV level: h0h/k = 10.2 against about 2.3 in the figure, in both frames left by Q140. `cross_section_crystal` agrees with Sunny to 2.5·10⁻¹¹, so the difference is not in its formula | Check the paper's model curve (offset, background, integration window) |
| P24 | later | open | CePdAl3, the S(E) panel (e) of the INS figure | The 2.05 meV peak comes out 1.4 (powder) to 1.8 (the (hkh) plane) times the one near 7 meV; the figure shows it weaker. PyCrystalField gives the same 1.407 | Check whether the panel shows S (k_f/k_i removed: powder 1.10), peak heights against areas with an energy-dependent resolution, and the Q range each energy covers |
| P25 | later | gap | CONV-0011 | The canonical basis is not always defined: rule 2 pairs Kramers partners from the state with `<J_z> < 0`, which a doublet without a moment along z lacks (Ce³⁺, B20 = 0.5, B22 = −1.5 meV, Ising along x); in a doublet without any moment (cubic Γ3 of Pr³⁺, J below 6·10⁻¹⁶) rules 1–3 fix no basis; no tolerance says when J_z is degenerate inside a level (scratch run, 2026-12-09) | A CONV superseding CONV-0011, or the basis from the irreducible representations (ROADMAP, Symmetry) |

### 1.2 Documentation (from the reproducibility examples)

| ID | Importance | Severity | Finding | Proposal |
|---|---|---|---|
| D2 | soon | docs | `cft.constants` has no N_A, μ₀, k_B in J/K, μB in J/T or emu: every example converts to emu/mol, SI molar χ or J/(K mol) with its own CODATA values | Add them with their sources, or conversion helpers; decide with D1 |
| D3 | later (a CONV) | docs | `magnetization_exchange` is in ADR-0013's register but not implemented; no mean-field χ | A CONV for the mean field, then the observable (section 2) |
| D4 | soon | docs | The docstrings say what CONV-0004 fixes (`011f6e5`): one local frame, z the quantisation axis, x and y in the plane not fixed. `allowed` doesn't state the setting of x and y in which McPhase's Table 7 lists its (l, m), which CONV-0004 asks of each table (Consequences) | Read the setting from the McPhase manual or Bauer and Rotter (2009) and state it in `allowed`; the crystal frame with qespace's crystallography |
| D6 | later | suggestion | No unit mK for parameters; no line shape for excitations (CONV-0014 leaves it to the user) | Leave, or add with D2 |
| D7 | soon | docs | Every CONV, and the CONV template, has `owner: qespace_cef`, the name before the rename (found on `feat/g-tensor`) | Set `owner: qespace_cft` in all of them, an editorial edit (ADR-0004) |

### 1.3 Code, dependencies and tests

| ID | Importance | Severity | Finding | Proposal |
|---|---|---|---|
| A6 | later | suggestion | `StevensOperators` builds its 49 operators from hand-written formulas | Generate them from one closed formula later; keep the table as a test fixture |
| A7 | later | suggestion | `point_group` is stored, not used: `CrystalFieldParameters` accepts any (l, m), allowed or not; `allowed` has no relations between parameters | Decide what point-group support is (ROADMAP.md) |
| T3 | soon | suggestion | `tests/cft/test_pycrystalfield_references.py` imports the private `_levels` (CLAUDE.md 6.2 prefers the public entry point, `get_degeneracies`); the crosscheck run prints 1142 of our own odd-rank warnings, from the parameter sets that include odd ranks on purpose | Use the public name; mark the warnings as expected in those tests |
| A19 | soon | rule | `IonData.name` is public in the code but not in ADR-0013's register (a public name enters the register by an ADR) | Add it with the next ADR that changes the register, or make it private |
| T4 | soon | suggestion | `tests/data/check_itc_form_factors.py` and `check_ndb_form_factors.py` compare Ce with the tables' Ce²⁺ rows, while `_IONS` holds Ce³⁺ from Lisher and Forsyth since `5a83b55`: all 14 differences each script reports are Ce's, so a real one elsewhere would be hard to see | Compare Ce with Lisher and Forsyth, as `tests/cft/test_tables.py` does, or report it as skipped |
| A20 | soon | docs | `operators.pauli` (`feat/g-tensor`) is a module-level array, which Sphinx skips (`docs/conf.py` mocks numpy), so it has no entry on the API page; the J matrices behind `StevensOperators` are the private class `_Jmatrices` | The maintainer (2026-12-10): promote `pauli` and `_Jmatrices` to public classes, with their own docstrings; by an ADR that changes the register (ADR-0013) |

## 2. Open decisions

| ID | Question | Waits for |
|---|---|---|
| C7 | The g-tensor: its definition from the ground doublet, what is returned, non-Kramers doublets | the maintainer: draft CONV-0017 and `examples/g-tensor.py`, read with Chibotaru et al. (2008, 2012; `REFERENCES.md`, Foundation); then the draft ADR-0014 (P4, P17) |
| Mean field | `magnetization_exchange` and a mean-field χ (D3) | a draft CONV |
| Q140 | CePdAl3: is the parameters' z along a or c? The data fix y along b only | the maintainer |
| Q141 | CePdAl3, the S(E) panel (e): E_i and the range of Q in the in-plane average | the maintainer |
| Q32 | IDs: our ADR/CONV numbers and copies of suite ADRs can collide; prefix ours, or keep copies apart? | the maintainer |
| Q33 | Sine-type labels: CONV-0001 writes `B4m3`, McPhase `B43S`; v2 indexes by `(l, m)`; matters only when McPhase files are read | the maintainer |
| Q34 | CONV-0001 has no `enforced_by` line; leave it (tests name the CONV) or supersede with one? | the maintainer |


## 3. Michal loose ideas
MS1. _thermal helper lives in observables and lot of them see mt oreuse it. Would it make more sense to make it an Ion field?