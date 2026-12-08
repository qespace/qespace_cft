"""How the observables are called, and the shapes they return: [N] + [M] + core.

ADR-0010 (the Ion and its rows), ADR-0011 (shapes), ADR-0012 (observables) and
ADR-0013 (names). N is the Ion's axis, its parameter sets or its fields; M the
rows of the conditions (temperature, Q); the core ends in the quantity the name
gives. Every observable is taken at the Ion's field.

Status: runs. The parameter values, fields, temperatures and Q are made up, to
show the calls and shapes, not a material (# approx).

Run: uv run python examples/obs-signatures.py
"""

import numpy as np

import qespace_cft as cft

ho = cft.IonData("Ho")  # J = 8, 2J+1 = 17
indices = [(2, 0), (4, 0), (4, 4), (6, 0), (6, 4)]
one_set = [0.05, 1e-4, 5e-4, 1e-6, 2e-6]  # meV, approx, made up for shapes
p = cft.CrystalFieldParameters(indices, one_set)


def show(label, x):
    print(f"{label:<58} {np.shape(x)}")


print("\n== 1. Observables as a function of field: the field rows are the Ion's ==")
B_scan = np.outer(np.linspace(0, 14, 200), [0, 0, 1])  # (200, 3) T, approx, B along z
ion_B = cft.Ion(ho, p, B_scan)
print(repr(ion_B))
show("ion_B.energies (Zeeman diagram)", ion_B.energies)
show("magnetization(ion_B, temperature=2.0)", cft.magnetization(ion_B, 2.0))
show(
    "magnetization(ion_B, temperature=[2, 5, 10, 20])",
    cft.magnetization(ion_B, [2, 5, 10, 20]),
)
print("   axes: fields, temperatures, xyz")
show("susceptibility(ion_B, 2.0)   dM/dB at each field", cft.susceptibility(ion_B, 2.0))
show("thermodynamics(ion_B, 2.0).heat_capacity", cft.thermodynamics(ion_B, 2.0).heat_capacity)
show("boltzmann_population(ion_B, 2.0)", cft.boltzmann_population(ion_B, 2.0))

print("\n== 2. A measured log of (T, B) pairs: a grid, the log is its diagonal ==")
T_log = np.linspace(2, 4, 200)  # K, approx, logged together with B_scan
M_grid = cft.magnetization(ion_B, T_log)
show("magnetization(ion_B, T_log)", M_grid)
M_log = M_grid[np.arange(200), np.arange(200)]
show("M_grid[k, k]: the 200 measured points", M_log)

print("\n== 3. Spectra as a function of field ==")
ion_B50 = cft.Ion(ho, p, np.outer(np.linspace(0, 10, 50), [1, 0, 0]))  # (50, 3) T, along x
Q_rows = np.outer(np.linspace(0.5, 3, 30), [1, 0, 0])  # (30, 3) 1/A, approx
show("ion_B50.excitation_energies  [., i, f]", ion_B50.excitation_energies)
show("scattering_weights(ion_B50, 5.0)  [., i, f, a, b]", cft.scattering_weights(ion_B50, 5.0))
show(
    "cross_section_crystal(ion_B50, 5.0, (1, 0, 0), 50.0)",
    cft.cross_section_crystal(ion_B50, 5.0, (1, 0, 0), E_incident=50.0),  # meV, approx
)
show(
    "cross_section_crystal(ion_B50, 5.0, Q_rows (30, 3), 50.0)",
    cft.cross_section_crystal(ion_B50, 5.0, Q_rows, E_incident=50.0),
)

print("\n== 4. A fit or a search: many parameter sets at one field ==")
rng = np.random.default_rng(0)
sets = one_set * rng.uniform(0.5, 1.5, (500, 5))  # meV, approx
ion_500 = cft.Ion(ho, p.with_values(sets), (0, 0, 0.1))
print(repr(ion_500))
show("susceptibility(ion_500, T_300)", cft.susceptibility(ion_500, np.linspace(2, 300, 300)))
show("magnetization(ion_500, 2.0)", cft.magnetization(ion_500, 2.0))

print("\n== 5. Many sets AND a field scan: not one Ion (ADR-0010) ==")
try:
    cft.Ion(ho, p.with_values(sets), B_scan)
except ValueError as e:
    print("   cft.Ion(ho, 500 sets, 200 fields) -> ValueError:", str(e)[:60], "...")
M_sets_B = np.stack(
    [cft.magnetization(cft.Ion(ho, p.with_values(v), B_scan), 2.0) for v in sets[:20]]
)
show("np.stack over 20 sets of magnetization(Ion(.., B_scan), 2.0)", M_sets_B)
print("   one Ion per set: 20 x 200 eigensystems, a Python loop over the sets")

print("\n== 6. The field is always the Ion's; no observable takes one ==")
print("   Not offered: magnetization(ion_500, temperature=T_log, Bxyz=B_log). The (T, B) log is")
print("   the grid of section 2; many sets over a field scan the loop of section 5.")

print("\n== 7. An Ion of one set without field, then the magnetization in a field ==")
ion0 = cft.Ion(ho, p)  # one set, Bxyz = (0, 0, 0)
print(repr(ion0)[:70], "...")
print("   ion0's own field is zero: its moment is zero (a time-even H, no exchange)")
show("magnetization(ion0, 2.0)", cft.magnetization(ion0, 2.0))
print("   max |M| =", float(np.abs(cft.magnetization(ion0, 2.0)).max()), "muB")

print("\n   A field is a new Ion of the same inputs: ion0.with_field(Bxyz)")
ion_1T = ion0.with_field((0, 0, 1.0))  # 1 T along z
show("magnetization(ion0.with_field((0, 0, 1)), 2.0)", cft.magnetization(ion_1T, 2.0))
print("   M =", np.round(cft.magnetization(ion_1T, 2.0), 3).tolist(), "muB, along +B (CONV-0006)")
show("magnetization(ion0.with_field(B_scan), 2.0)", cft.magnetization(ion0.with_field(B_scan), 2.0))
print("   What carries over from ion0: its inputs, and the Stevens operators (one")
print("   StevensOperators(J) per J). What doesn't: ion0's eigensystem; each new Ion")
print("   solves its own Hamiltonians.")
try:
    ion_500.with_field(B_scan)
except ValueError:
    print(
        "   ion_500.with_field(B_scan) -> ValueError: 500 sets and 200 fields, as the constructor"
    )
