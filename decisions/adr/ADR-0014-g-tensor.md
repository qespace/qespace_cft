---
id: ADR-0014
title: The g-tensor observable
status: accepted
date: 2026-12-09
supersedes:
superseded_by:
---

## Context

CONV-0017 defines the g-tensor of a doublet at zero field: G = g gᵀ, its
principal values and principal axes, independent of the basis inside the
doublet; levels of other sizes have none. ADR-0012 left the observable to
that convention, and ADR-0013 keeps `g_tensor` in its register as "later".
`examples/g-tensor.py` is a mock-up of it on the public API.

Four questions are left to the design: which level, what the `Ion`'s field
does, what is returned, and what happens where a level has no g-tensor.
ADR-0012 takes every observable at the `Ion`'s field, but the g-tensor
exists only at zero field.

## Options

The field:

1. Raise `ValueError` for an `Ion` with a field.
2. Use the crystal-field part of the `Ion` and ignore its field.

A level that is not a doublet, in some rows of the axis N:

1. Raise `ValueError`.
2. NaN in those rows, as a cross section the neutron cannot make
   (ADR-0012).

What is returned:

1. G alone.
2. G, the principal values and the principal axes.

## Decision

Field option 1, level option 1, return option 2.

- **`g_tensor`** in `observables` takes the `Ion` and a setting `level`
  (ADR-0011, rule 1): the position of the level among the levels of
  CONV-0015, ascending, 0 the ground level by default.
- **The field.** A field other than zero raises `ValueError`: the g-tensor
  is a property of the zero-field doublet (CONV-0017), and an input the
  function ignores would be read as used. `ion.with_field((0, 0, 0))`
  gives the zero-field `Ion`.
- **Parameters of odd rank** with values other than zero raise
  `ValueError`: they split Kramers doublets and take the doublet out of
  CONV-0017.
- **A level that is not a doublet** raises `ValueError`, naming the level,
  its number of states and, with the axis N, the first such row. A Γ8
  quartet or a singlet is a wrong question, not a missing value. A level
  out of range, or a negative one, has no states and raises the same; a
  `level` that is not an integer raises `ValueError`, as `Ion`'s `index`.
- **The result** is a named tuple `GTensor` of `G`, `principal_values` and
  `principal_axes` (ADR-0012, as `Thermodynamics`):
  - `G`, the 3×3 matrix of CONV-0017, dimensionless, in the frame of
    CONV-0004;
  - `principal_values`, ascending, `g_i ≥ 0`;
  - `principal_axes`, the unit vectors as columns, column i the axis of
    value i (as kets in CONV-0002), each with its largest component
    positive; of components equal in size within `config.rtol`, the
    first. Where two principal values are equal within the numerical
    precision of G, the axes in their plane are any orthonormal pair, and
    the docstring says so.
- **Shapes** (ADR-0011): `[N] + (3, 3)`, `[N] + (3,)` and `[N] + (3, 3)`;
  no axis M, as `g_tensor` takes no condition.
- **Logging** once per call, `DEBUG`, as the other observables
  (ADR-0009).
- **The Pauli matrices** are `pauli` in `operators`: a read-only array
  (3, 2, 2) of σ_x, σ_y, σ_z, equal to 2 J_a(½) in the basis of
  CONV-0005, beside the J matrices; the matrices of an effective spin ½,
  for the g-tensor's tests and later pseudospins (ROADMAP).

The register of ADR-0013 gains `g_tensor` (no longer "later"), `GTensor`
with `G`, `principal_values` and `principal_axes`, the argument `level`,
and `pauli` in `operators`. It also gains `IonData.name`, public in the code since 2.0 (AUDIT
A19, which proposed adding it with the next ADR that changes the register).

## Consequences

- The g-tensor of a doublet comes in one call, for every parameter set of
  an `Ion` at once; one that has a field needs `with_field` first.
- Nothing returned depends on the basis inside the level, except the
  axes inside a plane of equal principal values, which no basis fixes.
- A wider g-tensor (pseudospins above ½, ROADMAP) keeps the argument
  `level` and the result; the levels it accepts grow, by a new CONV and
  ADR.
- Tests: those of CONV-0017, plus the errors above, the shapes with and
  without the axis N, `principal_axes` against `numpy.linalg.eigh` of G
  up to the sign rule, and `pauli`'s algebra: σ_a σ_b = δ_ab + i ε_abc σ_c
  (the commutators and anticommutators), Hermitian, traceless.
