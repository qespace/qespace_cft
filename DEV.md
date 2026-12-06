# Developing qespace_cef

Commands for working on the package. The rules for agents are in
[`CLAUDE.md`](CLAUDE.md) and the decisions in [`decisions/`](decisions/)
(ADRs and CONVs); the code is described in
[`ARCHITECTURE.md`](ARCHITECTURE.md); the open problems are in
[`AUDIT.md`](AUDIT.md), the next step in [`PLAN.md`](PLAN.md) and feature
ideas in [`ROADMAP.md`](ROADMAP.md). Everything goes through `uv`; `python`
is not expected on the PATH.

## Environment

```bash
uv sync                      # the package and the dev group into .venv
uv sync --group symbolic     # also sympy, for qespace_cef/symbolic
uv sync --group crosscheck   # also PyCrystalField (pinned) and PyYAML, for tests/crosscheck
```

Dependencies: `numpy>=1.26` at run time; the groups `dev` (pytest, ruff, nox,
sphinx, furo) and `symbolic` (sympy) are for development only. After
changing them, run `uv lock`; `uv.lock` is tracked. Ask the maintainer before
adding a dependency (CLAUDE.md 4.2).

To try something without touching `.venv`:

```bash
uv run --no-project --isolated --with-editable . --with pytest pytest
```

## Checks

```bash
uv run pytest                     # tests; perf stubs and known problems excluded
uv run pytest -m perf -s          # the performance stubs, with timings
uv run pytest --doctest-modules qespace_cef qespace_cft --ignore=qespace_cef/symbolic
uv run ruff check .
uv run ruff format --check .      # `uv run ruff format .` to apply
uv run nox                        # before a release: numpy x Python matrix and crosscheck
```

### Against v1, frozen

The tests of `qespace_cft` (`tests/cft/`) compare with v1's results frozen
in `tests/data/v1_references.json`: v1 at commit 8d671d1 (its version string 1.3.0; 45 commits to `qespace_cef/` after the release v1.3.0, 14 of them breaking), not
the released 1.3.0. They are read through `tests/cft/_v1_frozen.py`;
none imports `qespace_cef` (a test asserts it). The file is written while v1
still exists, and only when v1 or the cases of those tests change
(CLAUDE.md 6.7):

```bash
uv run python tests/write_v1_references.py
```

It runs the tests of `tests/cft` with a recorder that computes every value
with v1, so the file holds exactly what they ask; they must pass, or nothing
is written. Written twice, the file is bit-identical. After v1 is removed it
can't be written again: a new comparison with v1 then needs another reference.

### Against PyCrystalField

`tests/crosscheck/` compares `qespace_cft` with PyCrystalField, pinned in
`pyproject.toml` (the dependency group `crosscheck`); every difference of
conventions is named in `tests/crosscheck/pycrystalfield/_pcf.py`. The tests have the
marker `crosscheck` and are deselected by default; without the group they
are skipped. They take about 10 s.

```bash
uv run --group crosscheck pytest -m crosscheck   # the live comparisons
uv run nox -s crosscheck                         # the same in a fresh environment
```

Run them in the checks of a branch that touches the Hamiltonian or the
observables, in the review of such a branch, and before a release. The
default suite checks `qespace_cft` against `tests/data/pycrystalfield_references.json`
without PyCrystalField. That file is written by
`uv run --group crosscheck python tests/crosscheck/pycrystalfield/write_references.py` and
regenerated only when the pin of PyCrystalField changes (CLAUDE.md 6.7).

### Against Sunny

Sunny, a Julia package, checks the single-crystal cross section, which
PyCrystalField doesn't compute. It is installed by hand at the qespace root,
in `crosscheck/sunny/` (Sunny 0.9.2, Julia 1.12.4, a server started by hand;
its `README.md` says how). **Nothing in the package requires Julia or
Sunny**: the default suite checks `qespace_cft` against
`tests/data/sunny_references.json` (`tests/cft/test_sunny_references.py`).

The scripts are in `tests/crosscheck/sunny/` and run only through the two
wrappers there, from the package's folder:

```bat
cmd /c <qespace>\crosscheck\sunny\run.cmd tests\crosscheck\sunny\isolated_ion.jl
cmd /c <qespace>\crosscheck\sunny\run-cold.cmd tests\crosscheck\sunny\write_references.jl
```

`run.cmd` uses the server (about a second); `run-cold.cmd` a fresh process
(minutes for these scripts), for every run whose numbers count. The data
file is written by `write_references.jl`, cold, and regenerated only when
Sunny's environment (`Manifest.toml`, whose hash the file holds) changes
(CLAUDE.md 6.7). The conventions are in `tests/crosscheck/sunny/AUDIT_SUNNY.md`.

`uv run pytest` reports the known problems from `AUDIT.md` as `xfailed`.
They are strict: a fixed problem shows as a failure (XPASS) until its
marker is removed.

### numpy and Python matrix

`noxfile.py` runs the tests and the doctests in fresh uv environments:

| Python | numpy |
|---|---|
| 3.12 | 1.26.0 (the floor in `pyproject.toml`), 2.0.2 (the first numpy 2), newest |
| 3.13 | newest |
| 3.14 | newest |

```bash
uv run nox -l                                  # list the sessions
uv run nox -s "tests(3.12-numpy-1.26.0)"      # one session
```

The environments go to `.nox/`. If numpy fails to load its DLLs because the
path is too long, point them to a short folder:
`QESPACE_NOX_ENVDIR=C:/tmp/nox uv run nox`. The interpreters come from
`uv python list`. When the floor changes, change the matrix with it.

## Documentation

```bash
uv run python docs/build.py       # Sphinx, into docs/_build/html
```

## Releases

The version is set in `pyproject.toml` only, and `__version__` reads it from
the package metadata. As done for 1.3.0:

1. On a branch: `uv version --bump minor` (or `patch`, `major`), and the
   `Unreleased` section of `CHANGELOG.md` renamed to the new version.
2. After the maintainer's review, merged into `main`.
3. The maintainer tags `main` as `vX.Y.Z` and pushes `main` and the tag.
