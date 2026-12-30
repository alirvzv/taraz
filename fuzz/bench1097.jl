# Lane-5 competitor point re-measure 2026-12-30a (step 1097): Julia arm.
# One round per process invocation; native equivalents of the Taraz
# workloads (string g, sort g, sortrows g via sortslices, cell e/f via
# Vector{Any}). Each workload is repeated in-process (string x5, sort x3,
# sortrows x3, cell x9) and the median reported, matching notes e/g;
# rounds interleave across arms in the orchestrator. CPU via
# clock_gettime(CLOCK_PROCESS_CPUTIME_ID), wall via time_ns. Input data
# read from the shared binary files (column-major doubles). Everything
# timed runs inside main(): top-level script statements carry a ~20 ms
# first-statement cost that landed inside the first timed arm when this
# script was flat (measured 2026-12-29h: cell build 19.9 ms flat vs
# 20 us inside main()).
using Printf, Statistics, FFTW
fmt(x) = @sprintf("%.17g", x)

function cpu_ns()
    ts = Ref{NTuple{2,Int64}}((0, 0))
    ccall(:clock_gettime, Cint, (Cint, Ptr{NTuple{2,Int64}}), 2, ts)
    sec, nsec = ts[]
    return sec * 1_000_000_000 + nsec
end

function stringops()
    s = ""
    for _ in 1:10000
        s *= "x"
    end
    u = uppercase(s)
    return first(findfirst("XXXX", u)), length(u)
end

function cellbuild(n)
    c = Vector{Any}(undef, n)
    for i in 1:n
        c[i] = i
    end
    return c
end

function cellread(c)
    s = 0
    for i in 1:length(c)
        s = s + c[i]
    end
    return s
end

# run f reps times, return (median cpu, median wall, last result)
function bench(f, reps)
    tc = Float64[]; tw = Float64[]; out = nothing
    for _ in 1:reps
        GC.gc()
        c0 = cpu_ns(); t0 = time_ns()
        out = f()
        push!(tw, (time_ns() - t0) / 1e9)
        push!(tc, (cpu_ns() - c0) / 1e9)
    end
    return median(tc), median(tw), out
end

function indexedloop(a)
    s = 0.0
    for i in 1:length(a)
        s = s + a[i]
    end
    return s
end

function main()
    vec = Vector{Float64}(undef, 1_000_000)
    read!(ARGS[1], vec)
    rows = Matrix{Float64}(undef, 100_000, 3)
    read!(ARGS[2], rows)
    loopa = Vector{Float64}(undef, 1_000_000)
    read!(ARGS[3], loopa)
    mata = Matrix{Float64}(undef, 1000, 1000)
    read!(ARGS[4], mata)
    matb = Matrix{Float64}(undef, 1000, 1000)
    read!(ARGS[5], matb)
    fftx = Vector{Float64}(undef, 2^20)
    read!(ARGS[6], fftx)

    # warmup / JIT: three full passes so lazy loading settles
    for _ in 1:3
        cellread(cellbuild(2000)); stringops()
        sort(vec); sortslices(rows, dims=1)
    end
    indexedloop(loopa[1:1000]); mata[1:10, 1:10] * matb[1:10, 1:10]
    fft(fftx[1:1024])

    dc, dt, (pos, ln) = bench(stringops, 5)
    println("RESULT string10k $dc $dt $ln,$pos,$(ln - 3)")

    dc, dt, w = bench(() -> sort(vec), 3)
    println("RESULT sort1000000 $dc $dt $(fmt(w[1])),$(fmt(w[end])),$(issorted(w) ? 1 : 0)")

    dc, dt, B = bench(() -> sortslices(rows, dims=1), 3)
    println("RESULT sortrows100000x3 $dc $dt $(fmt(B[1,1])),$(fmt(B[end,1])),$(issorted(B[:,1]) ? 1 : 0)")

    dc, dt, c = bench(() -> cellbuild(2000), 9)
    println("RESULT cell_build2000 $dc $dt $(length(c)),$(c[1]),$(c[end])")

    dc, dt, s = bench(() -> cellread(c), 9)
    println("RESULT cell_read2000 $dc $dt $s")

    dc, dt, s = bench(() -> indexedloop(loopa), 3)
    println("RESULT loop_indexed1000000 $dc $dt $(Int(s))")

    dc, dt, C = bench(() -> mata * matb, 3)
    tr = sum(C[i, i] for i in 1:1000)
    println("RESULT matmul1000 $dc $dt $(@sprintf("%.7g", C[1,1])),$(@sprintf("%.7g", tr))")

    dc, dt, y = bench(() -> fft(fftx), 3)
    println("RESULT fft1048576 $dc $dt $(@sprintf("%.7g", abs(y[2]))),$(@sprintf("%.7g", abs(y[1001])))")
end

main()
