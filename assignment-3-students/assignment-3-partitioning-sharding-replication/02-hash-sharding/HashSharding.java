import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

/**
 * Exercise 02 - Sharding with hash % N
 *
 * Run:   java HashSharding.java
 *
 * Partitioning (exercise 01) split the table but kept it on ONE machine.
 * QuickBite now has too many users for one database server, so user profiles
 * are spread across N database servers (shards). The simplest router is:
 *
 *     shard = hash(key) % N
 *
 * You will build that router and a small sharded key-value store, then
 * measure what happens when we add one more shard. (Spoiler: it hurts.)
 */
public class HashSharding {

    /** Given: a stable hash. Unlike String.hashCode(), it spreads similar keys well. */
    static long stableHash(String key) {
        try {
            byte[] d = MessageDigest.getInstance("MD5").digest(key.getBytes(StandardCharsets.UTF_8));
            long h = 0;
            for (int i = 0; i < 8; i++) h = (h << 8) | (d[i] & 0xff);
            return h;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    // ---------------------------------------------------------------------
    // TODO(1): return the shard number (0 .. n-1) for this key.
    // Use stableHash(key) and Math.floorMod so negative hashes still work.
    // ---------------------------------------------------------------------
    static int shardFor(String key, int n) {
        throw new UnsupportedOperationException("TODO 1");
    }

    /** N shards. Each shard is just a HashMap standing in for a database server. */
    static class ShardedStore {
        final List<Map<String, String>> shards = new ArrayList<>();

        ShardedStore(int n) {
            for (int i = 0; i < n; i++) shards.add(new HashMap<>());
        }

        // -----------------------------------------------------------------
        // TODO(2): store the value on the shard that owns the key.
        // -----------------------------------------------------------------
        void put(String key, String value) {
            throw new UnsupportedOperationException("TODO 2");
        }

        // -----------------------------------------------------------------
        // TODO(3): read the value from the shard that owns the key.
        // Look in ONE shard only; that is the whole point of a router.
        // Return null if the key is not there.
        // -----------------------------------------------------------------
        String get(String key) {
            throw new UnsupportedOperationException("TODO 3");
        }

        /** Given: how many keys each shard holds. */
        int[] loads() {
            return shards.stream().mapToInt(Map::size).toArray();
        }
    }

    // ---------------------------------------------------------------------
    // TODO(4): RESHARDING COST.
    // We go from oldN shards to newN shards. Count how many of `keys` would
    // live on a DIFFERENT shard number afterwards (those keys must be copied
    // over the network to another server).
    // ---------------------------------------------------------------------
    static int countMovedKeys(List<String> keys, int oldN, int newN) {
        throw new UnsupportedOperationException("TODO 4");
    }

    // ======================= CHECKER (don't edit below) =======================

    static List<String> userKeys(int count) {
        List<String> keys = new ArrayList<>();
        for (int i = 1; i <= count; i++) keys.add("user:" + i);
        return keys;
    }

    public static void main(String[] args) {
        System.out.println("\nExercise 02 - Hash sharding\n");

        check("TODO 1: shardFor is in range and always gives the same answer", () -> {
            for (String k : userKeys(1000)) {
                int s = shardFor(k, 4);
                expect(s >= 0 && s < 4, k + " went to shard " + s);
                expectEq(s, shardFor(k, 4), "same key twice");
            }
            expectEq(0, shardFor("user:42", 4), "user:42 with 4 shards");
        });

        check("TODO 2+3: put then get returns the value", () -> {
            ShardedStore db = new ShardedStore(4);
            db.put("user:7", "Asha, Bangalore");
            db.put("user:8", "Rohit, Pune");
            expectEq("Asha, Bangalore", db.get("user:7"), "user:7");
            expectEq("Rohit, Pune", db.get("user:8"), "user:8");
            expectEq(null, db.get("user:999"), "missing key");
        });

        check("TODO 2: each key is stored on exactly one shard", () -> {
            ShardedStore db = new ShardedStore(4);
            for (String k : userKeys(500)) db.put(k, "profile");
            expectEq(500, Arrays.stream(db.loads()).sum(), "total keys across shards");
            for (String k : userKeys(500)) {
                int copies = 0;
                for (var shard : db.shards) if (shard.containsKey(k)) copies++;
                expectEq(1, copies, "copies of " + k);
            }
        });

        check("TODO 2: 20,000 users spread evenly over 4 shards", () -> {
            ShardedStore db = new ShardedStore(4);
            for (String k : userKeys(20_000)) db.put(k, "profile");
            int[] loads = db.loads();
            System.out.println("        keys per shard: " + Arrays.toString(loads));
            for (int l : loads) expect(l > 4500 && l < 5500, "a shard has " + l + " keys; expected about 5000");
        });

        check("TODO 4: going from 4 to 5 shards moves most keys", () -> {
            List<String> keys = userKeys(20_000);
            int moved = countMovedKeys(keys, 4, 5);
            double pct = 100.0 * moved / keys.size();
            System.out.printf("        4 -> 5 shards moved %d of %d keys (%.0f%%)%n", moved, keys.size(), pct);
            expect(pct > 70, "expected more than 70% to move, got " + pct);
            expectEq(0, countMovedKeys(keys, 4, 4), "same shard count moves nothing");
        });

        check("TODO 4: doubling 4 -> 8 moves about half", () -> {
            List<String> keys = userKeys(20_000);
            double pct = 100.0 * countMovedKeys(keys, 4, 8) / keys.size();
            System.out.printf("        4 -> 8 shards moved %.0f%% of keys%n", pct);
            expect(pct > 45 && pct < 55, "expected about 50%, got " + pct);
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
