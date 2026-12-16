# JVM Garbage Collector Benchmark (`jvm` branch)

**Part of:** *Garbage Collector Design Trade-offs: Go vs. JVM & CPython* (ASOIU, 2026)  
**Owner:** Student 2 — `[Student 2 Name]`

## Scope
- Generational tracing GC trade-offs: Young vs. Old isolation, TLAB bump-pointer allocation, write barriers, Card Tables / Remembered Sets, and compaction.
- OpenJDK 25 LTS collector spectrum: `Parallel GC`, `G1 GC`, and `Generational ZGC`.
- Identical workload to the Go benchmark (500k retained `SmallObj` + 20M short-lived objects through a 250k ring buffer).

## Structure
```text
.
├── .gitignore
├── README.md
└── Main.java
```

## How to Run
```bash
javac Main.java

java -Xms256m -Xmx512m -XX:+UseParallelGC -Xlog:gc Main
java -Xms256m -Xmx512m -XX:+UseG1GC       -Xlog:gc Main
java -Xms256m -Xmx512m -XX:+UseZGC        -Xlog:gc Main
```

## Benchmark Output (OpenJDK 25.0.1 LTS · `darwin/arm64` · 500k live + 20M churn)

Example stdout (`G1 GC`):
```text
Wall:     206.8 ms
GC count: 10 (time: 84 ms)
Heap:     128.0 MB
```

| Collector | GC Cycles | Peak Heap (MB) | Wall Time (ms) | Process CPU (ms) | Max STW (ms) | Total STW (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `Parallel GC` | 11 (0 Old) | 270 | **192.1** | 494.0 | 16.877 | 96.13 |
| `G1 GC` (default) | 10 (0 Old) | 367 | 206.8 | 451.3 | 11.955 | 84.28 |
| `Generational ZGC` | 10 (45 pauses) | 298 | **177.6** | 562.4 | **0.021** | **0.29** |

## Chart: OpenJDK 25 Collectors (Wall Time vs. Total STW Pause)

```mermaid
xychart-beta
    title "OpenJDK 25 Collectors: Wall Time (ms) vs. Total STW (ms)"
    x-axis ["Parallel GC", "G1 GC", "Generational ZGC"]
    y-axis "Time (ms)" 0 --> 220
    bar [192.1, 206.8, 177.6]
    line [96.13, 84.28, 0.29]
```

> **Bars:** Wall Time (ms) · **Line:** Total STW Pause Time (ms). Generational ZGC reduces total STW from ~84–96 ms down to **0.29 ms** (max pause **0.021 ms** = 21 µs) at a modest CPU trade-off.
