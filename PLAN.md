# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: nothing in progress

The next step is chosen with the maintainer: the documentation on GitHub
Pages (Q185, Q186), or item 1 below.

## Next

1. The documentation on GitHub Pages, branch `ci/docs-on-github-pages`:
   a workflow building `docs/` with `-W` and publishing it, after Q185
   (is the repository public?) and Q186 (the docs of `main` or of the
   latest tag).
2. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, A19.
3. **The g-tensor (C7)**, then **the mean field (D3)**, each after its
   draft CONV.
4. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
