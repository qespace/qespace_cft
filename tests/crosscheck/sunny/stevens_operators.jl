# Runs only through crosscheck/sunny/run.cmd or run-cold.cmd; see tests/crosscheck/sunny/README.md.
# Prints Sunny's Stevens operators O_k^q, k = 1 ... 6 (O_0^0 is the identity, not indexable), q = k ... -k, for J = 1/2 ... 8:
# one line per operator, "J k q" then the real and imaginary parts of its matrix,
# row by row, in Sunny's basis (S_z descending).
using Sunny

for twoJ in 1:16
    J = twoJ / 2
    for k in 1:6
        ops = stevens_matrices(J)
        for q in k:-1:-k
            O = Matrix(ops[k, q])
            vals = vcat(vec(permutedims(real(O))), vec(permutedims(imag(O))))
            println(J, " ", k, " ", q, " ", join(vals, " "))
        end
    end
end
