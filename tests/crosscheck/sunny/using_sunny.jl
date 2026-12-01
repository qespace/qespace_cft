# Runs only through crosscheck/sunny/run.cmd or run-cold.cmd; see tests/crosscheck/sunny/README.md.
# Loads Sunny and prints its version: the time of a run with Sunny, on the server and cold.
using Sunny
println("Sunny ", pkgversion(Sunny), ", Julia ", VERSION)
