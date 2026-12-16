package main

import (
	"fmt"
	"runtime"
	"time"
)

type SmallObj struct {
	ID      uint64
	Payload [4]uint64
	Next    *SmallObj
}

func newObj(id uint64, next *SmallObj) *SmallObj {
	return &SmallObj{
		ID: id, 
		Payload: [4]uint64{id, id + 1, id + 2, id + 3}, 
		Next:    next,
	}
}

func main() {
	const (
		liveCount  = 500_000
		ringSize   = 250_000
		totalChurn = 20_000_000
	)

	start := time.Now()

	live := make([]*SmallObj, liveCount)
	var prev *SmallObj
	for i := 0; i < liveCount; i++ {
		live[i] = newObj(uint64(i), prev)
		prev = live[i]
	}

	ring := make([]*SmallObj, ringSize)
	var sum uint64
	for i := 0; i < totalChurn; i++ {
		slot := i % ringSize
		if ring[slot] != nil {
			sum += ring[slot].ID
		}
		var link *SmallObj
		if slot > 0 {
			link = ring[slot-1]
		}
		ring[slot] = newObj(uint64(i), link)
	}

	sum += live[liveCount-1].ID + ring[ringSize-1].ID

	var m runtime.MemStats
	runtime.ReadMemStats(&m)

	fmt.Printf("Wall:        %.1f ms\n", float64(time.Since(start).Microseconds())/1000)
	fmt.Printf("GC cycles:   %d\n", m.NumGC)
	fmt.Printf("Heap alloc:  %.1f MB\n", float64(m.HeapAlloc)/(1024*1024))
	fmt.Printf("Total alloc: %.1f MB\n", float64(m.TotalAlloc)/(1024*1024))
	fmt.Printf("Checksum:    %d\n", sum)
}
