# Plan: the next implementation step

The step being worked on now, in the form of CLAUDE.md 2.3. It borrows from
[`AUDIT.md`](AUDIT.md) or comes from a discussion, follows the rules
(`CLAUDE.md` and `decisions/`), and is replaced when the step is done. It is
tracking, not a rule (ADR-0004). Ideas for later are in
[`ROADMAP.md`](ROADMAP.md).

## Now: none

`feat/g-tensor` (C7) is merged (`cb118ac`), and the maintainer accepted
CONV-0017 and ADR-0014 on 2026-12-10. The next step is chosen from *Next*.

## Next

1. The findings marked **soon** in `AUDIT.md`, as one branch: D2 (N_A, μ₀,
   μB and k_B in SI and emu, with sources; new API, so 2.1), D4 (the x/y
   setting of Table 7 in `allowed`), T3, T4, D7; `CHANGELOG.md` still calls
   CONV-0017 and ADR-0014 draft. A20 (`pauli` and the J matrices as public
   classes) needs an ADR first.
2. **The mean field (D3)**, after its draft CONV.
3. For decision: the ways of keeping helpers shared, set aside until after
   2.0 (`ROADMAP.md`, "How the work is done"; Q132).
