# Runs only through crosscheck/sunny/run-cold.cmd; see tests/crosscheck/sunny/README.md.
# Writes tests/data/sunny_references.json: the cases of isolated_ion.jl, computed by Sunny, with
# the Sunny version and the hash of the environment's Manifest.toml. Run cold (on the server
# @__DIR__ is not this folder), and only when the environment changes (CLAUDE.md 6.7):
#
#     cmd /c <qespace>\crosscheck\sunny\run-cold.cmd tests\crosscheck\sunny\write_references.jl
using Sunny, LinearAlgebra, Random, SHA

(@__FILE__) == "string" && error("write_references.jl runs cold only: run-cold.cmd")

const WRITING_REFERENCES = true  # isolated_ion.jl then defines its functions and prints nothing
include(joinpath(@__DIR__, "isolated_ion.jl"))

const OUT = normpath(joinpath(@__DIR__, "..", "..", "data", "sunny_references.json"))

function references_json()
    manifest = joinpath(dirname(Base.active_project()), "Manifest.toml")
    definitions = "Sunny's own (tests/crosscheck/sunny/AUDIT_SUNNY.md): one ion, no exchange, " *
        "SU(N) mode, in a cubic P1 cell of edge 2 pi A; the crystal field as onsite coupling " *
        "sum B O_k^q with stevens_matrices (Stevens, CONV-0001), the field by set_field! " *
        "(+muB B.(g S)). ground_energy_meV: energy_per_site after minimize_energy!. From linear " *
        "spin-wave theory (SpinWaveTheory, regularization 1e-8, intensities_bands), T = 0, one " *
        "entry per band, the transitions from the ground state: excitation_energies_meV; " *
        "spin_correlations <0|S_a|m><m|S_b|0> (apply_g = false, dimensionless, real and imag " *
        "parts, [band][a][b]); ssf_perp, ssf_perp_with_form_factor_j0 and " *
        "ssf_perp_with_form_factor_free_ion: g^2 sum_ab (delta_ab - q_a q_b / q^2) " *
        "<0|S_a|m><m|S_b|0>, times F^2 of FormFactor(ion3) (<j0> alone) or of " *
        "FormFactor(ion3; j2_weight = :free_ion), [Q][band]. Q_inverse_angstrom: in the global " *
        "Cartesian frame of the spins and the field, which reciprocal lattice units equal here."
    return json_object([
        "source" => "Sunny, github.com/SunnySuite/Sunny.jl",
        "sunny_version" => string(pkgversion(Sunny)),
        "julia_version" => string(VERSION),
        "manifest_sha256" => bytes2hex(open(sha256, manifest)),
        "written_by" => "tests/crosscheck/sunny/write_references.jl",
        "definitions" => definitions,
        "units" => JsonRaw(json_object([
            "parameters" => "meV, Stevens (CONV-0001)",
            "field" => "T",
            "temperature" => "0 K: spin-wave theory from the ground state",
            "Q" => "1/A, the local Cartesian frame (CONV-0004)",
            "energies" => "meV",
        ])),
        "constants" => JsonRaw(units_json()),
        "cases" => JsonRaw("[" * join(case_json.(CASES), ",") * "]"),
    ])
end

text = references_json()
write(OUT, text * "\n")
println("wrote ", OUT, " (", round(filesize(OUT) / 1e3; digits=1), " kB)")
