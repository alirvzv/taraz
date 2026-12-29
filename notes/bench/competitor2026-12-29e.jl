# Lane-5 competitor re-measure 2026-12-29e, Julia arm: Vector{Any} is the
# native equivalent of a MATLAB cell array. Warmup call first (JIT),
# median of 5 timed reps per phase, checksum verified. Times in seconds.
using Statistics

function build(n)
    c = Vector{Any}(undef, n)
    for i in 1:n
        c[i] = i
    end
    return c
end
function readsum(c)
    s = 0
    for i in 1:length(c)
        s = s + c[i]
    end
    return s
end

build(10) |> readsum  # warmup / JIT
sum(build(10))

for n in (1000, 2000)
    expect = n * (n + 1) ÷ 2
    tb = Float64[]; tr = Float64[]; tc = Float64[]
    for _ in 1:5
        t0 = time_ns(); c = build(n); push!(tb, (time_ns() - t0) / 1e9)
        t0 = time_ns(); s = readsum(c); push!(tr, (time_ns() - t0) / 1e9)
        t0 = time_ns(); s2 = sum(c); push!(tc, (time_ns() - t0) / 1e9)
        @assert s == expect && s2 == expect
    end
    println("n=$n checksum=$expect build=$(median(tb)) read=$(median(tr)) concat_sum=$(median(tc))")
    println("  raw build=$tb")
    println("  raw read=$tr")
    println("  raw concat_sum=$tc")
end
println("julia ", VERSION)
