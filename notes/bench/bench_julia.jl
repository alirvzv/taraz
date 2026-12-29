# Julia side of the head-to-head. Same workloads/sizes as bench_matlab.m:
# 1 warmup (JIT compile) + 5 timed reps, median. Setup outside timing.
using LinearAlgebra, Statistics, Random, FFTW
Random.seed!(42)

const SINK = Ref{Any}(nothing)
function bench(name, f, chk)
    SINK[] = f()
    ts = Float64[]
    for _ in 1:5
        t = @elapsed SINK[] = f()
        push!(ts, t)
    end
    println("RESULT $name $(round(median(ts), digits=6)) $chk")
end

A = rand(1000, 1000); B = rand(1000, 1000)
bench("matmul1000", () -> A * B, sum(A * B))

A = rand(1000, 1000); b = rand(1000)
bench("solve1000", () -> A \ b, norm(A * (A \ b) - b))

v = rand(1_000_000)
bench("sort1e6", () -> sort(v), sort(v)[1] + sort(v)[end])

for (n, inner) in [(1024, 200), (65536, 20), (1048576, 1), (1000000, 1)]
    v = rand(n)
    f = () -> (for _ in 1:inner; fft(v); end)
    f()
    ts = Float64[]
    for _ in 1:5
        push!(ts, (@elapsed f()) / inner)
    end
    println("RESULT fft$n $(round(median(ts), digits=6)) $(abs(fft(v)[1]))")
end

const _a = collect(1.0:1_000_000)
function loop1e6()
    s = 0.0
    for i in 1:1_000_000
        s += _a[i]
    end
    return s
end
bench("loop1e6", loop1e6, loop1e6())

function stringops()
    s = ""
    for _ in 1:10000
        s *= "x"
    end
    u = uppercase(s)
    return findfirst("XXXX", u)
end
bench("string10k", stringops, 10000)

const _v = rand(10000)
function structops()
    t = [(a = _v[i], b = _v[i] * 2) for i in 1:10000]
    return (t, sum(x -> x.a, t))  # return t too: else compiler eliminates it
end
bench("struct10k", structops, structops()[2])
