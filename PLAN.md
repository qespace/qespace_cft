# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: none

`feat/lab-units` (D2) is merged (`7243fba`), and the maintainer accepted
ADR-0015 on 2026-12-10. The next step is chosen from *Next*; the
maintainer's route is the v2.1.0 release (`DEV.md`, "Releases"), whose
branch also drops "draft" from ADR-0015 in `CHANGELOG.md` and adds
CONV-0017 to the conventions listed in `README.md`.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, D7. A20 (`pauli` and the J matrices as public
   classes) needs an ADR first.
2. **The mean field (D3)**, after its draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
