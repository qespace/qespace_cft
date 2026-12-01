# Runs only through crosscheck/sunny/run.cmd or run-cold.cmd; see tests/crosscheck/sunny/README.md.
# One isolated ion in Sunny (no exchange, SU(N) mode, one site in a P1 cell): its ground-state
# energy, the excitations from the ground state by linear spin-wave theory with their spin
# correlations, and the single-crystal intensity (I - q q / q^2) at Q vectors, with and without
# Sunny's form factor. Prints the results as JSON to stdout. write_references.jl includes this
# file (with WRITING_REFERENCES defined, so that nothing is printed) and writes the JSON to
# tests/data/; it runs cold only, as on the server @__DIR__ is the client's folder.
using Sunny, LinearAlgebra, Random

#
# One ion in a cubic P1 cell of edge 2π Å, so that the reciprocal lattice vectors are 1 1/A along
# x, y, z: a Q in reciprocal lattice units is Q in 1/A in Sunny's global Cartesian frame, which is
# the frame of the spin operators and of the field, and qespace_cft's local frame (CONV-0004).

# The cases: ion (S, L, J of Hund's rules), parameters (k, q) => B in meV (Stevens, Sunny's
# stevens_matrices, equal to CONV-0001's), field in T. Test values.
const CASES = [
    (ion="Ce", SLJ=(1/2, 3, 5/2), pars=[(2, 0) => 0.5], field=[0.0, 0.0, 1.0]),
    (ion="Pr", SLJ=(1, 5, 4),
     pars=[(2, 0) => 0.3, (2, 2) => -0.1, (2, -1) => 0.05, (4, 0) => 3e-3, (4, -3) => 2e-3,
           (4, 4) => -1e-3, (6, -5) => 2e-5, (6, 6) => 1e-5],
     field=[0.0, 0.0, 0.0]),
    (ion="Pr", SLJ=(1, 5, 4),
     pars=[(2, 0) => 0.3, (2, 2) => -0.1, (2, -1) => 0.05, (4, 0) => 3e-3, (4, -3) => 2e-3,
           (4, 4) => -1e-3, (6, -5) => 2e-5, (6, 6) => 1e-5],
     field=[0.3, -0.5, 2.0]),
    (ion="Yb", SLJ=(1/2, 3, 7/2),
     pars=[(2, 0) => 0.4, (4, 3) => 0.1, (4, -3) => 0.02, (6, -6) => 1e-4],
     field=[1.0, 0.5, 2.0]),
]
const Q_VECTORS = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [0.3, -1.2, 2.0], [2.0, 2.0, 0.5]]

lande(S, L, J) = 3/2 + (S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1))

function run_case(case)
    S, L, J = case.SLJ
    gJ = lande(S, L, J)
    cryst = Crystal(lattice_vectors(2π, 2π, 2π, 90, 90, 90), [[0.0, 0.0, 0.0]], 1)
    sys = System(cryst, [1 => Moment(s=J, g=gJ)], :SUN; seed=20261201)
    O = stevens_matrices(J)
    H = sum(B * O[k, q] for ((k, q), B) in case.pars)
    set_onsite_coupling!(sys, H, 1)
    units = Units(:meV, :angstrom)
    set_field!(sys, case.field * units.T)
    randomize_spins!(sys)  # from the system's own generator, seed above
    minimize_energy!(sys; maxiters=10_000)
    E0 = energy_per_site(sys)

    bare = SpinWaveTheory(sys; measure=ssf_custom((q, ssf) -> ssf, sys; apply_g=false))
    res = intensities_bands(bare, [Q_VECTORS[1]])
    energies = [res.disp[b, 1] for b in axes(res.disp, 1)]
    corr = [Matrix(res.data[b, 1]) for b in axes(res.data, 1)]

    perp = SpinWaveTheory(sys; measure=ssf_perp(sys))
    res_perp = intensities_bands(perp, Q_VECTORS)
    # Sunny's default form factor is <j0> alone (j2_weight = 0); :free_ion adds (2 - gJ)/gJ <j2>.
    ff = SpinWaveTheory(sys; measure=ssf_perp(sys; formfactors=[1 => FormFactor(case.ion * "3")]))
    res_ff = intensities_bands(ff, Q_VECTORS)
    ff2 = FormFactor(case.ion * "3"; j2_weight=:free_ion)
    ff_free = SpinWaveTheory(sys; measure=ssf_perp(sys; formfactors=[1 => ff2]))
    res_ff_free = intensities_bands(ff_free, Q_VECTORS)
    return (; gJ, E0, energies, corr, perp=res_perp.data, perp_ff=res_ff.data,
            perp_ff_free=res_ff_free.data, disp_perp=res_perp.disp)
end

# A small JSON writer: Julia has none in its standard library.
json(x::AbstractString) = "\"" * x * "\""
json(x::Integer) = string(x)
json(x::Real) = isfinite(x) ? repr(Float64(x)) : "null"
json(x::AbstractVector) = "[" * join(json.(x), ",") * "]"
json(x::AbstractMatrix) = json([collect(r) for r in eachrow(x)])
json(x::Pair) = json(x.first) * ":" * json(x.second)
json_object(pairs) = "{" * join(json.(pairs), ",") * "}"

function case_json(case)
    r = run_case(case)
    nb = length(r.energies)
    return json_object([
        "ion" => case.ion,
        "indices" => [[k, q] for ((k, q), _) in case.pars],
        "values_meV" => [B for (_, B) in case.pars],
        "field_T" => case.field,
        "gJ" => r.gJ,
        "ground_energy_meV" => r.E0,
        "excitation_energies_meV" => r.energies,
        "spin_correlations_real" => [real(c) for c in r.corr],
        "spin_correlations_imag" => [imag(c) for c in r.corr],
        "Q_inverse_angstrom" => Q_VECTORS,
        "excitation_energies_at_Q_meV" => [[r.disp_perp[b, i] for b in 1:nb] for i in eachindex(Q_VECTORS)],
        "ssf_perp" => [[r.perp[b, i] for b in 1:nb] for i in eachindex(Q_VECTORS)],
        "ssf_perp_with_form_factor_j0" => [[r.perp_ff[b, i] for b in 1:nb] for i in eachindex(Q_VECTORS)],
        "ssf_perp_with_form_factor_free_ion" =>
            [[r.perp_ff_free[b, i] for b in 1:nb] for i in eachindex(Q_VECTORS)],
    ])
end

function units_json()
    units = Units(:meV, :angstrom)
    return json_object(["mu_B_meV_per_T" => units.T, "k_B_meV_per_K" => units.K])
end

cases_json() = json_object(["constants" => JsonRaw(units_json()),
                            "cases" => JsonRaw("[" * join(case_json.(CASES), ",") * "]")])

# Already-written JSON, passed through unchanged.
struct JsonRaw
    text::String
end
json(x::JsonRaw) = x.text

isdefined(@__MODULE__, :WRITING_REFERENCES) || println(cases_json())
