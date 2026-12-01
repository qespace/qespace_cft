"""``qespace_cft`` against frozen references of Sunny, without Julia: first the single-crystal cross section.

``tests/data/sunny_references.json`` was written by Sunny (its version and the
hash of its ``Manifest.toml`` inside) with ``tests/crosscheck/sunny/write_references.jl``,
in Sunny's own definitions. Here they are mapped to ours as
``tests/crosscheck/sunny/AUDIT_SUNNY.md`` names them:

- the basis, the Stevens operators (CONV-0001, CONV-0005) and the Zeeman sign
  (CONV-0006) are the same; Sunny's mu_B (CODATA 2018) is mapped by giving our
  field the same Zeeman energy;
- Sunny's spin-wave theory gives the transitions from the ground state, T = 0:
  compared with ours at 1e-3 K, cases with a non-degenerate ground state;
- its ``ssf_perp`` is g^2 sum (delta - q q) <0|S_a|m><m|S_b|0>, so our
  cross-section weight is (gamma r0)^2 (k_f/k_i) (F^2 / 4) ssf_perp (CONV-0007);
- its Q is in 1/A in the frame of the spins, our local frame (CONV-0004);
- its excitations carry its regularisation of 1e-8 meV.

The file is regenerated only when Sunny's environment changes (CLAUDE.md 6.7).
"""

import json
import pathlib

import numpy as np
import pytest

import qespace_cft as cft

PATH = pathlib.Path(__file__).parents[1] / "data" / "sunny_references.json"
DATA = json.loads(PATH.read_text(encoding="utf-8"))
MU_B = DATA["constants"]["mu_B_meV_per_T"]
CASES = DATA["cases"]
IDS = [f"{c['ion']}-B{'-'.join(str(b) for b in c['field_T'])}" for c in CASES]
T_ZERO = 1e-3  # K: our populations of excited states vanish (e^-50 or less here)
E_INCIDENT = 1000.0  # meV: any; k_f/k_i is divided out


def _ion(case):
    """Our Ion of the case, its field mapped to the same Zeeman energy as Sunny's."""
    p = cft.CrystalFieldParameters([tuple(lm) for lm in case["indices"]], case["values_meV"])
    return cft.Ion(
        cft.IonData(case["ion"]), p, np.asarray(case["field_T"]) * MU_B / cft.constants.mu_B
    )


def _levels(ion):
    """(energy above the ground state, slice of its states) of each excited level (CONV-0015)."""
    out, start = [], 0
    for _, d in ion.get_degeneracies():
        out.append((ion.energies[start] - ion.energies[0], slice(start, start + d)))
        start += d
    return out[1:]


def _bands(energies, e, spread):
    """Sunny's bands at the excitation energy e: within 1e-6 of the spread (levels are far apart)."""
    return np.abs(np.asarray(energies) - e) < 1e-6 * spread


def test_the_file_names_its_source():
    assert DATA["sunny_version"] == "0.9.2" and DATA["julia_version"] == "1.12.4"
    assert len(DATA["manifest_sha256"]) == 64 and PATH.stat().st_size < 200e3


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_ground_state_non_degenerate(case):
    """Spin-wave theory starts from one ground state: each case has a non-degenerate one."""
    assert _ion(case).get_degeneracies()[0][1] == 1


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_energies(case):
    """The ground-state energy to config.rtol of the spread (unshifted, CONV-0014); the
    excitations from it to 1e-8 of the spread, set by Sunny's regularisation (1e-8 meV)."""
    ion = _ion(case)
    E, spread = ion.energies, np.ptp(ion.energies)
    assert abs(case["ground_energy_meV"] - E[0]) <= cft.config.rtol * spread
    theirs = np.sort(case["excitation_energies_meV"])
    assert np.abs(theirs - (E[1:] - E[0])).max() <= 1e-8 * spread


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_spin_correlations(case):
    """<0|J_a|m><m|J_b|0> of each level, summed over its states, equal to Sunny's bare
    correlations (apply_g = false), to 1e-9 of the largest."""
    ion = _ion(case)
    spread = np.ptp(ion.energies)
    W = cft.scattering_weights(ion, T_ZERO)[0]  # [m, a, b] from the ground state
    C = np.asarray(case["spin_correlations_real"]) + 1j * np.asarray(case["spin_correlations_imag"])
    scale = np.abs(W[1:]).max()
    for e, s in _levels(ion):
        theirs = C[_bands(case["excitation_energies_meV"], e, spread)].sum(0)
        assert np.abs(W[s].sum(0) - theirs).max() <= 1e-9 * scale


def _cross_section_over_ssf(case, with_form_factor):
    """Our single-crystal weights from the ground state, divided as Sunny's ssf_perp is:
    w / ((gamma r0)^2 (k_f/k_i) / 4), and by F^2 unless with_form_factor. (M, levels)."""
    ion = _ion(case)
    Q = np.asarray(case["Q_inverse_angstrom"])
    w = cft.cross_section_crystal(ion, T_ZERO, Q, E_INCIDENT)[:, 0]  # (M, 2J+1)
    kf_ki = np.sqrt(1 - ion.excitation_energies[0] / E_INCIDENT)
    w = w / (cft.constants.gamma_r0_sq * kf_ki / 4)
    if not with_form_factor:
        w = w / ion.ion_data.form_factor(np.linalg.norm(Q, axis=-1))[:, np.newaxis] ** 2
    return ion, w


def _compare_ssf(case, key, with_form_factor):
    ion, w = _cross_section_over_ssf(case, with_form_factor)
    spread = np.ptp(ion.energies)
    worst = 0.0
    for k in range(len(case["Q_inverse_angstrom"])):
        theirs = np.asarray(case[key][k])
        bands = case["excitation_energies_at_Q_meV"][k]
        for e, s in _levels(ion):
            worst = max(
                worst, abs(w[k, s].sum() - theirs[_bands(bands, e, spread)].sum()) / theirs.max()
            )
    return worst


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_single_crystal_cross_section(case):
    """AUDIT T2: cross_section_crystal from the ground state, at five Q directions, against
    Sunny's ssf_perp (projector delta - Q Q, CONV-0007), each level, without form factor,
    to 1e-9 of the largest."""
    assert _compare_ssf(case, "ssf_perp", with_form_factor=False) <= 1e-9


def _form_factor_case(case):
    if case["ion"] == "Ce":
        return pytest.param(
            case,
            marks=pytest.mark.xfail(
                strict=True,
                reason="AUDIT P13: our Ce3+ form factor uses the Ce2+ coefficients; Sunny's "
                "Ce3+ differs by 3 % in F^2 at 2.9 1/A (ours 0.6422, Sunny 0.6623)",
            ),
        )
    return case


@pytest.mark.parametrize("case", [_form_factor_case(c) for c in CASES], ids=IDS)
def test_single_crystal_cross_section_with_form_factor(case):
    """The same with form factors: ours (dipole, <j0> + (2 - gJ)/gJ <j2>) against Sunny's
    FormFactor(ion3; j2_weight = :free_ion), to 1e-9. Sunny's default form factor is <j0>
    alone (AUDIT_SUNNY.md, difference 11) and is not compared."""
    assert _compare_ssf(case, "ssf_perp_with_form_factor_free_ion", with_form_factor=True) <= 1e-9
