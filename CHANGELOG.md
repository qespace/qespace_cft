# Changelog

`qespace_cef` continues `crysfipy`; its history and version numbers carry on.

## 1.3.1

The last v1 release: 1.3.0 unchanged, except for the two points below.

- New `BUGS.md`, the known bugs of 1.3.x. For each: what it affects, how
  large, a workaround, and whether `qespace_cft` 2.0 fixes it. None is
  fixed in 1.3.x.
- `import qespace_cef` warns once with a `FutureWarning`. It points to
  `BUGS.md` and to the package's successor, `qespace_cft` 2.0.

## 1.3.0

- Rename the package from `crysfipy` to `qespace_cef`, part of the qespace
  suite.
- Build with `uv_build`; licence GPL-3.0-or-later shipped as `LICENSE`.
- The version is set in `pyproject.toml` only; `__version__` reads it from
  the package metadata.
- Tests of the Stevens matrices run and assert (J = 1/2 ... 8).
- Documentation sources pruned; build with `uv run python docs/build.py`.
- Symbolic scripts in `qespace_cef/symbolic/` marked experimental.

## 1.2

- Implement additional Stevens operators and reimplement the way to
  initialise crystal-field parameters.

## 1.1

- Implement magnetisation.

## 1.0

- Hello World!
