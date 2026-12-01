# Sunny scripts

Julia scripts that compare `qespace_cft` with Sunny, an independent code that
computes single-crystal neutron intensities. They run only on the Julia
environment the maintainer installed by hand at the qespace root,
`crosscheck/sunny/` (Sunny 0.9.2, Julia 1.12.4), through its two wrappers:

```bat
cmd /c <qespace>\crosscheck\sunny\run.cmd tests\crosscheck\sunny\<script.jl> [args]
cmd /c <qespace>\crosscheck\sunny\run-cold.cmd tests\crosscheck\sunny\<script.jl> [args]
```

`run.cmd` sends the script to the server (`serve.jl`, started by hand) and
takes about a second; `run-cold.cmd` starts a fresh Julia process and loads
Sunny again (about 7 s for `using Sunny`, minutes for a script that compiles
much). Arguments without spaces. Numbers that count come from `run-cold.cmd`.
Nothing in the package requires Julia: pytest and ruff don't read `.jl`, and
the default suite checks the frozen results in `tests/data/sunny_references.json`.

Every script follows the clean-slate rules of `crosscheck/sunny/README.md`: its
own seeded random number generator, no `cd`, no extension of Base or Sunny, no
global setting, its own `using` lines; and starts with a comment pointing here.

On the server, `@__DIR__` is the folder the client was called from and
`@__FILE__` is `"string"`; only a cold run sees the script's own place
(`where_am_i.jl`). So a script that reads or writes a file next to itself
runs cold.

| Script | What it does |
|---|---|
| `clean_slate_set.jl`, `clean_slate_check.jl` | the clean-slate check: the second, after the first on the same server, prints `isdefined(x) = false` |
| `using_sunny.jl` | loads Sunny and prints its version: the time of a run with Sunny |
| `where_am_i.jl` | prints `@__DIR__`, `@__FILE__`, `PROGRAM_FILE`, `pwd()` |
| `stevens_operators.jl` | Sunny's Stevens operators O_k^q, k = 1 ... 6, J = 1/2 ... 8, as text |
| `explore_ce.jl` | the first exploration: Ce3+ with B20 in a field, what Sunny gives for one ion |
| `isolated_ion.jl` | the comparison: four isolated ions, their ground energy, excitations, spin correlations and single-crystal intensities at five Q, as JSON |
| `write_references.jl` | cold only: writes the results of `isolated_ion.jl` to `tests/data/sunny_references.json`, with Sunny's version and the hash of its `Manifest.toml`; run again only when that environment changes (CLAUDE.md 6.7) |

What was found is in `AUDIT_SUNNY.md`.
