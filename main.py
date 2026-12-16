#!/usr/bin/env python3
"""CPython refcounting vs. cyclic GC benchmark."""

import gc
import time
import tracemalloc


class Node:
    __slots__ = ("id", "peer")

    def __init__(self, obj_id, peer=None):
        self.id = obj_id
        self.peer = peer


def mb(n):
    return n / (1024 * 1024)


def part_a_when_freed(count=500_000):
    print("=== Part A: When is memory freed? (500k objects) ===")

    # 1. Acyclic: freed immediately on del (refcount -> 0).
    gc.collect()
    gc.disable()
    tracemalloc.clear_traces()
    objs = [Node(i) for i in range(count)]
    alloc_mb = mb(tracemalloc.get_traced_memory()[0])
    del objs
    after_del_mb = mb(tracemalloc.get_traced_memory()[0])
    collected = gc.collect()
    gc.enable()
    print(f"Acyclic: alloc={alloc_mb:.1f} MB -> after del={after_del_mb:.2f} MB -> gc.collect()={collected}")

    # 2. Cyclic: stays in memory after del until gc.collect().
    gc.collect()
    gc.disable()
    tracemalloc.clear_traces()
    pairs = []
    for i in range(count // 2):
        a = Node(i * 2)
        b = Node(i * 2 + 1, a)
        a.peer = b
        pairs.append((a, b))
    alloc_mb = mb(tracemalloc.get_traced_memory()[0])
    del a, b, pairs
    after_del_mb = mb(tracemalloc.get_traced_memory()[0])
    collected = gc.collect()
    after_gc_mb = mb(tracemalloc.get_traced_memory()[0])
    gc.enable()
    print(f"Cyclic:  alloc={alloc_mb:.1f} MB -> after del={after_del_mb:.2f} MB -> after gc={after_gc_mb:.2f} MB (collected={collected})")


def part_b_stream(total=1_000_000, ring_size=50_000, cyclic=False):
    gc.enable()
    gc.collect()
    tracemalloc.clear_traces()
    tracemalloc.reset_peak()

    t0 = time.perf_counter()
    ring = [None] * ring_size

    if not cyclic:
        for i in range(total):
            ring[i % ring_size] = Node(i)
    else:
        for i in range(0, total, 2):
            a = Node(i)
            b = Node(i + 1, a)
            a.peer = b
            ring[(i // 2) % ring_size] = a

    _, peak = tracemalloc.get_traced_memory()
    wall_ms = (time.perf_counter() - t0) * 1000
    label = "Cyclic " if cyclic else "Acyclic"
    print(f"{label} stream (1M): peak={mb(peak):.2f} MB, wall={wall_ms:.1f} ms")


def main():
    tracemalloc.start()
    part_a_when_freed()
    print("\n=== Part B: Streaming 1M objects (auto GC on) ===")
    part_b_stream(cyclic=False)
    part_b_stream(cyclic=True)
    tracemalloc.stop()


if __name__ == "__main__":
    main()
