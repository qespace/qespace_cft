"""Tests of the package ``qespace_cft`` itself (ADR-0013, rule 10)."""

import ast
import importlib.metadata
import pathlib

import qespace_cft as cft

PACKAGE = pathlib.Path(cft.__file__).parent


def test_version_is_that_of_the_distribution():
    """qespace_cft's version is that of its distribution, qespace_cft."""
    assert cft.__version__ == importlib.metadata.version("qespace_cft")


def test_public_names_are_listed():
    """The package lists its public names in __all__, and each exists (ADR-0013, rule 10)."""
    assert isinstance(cft.__all__, list)
    assert all(hasattr(cft, name) for name in cft.__all__)


def test_no_import_of_qespace_cef():
    """qespace_cft imports nothing from qespace_cef, which was removed at 2.0."""
    for path in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(n.split(".")[0] == "qespace_cef" for n in names), path.name


def _imported_modules(path):
    """The top-level names of every module a Python file imports."""
    names = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names += [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names.append((node.module or "").split(".")[0])
    return names


def test_tests_of_qespace_cft_import_no_qespace_cef():
    """No file of tests/cft imports qespace_cef: v1's results come frozen from
    tests/data/v1_references.json (_v1_frozen), so v1 can be removed (2.0)."""
    files = sorted(pathlib.Path(__file__).parent.glob("*.py"))
    assert len(files) > 10
    importing = [path.name for path in files if "qespace_cef" in _imported_modules(path)]
    assert importing == []


def test_no_star_imports():
    """Nothing in qespace_cft uses import * (ADR-0013, rule 10)."""
    for path in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                assert all(alias.name != "*" for alias in node.names), path.name


def test_g_tensor_is_public():
    """ADR-0014: g_tensor is in the __all__ of observables and of the package, the same function."""
    from qespace_cft import observables

    assert "g_tensor" in observables.__all__ and "g_tensor" in cft.__all__
    assert cft.g_tensor is observables.g_tensor


def test_molar_conversions_are_public():
    """ADR-0015: N_A, R and the four molar conversions are in the __all__ of constants and
    reached as cft.constants.<name>; the package's own __all__ lists the module only."""
    names = ["N_A", "R", "muBT2emumol", "muBT2m3mol", "muB2emumol", "muB2Am2mol"]
    assert all(name in cft.constants.__all__ for name in names)
    assert all(isinstance(getattr(cft.constants, name), float) for name in names)
    assert "constants" in cft.__all__ and not any(name in cft.__all__ for name in names)
