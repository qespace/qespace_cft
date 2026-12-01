# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `test/crosscheck-sunny` (AUDIT T2, P23)

**Goal.** Check `qespace_cft` against Sunny, an independent code that
computes single-crystal neutron intensities with a Q direction, which
PyCrystalField doesn't (AUDIT T2). Sunny 0.9.2 (Julia 1.12.4) is installed
by hand in `qespace/crosscheck/sunny/`, an isolated Julia environment (its
own depot), with a DaemonMode server the maintainer starts by hand; its
`README.md` says how. Everything Julia lives there; neither `qespace_cft`
nor the qespace root requires Julia. The package keeps the Julia scripts
that run on the server, and a frozen copy of their results that its
default suite checks. Where the two codes differ, the difference is named
and explained, never tuned away; `qespace_cft` itself doesn't change.

**Before it starts.** The maintainer has started the server (`serve.jl`)
and given the word.

**Steps.** Branch `test/crosscheck-sunny`, one commit each:

1. `refactor(tests): PyCrystalField comparisons into
   tests/crosscheck/pycrystalfield`. `_pcf.py`, the `test_pcf_*.py`,
   `write_references.py` and `AUDIT_PCF.md` move, beside the coming
   `sunny/`; the imports (`from crosscheck.pycrystalfield import _pcf`),
   the paths in `noxfile.py`, `DEV.md`, `ARCHITECTURE.md` and the docstring
   of `tests/cft/test_pycrystalfield_references.py` follow;
   `pycrystalfield_references.json` is rewritten for its `written_by`
   field only (CLAUDE.md 6.7; the commit says so). The folder, marker and
   group keep the name `crosscheck`. The 208 crosscheck tests and the
   default suite pass unchanged.
2. `test(crosscheck): Sunny on one isolated ion`. `tests/crosscheck/sunny/`
   with a `README.md` (these scripts run only on the server of
   `crosscheck/sunny/`, through its `run.ps1`; pytest and ruff don't read
   `.jl`) and the exploration scripts, each following the clean-slate rules
   of the root's `README.md`. First the clean-slate check of that README.
   Then one isolated ion (Ce³⁺ with B₂⁰ alone, then a low-symmetry set with
   a sine-type parameter, then a field): levels, eigenstates and the
   single-crystal cross section at Q directions, against `qespace_cft`.
   Every convention difference (Stevens normalisation and sine type, basis
   order, Zeeman sign, intensity factors and units, the frame of Q) named
   in an `AUDIT_SUNNY.md` beside `AUDIT_PCF.md`. If Sunny can't treat one
   isolated ion, stop here and report.
3. `test: frozen references from Sunny`. A script in
   `tests/crosscheck/sunny/` that writes `tests/data/sunny_references.json`,
   run once with `run.ps1 -Cold`; laid out as
   `pycrystalfield_references.json` (`source`, the Sunny version and the
   hash of its `Manifest.toml` in place of `commit`, `written_by`,
   `definitions`, `units`, `constants`, `cases`), each case with the ion,
   the (l, m) and values in meV, fields in T, temperatures in K, Q vectors
   in Å⁻¹ with their frame, and results named with their units; below
   200 kB. And `tests/cft/test_sunny_references.py`, in the default suite,
   without Julia: our results against the file, Sunny's conventions mapped
   and named in its docstring, first of all the single-crystal cross
   section (T2).
4. `docs: describe the Sunny crosscheck`. `DEV.md` (Sunny installed by hand
   at the qespace root, required by nothing; how the file is regenerated:
   only when the pin changes, CLAUDE.md 6.7) and `ARCHITECTURE.md` (test
   tree).

**Files.** `tests/crosscheck/` (moves and `sunny/`), `tests/data/`
(`pycrystalfield_references.json` for one field, `sunny_references.json`
new), `tests/cft/test_pycrystalfield_references.py` (docstring),
`tests/cft/test_sunny_references.py` (new), `noxfile.py`, `DEV.md`,
`ARCHITECTURE.md`. Not `qespace_cft/`, `qespace_cef/`, `pyproject.toml`,
`uv.lock`, nor anything in `qespace/crosscheck/sunny/`: if the environment
or the server needs a change, stop and ask. A difference that looks like a
bug of `qespace_cft` becomes a strict `xfail` with the numbers.

**Risks.** Sunny models coupled spins; whether its intensities reduce to
one isolated ion (no exchange, SU(N) mode with a single-ion anisotropy) is
the first thing to find out. Its conventions may differ from ours in each
place listed in step 2; none is decided in a test (CLAUDE.md 3.1). If the
server isn't running, `run.ps1` fails at once: ask the maintainer to start
it, don't work around it.

**The report** gives, per quantity, the largest deviation and its
tolerance, every convention difference found, whether the single-crystal
cross section agrees (P23), the size of the data file, and findings as
proposals.

**Tests.** pytest (1777 passed, 20 xfailed on `main`, plus the new test),
the crosscheck tests with the group, ruff on `tests`.

## After that

1. **The rest of the grand audit:** `nox` on v2 (AUDIT T1); NAMING.md and
   ROADMAP.md brought to v2; then the plan of the branches for 2.0.
2. **Release 2.0:** AUDIT.md, section 5.

Then **the g-tensor (C7):** a draft CONV on the CONV-0015 grouping and
CONV-0011's basis, returning G or the principal values and axes; then P4
and P17. Other fixes wait for a source: P14 (sources of the ion table).
