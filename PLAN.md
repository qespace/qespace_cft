# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `test/v2-without-v1` (2.0, step 1 of 7; AUDIT.md section 5, item 2)

**Goal.** The tests of `qespace_cft` stop importing `qespace_cef`, so v1 can
be removed without losing what they check. Today nine files in
`tests/cft/` compare with v1 at run time. What v2 is checked against stays
the same, only frozen: v1's results written once, while v1 still exists,
into a data file in `tests/data/`, as for PyCrystalField and Sunny.
`qespace_cft` itself doesn't change.

**Steps.** Branch `test/v2-without-v1`, one commit each:

1. `test: frozen references from v1`. A script in `tests/` (beside the
   other writers' pattern) that writes `tests/data/v1_references.json`:
   every v1 result the tests of `tests/cft/` compare with, for their cases,
   with v1's version (1.3.0) and commit inside, in v1's own conventions
   (rows as kets, the moment +gJ<J>, its sign of the field), named in the
   file. Below 1 MB; written twice, bit-identical.
2. `test: tests/cft against the frozen v1 references`. The nine files read
   the file instead of importing `qespace_cef`, with the same cases and the
   same tolerances; the mappings (v2 at B against v1 at −B, kets as
   columns, the sign of the moment) stay in the tests. Where a test checks
   v2 against data that also exists frozen from PyCrystalField or Sunny,
   it says so. A test asserts that no file of `tests/cft/` imports
   `qespace_cef`.
3. `docs: the tests of v2 without v1` in `ARCHITECTURE.md` (test tree)
   and `DEV.md`.

**Files.** `tests/` (the writer script), `tests/data/v1_references.json`
(new), `tests/cft/*.py`, `ARCHITECTURE.md`, `DEV.md`. Not `qespace_cft/`,
`qespace_cef/`, `tests/test_*.py` (v1's own tests), `tests/reference/`.

**Tests.** pytest unchanged in count except the new tests (1797 passed,
21 xfailed on `main`), with the same results; `nox`; ruff on `tests`. The
report gives the number of comparisons moved, the file's size, and any
comparison that couldn't be frozen.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

2. **`fix(tables): sources for the ion and point-group tables`.** The
   data findings before 2.0 (Q154): the Ce³⁺ form factor from a cited
   table (P13; Sunny's coefficients are a candidate, with their source,
   and the strict `xfail` of `test_sunny_references.py` turns green), a
   source next to every value of the ion table (P14), and the point-group
   table corrected with a source (H6). Data changes computed results:
   `!` and `BREAKING CHANGE:`, with the size of each change.
3. **1.3.1: the last v1 release, with a warning and `BUGS.md`** (Q153,
   Q156). A branch `fix/v1.3.1` cut from the tag `v1.3.0`, not from
   `main`, and never merged into it: the 40 v1 changes on `main` since
   1.3.0 include 14 breaking ones (API and results), which a 1.x release
   must not bring; they reach users with 2.0. On the branch:
   - `BUGS.md`: the known bugs of 1.3.0, each with the functions it
     affects, what is wrong and how large, a workaround if there is one,
     and whether `qespace_cft` 2.0 fixes it. Its sources: the fixes on
     `main` since `v1.3.0` (`git log v1.3.0..main -- qespace_cef`,
     `CHANGELOG.md`), the audit of v1 (`git show b6c4996:AUDIT.md`) and
     `AUDIT_GPT.md`;
   - `import qespace_cef` warns once, with a `FutureWarning` (shown by
     default, unlike `DeprecationWarning`), that 1.3.x has known bugs, at
     `https://github.com/qespace/qespace_cef/blob/v1.3.1/BUGS.md`, and that
     the package moves to `qespace_cft` 2.0; a test for the warning;
   - version 1.3.1 (`uv version`) and a 1.3.1 entry in `CHANGELOG.md`.

   The maintainer tags `v1.3.1` on the branch; `main` gets a 1.3.1 entry
   in its `CHANGELOG.md` pointing to the branch.
4. **`refactor!: remove qespace_cef`.** `qespace_cef/` and v1's own tests
   (`tests/test_*.py`), `tests/reference/` where nothing of v2 uses it
   (AUDIT D7), v1's files without a use (A9), the v1 parts of
   `ARCHITECTURE.md`, `DEV.md` and `pyproject.toml` (`module-name`); v1's
   findings of AUDIT.md section 6 close with it. `qespace_cef/symbolic/`
   moves to a subpackage `qespace_cft.symbolic` (Q151), uncoupled from the
   rest: nothing of `qespace_cft` imports it, `import qespace_cft` doesn't
   load it or sympy (CLAUDE.md 5.1), and it stays experimental, as its
   README says, until it becomes an API of its own (ROADMAP.md).
5. **`docs: v2 documentation`.** `README.md` for v2 under the new name
   (D1); the Sphinx pages; the migration guide from `NAMING.md`; a 2.0
   entry in `CHANGELOG.md` that leads with the rename; the stale ADR
   references (D5) and the frame of the parameters (D4).
6. **`docs(examples): the examples against v2`.** `obs-signatures.py` from
   mock-up to the real API; the published examples rerun; the
   maintainer's older scripts with `mikibox` (`fit_cef_mock.py`,
   `CePdAl3-analysis*.py`) updated to v2 (Q152, A17), so `ruff check .`
   passes.
7. **The release.** The distribution named `qespace_cft` and the version
   2.0.0 (`uv version`) in `pyproject.toml`, `__version__` from it; `nox`
   green; then the maintainer renames the repository and tags the release
   (agents never tag).

The other open findings are not needed for 2.0; AUDIT.md marks each with
its importance (Q154).

Then **the g-tensor (C7)** and **the mean field (D3)**, each after its
draft CONV.
