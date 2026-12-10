"""qespace_cft: crystal-field theory of one rare-earth ion, version 2 of qespace_cef.

Used as ``import qespace_cft as cft`` (ADR-0010). v1, the package
``qespace_cef``, is no longer in this repository: it is 1.3.1, at the tag
``v1.3.1``.
"""

from importlib.metadata import version as _version

from . import config, constants, operators, parameters
from .ion import Ion
from .ion_data import IonData
from .observables import (
    boltzmann_population,
    cross_section_crystal,
    cross_section_powder,
    g_tensor,
    magnetization,
    scattering_weights,
    susceptibility,
    thermodynamics,
)
from .operators import StevensOperators
from .parameters import CrystalFieldParameters

__all__ = [
    "config",
    "constants",
    "operators",
    "parameters",
    "IonData",
    "CrystalFieldParameters",
    "Ion",
    "StevensOperators",
    "boltzmann_population",
    "thermodynamics",
    "magnetization",
    "susceptibility",
    "scattering_weights",
    "cross_section_crystal",
    "cross_section_powder",
    "g_tensor",
]

# The version is set in pyproject.toml only.
__version__ = _version("qespace_cft")
del _version
