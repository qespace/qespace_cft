"""Write tests/data/v1_references.json: v1's results that the tests of tests/cft compare with.

The source is the v1 of the working tree; the file names its version string and the
last commit to ``qespace_cef/`` (8d671d1 when written: its version string is 1.3.0,
but it is 45 commits, 14 of them breaking, after the release v1.3.0).

Run from the repository's root, while ``qespace_cef`` (v1) still exists, only
when v1 or the cases of those tests change (CLAUDE.md 6.7):

    uv run python tests/write_v1_references.py

How: ``tests/cft/_v1_frozen.py`` mirrors the parts of v1's API the tests use
and reads every value from the file. Here its ``RECORDER`` computes each value
with v1 instead, and modules built from it stand in for ``qespace_cef`` while
the tests of ``tests/cft`` run in this process. So the file holds exactly the
results those tests ask for, keyed as ``_v1_frozen`` looks them up, in v1's own
conventions. The tests must all pass, or nothing is written.
"""

import json
import pathlib
import subprocess
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

from cft import _v1_frozen as frozen  # noqa: E402

import qespace_cef as v1  # noqa: E402
import qespace_cef.cefmatrices  # noqa: E402, F401
import qespace_cef.cefpars  # noqa: E402, F401
import qespace_cef.config  # noqa: E402, F401
import qespace_cef.constants  # noqa: E402, F401
import qespace_cef.data_containers  # noqa: E402, F401
import qespace_cef.observables  # noqa: E402, F401

OUT = ROOT / "tests" / "data" / "v1_references.json"
REAL = {
    name: sys.modules[name] for name in list(sys.modules) if name.split(".")[0] == "qespace_cef"
}
RESULTS = {}
_CEFIONS = {}


def _real(x):
    """A frozen v1 object as the real one; anything else unchanged."""
    if isinstance(x, frozen._FrozenIon):
        return v1.Ion(x.args[1])
    if isinstance(x, frozen._FrozenPars):
        return v1.CEFpars(x.args[1], **x.args[2])
    if isinstance(x, frozen._FrozenCEFion):
        k = frozen.key("CEFion", x.args)
        if k not in _CEFIONS:
            _, ion, cfp, kwargs = x.args
            _CEFIONS[k] = v1.CEFion(v1.Ion(ion[1]), v1.CEFpars(cfp[1], **cfp[2]), **kwargs)
        return _CEFIONS[k]
    return x


def _from_args(args):
    """The real v1 object of an ['Ion' | 'CEFpars' | 'CEFion', ...] argument list."""
    kind = args[0]
    if kind == "Ion":
        return v1.Ion(args[1])
    if kind == "CEFpars":
        return v1.CEFpars(args[1], **args[2])
    obj = frozen._FrozenCEFion.__new__(frozen._FrozenCEFion)
    obj.args = args
    return _real(obj)


def compute(kind, args):
    """v1's value of kind for args, with v1 itself."""
    group, _, name = kind.partition(".")
    if kind == "Ion.mff":
        return _from_args(args[0]).mff(args[1])
    if kind == "CEFpars.allowed_Bpars":
        return REAL["qespace_cef.cefpars"].CEFpars.allowed_Bpars(args[0])
    if kind == "CEFion.get_degeneracies":
        return _from_args(args[0]).get_degeneracies()
    if kind == "CEFion.summary":
        return _from_args(args[0]).summary(**args[1])
    if group in ("Ion", "CEFpars", "CEFion"):
        return getattr(_from_args(args[0]), name)
    if group == "observables":
        call_args, kwargs = args
        return getattr(REAL["qespace_cef.observables"], name)(
            *[_real(a) for a in call_args], **kwargs
        )
    if kind == "StevensBase":
        return REAL["qespace_cef.cefmatrices"].StevensBase(args[0])[args[1]]
    if group == "cefmatrices":
        return getattr(REAL["qespace_cef.cefmatrices"], name)(args[0])
    if group in ("config", "constants"):
        return getattr(REAL[f"qespace_cef.{group}"], name)
    if kind == "point_group_synonyms.tolist":
        return REAL["qespace_cef.data_containers"].point_group_synonyms(args[0]).tolist()
    if kind == "point_group_synonyms.row":
        return REAL["qespace_cef.data_containers"].point_group_synonyms(args[0])[args[1]]
    raise ValueError(f"unknown kind {kind}")


def record(k, kind, args):
    """frozen.RECORDER: compute, keep the encoded value, return it decoded as the tests see it."""
    group = RESULTS.setdefault(kind, {})
    if k not in group:
        canonical_args = frozen.canonical(list(args))
        text = json.dumps(canonical_args, separators=(",", ":"))
        entry = {"value": frozen.encode(compute(kind, args))}  # the kind is in the key
        if len(text) <= 100:  # short arguments are kept, readable; long ones by their hash only
            entry["args"] = canonical_args
        group[k] = entry
    return frozen.decode(group[k]["value"])


def _module(name, **attributes):
    module = types.ModuleType(name)
    module.__dict__.update(attributes)
    return module


def _lazy(name, namespace):
    """A module whose attributes are read, and recorded, through a frozen namespace."""
    module = types.ModuleType(name)
    module.__getattr__ = lambda attribute: getattr(namespace, attribute)
    return module


def stand_ins():
    """Modules built from _v1_frozen, in place of qespace_cef and the submodules the tests import."""
    observables = {
        n: getattr(frozen, n)
        for n in [
            "boltzman_population",
            "thermodynamics",
            "magnetization",
            "susceptibility",
            "scattering_function",
            "cross_section_crystal",
            "cross_section_powder",
        ]
    }
    top = _module(
        "qespace_cef",
        Ion=frozen.Ion,
        CEFpars=frozen.CEFpars,
        CEFion=frozen.CEFion,
        __version__=v1.__version__,
        **observables,
    )
    return {
        "qespace_cef": top,
        "qespace_cef.config": _lazy("qespace_cef.config", frozen.config),
        "qespace_cef.constants": _lazy("qespace_cef.constants", frozen.constants),
        "qespace_cef.cefmatrices": _module(
            "qespace_cef.cefmatrices",
            **{
                n: getattr(frozen.cefmatrices, n)
                for n in ["J_x", "J_y", "J_z", "J_plus", "J_minus"]
            },
            StevensBase=frozen.StevensBase,
        ),
        "qespace_cef.cefpars": _module("qespace_cef.cefpars", CEFpars=frozen.CEFpars),
        "qespace_cef.data_containers": _module(
            "qespace_cef.data_containers", point_group_synonyms=frozen.point_group_synonyms
        ),
        "qespace_cef.observables": _module("qespace_cef.observables", **observables),
    }


def main():
    frozen.RECORDER = record
    sys.modules.update(stand_ins())
    try:
        code = pytest.main([str(ROOT / "tests" / "cft"), "-q", "-p", "no:cacheprovider"])
    finally:
        sys.modules.update(REAL)
        frozen.RECORDER = None
    if code != 0:
        raise SystemExit(f"The tests of tests/cft failed ({code}); nothing written.")
    commit = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", "qespace_cef"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    data = {
        "source": "qespace_cef (v1), this repository",
        "version": v1.__version__,
        "commit": commit,
        "written_by": "tests/write_v1_references.py",
        "definitions": (
            "v1's own conventions, as tests/cft/_v1_frozen.py reads them: CEFion eigenvectors "
            "as rows (kets), magnetic_moment +gJ <J>, the Zeeman term -gJ muB J.B of the field "
            "Hfield as given (AUDIT P21; v2 at B is compared with v1 at -B); scattering_function "
            "and the cross sections as flat entries k = (i, f); constants under v1's names (uB, "
            "K2meV). The results are grouped by what was asked (kind), each keyed by the first "
            "12 hex digits of the sha256 of its arguments; short arguments are kept with it. "
            "Arrays of more than 16 floats are their little-endian bytes, zlib, base64."
        ),
        "units": "v1's: meV, K, T, 1/A, muB, barn/sr",
        "results": {kind: dict(sorted(group.items())) for kind, group in sorted(RESULTS.items())},
    }
    OUT.write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8"
    )
    n = sum(len(group) for group in RESULTS.values())
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e3:.1f} kB, {n} results)")


if __name__ == "__main__":
    main()
