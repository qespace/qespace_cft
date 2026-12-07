# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `fix/v1.3.1` (2.0, step 3 of 7; Q153, Q156)

**Goal.** 1.3.1, the last v1 release: 1.3.0 unchanged, except that
`import qespace_cef` says it has known bugs, where they are listed, and
that the package moves to `qespace_cft` 2.0. No bug is fixed in it: the 45
v1 commits on `main` since `v1.3.0` include 14 breaking ones, which reach
users with 2.0, not in a 1.x release.

**The branch** is cut from the tag `v1.3.0`, not from `main`, and is never
merged into `main`. Its checkout holds 1.3.0's own `CLAUDE.md`; the rules
are `main`'s (`git show main:CLAUDE.md`, `main:decisions/`).

**Steps.** One commit each:

1. `docs: the known bugs of 1.3.0`. A new `BUGS.md`. Each bug: the
   functions it affects, what is wrong and how large, a workaround if
   there is one, and whether `qespace_cft` 2.0 fixes it (with the AUDIT
   ID). Sources: the fixes on `main` since the tag (`git log
   v1.3.0..main -- qespace_cef`, `main:CHANGELOG.md`), the audit of v1
   (`git show b6c4996:AUDIT.md`), `main:AUDIT_GPT.md`, and the tables
   branch (merged in `5a83b55`):
   - Ce's form factor is Ce²⁺'s (P13);
   - Nd α and the γ of Tb, Ho, Er are wrong (P14; the right values in
     `main:qespace_cft/tables.py`);
   - the point groups C2, Cs and C2h allow m = ±3, and Ci is missing (H6);
   - `qespace_cef/atoms-form-factors.txt` has Er²⁺ ⟨j₂⟩ C = 0.8679, the
     booklet 0.8579, its only difference from the booklet
     (`main:tests/data/check_ndb_form_factors.py`); a bug only if 1.3.0
     reads that file.

   Every bug is checked on 1.3.0 itself, run on the branch, not assumed
   from `main`: a bug that doesn't show at 1.3.0 is left out and
   reported. Sizes are measured, not estimated.
2. `feat: warn on import of the known bugs and the move to qespace_cft`.
   `import qespace_cef` warns once with a `FutureWarning` (shown by
   default, unlike `DeprecationWarning`): 1.3.x has known bugs, listed at
   `https://github.com/qespace/qespace_cef/blob/v1.3.1/BUGS.md`, and the
   package moves to `qespace_cft` 2.0. A test checks the warning, its
   category and the URL.
3. `chore: release 1.3.1`. `uv version 1.3.1` (it updates `uv.lock`) and a
   1.3.1 entry in `CHANGELOG.md`: the warning and `BUGS.md`.

The maintainer tags `v1.3.1` on the branch and pushes it; the URL works
from then on. Afterwards, on the maintainer's word, a one-commit branch
from `main`: `docs: 1.3.1 in the changelog`, an entry in `main`'s
`CHANGELOG.md` pointing to the tag.

**Files.** On `fix/v1.3.1`: `BUGS.md` (new), `qespace_cef/__init__.py`,
`tests/test_init.py` (new), `pyproject.toml`, `uv.lock`, `CHANGELOG.md`.
Nothing else of 1.3.0 changes. On `main` afterwards: `CHANGELOG.md` only.

**Risks.** A bug of the audits may not show at 1.3.0, or show differently
there; the report says so. A warning at import shows in every v1 user's
scripts and tests once per process, which is its purpose.

**The report** lists every bug with how it was checked at 1.3.0 and its
size, and the ones left out with the reason.

**Tests.** 1.3.0's suite (`tests/`) passes with the new test; ruff on the
changed files with `main`'s settings.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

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
