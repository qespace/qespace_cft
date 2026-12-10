---
id: CONV-0017
title: The g-tensor of a doublet
status: accepted
owner: qespace_cef
supersedes:
superseded_by:
---

## Statement

A g-tensor belongs to a doublet: a level of two states (CONV-0015) of the
crystal-field Hamiltonian at zero field. With P the projector onto the
doublet, σ_β the Pauli matrices in an orthonormal basis of it and the
effective spin S̃ = σ/2, the Zeeman term of CONV-0006 inside the doublet is

    P H_Z P = gJ μB B·(P J P) = μB Σ_αβ B_α g_αβ S̃_β,
    g_αβ = gJ Tr(P J_α σ_β),

α a component of the field in the frame of CONV-0004, β one of S̃; g is
dimensionless. `Tr(P J_α) = 0`, so P J P has no part proportional to the
identity.

g depends on the basis of the doublet; the g-tensor is given by the
basis-invariant

    G = g gᵀ,   G_αβ = 2 gJ² Tr(P J_α P J_β),

the second form needing no basis of the doublet: its principal values `g_i = √λ_i ≥ 0`, λ_i the
eigenvalues of G, and its principal axes, the eigenvectors of G in the frame
of CONV-0004. The sign of det g is not defined here.

The doublet is a Kramers doublet (half-integer J, no parameter of odd rank)
or a doublet of an integer-J ion. A level of one, three or four states has
no g-tensor here, nor have two levels split above the tolerance of
CONV-0015 (a quasi-doublet).

## Rationale

This is first-order degenerate perturbation theory in the field: inside the
doublet the Zeeman term is a 2×2 Hermitian matrix linear in B, written as a
spin ½ in a field. Two results follow, and fix G without a basis:

- the doublet splits by `ΔE = μB √(Bᵀ G B)` to first order in B; the next
  order is the third for a Kramers doublet and the second for a
  non-Kramers one (the Ising doublet of Pr³⁺ below: 5·10⁻⁹ meV at 1 mT
  perpendicular to its axis, against 0, `feat/g-tensor`);
- while only the doublet is populated, its Curie susceptibility is
  `χ_αβ = μB G_αβ / (4 k_B T)` in μB/T (CONV-0003, CONV-0016), the van Vleck
  part aside.

Another basis of the doublet, `U ∈ U(2)`, turns σ by a proper rotation R:
`g → g Rᵀ`, and G is unchanged. With `P J_α P = Σ_γ A_αγ σ_γ` and
`Tr(σ_γ σ_δ) = 2 δ_γδ`, `Tr(P J_α P J_β) = 2 (A Aᵀ)_αβ`, and `g = 2 gJ A`
gives the trace form of G. v1 returned the g of whatever basis the
eigensolver gave, and took `abs()` of its elements, so in a general basis
even its G was wrong (AUDIT P4, P17). CONV-0015 already names the g-tensor
as a quantity that must not depend on the basis inside a level.

The sign of det g is unchanged by any U(2) and is measurable, with
circularly polarised resonance. It is left out: under the other
convention of CONV-0006 (moment parallel to J), g → −g and det g changes
sign, and fixing it needs a convention for the handedness of S̃. G is the
same in both conventions, so a code of either convention (McPhase, Jensen and
Mackintosh, PyCrystalField) can be compared through G directly.

`Tr(P J_α) = 0`: the crystal field is even under time reversal Θ, which maps
the doublet onto itself (Kramers pair, or a degeneracy of an integer-J ion
held by the site symmetry), and J is odd under Θ. Parameters of odd rank are
odd under Θ and split a Kramers doublet like a field. In a non-Kramers
doublet a basis that Θ leaves real exists, and in it J, odd under Θ, is
imaginary: P J_α P is proportional to σ_y alone, g has at most one column
and G has rank at most 1. It is 1 for an Ising doublet, `g⊥ = 0` (the Pr³⁺
doublets of CONV-0011), and 0 for a non-magnetic doublet, in which J has
no elements at all (the cubic Γ3 of Pr³⁺). A quasi-doublet needs its
splitting as a second parameter of an effective Hamiltonian; an effective spin above ½ (the Γ8
quartet) needs a Zeeman term with more than one tensor. Both are left to
later CONVs.

Checked numerically on `main` (scratch run, 2026-12-09), Ce³⁺ (gJ = 6/7):
pure `|±5/2>` gives principal values (0, 0, 30/7) and `|±1/2>`
(6/7, 18/7, 18/7); the cubic Γ7 (`B44 = 5 B40`, `B40 > 0`) is isotropic with
10/7. For a low-symmetry Ce³⁺ doublet a random unitary in the doublet changed
g by 2.3 and G by 6·10⁻¹⁶ relative; the splitting at |B| = 10⁻⁴ T agreed with
`μB √(Bᵀ G B)` to 1·10⁻⁹, and the Curie part of CONV-0016's χ with
`μB G / (4 k_B T)` to 4·10⁻¹⁶. The Pr³⁺ doublets of CONV-0011 gave G of
rank 1, and the Γ3 doublet of cubic Pr³⁺ (`B44 = 5 B40`, either sign) G = 0,
its J at most 6·10⁻¹⁶.

Chibotaru, Ceulemans and Bolvin (2008) discuss which part of g a
measurement fixes (`REFERENCES.md`, not checked yet).

## Consequences

- No result depends on the basis inside the doublet; the g of one basis is
  not a result.
- Codes of the other sign convention are compared through G.
- Tests, each naming CONV-0017:
  - Ce³⁺ pure `|±m>`: `g∥ = 2 gJ |m|`, `g⊥ = 0` for `|m| > ½`, and
    `g⊥ = gJ (J + ½)` for `|±½>`;
  - Ce³⁺ cubic Γ7: isotropic, 10/7; a Γ8 ground level has no g-tensor;
  - G is unchanged under a random unitary inside the doublet, and equals
    its trace form;
  - the splitting in a small field is `μB √(Bᵀ G B)` to first order;
  - the low-temperature Curie part of χ (CONV-0016) is `μB G / (4 k_B T)`;
  - a non-Kramers doublet gives G of rank at most 1: 1 for the tetragonal
    Pr³⁺ doublets of CONV-0011, 0 for the cubic Γ3 of Pr³⁺.
