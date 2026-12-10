# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `feat/lab-units` (D2)

**Goal.** Every observable is per ion in the units of CONV-0003 (χ in μB/T,
M in μB, C and S in k_B); measurements are molar, in SI or CGS. Each
example converts with CODATA values of its own (AUDIT D2: NdRhIn5,
NdPd5Al2, ErB2). `constants` gains N_A and the molar conversions, with
their sources, so that a result times one public number is in lab units.
New public names change ADR-0013's register: draft ADR-0015 names them,
and it is decided in code on this branch (CLAUDE.md 10.5). Follow it; report
anything the code shows wrong or unclear in it, don't edit it. Q205–Q209
answered as recommended (2026-12-10).

**The names** (ADR-0015), per mole of magnetic ions: `N_A` (mol⁻¹), `R`
(J/(mol K)), `muBT2emumol` (≈ 0.558 494), `muBT2m3mol`
(≈ 7.018 242 × 10⁻⁶), `muB2emumol` and `muB2Am2mol`. μ0 is CODATA 2022's
measured value (1.256 637 061 27(20) × 10⁻⁶ N A⁻²), private as the other
SI values, so the SI and CGS molar χ differ by 4π × 10⁻⁶ only to
1.3 × 10⁻¹⁰. Not here: the volume χ and the
demagnetisation factor, which need the volume per ion, a property of the
crystal (ROADMAP, crystal structure).

**Steps.** One commit each:

1. `feat: add N_A and molar conversions to constants`. In `constants.py`
   and its `__all__`, with the module docstring's source (CODATA 2022) and
   the rule that the public names stay in the package's units or are
   conversions from them. Tests in `tests/cft/test_constants.py`: each
   value against CODATA written in the test; the SI and CGS χ factors
   against each other (4π × 10⁻⁶, to 10⁻⁹, Q207); the Curie law of a free
   ion as a physics check: `susceptibility` of Er³⁺ without crystal field
   at 300 K, times the emu factor and T, equals
   gJ² J(J + 1) N_A μB²/(3 k_B) in emu K/mol (≈ 0.125 μ_eff²), derived in
   the test. `test_init.py` for `__all__`.
2. `docs: document the molar conversions`. `ARCHITECTURE.md` (module map),
   `README.md` (one usage line: χ in emu/mol), `CHANGELOG.md` Unreleased;
   there also CONV-0017 and ADR-0014 as accepted, no longer draft.
3. `docs: use the molar conversions in two examples`.
   `examples/NdRhIn5/NdRhIn5.py` and `examples/NdPd5Al2/NdPd5Al2.py` use
   them in place of their own constants; their printed numbers unchanged
   (report the largest change). Not `examples/ErB2/` (the maintainer's).

**Files.** `qespace_cft/constants.py`, `tests/cft/test_constants.py`,
`tests/cft/test_init.py`, `ARCHITECTURE.md`, `README.md`, `CHANGELOG.md`,
the two examples. Not `decisions/`, the tracking files, other modules or
`pyproject.toml`.

**Checks.** `uv run pytest` (1339 passed on `main`, the same IDs plus the
new tests), ruff, the doctests, the Sphinx build with `-W`, and the two
examples run with their numbers as before.

The implementer runs on Sonnet at medium effort: nothing here is to be
worked out (implementation-round skill).

Then the maintainer merges and accepts ADR-0015; the advisor removes D2
from `AUDIT.md` and the item from `ROADMAP.md` (Physics, unit
conversions).

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, D7. A20 (`pauli` and the J matrices as public
   classes) needs an ADR first.
2. **The mean field (D3)**, after its draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
