"""Fit crystal-field parameters to several data sets at once.

Goal: one model function for every data set (peak energies, a peak-intensity
ratio, chi(T) along c and a, M(B) along c) that works for one parameter set,
the fit, and for a whole grid of them, the scan for a start value. It is built
on CrystalFieldParameters.with_values and parameter sets as rows (ADR-0010,
ADR-0011), as ROADMAP.md (Fitting) sketches it: values (K,) give results
(data points,), values (N, K) give (N, data points).

Status: runs. The data are synthetic, made from made-up parameters plus
made-up noise (# approx); the fit recovers B20, B40 and |B44| within a few of
its errors. The sign of B44 is not in these data: a rotation by 45 degrees
about z turns O_4^4 into -O_4^4 and leaves every observable along c and along
a (= b) as it is, so either sign fits.

Packages: qespace_cft, numpy, lmfit (not a project dependency):
    uv run --with lmfit python examples/fit_cef.py

Units (CONV-0003): energies and parameters in meV, temperatures in K, fields
in T, moments in muB per ion, susceptibility in muB/T per ion. The field and
the parameters are in the local frame of CONV-0004, z the quantisation axis
(here c).
"""

import time

import lmfit
import numpy as np

import qespace_cft as cft

# =============================================================================
# The model: Ce3+ in a tetragonal field.
# =============================================================================

ce = cft.IonData("Ce")  # J = 5/2, a Kramers ion: three doublets
NAMES = ("B20", "B40", "B44")
INDICES = [(2, 0), (4, 0), (4, 4)]
TRUE = np.array([0.5, 0.01, 0.1])  # meV, approx, made up for the synthetic data
parameters = cft.CrystalFieldParameters(INDICES, TRUE)

T_ins = 5.0  # K, approx, temperature of the neutron spectrum
T_chi = np.geomspace(2, 300, 30)  # K, approx, (30,)
B_mag = np.outer(np.linspace(0.5, 10, 20), [0, 0, 1])  # T, approx, (20, 3), along c
T_mag = 2.0  # K, approx


def model(values):
    """All observables for one parameter set (K,) or N sets (N, K), in meV.

    Each result is [N] + (data points,): E (2,) the two excited doublets in meV,
    ratio (1,) the intensity of the upper peak over the lower one, chi_c and
    chi_a (30,) in muB/T, M_c (20,) in muB. One Ion at zero field with the N
    sets as rows, and one Ion per field of B_mag: the rows of an Ion are sets
    or fields, never both (ADR-0010).
    """
    p = parameters.with_values(values)
    ion0 = cft.Ion(ce, p)
    # Peaks out of the ground doublet: levels are the pairs (0, 1), (2, 3), (4, 5) of
    # the ascending energies. The powder weight of i -> f, without the neutron's
    # factors (form factor, k_f/k_i), is (2/3) p_i sum_a |<i|J_a|f>|^2; summed over a
    # pair of degenerate states, it doesn't depend on their basis (CONV-0015).
    weights = cft.scattering_weights(ion0, T_ins)  # [N] + (6, 6, 3, 3)
    powder = 2 / 3 * np.trace(weights, axis1=-2, axis2=-1).real  # [N] + (6, 6)
    from_ground = powder[..., :2, :].sum(-2)  # [N] + (6,)
    peaks = from_ground.reshape(*from_ground.shape[:-1], 3, 2).sum(-1)[..., 1:]  # [N] + (2,)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = peaks[..., 1:] / peaks[..., :1]  # [N] + (1,)
    chi = cft.susceptibility(ion0, T_chi)  # [N] + (30, 3, 3), dM/dB at B = 0
    M_c = np.stack(
        [cft.magnetization(ion0.with_field(B), T_mag)[..., 2] for B in B_mag], axis=-1
    )  # [N] + (20,)
    return dict(
        E=ion0.excitation_energies[..., 0, 2::2],  # [N] + (2,), E_f - E_0
        ratio=ratio,
        chi_c=chi[..., 2, 2],
        chi_a=chi[..., 0, 0],
        M_c=M_c,
    )


# =============================================================================
# Synthetic data: the model at TRUE plus noise.
# =============================================================================

rng = np.random.default_rng(0)
truth = model(TRUE)
data = {  # (values, standard deviations), noise levels approx, made up
    "E": (truth["E"] + rng.normal(0, 0.05, 2), np.full(2, 0.05)),  # meV
    "ratio": (truth["ratio"] * (1 + rng.normal(0, 0.1)), 0.1 * truth["ratio"]),
    "chi_c": (truth["chi_c"] * (1 + rng.normal(0, 0.02, 30)), 0.02 * truth["chi_c"]),
    "chi_a": (truth["chi_a"] * (1 + rng.normal(0, 0.02, 30)), 0.02 * truth["chi_a"]),
    "M_c": (truth["M_c"] + rng.normal(0, 0.01, 20), np.full(20, 0.01)),  # muB
}


def residuals(values):
    """Weighted residuals, [N] + (all data points,)."""
    m = model(values)
    return np.concatenate(
        [(m[key] - value) / sigma for key, (value, sigma) in data.items()], axis=-1
    )


# =============================================================================
# 1. A scan of the parameter space for a start value: a grid made into rows.
# =============================================================================
# 21 x 21 x 21 = 9261 parameter sets as rows (N, K) of one Ion (ADR-0011, rule 3).

axes = [
    np.linspace(-1, 1, 21),  # B20, meV, approx
    np.linspace(-0.05, 0.05, 21),  # B40, meV, approx
    np.linspace(-0.3, 0.3, 21),  # B44, meV, approx
]
grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)  # (9261, 3)
t0 = time.perf_counter()
chi2 = np.sum(residuals(grid) ** 2, axis=-1)  # (9261,)
chi2[~np.isfinite(chi2)] = np.inf
start = dict(zip(NAMES, grid[np.argmin(chi2)].tolist()))
print(f"scan: {len(grid)} parameter sets in {time.perf_counter() - t0:.2f} s, start {start}")


# =============================================================================
# 2. A local fit with lmfit, from the scan's best point.
# =============================================================================
# Constraints are lmfit expressions, e.g. for a cubic site params["B44"].expr = "5 * B40".

params = lmfit.Parameters()
for name, value in start.items():
    params.add(name, value=value)

t0 = time.perf_counter()
result = lmfit.minimize(lambda prm: residuals([prm[name].value for name in NAMES]), params)
print(
    f"fit: {result.nfev} evaluations in {time.perf_counter() - t0:.2f} s, "
    f"reduced chi2 {result.redchi:.2f}"
)
for name, true in zip(NAMES, TRUE):
    prm = result.params[name]
    print(f"  {name}: {prm.value:+.5f} +- {prm.stderr:.5f} meV (true {true:+.5f})")
print("  the sign of B44 is not in these data: a 45 degree rotation about z flips it")

# WISH: an analytic Jacobian for lmfit (Dfun): dE_n/dB_lm = <n|O_lm|n> comes from the
# same eigensystem (Hellmann-Feynman); the derivatives of chi and M need more work.
# WISH: fit whole spectra with a resolution function instead of peak lists.
# WISH: several sites or ions in one fit: one CrystalFieldParameters per site,
# residuals concatenated.
