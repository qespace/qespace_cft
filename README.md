# qespace_cft

Crystal-field theory of one rare-earth ion: build the crystal-field
Hamiltonian from Stevens operators, add a magnetic field, solve it, and
compute the observables that follow (energy levels, thermodynamics,
magnetisation, susceptibility, neutron cross sections). Used as
`import qespace_cft as cft`. Version 2 of `qespace_cef`; v1 scripts move with
the [migration guide](docs/source/migration.rst).

The theory follows J. Jensen and A. R. Mackintosh, *Rare Earth Magnetism:
Structures and Excitations* (Clarendon Press, Oxford, 1991), chapters 2
and 4, against which the conventions are checked
([`decisions/conventions/REFERENCES.md`](decisions/conventions/REFERENCES.md));
the author offers the chapters free, e.g.
[chapter 4](https://www.fys.ku.dk/~jjensen/Book/echap4.pdf). Further
reading: A. T. Boothroyd, *Principles of Neutron Scattering from Condensed
Matter* (Oxford University Press, 2020),
DOI: [10.1093/oso/9780198862314.001.0001](https://doi.org/10.1093/oso/9780198862314.001.0001).

## Installation

Installed from this repository. With [`uv`](https://docs.astral.sh/uv/),
a release from GitHub, by its tag:

```bash
uv add git+https://github.com/qespace/qespace_cft@v2.0.1
```

the development version:

```bash
uv add git+https://github.com/qespace/qespace_cft@main
```

or from a local checkout, editable:

```bash
uv add --editable path/to/qespace_cft
```

Requires Python ≥ 3.12 and `numpy` ≥ 1.26; numpy 1 and 2 are both tested.
v1 stays available as 1.3.1, at the tag `v1.3.1`.

## Quick start

```python
import numpy as np
import qespace_cft as cft

ce = cft.IonData("Ce")  # Ce3+, J = 5/2
parameters = cft.CrystalFieldParameters([(2, 0), (4, 0), (4, 4)], [0.5, 0.01, 0.1], units="meV")
ion = cft.Ion(ce, parameters)  # zero field; computed on first access, nothing to call

ion.energies  # eigenvalues of H in meV, not shifted (CONV-0014)
ion.excitation_energies[0]  # E_f - E_0 in meV: the excitations from the ground state
ion.get_degeneracies()  # [[energy, degeneracy], ...]: three Kramers doublets here

T = np.linspace(1, 300, 300)  # K, 300 rows
cft.thermodynamics(ion, T).heat_capacity.shape  # (300,), in k_B per ion
cft.susceptibility(ion, T).shape  # (300, 3, 3), in muB/T per ion
cft.susceptibility(ion, T) * cft.constants.muBT2emumol  # in emu/mol, per mole of Ce
cft.magnetization(ion.with_field([0, 0, 1]), 2.0)  # B = 1 T along z, T = 2 K: M in muB, (3,)

# 10 K, |Q| in 1/A as 3 rows, incident energy in meV: weights [|Q|, i, f] in barn/sr per ion
cft.cross_section_powder(ion, 10.0, [0.5, 1.0, 2.0], E_incident=50.0).shape  # (3, 6, 6)
```

Parameter values `(N, K)` or fields `(N, 3)` give N Hamiltonians in one `Ion`,
and every result then starts with that axis: `[N] + [M] + core`, M the rows of
the conditions (ADR-0011).

## What is in the package

| Name | What it is |
|---|---|
| `IonData` | The free rare-earth ion (Ce, Pr, Nd, Sm, Tb, Dy, Ho, Er, Tm, Yb, 3+): `J`, Landé `gJ`, Stevens factors `alpha`, `beta`, `gamma`, the dipole form factor `form_factor(Qnorm)`, each value with its source |
| `CrystalFieldParameters` | One set or N sets of parameters `B_l^m`, indexed by `(l, m)`; given in `meV`, `K` or `invcm`, stored in meV; `parameters.allowed(point_group)` lists the allowed `(l, m)` |
| `Ion` | The ion in its crystal field and a field `Bxyz` in T: `hamiltonian`, `energies`, `excitation_energies`, `eigenvectors`, `Jxyz`, `magnetic_moment`, `get_degeneracies`, `summary`, `with_field` |
| `StevensOperators`, `operators` | The Stevens operators and the angular-momentum matrices of a J multiplet |
| `boltzmann_population`, `thermodynamics` | Populations; partition function, internal and free energy (meV), entropy and heat capacity (k_B), per ion |
| `magnetization`, `susceptibility` | M in μB and the tensor dM/dB in μB/T, per ion, at the `Ion`'s field |
| `g_tensor` | The g-tensor of a doublet at zero field (CONV-0017): `G` = g gᵀ, its principal values and axes, independent of the basis inside the doublet; dimensionless |
| `scattering_weights`, `cross_section_crystal`, `cross_section_powder` | The neutron spectra as excitations i → f: weights, and cross sections in barn sr⁻¹ per ion; their energies are `ion.excitation_energies` |
| `constants`, `config` | CODATA 2022 constants in the package's units, and the factors to molar lab units (emu/mol, m³/mol, J/(mol K)), per mole of magnetic ions; the tolerances and the log level |

Not in 2.0 yet: the mean-field magnetisation of v1.

## Conventions

The physics conventions are the CONVs in
[`decisions/conventions/`](decisions/conventions/), the design decisions the
ADRs in [`decisions/adr/`](decisions/adr/). In force:

- CONV-0001: the parameters and Stevens operators as in McPhase,
  `H = Σ B_l^m O_l^m`, m < 0 the sine type;
- CONV-0002: vectors and matrices of vectors, kets as columns;
- CONV-0003: units, meV, K, T, Å⁻¹;
- CONV-0004: one local frame for the parameters, J, the field and Q, z the
  quantisation axis;
- CONV-0005: the ground J multiplet, basis `|J>, ..., |-J>`;
- CONV-0006: the Zeeman term `+gJ μB J·B` and the moment `−gJ⟨J⟩`;
- CONV-0007: the neutron scattering function and cross section;
- CONV-0011: the canonical basis inside a degenerate level;
- CONV-0014: energies, excitation energies and spectral weights;
- CONV-0015: degenerate levels;
- CONV-0016: the single-ion susceptibility, at zero field and in a field.

## Documentation

The reference is built with Sphinx from the docstrings; the sources, with the
[migration guide](docs/source/migration.rst), are in `docs/`. Build it into
`docs/_build/html` with:

```bash
uv run python docs/build.py
```

## The repository

| File | What it holds |
|---|---|
| [`CHANGELOG.md`](CHANGELOG.md) | The changes of each version |
| [`docs/`](docs/) | The Sphinx sources of the reference and the migration guide |
| [`decisions/`](decisions/) | The rules: physics conventions (CONVs) and design decisions (ADRs) |
| [`DEV.md`](DEV.md) | The commands for development, checks and releases |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | How the package and its tests are built |
| [`AUDIT.md`](AUDIT.md), [`PLAN.md`](PLAN.md), [`ROADMAP.md`](ROADMAP.md) | Known problems, the next step and feature ideas |
| [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) | The instructions for coding agents |
| [`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md) | The history of the project and how agentic coding was used |

## Authors and licence

Michal Stekiel. `qespace_cft` descends from `crysfipy` by Petr Čermák, Jan
Zubáč and Karel Pajskr (2014–2018); the history is in
[`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md). Distributed under the GNU
General Public License, version 3 or later ([`LICENSE`](LICENSE)).
