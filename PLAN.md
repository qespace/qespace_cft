# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `chore/release-2.0.1` (Q188–Q192)

**Goal.** 2.0.1, a patch release: the README up to date and the
documentation and metadata changed since 2.0.0. No change to the code or
its results (`qespace_cft/` is the same as at `v2.0.0`).

**Steps.** One commit each:

1. `docs: bring the README up to date`. In `README.md`:
   - The source (Q189): the theory follows J. Jensen and A. R. Mackintosh,
     *Rare Earth Magnetism: Structures and Excitations* (Clarendon Press,
     Oxford, 1991), chapters 2 and 4, against which the conventions are
     checked (`decisions/conventions/REFERENCES.md`), with the link to the
     author's free chapters (check that https://www.fys.ku.dk/~jjensen/Book/
     opens; else the chapter-4 link of `REFERENCES.md`). Boothroyd (2020)
     stays as further reading, with its DOI.
   - Authors and licence (Q190): Michal Stekiel; `qespace_cft` descends
     from `crysfipy` by Petr Čermák, Jan Zubáč and Karel Pajskr
     (2014–2018), the history in `ACKNOWLEDGEMENTS.md`; GNU GPL version 3
     or later, linking `LICENSE`.
   - The repository (Q191): the section "Development" becomes a short
     table, one line per entry: `CHANGELOG.md`, `docs/`, `decisions/`,
     `DEV.md`, `ARCHITECTURE.md`, `AUDIT.md` with `PLAN.md` and
     `ROADMAP.md`, `CLAUDE.md` with `AGENTS.md`, `ACKNOWLEDGEMENTS.md`.
   - Installation (Q192): a release first,
     `uv add git+https://github.com/qespace/qespace_cft@v2.0.1`, then
     `@main` as the development version, then the editable checkout.
2. `chore: release 2.0.1`. `uv version 2.0.1` (it updates `uv.lock`);
   `CHANGELOG.md` gets a section 2.0.1 above 2.0.0: the README (the
   source, the authors, the install line, the repository table); the
   migration guide maps every public name of v1 (`NAMING.md` removed);
   the package metadata lists one author; the documents say what is true
   after 2.0.0; no change to the code or its results.

**Files.** `README.md`, `pyproject.toml` (version only), `uv.lock`,
`CHANGELOG.md`. Not `qespace_cft/`, the tests, `docs/`, `decisions/` or
the tracking files.

**Tests.** `uv run pytest` (1298 passed, the same IDs), the 14 doctests,
ruff, the Sphinx build with `-W`; `git diff v2.0.0 -- qespace_cft` is
empty; in a fresh environment `qespace_cft.__version__` is `2.0.1`; `uv
build` gives `qespace_cft-2.0.1` (not committed); every link in the
README opens or is a path in the repository.

Then the maintainer merges, tags `v2.0.1` and pushes; the advisor prepares
the release notes and the files from the merged `main`.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, A19.
2. **The g-tensor (C7)**, then **the mean field (D3)**, each after its
   draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
