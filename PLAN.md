# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `feat/g-tensor` (C7)

**Goal.** `g_tensor`, the g-tensor of a doublet: G = g gᵀ, its principal
values and axes, as draft CONV-0017 defines them and draft ADR-0014 designs
the function. A trial branch: the maintainer starts it with CONV-0017 still
a draft (2026-12-10, an exception to CLAUDE.md 3.1), to see the convention
in practice. Follow both drafts fully, as if accepted; they are adjusted in
place while the branch is open and accepted at its merge: report anything
in either that the code shows wrong or unclear, don't edit them.
`examples/g-tensor.py` is the mock-up to start from.

**Steps.** One commit each:

1. `feat: add g_tensor, the g-tensor of a doublet`. In `observables.py`,
   `g_tensor` and its named tuple `GTensor`, as ADR-0014: the setting
   `level`; `ValueError` for a field other than zero, for parameters of odd
   rank with values other than zero, for a level that is not a doublet
   (naming the level, its states and, with the axis N, the first such row)
   and for a level out of range; `principal_axes` as columns, each with its
   largest component positive; shapes `[N] + core`; `DEBUG` once per call
   (ADR-0009). The level grouping is the one `susceptibility` uses
   (CONV-0015). Exported in `__init__.py` and `__all__`. Tests in
   `tests/cft/test_observables.py` (and `test_init.py` for `__all__`).
2. `test: cross-check g_tensor against PyCrystalField`. A test with the
   marker `crosscheck` in `tests/crosscheck/pycrystalfield/`: G against
   G = g gᵀ from PyCrystalField's `gtensor()` for low-symmetry doublets of
   Ce³⁺ and Yb³⁺, in the frame and units of `_pcf.py`. Compare G only (it
   is the same in both sign conventions of CONV-0006). Name any difference
   of convention in `_pcf.py`; a disagreement left over is a strict
   `xfail` with its reason, reported.
3. `docs: document g_tensor`. `ARCHITECTURE.md` (module map: the
   `observables` and `__init__` rows; the test tree), `README.md` (the
   table of names; "Not in 2.0 yet" keeps the mean field only),
   `docs/source/migration.rst` (v1 `gtensor` → `g_tensor`, its three
   places), `CHANGELOG.md` (a section `Unreleased`: the new observable),
   `examples/g-tensor.py` (`cft.g_tensor` in place of the mock, its checks
   against the result kept; `Status: runs`).

**Files.** `qespace_cft/observables.py`, `qespace_cft/__init__.py`,
`tests/cft/test_observables.py`, `tests/cft/test_init.py`, one new file in
`tests/crosscheck/pycrystalfield/` and `_pcf.py` there, `ARCHITECTURE.md`,
`README.md`, `docs/source/migration.rst`, `CHANGELOG.md`,
`examples/g-tensor.py`. Not `decisions/`, the tracking files, the other
observables or `pyproject.toml`.

**Tests**, each naming CONV-0017 or ADR-0014; expected values derived, not
taken from a run:

- Ce³⁺ (gJ = 6/7): `B20 = −1` meV, principal values (0, 0, 30/7), axis z;
  `B20 = +1` meV, (6/7, 18/7, 18/7); cubic `B40 = 0.5`, `B44 = 2.5` meV,
  Γ7, isotropic 10/7; cubic `B40 = −0.5`, `B44 = −2.5` meV, a Γ8 ground
  level, `ValueError`.
- A low-symmetry Ce³⁺ doublet: G equals `2 gJ² Tr(P J_α P J_β)` computed in
  the test from `ion.Jxyz` after a random unitary inside the doublet;
  `principal_axes` orthonormal, `G a_i = g_i² a_i`, the sign rule.
- G against the package's own results: the splitting of the doublet with
  `with_field(B)`, |B| = 1 mT along several directions and the principal
  axes, against `μB √(Bᵀ G B)`; the Curie constant from `susceptibility` at
  0.5 and 1 K against `μB G / (4 k_B)`.
- Non-Kramers (Pr³⁺): tetragonal `B20 = 0.3`, `B40 = 0.01`, `B44 = 0.05`
  meV, level 1, G of rank 1; cubic `B40 = 0.05`, `B44 = 0.25` meV, level 1
  (Γ3), G = 0; level 0 of the tetragonal one, a singlet, `ValueError`.
- The errors of ADR-0014, the field also as N rows; shapes without the
  axis N, with N parameter sets, and with N = 1.
- `uv run pytest` (1298 passed on `main`, the same IDs plus the new
  tests), ruff, the Sphinx build with `-W`, the doctests, the crosscheck
  (`uv run --group crosscheck pytest -m crosscheck`), and
  `uv run python examples/g-tensor.py`.

**Corrections after review** (2026-12-10), new commits on the branch, after
the drafts were adjusted on `main` (read them with `git show main:<path>`):

4. `feat: add pauli to operators`. `pauli` in `operators.py` and its
   `__all__` as ADR-0014 now says, tested in `tests/cft/test_operators.py`:
   σ_a σ_b = δ_ab + i ε_abc σ_c (commutators and anticommutators),
   Hermitian, traceless, equal to 2 J_a(½), read-only.
5. `refactor: compute G in its trace form`. In `g_tensor`, G =
   2 gJ² Tr(P J_α P J_β) of CONV-0017 with P J P as `Jxyz` times the
   level's mask: no state positions, no `take_along_axis`, no Pauli
   matrices. A level out of range or negative falls into the doublet
   check (ADR-0014); the message helpers shrink with it. The test that
   compared G with the trace form compares it with g gᵀ built from `pauli`
   in a rotated basis instead. G unchanged to rounding.
6. `docs: list the PyCrystalField differences 14 and 15` in
   `tests/crosscheck/pycrystalfield/AUDIT_PCF.md`; `ARCHITECTURE.md` for
   `pauli` and the changed `g_tensor`.

Files of the corrections: `qespace_cft/operators.py`,
`qespace_cft/observables.py`, `tests/cft/test_operators.py`,
`tests/cft/test_observables.py`, `tests/crosscheck/pycrystalfield/AUDIT_PCF.md`,
`ARCHITECTURE.md`. The example stays as it is (the maintainer's).

Then the maintainer merges and accepts CONV-0017 and ADR-0014; the advisor
updates `AUDIT.md` (P4, P17, C7, A19) and `ROADMAP.md`.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, A19.
2. **The mean field (D3)**, after its draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
