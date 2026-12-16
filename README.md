# Go Garbage Collector Benchmark (`go` branch)

**Part of:** *Garbage Collector Design Trade-offs: Go vs. JVM & CPython* (ASOIU, 2026)  
**Owner:** Fuad Abbasov

## Note  
1. It is my first experience with go in that way, so do not blame me strictly pls
2. AI is used as a guideline and tutor. Code is written by me, however ai helped me with debugging.
3. Readme is written by AI as well to be more demonstrative

## Scope
- Concurrent, non-generational GC design (Hudson, ISMM 2018) and compile-time escape analysis.
- **Green Tea GC (Go 1.26):** 8 KiB span-based sequential scanning and SIMD vectorization targeting DRAM cache misses.
- Empirical trade-off measurement across `GOGC` and `GOMEMLIMIT`.

## Structure
```text
.
├── .gitignore
├── README.md
├── go.mod
└── main.go
```

## How to Run
```bash
go build -o go_gc_bench .

GODEBUG=gctrace=1 GOGC=50 ./go_gc_bench
GODEBUG=gctrace=1 GOGC=100 ./go_gc_bench
GODEBUG=gctrace=1 GOGC=400 ./go_gc_bench
GODEBUG=gctrace=1 GOGC=off GOMEMLIMIT=128MiB ./go_gc_bench
```

## Benchmark Output (`darwin/arm64` · 500k live + 20M churn)

Example stdout (`GOGC=100`):
```text
Wall:        435.6 ms
GC cycles:   23
Heap alloc:  58.0 MB
Total alloc: 1280.0 MB
```

| Configuration | GC Cycles | Peak Heap (MB) | Wall Time (ms) | GC CPU (ms) | Total STW (ms) |
|---|---:|---:|---:|---:|---:|
| `GOGC=50` | 43 | 93 | 530.1 | 883.0 (7%) | 2.39 |
| `GOGC=100` (default) | 23 | 121 | 435.6 | 457.9 (5%) | 1.67 |
| `GOGC=400` | 6 | 294 | 364.3 | 130.1 (1%) | 0.28 |
| `GOGC=off` + `GOMEMLIMIT=128MiB` | 19 | **118** | 467.3 | 491.3 (4%) | **1.21** |

## Chart: Go `GOGC` & `GOMEMLIMIT` Trade-off (Peak Heap vs. GC CPU)

```mermaid
xychart-beta
    title "Go GC Trade-off: Peak Heap (MB) vs. GC CPU Time (ms)"
    x-axis ["GOGC=50", "GOGC=100", "GOGC=400", "GOMEMLIMIT=128MiB"]
    y-axis "Value (MB / ms)" 0 --> 950
    bar [93, 121, 294, 118]
    line [883, 458, 130, 491]
```

> **Bars:** Peak Heap (MB) · **Line:** GC CPU Time (ms). Lower `GOGC` saves RAM at the cost of 6.8× more GC CPU; `GOMEMLIMIT=128MiB` caps peak heap at 118 MB while keeping total STW at 1.21 ms.
