# Runs only through crosscheck/sunny/run.cmd; see tests/crosscheck/sunny/README.md.
# Clean-slate check, part 2: after clean_slate_set.jl on the same server, x must not exist here.
println("isdefined(x) = ", isdefined(@__MODULE__, :x))
