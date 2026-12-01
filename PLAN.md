# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: the rest of the grand audit (advisor with the maintainer; no worker branch)

**Goal.** Close the grand audit: what is still unchecked on v2, and the
tracking files brought to v2. Nothing in the package changes in this step;
what it finds goes into AUDIT.md and the plan of the branches for 2.0.

**Steps.**

1. **`nox` on v2** (AUDIT T1): every session, numpy 1 and 2, on `main`;
   the numbers into AUDIT.md section 1.
2. **NAMING.md** brought to v2: the map from v1's names to v2's as the
   accepted ADR-0013 and the code have them; the base of the migration
   guide (AUDIT.md section 5, item 4).
3. **ROADMAP.md** brought to v2: what v2 settled removed, the open
   decisions of AUDIT.md section 4 and the ideas set aside (Q132) in.
4. **The plan of the branches for 2.0**, from AUDIT.md section 5, as the
   next *Now*.

**Files.** The advisor writes only AUDIT.md, NAMING.md, ROADMAP.md and
PLAN.md, each change shown to the maintainer first.

## After that

1. **Sunny's frozen references** (AUDIT T2, P23). Sunny 0.9.2 (Julia
   1.12.4) is installed by hand in `qespace/crosscheck/sunny/`, an isolated
   Julia environment (its own depot) with a DaemonMode server the
   maintainer starts by hand; everything Julia lives there. Neither
   `qespace_cft` nor the qespace root requires Julia. A branch
   `test/crosscheck-sunny`, started on the maintainer's word once the
   server runs, would hold:
   - first, its own commit: the PyCrystalField comparisons moved into
     `tests/crosscheck/pycrystalfield/` (`_pcf.py`, the `test_pcf_*.py`,
     `write_references.py`, `AUDIT_PCF.md`), beside `sunny/`; the imports
     (`from crosscheck.pycrystalfield import _pcf`), the paths in
     `noxfile.py`, `DEV.md`, `ARCHITECTURE.md` and the docstring of
     `tests/cft/test_pycrystalfield_references.py` follow, and
     `pycrystalfield_references.json` is rewritten for its `written_by`
     field only (CLAUDE.md 6.7; the commit says so). The folder, marker and
     group keep the name `crosscheck`. The 208 crosscheck tests and the
     default suite pass unchanged;
   - `tests/crosscheck/sunny/`: Julia scripts that run only on that
     server, through `crosscheck/sunny/run.ps1`, with a `README.md` saying
     so (pytest and ruff don't read `.jl`). First the exploration: one
     isolated ion, levels, eigenstates and a single-crystal cross section
     against ours, every convention difference named; then the script
     that writes the references, run once on a freshly started server;
   - `tests/data/sunny_references.json`, written by that script; laid out
     as `pycrystalfield_references.json` (`source`, the Sunny version and
     the hash of its `Manifest.toml` in place of `commit`, `written_by`,
     `definitions`, `units`, `constants`, `cases`), each case with the ion,
     the (l, m) and values in meV, fields in T, temperatures in K, Q
     vectors in Å⁻¹ with their frame, and results named with their units;
   - `tests/cft/test_sunny_references.py`, in the default suite, without
     Julia: our results against the file, Sunny's conventions mapped and
     named in its docstring; first of all a single-crystal cross section
     with a Q direction (T2);
   - `DEV.md` (Sunny installed by hand and required by nothing; how the
     file is regenerated: only when the pin changes, CLAUDE.md 6.7) and
     `ARCHITECTURE.md` (test tree).
2. **Release 2.0**, as step 4 plans it.

Then **the g-tensor (C7):** a draft CONV on the CONV-0015 grouping and
CONV-0011's basis, returning G or the principal values and axes; then P4
and P17. Other fixes wait for a source: P14 (sources of the ion table).
