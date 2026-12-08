# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `chore/release-2.0.0` (2.0, step 7 of 7; AUDIT section 5, items 3 and 6; CONV-0016, Q177)

**Goal.** The distribution is `qespace_cft`, version 2.0.0, ready for the
maintainer to rename the repository and tag `v2.0.0`. Nothing computed
changes. Step 6 is merged (`8e5d657`).

**Steps.** One commit each:

1. `build!: rename the distribution to qespace_cft`. `pyproject.toml`
   (`name`), `uv.lock` (`uv lock`), `qespace_cft/__init__.py` (its
   `__version__` read from `qespace_cft`, the comment that says the
   distribution is still `qespace_cef`), `tests/cft/test_init.py` (the
   version test), `docs/conf.py`, `DEV.md` (title and commands),
   `README.md` (the install lines: `qespace_cft`, the repository
   `github.com/qespace/qespace_cft`, without the line for the time before
   the release). `BREAKING CHANGE:` the distribution is installed as
   `qespace_cft`; `qespace_cef` stays at 1.3.1.
2. `chore: release 2.0.0`. `uv version 2.0.0` (it updates `uv.lock`);
   `CHANGELOG.md`: "Unreleased" becomes "2.0.0". Its entries stay; the ones
   about v1 changes on `main` after 1.3.0, which never shipped, go under a
   subheading saying so, after the entries a 1.3.1 user meets.

Before them, a third commit: `docs: CONV-0016 is accepted`. The maintainer
accepted it on 2026-12-08 (Q176), superseding CONV-0013. The README lists
CONV-0016 among the CONVs in force and no longer CONV-0013; the docstrings
and comments that call it a draft say it is accepted: `ARCHITECTURE.md`,
`qespace_cft/observables.py` (the docstring of `susceptibility`, whose
sentence on the draft goes), `tests/cft/test_observables.py`,
`tests/cft/test_pycrystalfield_references.py`, and in
`tests/crosscheck/pycrystalfield/` `AUDIT_PCF.md`, `_pcf.py`,
`test_pcf_thermal.py`. Docstrings and comments only.

Then the maintainer, in this order: renames the GitHub repository
`qespace/qespace_cef` to `qespace/qespace_cft` (GitHub redirects the old
URLs, which the 1.3.1 warning's link to `BUGS.md` relies on: no new
repository may take the old name), merges, tags `v2.0.0` on `main` and
pushes. No PyPI (Q177): a GitHub release from the tag, with release notes,
sdist and wheel prepared by the advisor from the merged `main`.

**Files.** `pyproject.toml`, `uv.lock`, `qespace_cft/__init__.py`,
`tests/cft/test_init.py`, `docs/conf.py`, `DEV.md`, `README.md`,
`CHANGELOG.md`; for CONV-0016 the files named above. Not `CLAUDE.md`, `decisions/`, the tracking files, the
folder name `packages/qespace_cef` (the maintainer's), or the frozen
references and their docstrings, which name v1 as it was.

**Risks.** A stale installed `qespace_cef` distribution in an environment
makes `importlib.metadata.version("qespace_cft")` fail or the old name
linger: test in a fresh environment.

**Tests.** `uv run pytest` (1298 passed), the 14 doctests, ruff on the
whole repository, the Sphinx build with `-W`, and `nox`, all sessions; in
a fresh environment `import qespace_cft; qespace_cft.__version__` gives
`2.0.0`, and `git grep qespace_cef` lists only history, v1 and the
frozen references.

## After 2.0

First **a cleanup of the files**, scope to be agreed with the maintainer.
Candidates: `CHANGELOG.md` (its header still says `qespace_cef`; the 2.0.0
section keeps development-time lines now false: "drafts ADR-0010 to
ADR-0013", "the draft CONV-0016", "removed at 2.0", and `sympy` moving to
the group `symbolic`, which the same section says is removed);
`AUDIT_GPT.md` (findings on v1 with links into deleted files; what is open
moves to `AUDIT.md`); the name `qespace_cef` in `CLAUDE.md`, the skills
and the title of `ARCHITECTURE.md`; merged branches and old worktrees; the
folder `packages/qespace_cef` (the maintainer's).

Then the other open findings, which 2.0 did not need; AUDIT.md marks each
with its importance (Q154).

Then **the g-tensor (C7)** and **the mean field (D3)**, each after its
draft CONV.
