# Runs only through crosscheck/sunny/run.cmd or run-cold.cmd; see tests/crosscheck/sunny/README.md.
# Exploration: one isolated Ce3+ ion (no exchange), B20 = 0.5 meV and B = 0.1 T along z, in SU(N)
# mode. Prints the ground-state energy and, from linear spin-wave theory, the excitation energies
# and the 3x3 spin correlations of each band, to see what Sunny gives for one ion.
using Sunny, LinearAlgebra, Random

S, L, J = 1/2, 3, 5/2                                            # Ce3+, Hund's rules
gJ = 3/2 + (S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1))      # Lande factor, 6/7
cryst = Crystal(lattice_vectors(2π, 2π, 2π, 90, 90, 90), [[0.0, 0.0, 0.0]], 1)  # P1: no symmetry imposed
sys = System(cryst, [1 => Moment(s=J, g=gJ)], :SUN; seed=20261201)
O = stevens_matrices(J)
set_onsite_coupling!(sys, 0.5 * O[2, 0], 1)                      # meV
units = Units(:meV, :angstrom)
set_field!(sys, [0, 0, 0.1] * units.T)
randomize_spins!(sys)
minimize_energy!(sys)
println("E0 = ", energy_per_site(sys))
swt = SpinWaveTheory(sys; measure=ssf_custom((q, ssf) -> ssf, sys; apply_g=false))
res = intensities_bands(swt, [[0.1, 0.2, 0.3]])
println("disp size ", size(res.disp), " data size ", size(res.data))
for b in axes(res.disp, 1)
    println("band ", b, ": E = ", res.disp[b, 1])
    display(res.data[b, 1])
    println()
end
