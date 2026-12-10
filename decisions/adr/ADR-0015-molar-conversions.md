---
id: ADR-0015
title: Molar conversions in constants
status: accepted
date: 2026-12-10
supersedes:
superseded_by:
---

## Context

Every observable is per ion, in the units of CONV-0003: χ in μB/T, the
moment in μB, the heat capacity and the entropy in k_B. Measurements are
molar, in SI or CGS units, so every example that compares with them
carries CODATA values of its own (AUDIT D2: NdRhIn5, NdPd5Al2, ErB2).
`constants` keeps its SI values private and its public names in the
package's units (ADR-0013, rule 9: a physical constant named after itself,
a unit conversion after its units).

## Options

1. Floats in `constants`, each named after its units, as `invcm2meV`:
   a result times one number is in lab units.
2. Functions, e.g. a molar susceptibility with a keyword for the unit
   system.
3. The SI values made public (μB in J/T, k_B in J/K, μ0), the conversion
   left to the user.

## Decision

Option 1. `constants` gains, per mole of magnetic ions (CONV-0003's "per
ion"):

- `N_A`, the Avogadro constant in mol⁻¹, and `R`, the molar gas constant
  N_A k_B in J/(mol K): the heat capacity and the entropy in k_B per ion,
  times `R`, are in J/(mol K);
- `muBT2emumol`: χ in μB/T per ion to emu/mol (CGS, cm³/mol),
  N_A μB / (10⁴ G/T) with μB in erg/G;
- `muBT2m3mol`: χ in μB/T per ion to m³/mol (SI), μ0 N_A μB;
- `muB2emumol` and `muB2Am2mol`: the moment in μB per ion to emu/mol and
  to A m²/mol, N_A μB in erg/G and in J/T.

The values are CODATA 2022, as the module's others; μ0 is its measured
value and stays private with the SI values. The SI and CGS χ factors then
differ by 4π × 10⁻⁶ only to 1.3 × 10⁻¹⁰, and the docstring of
`muBT2emumol` says so.

The register of ADR-0013 gains these six names under `constants`.

## Consequences

- A comparison with molar data needs one multiplication and no constants
  in the script; the examples drop their own.
- Per mole of magnetic ions, not per formula unit: a compound with two
  magnetic ions per formula unit multiplies by 2 itself.
- Not covered: the volume susceptibility and the demagnetisation factor,
  which need the volume per ion, a property of the crystal.
- Tests: each value against CODATA 2022 written in the test, the two χ
  factors against each other, and the Curie law of a free ion through
  `susceptibility` and `muBT2emumol`.
