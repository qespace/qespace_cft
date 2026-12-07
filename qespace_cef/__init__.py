'''
Library for crystal field calculations.
'''

import warnings as _warnings
from importlib.metadata import version as _version

# The version is set in pyproject.toml only.
__version__ = _version('qespace_cef')
del _version

# 1.3.x is the last v1 release; FutureWarning is shown by default.
_warnings.warn(
    "qespace_cef 1.3.x has known bugs, listed at "
    "https://github.com/qespace/qespace_cef/blob/v1.3.1/BUGS.md. "
    "The package moves to qespace_cft 2.0 (import qespace_cft as cft).",
    FutureWarning,
    stacklevel=2,
)
del _warnings

# Import main classes
from .ion import Ion
from .cefpars import CEFpars
from .cefion import CEFion

# Import the functions
# from .cefmatrices import *
from .observables import *

# Original copyright:

# Copyright 2014-2018 Petr Čermák, Jan Zubáč and Karel Pajskr
# This file is part of qespace_cef.
# qespace_cef is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# qespace_cef is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
# <http://www.gnu.org/licenses/>.

# Further reworks by Michal Stekiel