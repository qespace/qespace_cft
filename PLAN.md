# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `docs/examples-v2` (2.0, step 6 of 7; Q152, Q174, Q175, A17)

**Goal.** Every script in `examples/` runs against `qespace_cft` on `main`,
its `Status:` line is true, and `ruff check .` and `ruff format --check .`
pass on the whole repository (A17). The published examples are rerun, and
every result that changed since they were written is reported with its
size; the Ce³⁺ form factor (P13, `5a83b55`) is the one change expected.

**Steps.** One commit each:

1. `docs(examples): remove the mikibox analysis of CePdAl3` (Q174).
   `examples/CePdAl3/CePdAl3-analysis.py` and `CePdAl3-analysis-MC.py`,
   the maintainer's original analysis with `mikibox`, `scipy` and a fixed
   local path, are deleted: `CePdAl3.py` reproduces it with `qespace_cft`.
   They stay in the history; the maintainer keeps a copy outside the
   repository. The figures of `examples/CePdAl3/` stay.
2. `docs(examples): the fitting sketch against v2` (Q175, M7). The mock of
   the v2 API in `examples/fit_cef_mock.py` goes; the model is built on
   `CrystalFieldParameters.with_values` and parameter sets as rows
   (ADR-0010, ADR-0011), as `ROADMAP.md` (Fitting) sketches it. `lmfit`
   stays outside the project, run with `uv run --with lmfit` (no new
   dependency). The file becomes `examples/fit_cef.py`, `Status: runs`,
   with its data marked `# approx` where made up.
3. `docs(examples): obs-signatures.py against the real API`. The mocked
   observables become the real ones; the script prints the shapes
   `[N] + [M] + core` it shows today, now computed. `Status: runs`.
4. `docs(examples): rerun the published examples`. `LiHoF4.py`,
   `NdPd5Al2.py`, `NdRhIn5.py` and `CePdAl3.py` run against `main`; a
   figure is regenerated only where its content changed, and the commit
   body and the report give each change with its size. The `Status:`
   lines stay true; what they say is still partial stays partial.
5. `style(examples): format with ruff`, only if a file is left
   unformatted after the steps above (CLAUDE.md 5.3).

**Files.** `examples/` only: `CePdAl3/CePdAl3-analysis.py` and
`CePdAl3-analysis-MC.py` (deleted), `fit_cef_mock.py` → `fit_cef.py`,
`obs-signatures.py`, `LiHoF4/`, `NdPd5Al2/`, `NdRhIn5/`, `CePdAl3/` (the
scripts and their `-qespace_cft.png` figures). Not `qespace_cft/`,
`tests/`, `pyproject.toml`; `ROADMAP.md` and `AUDIT.md`, which cite
`fit_cef_mock.py`, are the advisor's, after the merge.

**Risks.** An example may lean on a v2 name that changed after it was
written: fix the example, never the package. A result of a published
example that moved by more than the form factor explains is reported, not
adjusted. AUDIT's CePdAl3 numbers (the powder ratio 1.407, P23, P24) may
move with the Ce³⁺ form factor: report the new ones.

**The report** gives each script with its run time and `Status:`, every
changed result or figure with its size, and the ruff numbers.

**Tests.** `uv run pytest` unchanged (1298 passed); `ruff check .` and
`ruff format --check .` on the whole repository, `examples/` included;
each script of `examples/` run.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

7. **The release.** The distribution named `qespace_cft` and the version
   2.0.0 (`uv version`) in `pyproject.toml`, `__version__` from it; `nox`
   green; then the maintainer renames the repository and tags the release
   (agents never tag).

The other open findings are not needed for 2.0; AUDIT.md marks each with
its importance (Q154).

Then **the g-tensor (C7)** and **the mean field (D3)**, each after its
draft CONV.
