# Runs only through crosscheck/sunny/run.cmd or run-cold.cmd; see tests/crosscheck/sunny/README.md.
# Prints how this script sees its own place: @__DIR__, @__FILE__, PROGRAM_FILE, pwd().
println("@__DIR__     = ", @__DIR__)
println("@__FILE__    = ", @__FILE__)
println("PROGRAM_FILE = ", PROGRAM_FILE)
println("pwd()        = ", pwd())
