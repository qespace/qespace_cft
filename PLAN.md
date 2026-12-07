# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `fix/tables-and-sources` (2.0, step 2 of 7; AUDIT P13, P14, H6)

**Goal.** Every value in `qespace_cft`'s tables has its source next to it,
and the two known errors are corrected from a cited source: the Ce form
factor (P13) and the point-group table (H6). Values are never invented: a
value whose source can't be found is reported as missing, and a value that
disagrees with its source is reported, not silently changed (CLAUDE.md
3.2). The step 1 branch is merged (`befb44f`): the tests compare with v1
frozen, so where v2 now departs from v1 on purpose, that test says so.

**Steps.** Branch `fix/tables-and-sources`, one commit each:

1. `docs(tables): sources of the ion table (P14)`. Next to the values of
   `tables._IONS`: J and gJ (Hund's rules, the Landé formula), the Stevens
   factors α, β, γ (Stevens 1952, Hutchings 1964, or the source the
   values agree with), and the form-factor coefficients of ⟨j₀⟩ and ⟨j₂⟩
   from the transcribed references in `tests/data/` (merged in
   `567ae98`): `itc_form_factors.json` (International Tables for
   Crystallography (2006), Vol. C, section 4.4.5, P. J. Brown) for the
   trivalent ions it prints, `ndb_form_factors.json` (Brown's Neutron Data
   Booklet, section 2.5) for Pr³⁺, which ITC lacks. Where the two
   disagree, ITC is the reference, except ten sign cells of ⟨j₄⟩ and ⟨j₆⟩
   where the booklet is (the maintainer, 2026-12-07; the files' notes say
   which and why); for the ⟨j₀⟩ and ⟨j₂⟩ of the ten ions they agree. A test checks `_IONS` against these files, so
   the citation is checked, not only written. Each other value is checked
   against its source: the report lists every one that disagrees beyond
   the source's printed digits; nothing changes in this commit. A test
   that γ, β, α carry the signs and orders of magnitude of their source
   is optional.
2. `fix(tables)!: the form factor of Ce³⁺ (P13)`. Neither ITC nor the
   booklet prints Ce³⁺ (only Ce²⁺, which `_IONS` holds today). Decided
   (Q159, 2026-12-07): Ce³⁺ from Lisher & Forsyth, Acta Cryst. A 27,
   545 (1971), doi:10.1107/S0567739471001219, the coefficients Sunny uses
   too. Their fit has two Gaussians and a constant, A e^(−a s²) +
   B e^(−b s²) + C for ⟨j₀⟩ and the same times s² for ⟨j₂⟩; in our
   three-term form A, a, B, b are theirs, C = 0 and c = 0, and our D is
   their C (the maintainer, 2026-12-07), and the docstring says so. Their
   ⟨j₀⟩ is in their Table 1, p. 545 (the page image is in `tmp/`); their
   ⟨j₂⟩ table is on a later page, needed from the maintainer as well
   (OPEN: a page image of it, under `tmp/`). The strict `xfail` of
   `tests/cft/test_sunny_references.py` turns into a passing test. The
   comparisons with v1 that involve Ce's form factor (in `test_ion_data.py`,
   `test_tables.py`, and the cross sections of `test_observables.py`, if
   any use Ce at Q > 0) become explicit, documented differences from v1
   with the size of each change, not loosened tolerances. `BREAKING
   CHANGE:` with the change of F² over the Q range of the tables.
3. `fix(tables)!: the point-group table (H6)`. C2 doesn't allow m = ±3,
   and Ci is added, both from a cited table of allowed parameters per
   point group (e.g. Walter 1984, or another published source with DOI).
   The rest of `_ALLOWED` is checked against the same source; every other
   difference is reported, not changed. Tests: the allowed (l, m) of C2
   and Ci against the source, and a sample of other groups.
   `BREAKING CHANGE:` for what `allowed` returns.
4. `docs: the tables and their sources`. `ARCHITECTURE.md`, `CHANGELOG.md`,
   and the docstrings of `IonData` and `allowed` where they cite P13, P14
   or H6.

**Files.** `qespace_cft/tables.py`, `qespace_cft/ion_data.py` and
`qespace_cft/parameters.py` (docstrings only), `tests/cft/test_tables.py`,
`tests/cft/test_ion_data.py`, `tests/cft/test_parameters.py`,
`tests/cft/test_sunny_references.py`, `tests/cft/test_observables.py`
(only the Ce comparisons with v1), `ARCHITECTURE.md`, `CHANGELOG.md`. Not
`qespace_cef/` (v1 keeps its table; 1.3.1's `BUGS.md` will name P13), the
frozen data in `tests/data/`, or `tests/reference/`.

**Risks.** A source may be missing for some value, or two sources may
disagree; the report says so and the maintainer decides. Changing Ce's
form factor changes Ce cross sections by up to 3 % at 2.9 Å⁻¹.

**The report** gives each source with its DOI, every value that disagrees
with its source, the size of each changed result, and which comparisons
with v1 now differ on purpose.

**Tests.** pytest (1798 passed, 21 xfailed on `main`; one xfail fewer
after step 2), `nox`, ruff.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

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
