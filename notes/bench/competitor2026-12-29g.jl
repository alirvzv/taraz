# Lane-5 competitor point re-measure 2026-12-29g (step 1065): Julia arm.
# Same workloads as competitor2026-12-29g.py / morning bench_julia.jl:
# string build 10k + uppercase + search; sort 1e4/1e5/1e6; sortrows
# 100000x3 via sortslices(dims=1). CPU time via time_ns wall in-process
# (Julia has no process_time split here; single-threaded arms, wall==CPU
# to first order, labelled as such). 1 warmup + 9 timed, median.
using Random, Statistics
Random.seed!(20261229)
data = Dict(n => rand(n) for n in (10_000, 100_000, 1_000_000))
rows = rand(100_000, 3)

function bench(name, f, chk)
    f()  # warmup / JIT
    ts = Float64[]
    for _ in 1:9
        t0 = time_ns()
        f()
        push!(ts, (time_ns() - t0) / 1e9)
    end
    println("RESULT $name $(median(ts)) chk=$chk all=$(join(ts, ','))")
end

function stringops()
    s = ""
    for _ in 1:10000
        s *= "x"
    end
    u = uppercase(s)
    return findfirst("XXXX", u), length(u)
end
bench("string10k", stringops, stringops())

for n in (10_000, 100_000, 1_000_000)
    v = data[n]
    bench("sort$n", () -> sort(v), (sort(v)[1], sort(v)[end]))
end
bench("sortrows100000x3", () -> sortslices(rows, dims=1),
      (sortslices(rows, dims=1)[1, 1], sortslices(rows, dims=1)[end, 1]))
println("VERSION ", VERSION)
