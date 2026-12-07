r"""The data of a free rare-earth ion (v1's ``Ion``)."""

from types import MappingProxyType

import numpy as np
from numpy.typing import ArrayLike

from .tables import _ion

__all__ = ["IonData"]


def _read_only(values) -> np.ndarray:
    array = np.array(values, dtype=float)
    array.flags.writeable = False
    return array


class IonData:
    r"""The free trivalent rare-earth ion: its ground J multiplet and form factor.

    Immutable (ADR-0008): the attributes cannot be assigned, and the arrays
    are read-only.

    Parameters
    ----------
    name : str
        Element symbol, case-insensitive: Ce, Pr, Nd, Sm, Tb, Dy, Ho, Er, Tm
        or Yb.

    Attributes
    ----------
    name : str
        Element symbol, e.g. ``'Ce'``.
    J : float
        Total angular momentum of the ground multiplet (Hund's rules).
    gJ : float
        Landé factor, dimensionless.
    alpha, beta, gamma : float
        Stevens factors :math:`\alpha_J, \beta_J, \gamma_J` of the rank 2, 4
        and 6 operators, dimensionless.
    form_factor_coefficients : mapping of str to ndarray, shape (7,)
        ``{'j0': [A, a, B, b, C, c, D], 'j2': [A, a, B, b, C, c, D]}``, the
        coefficients of :math:`\langle j_0 \rangle` and
        :math:`\langle j_2 \rangle` (a, b, c in Å²) used by
        :meth:`form_factor`; read-only.

    Raises
    ------
    ValueError
        If the ion is not in the table.

    Warnings
    --------
    Four Stevens factors disagree with Hutchings' table and are kept until
    the maintainer decides (AUDIT P14): the sign of Nd's alpha and of Tb's
    gamma; Ho's gamma is 1/13 and Er's 13 times the table's.

    Notes
    -----
    Sources (AUDIT P14), cited next to the values in ``qespace_cft.tables``
    and checked against them by tests: J and gJ by Hund's rules and the
    Landé formula; the Stevens factors from Hutchings (1964), Table VI,
    doi:10.1016/S0081-1947(08)60517-2; the form-factor coefficients from
    International Tables for Crystallography (2006), Vol. C, section 4.4.5,
    and the Neutron Data Booklet (2003), section 2.5, and for Ce3+ from
    Lisher and Forsyth (1971), doi:10.1107/S0567739471001219 (AUDIT P13).

    Examples
    --------
    >>> import qespace_cft as cft
    >>> ce = cft.IonData("Ce")
    >>> ce.J, round(ce.gJ, 4)
    (2.5, 0.8571)
    """

    __slots__ = ("name", "J", "gJ", "alpha", "beta", "gamma", "form_factor_coefficients")

    def __init__(self, name: str):
        entry = _ion(name)
        values = {
            "name": entry["name"],
            "J": entry["J"],
            "gJ": entry["gJ"],
            "alpha": entry["alpha"],
            "beta": entry["beta"],
            "gamma": entry["gamma"],
            "form_factor_coefficients": MappingProxyType(
                {"j0": _read_only(entry["j0"]), "j2": _read_only(entry["j2"])}
            ),
        }
        for attribute, value in values.items():
            object.__setattr__(self, attribute, value)

    def __setattr__(self, attribute, value):
        raise AttributeError(f"IonData is immutable; cannot set {attribute!r}.")

    def __delattr__(self, attribute):
        raise AttributeError(f"IonData is immutable; cannot delete {attribute!r}.")

    def __repr__(self) -> str:
        return f"IonData({self.name!r})"

    def form_factor(self, Qnorm: ArrayLike) -> float | np.ndarray:
        r"""Magnetic form factor in the dipole approximation.

        .. math::

            F(Q) = \langle j_0 \rangle + \frac{2 - g_J}{g_J} \langle j_2 \rangle,

        with :math:`s = |Q| / 4\pi` and the coefficients in
        ``form_factor_coefficients``:

        .. math::

            \langle j_0 \rangle = A e^{-a s^2} + B e^{-b s^2} + C e^{-c s^2} + D, \qquad
            \langle j_2 \rangle = s^2 \left( A e^{-a s^2} + B e^{-b s^2} + C e^{-c s^2} + D \right).

        The dipole approximation holds at small Q.

        Parameters
        ----------
        Qnorm : float or array_like of float
            Length of the momentum transfer in Å⁻¹, any shape.

        Returns
        -------
        float or ndarray
            The form factor, dimensionless, with the shape of ``Qnorm``;
            :math:`F(0) \approx 1`.

        Raises
        ------
        ValueError
            If any ``Qnorm`` is negative or not finite.

        For Ce the coefficients are those of Ce3+ by Lisher and Forsyth
        (AUDIT P13), with C = c = 0: their fit has a constant where ours has D.
        """
        if not np.all(np.isfinite(Qnorm)) or np.any(np.asarray(Qnorm) < 0):
            raise ValueError("Qnorm must be finite and not negative.")
        s = np.divide(Qnorm, 4 * np.pi)
        c0 = [float(c) for c in self.form_factor_coefficients["j0"]]
        c2 = [float(c) for c in self.form_factor_coefficients["j2"]]

        j0 = (
            c0[0] * np.exp(-c0[1] * s**2)
            + c0[2] * np.exp(-c0[3] * s**2)
            + c0[4] * np.exp(-c0[5] * s**2)
            + c0[6]
        )
        j2 = s**2 * (
            c2[0] * np.exp(-c2[1] * s**2)
            + c2[2] * np.exp(-c2[3] * s**2)
            + c2[4] * np.exp(-c2[5] * s**2)
            + c2[6]
        )
        return j0 + j2 * (2 - self.gJ) / self.gJ
