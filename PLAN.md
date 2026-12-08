# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `refactor/remove-qespace-cef` (2.0, step 4 of 7; Q151, A5, A9, D7)

**Goal.** v1 leaves `main`: the package `qespace_cef/`, its tests, its
documentation pages and the configuration that names it. Nothing of
`qespace_cft` changes: its tests stay the same tests with the same results.
1.3.1 keeps v1 for its users, at the tag `v1.3.1` (merged `2933cdb`).
The distribution keeps the name `qespace_cef` until the release (step 7),
so `importlib.metadata.version("qespace_cef")` stays as it is.

**Steps.** One commit each:

1. `refactor: move the symbolic scripts to qespace_cft/symbolic` (Q151,
   A5). `git mv qespace_cef/symbolic qespace_cft/symbolic`, with its own
   `cefmatrices.py`; the scripts are not changed. No `__init__.py`: nothing
   of `qespace_cft` imports it and `import qespace_cft` loads neither it
   nor sympy (CLAUDE.md 5.1; a test checks both). Its `README.md` says
   so, and that it is experimental. In `pyproject.toml` the comment of the
   group `symbolic` and ruff's `extend-exclude`; in `noxfile.py` the
   doctests' `--ignore`.
2. `refactor!: remove qespace_cef`. Deleted:
   - `qespace_cef/` (with `atoms-form-factors.txt` and
     `thermodynamics-magnetism.png`, A9);
   - v1's tests: `tests/test_cefion.py`, `test_cefmatrices.py`,
     `test_cefpars.py`, `test_constants.py`, `test_ion.py`,
     `test_observables.py`, `test_performance.py`;
   - `tests/write_v1_references.py` (Q164): the frozen file stays, and
     `tests/cft/_v1_frozen.py` names the commit before this one where the
     writer can be read and run;
   - `tests/reference/old_stevens.py` and `pycrystalfield.py`, used only by
     v1's tests (D7); `tests/reference/mcphase.py` stays
     (`tests/cft/test_operators.py`);
   - the four v1 pages of `docs/source/` and their lines in
     `docs/index.rst` (Q166); the v2 pages come with step 5.

   Changed: `pyproject.toml` (`module-name = ["qespace_cft"]`, the
   per-file ignore of `qespace_cef/__init__.py`; the perf marker if
   nothing else uses it), `noxfile.py` (doctests of `qespace_cft` only),
   `tests/data/check_itc_form_factors.py` and `check_ndb_form_factors.py`
   without their comparison with v1's file (Q165; its result, one
   difference, Er²⁺ ⟨j₂⟩ C, stays in their docstrings), the docstrings of
   `qespace_cft/__init__.py` and `tests/cft/_v1_frozen.py` that speak of
   v1 as present, and the sentence on `tests/reference/` in
   `tests/crosscheck/pycrystalfield/AUDIT_PCF.md`. `BREAKING CHANGE:`
   `import qespace_cef` fails; v1 is 1.3.1, at the tag.
3. `docs: v2 only in ARCHITECTURE.md, DEV.md and CHANGELOG.md`. The v1
   parts of `ARCHITECTURE.md` (module map, test tree, Operators) and
   `DEV.md` go; an "Unreleased" entry in `CHANGELOG.md` says that
   `qespace_cef` is removed, where v1 lives (`v1.3.1`), and where the
   symbolic scripts went. `README.md` waits for step 5 (D1).

**Files.** `qespace_cef/` (deleted), `qespace_cft/symbolic/` (moved in),
`qespace_cft/__init__.py` (docstring), `tests/test_*.py` of v1 and
`tests/write_v1_references.py` (deleted), `tests/reference/old_stevens.py`
and `pycrystalfield.py` (deleted), `tests/cft/_v1_frozen.py` (docstring),
`tests/cft/test_init.py` (the test of step 1),
`tests/data/check_itc_form_factors.py`, `check_ndb_form_factors.py`,
`tests/crosscheck/pycrystalfield/AUDIT_PCF.md`, `docs/index.rst`,
`docs/source/` (deleted), `pyproject.toml`, `noxfile.py`, `uv.lock` (only
if `uv lock` changes it), `ARCHITECTURE.md`, `DEV.md`, `CHANGELOG.md`. Not
`tests/data/*.json`, `examples/` (step 6), `README.md` (step 5).

**Risks.** A v2 file that still reads a v1 file shows only when v1 is
gone: run the suite, the doctests and both check scripts after step 2.
`uv_build` packs `qespace_cft/symbolic/` into the wheel with the rest;
that is intended (Q167).

**The report** compares the node IDs of `tests/cft` and
`tests/crosscheck` before and after: the same set, the same outcome.

**Tests.** On `main` at `2933cdb`: 1909 passed, 19 xfailed, of which v1's
tests are 611 passed and 19 xfailed, `tests/cft` 1298 passed. After step
2: 1298 passed, 0 xfailed, and 14 doctests (v1's 7 go); the crosscheck
session unchanged (208 passed); ruff on the whole repository except
`examples/`; `nox`.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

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
