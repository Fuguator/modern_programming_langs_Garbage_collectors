# Garbage Collector Design Trade-offs: Go vs. JVM & CPython

**Course:** Runtime and Memory Models · Garbage Collection and Reference Counting

An academic study and reproducible empirical benchmark comparing **Go’s concurrent, non-generational garbage collector** (including Go 1.26’s **Green Tea GC**) against the **JVM** (OpenJDK 25: `Parallel GC`, `G1 GC`, `Generational ZGC`) and **CPython** (reference counting + generational cyclic GC).

> **Research Question:** *Is Go’s non-generational design (Hudson, 2018) convincing, what hardware bottleneck does Green Tea GC (Go 1.26) target, and how do Go, JVM, and CPython memory-management trade-offs behave under matched empirical workloads?*

---

## Branch Structure

This repository is organized into **4 branches** — `main` holds the overall project documentation, and each runtime lives in its own dedicated branch (benchmark source file, `.gitignore`, and `README.md` with run results and chart):

| Branch | Runtime / Scope | Owner | Files in Branch |
|---|---|---|---|
| `main` | Project overview & summary | All | `README.md`, `presentation_full.pptx` |
| `go` | Go (Concurrent, Non-Generational GC + Green Tea GC) | Student 1 — `Fuad Abbasov` | `main.go`, `go.mod`, `README.md`, `.gitignore` |
| `jvm` | JVM OpenJDK 25 (`Parallel GC`, `G1 GC`, `Generational ZGC`) | Student 2 — `Emil Kaybelev` | `Main.java`, `README.md`, `.gitignore` |
| `python` | CPython (Reference Counting + Generational Cyclic GC) | Student 3 — `Hebib Abdullazade` | `main.py`, `README.md`, `.gitignore` |

To inspect or run a specific runtime, switch to its branch:

```bash
git checkout go      # Go GC benchmark
git checkout jvm     # JVM (OpenJDK 25) GC benchmark
git checkout python  # CPython refcounting & cyclic GC benchmark
```

---

## Cross-Runtime Summary Chart (Matched 500k Live + 20M Churn: Go vs. JVM)

```mermaid
xychart-beta
    title "Matched Workload (Go vs. JVM): Wall Time (ms) & Total STW (ms)"
    x-axis ["Go GOGC=100", "Go GOMEMLIMIT", "JVM Parallel", "JVM G1", "JVM Gen ZGC"]
    y-axis "Time (ms)" 0 --> 480
    bar [435.6, 467.3, 192.1, 206.8, 177.6]
    line [1.67, 1.21, 96.13, 84.28, 0.29]
```

> **Bars:** Wall Time (ms) · **Line:** Total STW Pause Time (ms).
