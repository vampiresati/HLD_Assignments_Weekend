import java.time.LocalDate;
import java.time.YearMonth;
import java.util.*;
import java.util.function.Function;

/**
 * Exercise 01 - Partitioning (one database, one big table split into pieces)
 *
 * Run:   java Partitioning.java
 *
 * QuickBite's `orders` table has grown to millions of rows. Before we add more
 * machines, we first split the table INSIDE the same database into partitions.
 * You will write the three classic partitioning functions (range, list, hash)
 * and then use partition pruning so a date-range query only scans the
 * partitions it needs.
 *
 * Fill in every TODO. Then run the file; the checker at the bottom tells you
 * what passes.
 */
public class Partitioning {

    record Order(long orderId, long userId, String city, LocalDate createdAt, int amount) {}

    // ---------------------------------------------------------------------
    // TODO(1): RANGE partitioning by month.
    // Every order goes to a partition named "orders_YYYY_MM".
    // Example: 2026-03-14 -> "orders_2026_03"   (month is always 2 digits)
    // ---------------------------------------------------------------------
    static String rangePartition(LocalDate createdAt) {
        throw new UnsupportedOperationException("TODO 1");
    }

    // ---------------------------------------------------------------------
    // TODO(2): LIST partitioning by region.
    //   south: Bangalore, Chennai, Hyderabad   -> "orders_south"
    //   north: Delhi, Jaipur, Lucknow          -> "orders_north"
    //   west : Mumbai, Pune, Ahmedabad         -> "orders_west"
    //   any other city                         -> "orders_default"
    // Tip: a Map<String, String> from city to partition keeps this tidy.
    // ---------------------------------------------------------------------
    static String listPartition(String city) {
        throw new UnsupportedOperationException("TODO 2");
    }

    // ---------------------------------------------------------------------
    // TODO(3): HASH partitioning by userId into n partitions.
    // Return "orders_p0" .. "orders_p{n-1}".
    // Use Math.floorMod(userId, n) so the result is never negative.
    // ---------------------------------------------------------------------
    static String hashPartition(long userId, int n) {
        throw new UnsupportedOperationException("TODO 3");
    }

    /** A table that stores rows in partitions. The partitioner decides where a row goes. */
    static class PartitionedTable {
        final Function<Order, String> partitioner;
        final Map<String, List<Order>> partitions = new TreeMap<>();
        int partitionsScannedLastQuery = 0;

        PartitionedTable(Function<Order, String> partitioner) { this.partitioner = partitioner; }

        // -----------------------------------------------------------------
        // TODO(4): insert the order into the partition chosen by `partitioner`.
        // Create the partition's list the first time you see it.
        // -----------------------------------------------------------------
        void insert(Order o) {
            throw new UnsupportedOperationException("TODO 4");
        }

        // -----------------------------------------------------------------
        // TODO(5): PARTITION PRUNING for a RANGE-partitioned (by month) table.
        // Return the partition names that could hold orders between `from`
        // and `to` (both inclusive), one per month, oldest first.
        // Example: 2026-01-20 .. 2026-03-02 -> [orders_2026_01, orders_2026_02, orders_2026_03]
        // Tip: YearMonth.from(date) and ym.plusMonths(1) make this easy.
        // -----------------------------------------------------------------
        List<String> partitionsFor(LocalDate from, LocalDate to) {
            throw new UnsupportedOperationException("TODO 5");
        }

        /** Given: scans only the pruned partitions and filters rows by date. */
        List<Order> queryByDateRange(LocalDate from, LocalDate to) {
            List<Order> out = new ArrayList<>();
            partitionsScannedLastQuery = 0;
            for (String p : partitionsFor(from, to)) {
                List<Order> rows = partitions.get(p);
                if (rows == null) continue;           // partition does not exist yet
                partitionsScannedLastQuery++;
                for (Order o : rows) {
                    if (!o.createdAt().isBefore(from) && !o.createdAt().isAfter(to)) out.add(o);
                }
            }
            return out;
        }
    }

    // ======================= CHECKER (don't edit below) =======================

    static final String[] CITIES = {"Bangalore", "Chennai", "Hyderabad", "Delhi", "Jaipur",
            "Lucknow", "Mumbai", "Pune", "Ahmedabad", "Kochi", "Indore"};

    static List<Order> sampleOrders() {
        Random r = new Random(42);
        List<Order> list = new ArrayList<>();
        LocalDate start = LocalDate.of(2026, 1, 1);
        for (int i = 1; i <= 12_000; i++) {
            list.add(new Order(i, 1 + r.nextInt(3000), CITIES[r.nextInt(CITIES.length)],
                    start.plusDays(r.nextInt(365)), 100 + r.nextInt(900)));
        }
        return list;
    }

    public static void main(String[] args) {
        System.out.println("\nExercise 01 - Partitioning\n");

        check("TODO 1: range partition name by month", () -> {
            expectEq("orders_2026_03", rangePartition(LocalDate.of(2026, 3, 14)), "2026-03-14");
            expectEq("orders_2026_11", rangePartition(LocalDate.of(2026, 11, 1)), "2026-11-01");
            expectEq("orders_2027_01", rangePartition(LocalDate.of(2027, 1, 31)), "2027-01-31");
        });

        check("TODO 2: list partition by region", () -> {
            expectEq("orders_south", listPartition("Bangalore"), "Bangalore");
            expectEq("orders_north", listPartition("Jaipur"), "Jaipur");
            expectEq("orders_west", listPartition("Pune"), "Pune");
            expectEq("orders_default", listPartition("Kochi"), "Kochi");
        });

        check("TODO 3: hash partition by userId", () -> {
            expectEq("orders_p2", hashPartition(10, 4), "userId 10, n=4");
            expectEq("orders_p0", hashPartition(12, 4), "userId 12, n=4");
            expectEq("orders_p3", hashPartition(-1, 4), "userId -1, n=4 (must not be negative)");
        });

        check("TODO 4: insert puts every row in the right partition", () -> {
            PartitionedTable t = new PartitionedTable(o -> listPartition(o.city()));
            List<Order> all = sampleOrders();
            all.forEach(t::insert);
            expectEq(Set.of("orders_south", "orders_north", "orders_west", "orders_default"),
                    t.partitions.keySet(), "partition names");
            int total = t.partitions.values().stream().mapToInt(List::size).sum();
            expectEq(all.size(), total, "rows stored");
            for (Order o : t.partitions.get("orders_west"))
                expect(Set.of("Mumbai", "Pune", "Ahmedabad").contains(o.city()), o.city() + " found in orders_west");
        });

        check("TODO 4: hash partitions are roughly even", () -> {
            PartitionedTable t = new PartitionedTable(o -> hashPartition(o.userId(), 4));
            sampleOrders().forEach(t::insert);
            expectEq(4, t.partitions.size(), "number of hash partitions");
            for (var e : t.partitions.entrySet()) {
                int size = e.getValue().size();
                expect(size > 2400 && size < 3600, e.getKey() + " has " + size + " rows; expected about 3000");
            }
        });

        check("TODO 5: partitionsFor returns one partition per month", () -> {
            PartitionedTable t = new PartitionedTable(o -> rangePartition(o.createdAt()));
            expectEq(List.of("orders_2026_01", "orders_2026_02", "orders_2026_03"),
                    t.partitionsFor(LocalDate.of(2026, 1, 20), LocalDate.of(2026, 3, 2)), "Jan 20 - Mar 2");
            expectEq(List.of("orders_2026_12", "orders_2027_01"),
                    t.partitionsFor(LocalDate.of(2026, 12, 5), LocalDate.of(2027, 1, 5)), "across a year boundary");
            expectEq(List.of("orders_2026_06"),
                    t.partitionsFor(LocalDate.of(2026, 6, 1), LocalDate.of(2026, 6, 30)), "single month");
        });

        check("TODO 5: pruning scans 2 of 12 partitions and returns the right rows", () -> {
            PartitionedTable t = new PartitionedTable(o -> rangePartition(o.createdAt()));
            List<Order> all = sampleOrders();
            all.forEach(t::insert);
            LocalDate from = LocalDate.of(2026, 4, 10), to = LocalDate.of(2026, 5, 20);
            List<Order> got = t.queryByDateRange(from, to);
            long expected = all.stream().filter(o -> !o.createdAt().isBefore(from) && !o.createdAt().isAfter(to)).count();
            expectEq(12, t.partitions.size(), "partitions in table");
            expectEq(2, t.partitionsScannedLastQuery, "partitions scanned");
            expectEq((int) expected, got.size(), "rows returned");
            System.out.println("        scanned " + t.partitionsScannedLastQuery
                    + " of 12 partitions; pruning skipped the other " + (12 - t.partitionsScannedLastQuery));
        });

        summary();
    }

    static int passed = 0, failed = 0;

    static void check(String name, Runnable test) {
        try {
            test.run();
            passed++;
            System.out.println("  PASS  " + name);
        } catch (UnsupportedOperationException e) {
            failed++;
            System.out.println("  ....  " + name + "   (not done yet: " + e.getMessage() + ")");
        } catch (Throwable e) {
            failed++;
            System.out.println("  FAIL  " + name + "\n        -> " + e.getMessage());
        }
    }

    static void expect(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    static void expectEq(Object expected, Object actual, String what) {
        if (!Objects.equals(expected, actual))
            throw new AssertionError(what + ": expected " + expected + " but got " + actual);
    }

    static void summary() {
        System.out.println("\n  " + passed + " passed, " + failed + " remaining\n");
        if (failed == 0) System.out.println("  All checks pass. Now answer the questions in README.md.\n");
        System.exit(failed == 0 ? 0 : 1);
    }
}
