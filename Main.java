import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;

// JVM GC benchmark: 500k live SmallObj + 20M short-lived churn.
public class Main {

    static class SmallObj {
        long id, p0, p1, p2, p3;
        SmallObj next;

        SmallObj(long id, SmallObj next) {
            this.id = id;
            this.p0 = id;
            this.p1 = id + 1;
            this.p2 = id + 2;
            this.p3 = id + 3;
            this.next = next;
        }
    }

    static SmallObj[] keepLive;

    public static void main(String[] args) {
        int liveCount = 500_000;
        int ringSize = 250_000;
        int totalChurn = 20_000_000;

        long start = System.nanoTime();

        // 1. Long-lived objects (~32 MB).
        SmallObj[] live = new SmallObj[liveCount];
        SmallObj prev = null;
        for (int i = 0; i < liveCount; i++) {
            live[i] = new SmallObj(i, prev);
            prev = live[i];
        }
        keepLive = live;

        // 2. Short-lived churn through a ring buffer.
        SmallObj[] ring = new SmallObj[ringSize];
        long sum = 0;
        for (int i = 0; i < totalChurn; i++) {
            int slot = i % ringSize;
            if (ring[slot] != null) sum += ring[slot].id;
            SmallObj link = (slot > 0) ? ring[slot - 1] : null;
            ring[slot] = new SmallObj(i, link);
        }

        sum += live[liveCount - 1].id + ring[ringSize - 1].id;
        double wallMs = (System.nanoTime() - start) / 1_000_000.0;

        long gcCount = 0, gcTimeMs = 0;
        for (GarbageCollectorMXBean gc : ManagementFactory.getGarbageCollectorMXBeans()) {
            if (gc.getCollectionCount() > 0) gcCount += gc.getCollectionCount();
            if (gc.getCollectionTime() > 0) gcTimeMs += gc.getCollectionTime();
        }

        Runtime rt = Runtime.getRuntime();
        double usedMb = (rt.totalMemory() - rt.freeMemory()) / (1024.0 * 1024.0);

        System.out.printf("Wall:     %.1f ms%n", wallMs);
        System.out.printf("GC count: %d (time: %d ms)%n", gcCount, gcTimeMs);
        System.out.printf("Heap:     %.1f MB%n", usedMb);
        System.out.printf("Checksum: %d%n", sum);
    }
}
