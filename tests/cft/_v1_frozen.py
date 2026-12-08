"""The results of v1 that the tests of ``tests/cft`` compare with, frozen.

The source is v1 at commit 8d671d1 (its version string 1.3.0; 45 commits to ``qespace_cef/`` after the release v1.3.0, 14 of them breaking),
not the released 1.3.0.

The names here mirror the parts of v1's API the tests use: ``Ion``,
``CEFpars``, ``CEFion``, the observables, ``cefmatrices``, ``config``,
``constants``, ``point_group_synonyms``. Every value they return is read
from ``tests/data/v1_references.json``, keyed by what is asked and its
arguments, in v1's own conventions (as the file's ``definitions`` say): the
mappings to v2's conventions stay in the tests. Nothing here imports
``qespace_cef``.

v1 and the writer of the file, ``tests/write_v1_references.py``, are removed;
both can be read and run at commit 63a0fe6. The writer sets ``RECORDER``, which
computes each value with v1 instead of reading it, and runs the tests of
``tests/cft``, so the file holds what they ask, no more.
"""

import base64
import hashlib
import json
import pathlib
import types
import zlib

import numpy as np

PATH = pathlib.Path(__file__).parents[1] / "data" / "v1_references.json"

# Set only by tests/write_v1_references.py: a function (key, kind, args) -> value.
RECORDER = None
_DATA = None


# --- keys and values ------------------------------------------------------------------------


def canonical(x):
    """x as JSON-able plain Python, the same for the same arguments: arrays as nested lists."""
    if isinstance(x, np.ndarray):
        return canonical(x.tolist())
    if isinstance(x, np.generic):
        return canonical(x.item())
    if isinstance(x, (list, tuple)):
        return [canonical(v) for v in x]
    if isinstance(x, dict):
        return [[canonical(k), canonical(v)] for k, v in x.items()]
    if isinstance(x, float):
        return repr(x) if not np.isfinite(x) else x
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, (_FrozenIon, _FrozenPars, _FrozenCEFion)):
        return x.args
    raise TypeError(f"no canonical form for {type(x).__name__}")


def key(kind, *args):
    """The file's key of a result in its kind: the sha256 of its canonical arguments, 12 hex digits."""
    text = json.dumps(canonical(list(args)), separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def _floats(values):
    """Floats as JSON numbers; nan and +-inf as the strings 'nan', 'inf', '-inf'."""
    return [v if np.isfinite(v) else repr(float(v)) for v in values]


BYTES_ABOVE = 16  # arrays of more elements are kept as their bytes, compressed


def encode(value):
    """A v1 result as JSON-able data that decode turns back, bit for bit, dtype included.

    Arrays of more than BYTES_ABOVE floats are kept as their little-endian bytes,
    zlib-compressed and base64-encoded (the file stays below 1 MB); smaller ones as lists.
    """
    if isinstance(value, np.ndarray) and value.dtype.kind in "fc" and value.size > BYTES_ABOVE:
        little = np.ascontiguousarray(value, dtype=value.dtype.newbyteorder("<"))
        packed = base64.b64encode(zlib.compress(little.tobytes(), 9)).decode("ascii")
        return {"ndarray": str(value.dtype), "shape": list(value.shape), "zlib_base64": packed}
    if isinstance(value, np.ndarray) and value.dtype.names is None:
        flat = value.ravel()
        out = {"ndarray": str(value.dtype), "shape": list(value.shape)}
        if value.dtype.kind in "fc" and np.count_nonzero(flat) < flat.size / 2:
            index = np.flatnonzero(flat)
            out["index"], flat = index.tolist(), flat[index]
        if value.dtype.kind == "c":
            out["real"], out["imag"] = _floats(flat.real.tolist()), _floats(flat.imag.tolist())
        elif value.dtype.kind == "f":
            out["real"] = _floats(flat.tolist())
        else:
            out["values"] = flat.tolist()
        return out
    if isinstance(value, np.ndarray):  # structured: rows of named fields
        return {"records": [encode(row) for row in value]}
    if isinstance(value, np.void):
        return {"record": [[name, encode(value[name])] for name in value.dtype.names]}
    if isinstance(value, np.generic):
        return encode(value.item())
    if isinstance(value, float):
        return value if np.isfinite(value) else {"float": repr(value)}
    if isinstance(value, tuple):
        return {"tuple": [encode(v) for v in value]}
    if isinstance(value, list):
        return [encode(v) for v in value]
    if isinstance(value, dict):
        return {"dict": [[k, encode(v)] for k, v in value.items()]}
    if value is None or isinstance(value, (bool, int, str)):
        return value
    raise TypeError(f"no encoding for {type(value).__name__}")


def decode(data):
    """The inverse of encode."""
    if isinstance(data, list):
        return [decode(v) for v in data]
    if not isinstance(data, dict):
        return data
    if "ndarray" in data:
        dtype, shape = np.dtype(data["ndarray"]), tuple(data["shape"])
        if "zlib_base64" in data:
            raw = zlib.decompress(base64.b64decode(data["zlib_base64"]))
            return np.frombuffer(raw, dtype=dtype.newbyteorder("<")).astype(dtype).reshape(shape)
        if "values" in data:
            return np.array(data["values"], dtype=dtype).reshape(shape)
        flat = np.array([float(v) for v in data["real"]], dtype=float)
        if dtype.kind == "c":
            flat = flat + 1j * np.array([float(v) for v in data["imag"]], dtype=float)
        if "index" in data:
            full = np.zeros(int(np.prod(shape)), dtype=dtype)
            full[data["index"]] = flat
            flat = full
        return flat.astype(dtype).reshape(shape)
    if "records" in data:
        return [decode(row) for row in data["records"]]
    if "record" in data:
        return {name: decode(v) for name, v in data["record"]}
    if "float" in data:
        return float(data["float"])
    if "tuple" in data:
        return tuple(decode(v) for v in data["tuple"])
    if "dict" in data:
        return {k: decode(v) for k, v in data["dict"]}
    raise ValueError(f"unknown frozen value {list(data)}")


def _get(kind, *args):
    """v1's result of kind for args: from the file, or computed by the writer's RECORDER."""
    k = key(kind, *args)
    if RECORDER is not None:
        return RECORDER(k, kind, args)
    global _DATA
    if _DATA is None:
        _DATA = json.loads(PATH.read_text(encoding="utf-8"))["results"]
    if k not in _DATA.get(kind, {}):
        raise KeyError(
            f"No frozen v1 result {kind} for these arguments: write the file again with "
            "tests/write_v1_references.py (while v1 exists)."
        )
    return decode(_DATA[kind][k]["value"])


# --- v1's API, frozen -----------------------------------------------------------------------


class _FrozenIon:
    """v1's Ion(name): J, gJ, Alpha, Beta, Gamma, mffCoefficients, mff(Q)."""

    def __init__(self, name):
        self.args = ["Ion", name]

    def __getattr__(self, attribute):
        if attribute.startswith("_"):
            raise AttributeError(attribute)
        return _get(f"Ion.{attribute}", self.args)

    def mff(self, Qnorm):
        return _get("Ion.mff", self.args, Qnorm)


class _FrozenPars:
    """v1's CEFpars(Bdict, **kwargs): Bpars, symmetry; allowed_Bpars(point group)."""

    def __init__(self, Bdict, **kwargs):
        self.args = ["CEFpars", Bdict, kwargs]

    @property
    def Bpars(self):
        return _get("CEFpars.Bpars", self.args)

    @property
    def symmetry(self):
        return _get("CEFpars.symmetry", self.args)

    @staticmethod
    def allowed_Bpars(point_group):
        return _get("CEFpars.allowed_Bpars", point_group)


class _FrozenCEFion:
    """v1's CEFion(ion, cfp, **kwargs): its arrays, get_degeneracies(), summary(...).

    In v1's conventions: eigenvectors as rows (kets), the moment +gJ <J>, the
    Zeeman term of the field as given (AUDIT P21).
    """

    def __init__(self, ion, cfp, **kwargs):
        self.args = ["CEFion", ion.args, cfp.args, kwargs]

    def __getattr__(self, attribute):
        if attribute.startswith("_"):
            raise AttributeError(attribute)
        return _get(f"CEFion.{attribute}", self.args)

    def get_degeneracies(self):
        return _get("CEFion.get_degeneracies", self.args)

    def summary(self, **kwargs):
        return _get("CEFion.summary", self.args, kwargs)


def _observable(name):
    def call(*args, **kwargs):
        return _get(f"observables.{name}", list(args), kwargs)

    call.__name__ = name
    call.__doc__ = f"v1's observables.{name}, frozen."
    return call


class _FrozenStevens:
    """v1's StevensBase(J): ops['4m3'] etc."""

    def __init__(self, J):
        self.J = J

    def __getitem__(self, name):
        return _get("StevensBase", self.J, name)


class _Namespace:
    """A frozen v1 module whose attributes are values: config, constants."""

    def __init__(self, module):
        self.module = module

    def __getattr__(self, attribute):
        if attribute.startswith("_") and attribute != "__version__":
            raise AttributeError(attribute)
        return _get(f"{self.module}.{attribute}")


class _FrozenRows:
    """v1's point_group_synonyms(name): rows of the point-group table, .tolist() and [i]."""

    def __init__(self, name):
        self.name = name

    def tolist(self):
        return _get("point_group_synonyms.tolist", self.name)

    def __getitem__(self, i):
        return _get("point_group_synonyms.row", self.name, i)


Ion = _FrozenIon
CEFpars = _FrozenPars
CEFion = _FrozenCEFion
StevensBase = _FrozenStevens
point_group_synonyms = _FrozenRows
config = _Namespace("config")
constants = _Namespace("constants")
package = _Namespace("qespace_cef")

boltzman_population = _observable("boltzman_population")
thermodynamics = _observable("thermodynamics")
magnetization = _observable("magnetization")
susceptibility = _observable("susceptibility")
scattering_function = _observable("scattering_function")
cross_section_crystal = _observable("cross_section_crystal")
cross_section_powder = _observable("cross_section_powder")


def _matrix(name):
    def call(J):
        return _get(f"cefmatrices.{name}", J)

    call.__name__ = name
    return call


# v1's cefmatrices: J_x, J_y, J_z, J_plus, J_minus, StevensBase.
cefmatrices = types.SimpleNamespace(
    **{name: _matrix(name) for name in ["J_x", "J_y", "J_z", "J_plus", "J_minus"]},
    StevensBase=_FrozenStevens,
)
