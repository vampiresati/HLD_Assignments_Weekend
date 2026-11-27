
import hashlib


"""
Exercise 02 - Sharding with hash % N

Run:
    python hash_sharding.py

Partitioning (exercise 01) split the table but kept it on ONE machine.

QuickBite now has too many users for one database server, so user profiles
are spread across N database servers (shards).

The simplest router is:

    shard = hash(key) % N

You will build that router and a small sharded key-value store, then
measure what happens when we add one more shard.
"""


# Given: a stable hash.
# Unlike Python's built-in hash(), this produces a consistent result
# across different Python processes.
def stable_hash(key: str) -> int:

    digest = hashlib.md5(key.encode("utf-8")).digest()

    h = 0

    for i in range(8):
        h = (h << 8) | (digest[i] & 0xff)

    return h


# ---------------------------------------------------------------------
# TODO(1): return the shard number (0 .. n-1) for this key.
# Use stable_hash(key) and modulo so hashes map to valid shard numbers.
# ---------------------------------------------------------------------
def shard_for(key: str, n: int) -> int:
    return stable_hash(key)%n


"""
N shards.

Each shard is just a Python dictionary standing in for a database server.
"""


class ShardedStore:

    def __init__(self, n: int):

        self.shards = []

        for i in range(n):
            self.shards.append({})

    # -----------------------------------------------------------------
    # TODO(2): store the value on the shard that owns the key.
    # -----------------------------------------------------------------
    def put(self, key: str, value: str) -> None:
        n=len(self.shards)
        shard_key=shard_for(key,n)
        self.shards[shard_key][key] = value


    # -----------------------------------------------------------------
    # TODO(3): read the value from the shard that owns the key.
    # Look in ONE shard only; that is the whole point of a router.
    # Return None if the key is not there.
    # -----------------------------------------------------------------
    def get(self, key: str) -> str | None:
        n=len(self.shards)

        shard_key=shard_for(key,n)
        return self.shards[shard_key].get(key)
    """
    Given: how many keys each shard holds.
    """

    def loads(self) -> list[int]:
        return [len(shard) for shard in self.shards]


# ---------------------------------------------------------------------
# TODO(4): RESHARDING COST.
#
# We go from old_n shards to new_n shards.
# Count how many of keys would live on a DIFFERENT shard number
# afterwards (those keys must be copied over the network).
# ---------------------------------------------------------------------
def count_moved_keys(
    keys: list[str],
    old_n: int,
    new_n: int
) -> int:

    moved = 0
    for key in keys:
        old_shard = shard_for(key, old_n)
        new_shard = shard_for(key, new_n)
        if old_shard != new_shard:
            moved += 1
    return moved

# ======================= CHECKER (don't edit below) =======================


def user_keys(count: int) -> list[str]:

    keys = []

    for i in range(1, count + 1):
        keys.append(f"user:{i}")

    return keys


passed = 0
failed = 0


def check(name, test):

    global passed, failed

    try:
        test()
        passed += 1
        print(f"  PASS  {name}")

    except NotImplementedError as e:
        failed += 1
        print(f"  ....  {name}   (not done yet: {e})")

    except Exception as e:
        failed += 1
        print(f"  FAIL  {name}\n        -> {e}")


def expect(condition: bool, msg: str):

    if not condition:
        raise AssertionError(msg)


def expect_eq(expected, actual, what: str):

    if expected != actual:
        raise AssertionError(
            f"{what}: expected {expected} but got {actual}"
        )


def summary():

    print(f"\n  {passed} passed, {failed} remaining\n")

    if failed == 0:
        print("  All checks pass. Now answer the questions in README.md.\n")


def main():

    print("\nExercise 02 - Hash Sharding\n")

    # ---------------------------------------------------------------
    # TODO 1: shard_for is in range and always gives the same answer
    # ---------------------------------------------------------------

    def test_shard_for():

        for k in user_keys(1000):

            s = shard_for(k, 4)

            expect(
                s >= 0 and s < 4,
                f"{k} went to shard {s}"
            )

            expect_eq(
                s,
                shard_for(k, 4),
                "same key twice"
            )

        expect_eq(
            0,
            shard_for("user:42", 4),
            "user:42 with 4 shards"
        )

    check(
        "TODO 1: shardFor is in range and always gives the same answer",
        test_shard_for
    )

    # ---------------------------------------------------------------
    # TODO 2 + 3: put then get returns the value
    # ---------------------------------------------------------------

    def test_put_get():

        db = ShardedStore(4)

        db.put("user:7", "Asha, Bangalore")
        db.put("user:8", "Rohit, Pune")

        expect_eq(
            "Asha, Bangalore",
            db.get("user:7"),
            "user:7"
        )

        expect_eq(
            "Rohit, Pune",
            db.get("user:8"),
            "user:8"
        )

        expect_eq(
            None,
            db.get("user:999"),
            "missing key"
        )

    check(
        "TODO 2+3: put then get returns the value",
        test_put_get
    )

    # ---------------------------------------------------------------
    # TODO 2: each key is stored on exactly one shard
    # ---------------------------------------------------------------

    def test_one_shard_per_key():

        db = ShardedStore(4)

        for k in user_keys(500):
            db.put(k, "profile")

        expect_eq(
            500,
            sum(db.loads()),
            "total keys across shards"
        )

        for k in user_keys(500):

            copies = 0

            for shard in db.shards:

                if k in shard:
                    copies += 1

            expect_eq(
                1,
                copies,
                f"copies of {k}"
            )

    check(
        "TODO 2: each key is stored on exactly one shard",
        test_one_shard_per_key
    )

    # ---------------------------------------------------------------
    # TODO 2: 20,000 users spread evenly over 4 shards
    # ---------------------------------------------------------------

    def test_even_distribution():

        db = ShardedStore(4)

        for k in user_keys(20_000):
            db.put(k, "profile")

        loads = db.loads()

        print(f"        keys per shard: {loads}")

        for load in loads:

            expect(
                load > 4500 and load < 5500,
                f"a shard has {load} keys; expected about 5000"
            )

    check(
        "TODO 2: 20,000 users spread evenly over 4 shards",
        test_even_distribution
    )

    # ---------------------------------------------------------------
    # TODO 4: going from 4 to 5 shards moves most keys
    # ---------------------------------------------------------------

    def test_resharding_4_to_5():

        keys = user_keys(20_000)

        moved = count_moved_keys(keys, 4, 5)

        pct = 100.0 * moved / len(keys)

        print(
            f"        4 -> 5 shards moved "
            f"{moved} of {len(keys)} keys ({pct:.0f}%)"
        )

        expect(
            pct > 70,
            f"expected more than 70% to move, got {pct}"
        )

        expect_eq(
            0,
            count_moved_keys(keys, 4, 4),
            "same shard count moves nothing"
        )

    check(
        "TODO 4: going from 4 to 5 shards moves most keys",
        test_resharding_4_to_5
    )

    # ---------------------------------------------------------------
    # TODO 4: doubling 4 -> 8 moves about half
    # ---------------------------------------------------------------

    def test_resharding_4_to_8():

        keys = user_keys(20_000)

        pct = (
            100.0 * count_moved_keys(keys, 4, 8) / len(keys)
        )

        print(
            f"        4 -> 8 shards moved {pct:.0f}% of keys"
        )

        expect(
            pct > 45 and pct < 55,
            f"expected about 50%, got {pct}"
        )

    check(
        "TODO 4: doubling 4 -> 8 moves about half",
        test_resharding_4_to_8
    )

    summary()


if __name__ == "__main__":
    main()
