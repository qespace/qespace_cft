# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `docs/v2` (2.0, step 5 of 7; D1, D4, D5; Q171 to Q173)

**Goal.** A user of 2.0 finds `qespace_cft` described for what it is: the
README, the Sphinx pages, a migration guide for v1 scripts, and docstrings
that cite the decisions in force. v1 left `main` with step 4
(`fd04a41`). No computed result changes; the code changes only in
docstrings.

**Steps.** One commit each:

1. `docs: cite the current decisions and the frame of the parameters (D5,
   D4)`. The docstrings and comments citing superseded ADRs point to their
   successors: `ion.py` (`eigenvectors`, ADR-0007 → ADR-0011),
   `ion_data.py` and `tests/cft/test_ion_data.py` (ADR-0008 → ADR-0012).
   The docstrings of `CrystalFieldParameters` and `allowed` say what
   CONV-0004 fixes about the frame of the parameters, z and the axes in
   the plane; where CONV-0004 leaves something open, they say so rather
   than choose (CLAUDE.md 3.1).
2. `docs: the Sphinx pages of qespace_cft`. `docs/conf.py`: project
   `qespace_cft`, its release read from the distribution, still named
   `qespace_cef` until step 7. `docs/index.rst` and one page under
   `docs/source/` for each part of the public API (`__all__`): `IonData`,
   `CrystalFieldParameters` with `parameters`, `Ion`, `StevensOperators`
   with `operators`, the observables, `constants` and `config`, built
   with autodoc from the docstrings, which are not copied (Q173: a
   reference, not a tutorial; the README's quick start is the guide for
   2.0).
3. `docs: the migration guide from v1`. `docs/source/migration.rst`,
   written for users from `NAMING.md` (Q172): what a v1 script meets
   first, the map of names, and v1's README quick start next to its v2
   form. `NAMING.md` stays as the advisor's complete map.
4. `docs: README and CHANGELOG for qespace_cft 2.0`. `README.md` for v2
   (D1): the title `qespace_cft`, `import qespace_cft as cft`, a quick
   start, what the package holds, its conventions (the CONVs by ID), and
   links to the pages and the migration guide. Until the release the
   distribution is still `qespace_cef`, installed from this repository;
   one line says so (Q171). `CHANGELOG.md`: "Unreleased" leads with the
   rename and points to the migration guide; the version itself changes
   at step 7. The stale comment on `--import-mode=importlib` in
   `pyproject.toml` goes.

**Files.** `qespace_cft/ion.py`, `ion_data.py`, `parameters.py`
(docstrings only), `tests/cft/test_ion_data.py` (comments and docstrings
only), `docs/conf.py`, `docs/index.rst`, `docs/source/` (new pages),
`README.md`, `CHANGELOG.md`, `pyproject.toml` (the comment only),
`ARCHITECTURE.md` and `DEV.md` if they describe the docs. Not
`NAMING.md`, `examples/` (step 6), `decisions/`.

**Risks.** CONV-0004 may leave the axes in the plane open; then the
docstrings say that, and the report says it, and nothing is chosen. Code
in the README or the guide that doesn't run: each snippet is run.

**The report** lists every snippet of the README and the migration guide
with the result of running it, and the Sphinx warnings.

**Tests.** pytest unchanged (1298 passed, the same node IDs); the 14
doctests; ruff on the repository but `examples/`; `sphinx-build -W` (no
warnings) through `docs/build.py` or directly; every code block of
`README.md` and `migration.rst` run in a scratch script.

## After that: the rest of 2.0

Each a branch of its own, in this order; the maintainer's decisions of
2026-12-06 (Q151 to Q154) are folded in.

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
