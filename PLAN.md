# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: `docs/after-2.0` (the cleanup after 2.0.0; Q179)

**Goal.** The package's documents say what is true after 2.0.0: the name
is `qespace_cft`, ADR-0009 to ADR-0013 and CONV-0016 are accepted, and v1
is gone. Docs, docstrings and comments only; nothing computed changes. The
tracking files, `CLAUDE.md` and the skills are the advisor's, cleaned
before this plan.

**Steps.** One commit, `docs: say what is true after 2.0.0`:

1. `CHANGELOG.md`. The header: `qespace_cft` continues `qespace_cef` and,
   before it, `crysfipy`. In the 2.0.0 section, the lines written during
   development and now false say the released state: "(drafts ADR-0011
   and ADR-0012)", "(drafts ADR-0010 to ADR-0013)", "follows the drafts
   ADR-0010 to ADR-0013 (v2 unreleased)", "as a trial of the draft
   ADR-0009", "as the draft CONV-0016 defines it", "`qespace_cef` is
   unchanged; it is removed at 2.0", "v1 keeps its sign until 2.0", and
   "`sympy` moves to the dependency group `symbolic`" (the group went with
   v1, as the first entries say); the blank line inside the list goes. No
   entry is deleted and no number changes. The section "v1 on `main` after
   1.3.0, never released" and the 1.3.1 section stay as they are, their
   URLs included (1.3.1 ships them).
2. `ARCHITECTURE.md`. The title names `qespace_cft`; "(ADR-0010 and
   ADR-0013 accepted; the drafts ADR-0011 and ADR-0012 tried by the
   observables)" says all are accepted; the row of `_logging.py` cites
   ADR-0009, not a draft on trial.
3. `tests/cft/test_init.py`: the docstring of
   `test_no_import_of_qespace_cef`, v1 "goes at 2.0", says it was removed
   at 2.0. `tests/cft/test_logging.py`: the module docstring cites ADR-0009,
   not a draft on trial.

**Files.** `CHANGELOG.md`, `ARCHITECTURE.md`, `tests/cft/test_init.py`,
`tests/cft/test_logging.py`. Not `decisions/` (ADR-0008 and CONV-0015 name
`AUDIT_GPT.md` as history; it is at `v2.0.0`), the tracking files,
`CLAUDE.md`, the frozen references and their docstrings, which name v1 as
it was.

**Tests.** `uv run pytest` (1298 passed, the same test IDs), the 14
doctests, ruff on the whole repository, the Sphinx build with `-W`; `git
grep -n -i -E "drafts? (ADR-00(09|1[0-3])|CONV-0016)|until 2\.0|goes at
2\.0|v2 unreleased"` outside `decisions/` and `PLAN.md` lists nothing
(today it finds 12 lines in the four files); the phrases that wrap a line
(the draft CONV-0016, removed at 2.0, `sympy`) are checked by reading.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, A19.
2. **The g-tensor (C7)**, then **the mean field (D3)**, each after its
   draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
