# References for the conventions

The maintainer's list. "Checked" means compared with our formula, with the
equations named.

## Foundation

The bibliography `qespace_cft` rests on.

- J. Jensen and A. R. Mackintosh, *Rare Earth Magnetism: Structures and
  Excitations* (Oxford University Press, Oxford, 1991),
  doi:10.1093/oso/9780198520276.001.0001; ch. 4 free:
  https://www.fys.ku.dk/~jjensen/Book/echap4.pdf. Checked 2026-11-21: sec. 4.2
  (correlation function as matrix elements), (4.2.1)–(4.2.3c) (cross section,
  projector, ½gF(κ), e^{−2W} with W ≈ κ²⟨u²⟩/6, static and dynamic parts,
  χ″). Also (2.1.18) for CONV-0009, and sec. 2.1, (2.1.1a–c), the moment-parallel
  convention of CONV-0006 (checked 2026-11-23: H_Z = −Σ μ_i·H_i,
  μ_i = g μB J_i).
- K. W. H. Stevens, *Magnetic Ions in Crystals* (Princeton University Press,
  Princeton, 1997), doi:10.1515/9781400864461. Not checked.
- M. T. Hutchings, "Point-charge calculations of energy levels of magnetic
  ions in crystalline electric fields", Solid State Phys. 16, 227–273
  (1964), doi:10.1016/S0081-1947(08)60517-2. The source of the Stevens
  factors in `tables.py`; not checked against a CONV.

## Neutron scattering (CONV-0007)

- S. Raymond, "Magnetic excitations", Collection SFN 13, 02003 (2014),
  doi:10.1051/sfn/20141302003. Checked 2026-11-21: (1.4) cross section,
  (1.5) fluctuation–dissipation (no 1/π, unlike Jensen and Mackintosh
  (4.2.3c)). The source the old code cited as "the Enderle book following
  Stephane Raymond article".
- G. L. Squires, *Introduction to the Theory of Thermal Neutron Scattering*,
  3rd ed. (Cambridge University Press, 2012); chapter DOIs
  10.1017/CBO9781139107808.*. Not checked.
- S. W. Lovesey, *Theory of Neutron Scattering from Condensed Matter*, Vol. 2:
  Polarization Effects and Magnetic Scattering (Clarendon, Oxford, 1984). Not
  checked.
- A. T. Boothroyd, *Principles of Neutron Scattering from Condensed Matter*
  (Oxford University Press, 2020), doi:10.1093/oso/9780198862314.001.0001;
  ch. 6 magnetic cross section and form factors, ch. 8 excitations. Not
  checked.
- "Transition probabilities for f-electron J-multiplets in cubic crystal
  fields", J. Phys. Chem. Solids 33, 59–68 (1972),
  doi:10.1016/s0022-3697(72)80054-4 (attributed to Birgeneau, not confirmed).
  Not checked.

## Form factors (CONV-0007, AUDIT P13, P14)

- P. J. Brown, International Tables for Crystallography Vol. C, ch. 4.4,
  sec. 4.4.5, https://it.iucr.org/Cb/ch4o4v0001; coefficients at
  https://www.ill.eu/sites/ccsl/ffacts. Not checked.

## The g-tensor (CONV-0017)

- L. F. Chibotaru, A. Ceulemans and H. Bolvin, "Unique definition of the
  Zeeman-splitting g tensor of a Kramers doublet", Phys. Rev. Lett. 101,
  033003 (2008), doi:10.1103/PhysRevLett.101.033003. Not checked.
- L. F. Chibotaru and L. Ungur, "Ab initio calculation of anisotropic
  magnetic properties of complexes. I. Unique definition of pseudospin
  Hamiltonians and their derivation", J. Chem. Phys. 137, 064112 (2012),
  doi:10.1063/1.4739763. Not checked.
