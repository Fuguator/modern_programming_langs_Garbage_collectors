# CPython Reference Counting & Cyclic GC Benchmark (`python` branch)

**Part of:** *Garbage Collector Design Trade-offs: Go vs. JVM & CPython* (ASOIU, 2026)  
**Owner:** `[Habib Abdullazade]`

## Scope
- CPython memory model: heap-boxed `PyObject` (`ob_refcnt`, `ob_type`), `PyGC_Head` container overhead, deterministic deallocation for acyclic graphs, and free-threading (**PEP 703**) implications.
- Why reference counting fails on reference cycles (`a ↔ b`), generational cyclic GC (`Gen0/Gen1/Gen2`), shadow `gc_ref` traversal, and Gen2 promotion spikes.

## Structure
```text
.
├── .gitignore
├── README.md
└── main.py
```

## How to Run
```bash
python3 main.py
```

## Benchmark Output (CPython 3.15.2 · `darwin/arm64` · `tracemalloc`)

Example stdout:
```text
=== Part A: When is memory freed? (500k objects) ===
Acyclic: alloc=61.1 MB -> after del=0.01 MB -> gc.collect()=0
Cyclic:  alloc=74.4 MB -> after del=57.28 MB -> after gc=0.00 MB (collected=500000)

=== Part B: Streaming 1M objects (auto GC on) ===
Acyclic stream (1M): peak=6.11 MB, wall=1002.3 ms
Cyclic  stream (1M): peak=42.28 MB, wall=1864.5 ms
```

| Experiment | Peak RAM (MB) | Retained after `del` (MB) | Wall Time (ms) | Collected by Cyclic GC |
|---|---:|---:|---:|---:|
| Part A · Acyclic (500k) | 61.13 | **0.01** | 607.2 | 0 |
| Part A · Cyclic (500k) | 74.38 | **57.28** | 1016.0 | 500,000 |
| Part B · Acyclic Stream (1M) | **6.11** | — | **1002.3** | 0 |
| Part B · Cyclic Stream (1M) | **42.28** (6.9×) | — | **1864.5** (1.9×) | 698,386 (3 Gen2 sweeps) |

## Chart: CPython Acyclic vs. Cyclic Memory Behavior

```mermaid
xychart-beta
    title "CPython Memory: Part A (After del) & Part B (1M Stream Peak) in MB"
    x-axis ["Part A: Acyclic (after del)", "Part A: Cyclic (after del)", "Part B: Acyclic (peak)", "Part B: Cyclic (peak)"]
    y-axis "Memory (MB)" 0 --> 65
    bar [0.01, 57.28, 6.11, 42.28]
```

> Acyclic objects are reclaimed immediately on `del` (`ob_refcnt == 0`, 0.01 MB left). Cyclic pairs survive `del` (57.28 MB retained) and inflate streaming peak RAM by **6.9×** (42.28 MB vs. 6.11 MB) until Gen2 cyclic sweeps trigger.
