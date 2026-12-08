# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `docs/trim-root-docs` (Q181, the trim of ARCHITECTURE.md and DEV.md)

**Goal.** Fewer and shorter files at the root, each fact in one place.
`NAMING.md` did its job for 2.0: its map goes into the migration guide,
which users read, and the file goes. `ARCHITECTURE.md` and `DEV.md` lose
what is history or said twice. Docs only; nothing computed changes.

**Steps.** One commit each:

1. `docs: move the name-by-name map into the migration guide`.
   `docs/source/migration.rst` gets every v1 name of `NAMING.md`'s tables
   with its v2 form; 14 of the 47 aren't in it yet (among them `J_plus`,
   `J_x`, `StevensBase(J).O4m3()`, `diagonalize`, `summary`, `gtensor`,
   `magnetization_exchange`, `scattering_function`, `invcm2meV`, `uB_SI`,
   `from .x import *`). The guide's sentence sending users to `NAMING.md`
   goes. `NAMING.md` is deleted; its "Open" items are AUDIT A19, D3 and C7
   already.
2. `docs: trim ARCHITECTURE.md to the package as it is`. The heading
   "qespace_cft (v2, in progress)" and the paragraph under it say what the
   package is, not how it was built branch by branch; the row of
   `test_logging.py` cites ADR-0009, not "the trial of ADR-0009"; the
   paragraph on "Equal to v1's" keeps what a reader needs (v1 at
   `8d671d1`, frozen, read through `_v1_frozen.py`, the writer at
   `63a0fe6`) in fewer lines; the paragraph on `decisions/` points to
   ADR-0004 instead of restating it.
3. `docs: trim DEV.md to commands and the release as done for 2.0.0`. The
   section "Against v1, frozen" goes (no command; `ARCHITECTURE.md`
   describes the frozen references), and so does the paragraph on strict
   `xfail` under Sunny (`ARCHITECTURE.md`, Tests, says it). "Releases"
   says what 2.0.0 did: a branch with `uv version` and the changelog
   section; `uv run nox`; the maintainer merges, tags `vX.Y.Z` and pushes;
   a GitHub release from the tag with notes and the sdist and wheel of
   `uv build`, no PyPI (Q177).

Each of `ARCHITECTURE.md` and `DEV.md` ends shorter than it began; the
commit bodies give the line counts.

**Files.** `docs/source/migration.rst`, `NAMING.md` (deleted),
`ARCHITECTURE.md`, `DEV.md`. Not the tracking files, `decisions/` or
`CLAUDE.md`: after the merge the advisor points `AUDIT.md`, `ROADMAP.md`
and ADR-0013 (an editorial link) to the migration guide.

**Tests.** `uv run pytest` (1298 passed, the same IDs), the 14 doctests,
ruff, the Sphinx build with `-W`; a script in the scratchpad that lists
every v1 name in `NAMING.md`'s tables (at `main`) and finds each in the new
`migration.rst`, reported as found / missing.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, A19.
2. **The g-tensor (C7)**, then **the mean field (D3)**, each after its
   draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
