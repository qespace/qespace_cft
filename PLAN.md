# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `test/nox-green` (AUDIT T4, T5)

**Goal.** `nox` green on every session, numpy 1 and 2, and running the
docstring examples of `qespace_cft` too. Two tests compare the moments of
near-degenerate Ho³⁺ levels with v1 at an absolute tolerance below the
eigenvector noise, which grows as the spread of the energies over the gap
to the nearest other level; with numpy 1.26 they fail (AUDIT T4). The
results of `qespace_cft` are not wrong and don't change in this step.

**Steps.** Branch `test/nox-green`, one commit each:

1. `test: level moments with a tolerance from the gap of the level (T4)`.
   In `tests/cft/test_ion.py`, `test_level_moments_and_degeneracies_equal_v1`
   and `..._in_a_field_equal_v1` compare the summed moment of a level with
   a tolerance that follows its conditioning: relative to gJ J, scaled by
   the spread of the energies over the gap to the nearest other level,
   with a factor stated in the test and, where it is a tolerance of ours,
   from `config` (CLAUDE.md 5.6). This is not a loosening (CLAUDE.md 6.4):
   for every level with a gap of more than 10⁻³ of the spread the tolerance
   must be no larger than today's `1e-9`, and the report shows the tests
   failing for a moment of the wrong sign. The other absolute tolerances
   of moments in `tests/cft/` (e.g. lines 573, 604 and 738 of
   `test_ion.py`) are looked at in the same way, and changed only if they
   have the same weakness; the report says which.
2. `ci: run the doctests of qespace_cft in nox (T5)`. The doctest step of
   `noxfile.py` runs `--doctest-modules qespace_cef qespace_cft
   --ignore=qespace_cef/symbolic`, as `DEV.md` already writes it.

**Files.** `tests/cft/test_ion.py`, `noxfile.py`. Not `qespace_cft/`,
`qespace_cef/` or any other test file; if something else seems needed,
stop and report.

**Tests.** `uv run pytest` (1797 passed, 21 xfailed on `main`); the whole
`nox` run (`QESPACE_NOX_ENVDIR` set to a short path), every session green,
with its numbers and the doctest counts of both packages; ruff on `tests`
and `noxfile.py`.

**The report** gives, for the two tests, the old and new tolerance of each
level and the largest deviation seen with numpy 1.26 and 2.5, and the
wrong-sign check.

## After that

1. **The rest of the grand audit** (advisor with the maintainer): NAMING.md
   and ROADMAP.md brought to v2; then the plan of the branches for 2.0
   (AUDIT.md, section 5).
2. **Release 2.0**, as that plan gives it.

Then **the g-tensor (C7):** a draft CONV on the CONV-0015 grouping and
CONV-0011's basis, returning G or the principal values and axes; then P4
and P17. Other fixes wait for a source: P14 (sources of the ion table);
P13 has a candidate in Sunny's Ce³⁺ coefficients.
