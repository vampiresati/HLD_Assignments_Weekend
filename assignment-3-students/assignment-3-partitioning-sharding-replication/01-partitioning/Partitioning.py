
from dataclasses import dataclass
from datetime import date
from collections import defaultdict
from typing import Callable
import random


class Partitioning:

    # --------------------------------------------------
    # Order record
    # Java: record Order(...)
    # Python: @dataclass
    # --------------------------------------------------

    @dataclass
    class Order:
        order_id: int
        user_id: int
        city: str
        created_at: date
        amount: int

    # --------------------------------------------------
    # TODO 1: RANGE partitioning by month
    # --------------------------------------------------
#         // ---------------------------------------------------------------------
#         // Every order goes to a partition named "orders_YYYY_MM".
#         // Example: 2026-03-14 -> "orders_2026_03"   (month is always 2 digits)
    @staticmethod
    def range_partition(created_at: date) -> str:
        Y=created_at.year
        M=created_at.month
        return f"orders_{Y}_{M:02d}"



    # --------------------------------------------------
    # TODO 2: LIST partitioning by region
    # --------------------------------------------------

    @staticmethod
    def list_partition(city: str) -> str:
        if city in ['Bangalore', 'Chennai', 'Hyderabad']:
            region='orders_south'
            return region
        elif city in ['Delhi', 'Jaipur', 'Lucknow']:
            region='orders_north'
            return region
        elif city in ['Mumbai', 'Pune', 'Ahmedabad']:
            region='orders_west'
            return region
        region='orders_default'
        return region
    # --------------------------------------------------
    # TODO 3: HASH partitioning by userId
    # --------------------------------------------------

    @staticmethod
    def hash_partition(user_id: int, n: int) -> str:
        if n <= 0:
            raise ValueError("Number of partitions must be positive")
        partition = user_id % n
        return f"orders_p{partition}"


    # --------------------------------------------------
    # PartitionedTable
    # --------------------------------------------------

    class PartitionedTable:

        def __init__(self, partitioner: Callable):

            self.partitioner = partitioner

            self.partitions = {}

            self.partitions_scanned_last_query = 0

        # --------------------------------------------------
        # TODO 4: Insert order into correct partition
        # --------------------------------------------------

        def insert(self, order):
            partition_name=self.partitioner(order)
            if partition_name not in self.partitions:
                self.partitions[partition_name] = []
            self.partitions[partition_name].append(order)
        # --------------------------------------------------
        # TODO 5: Partition pruning
        # --------------------------------------------------

        def partitions_for(self, date_from: date, date_to: date):

            # TODO 5: Return partition names
            # One partition per month, oldest first
             if date_from > date_to:
                raise ValueError("date_from must be before or equal to date_to")
             partitions = []
             year = date_from.year
             month = date_from.month
             while (year, month) <= (date_to.year, date_to.month):
                partitions.append(f"orders_{year}_{month:02d}")
                if month == 12:
                    year += 1
                    month = 1
                else:
                    month += 1
             return partitions


        # --------------------------------------------------
        # GIVEN: Query by date range
        # --------------------------------------------------

        def query_by_date_range(self, date_from: date, date_to: date):

            result = []

            self.partitions_scanned_last_query = 0

            for partition_name in self.partitions_for(
                date_from, date_to
            ):

                rows = self.partitions.get(partition_name)

                if rows is None:
                    continue

                self.partitions_scanned_last_query += 1

                for order in rows:

                    if date_from <= order.created_at <= date_to:
                        result.append(order)

            return result


# ==================================================
# CHECKER (converted from Java)
# ==================================================

CITIES = [
    "Bangalore", "Chennai", "Hyderabad",
    "Delhi", "Jaipur", "Lucknow",
    "Mumbai", "Pune", "Ahmedabad",
    "Kochi", "Indore"
]


def sample_orders():
    rng = random.Random(42)
    orders = []
    start = date(2026, 1, 1)
    for i in range(1, 12001):

        order = Partitioning.Order(
            order_id=i,
            user_id=1 + rng.randrange(3000),
            city=CITIES[rng.randrange(len(CITIES))],
            created_at=date.fromordinal(
                start.toordinal() + rng.randrange(365)
            ),
            amount=100 + rng.randrange(900)
        )

        orders.append(order)

    return orders


# ==================================================
# TEST HELPERS
# ==================================================

passed = 0
failed = 0


def expect(condition, message):

    if not condition:
        raise AssertionError(message)


def expect_eq(expected, actual, what):

    if expected != actual:
        raise AssertionError(
            f"{what}: expected {expected} but got {actual}"
        )


def check(name, test):

    global passed, failed

    try:
        test()
        passed += 1
        print(f"  PASS  {name}")

    except Exception as error:

        failed += 1
        print(f"  FAIL  {name}")
        print(f"        -> {error}")


# ==================================================
# TEST TODO 1
# ==================================================

def test_todo_1():

    expect_eq(
        "orders_2026_03",
        Partitioning.range_partition(date(2026, 3, 14)),
        "2026-03-14"
    )

    expect_eq(
        "orders_2026_11",
        Partitioning.range_partition(date(2026, 11, 1)),
        "2026-11-01"
    )

    expect_eq(
        "orders_2027_01",
        Partitioning.range_partition(date(2027, 1, 31)),
        "2027-01-31"
    )


# ==================================================
# TEST TODO 2
# ==================================================

def test_todo_2():

    expect_eq(
        "orders_south",
        Partitioning.list_partition("Bangalore"),
        "Bangalore"
    )

    expect_eq(
        "orders_north",
        Partitioning.list_partition("Jaipur"),
        "Jaipur"
    )

    expect_eq(
        "orders_west",
        Partitioning.list_partition("Pune"),
        "Pune"
    )

    expect_eq(
        "orders_default",
        Partitioning.list_partition("Kochi"),
        "Kochi"
    )


# ==================================================
# TEST TODO 3
# ==================================================

def test_todo_3():

    expect_eq(
        "orders_p2",
        Partitioning.hash_partition(10, 4),
        "userId 10, n=4"
    )

    expect_eq(
        "orders_p0",
        Partitioning.hash_partition(12, 4),
        "userId 12, n=4"
    )

    expect_eq(
        "orders_p3",
        Partitioning.hash_partition(-1, 4),
        "userId -1, n=4"
    )


# ==================================================
# TEST TODO 4: LIST PARTITIONING
# ==================================================

def test_todo_4_list():

    table = Partitioning.PartitionedTable(
        lambda order: Partitioning.list_partition(order.city)
    )

    all_orders = sample_orders()

    for order in all_orders:
        table.insert(order)

    expect_eq(
        {
            "orders_south",
            "orders_north",
            "orders_west",
            "orders_default"
        },
        set(table.partitions.keys()),
        "partition names"
    )

    total = sum(
        len(rows)
        for rows in table.partitions.values()
    )

    expect_eq(len(all_orders), total, "rows stored")

    for order in table.partitions["orders_west"]:

        expect(
            order.city in ["Mumbai", "Pune", "Ahmedabad"],
            f"{order.city} found in orders_west"
        )


# ==================================================
# TEST TODO 4: HASH PARTITIONING
# ==================================================

def test_todo_4_hash():

    table = Partitioning.PartitionedTable(
        lambda order: Partitioning.hash_partition(
            order.user_id, 4
        )
    )

    for order in sample_orders():
        table.insert(order)

    expect_eq(4, len(table.partitions), "number of partitions")

    for partition_name, rows in table.partitions.items():

        size = len(rows)

        expect(
            2400 < size < 3600,
            f"{partition_name} has {size} rows; expected about 3000"
        )


# ==================================================
# TEST TODO 5: PARTITIONS FOR DATE RANGE
# ==================================================

def test_todo_5_partitions():

    table = Partitioning.PartitionedTable(
        lambda order: Partitioning.range_partition(
            order.created_at
        )
    )

    expect_eq(
        [
            "orders_2026_01",
            "orders_2026_02",
            "orders_2026_03"
        ],
        table.partitions_for(
            date(2026, 1, 20),
            date(2026, 3, 2)
        ),
        "Jan 20 - Mar 2"
    )

    expect_eq(
        [
            "orders_2026_12",
            "orders_2027_01"
        ],
        table.partitions_for(
            date(2026, 12, 5),
            date(2027, 1, 5)
        ),
        "across year boundary"
    )

    expect_eq(
        ["orders_2026_06"],
        table.partitions_for(
            date(2026, 6, 1),
            date(2026, 6, 30)
        ),
        "single month"
    )


# ==================================================
# TEST TODO 5: PARTITION PRUNING QUERY
# ==================================================

def test_todo_5_query():

    table = Partitioning.PartitionedTable(
        lambda order: Partitioning.range_partition(
            order.created_at
        )
    )

    all_orders = sample_orders()

    for order in all_orders:
        table.insert(order)

    date_from = date(2026, 4, 10)
    date_to = date(2026, 5, 20)

    result = table.query_by_date_range(date_from, date_to)

    expected = [
        order for order in all_orders
        if date_from <= order.created_at <= date_to
    ]

    expect_eq(12, len(table.partitions), "partitions in table")

    expect_eq(
        2,
        table.partitions_scanned_last_query,
        "partitions scanned"
    )

    expect_eq(
        len(expected),
        len(result),
        "rows returned"
    )

    print(
        f"        scanned {table.partitions_scanned_last_query} "
        f"of 12 partitions; pruning skipped the other "
        f"{12 - table.partitions_scanned_last_query}"
    )


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    print("\nExercise 01 - Partitioning\n")

    check("TODO 1: range partition name by month", test_todo_1)

    check("TODO 2: list partition by region", test_todo_2)

    check("TODO 3: hash partition by userId", test_todo_3)

    check(
        "TODO 4: insert puts every row in the right partition",
        test_todo_4_list
    )

    check(
        "TODO 4: hash partitions are roughly even",
        test_todo_4_hash
    )

    check(
        "TODO 5: partitionsFor returns one partition per month",
        test_todo_5_partitions
    )

    check(
        "TODO 5: pruning scans 2 of 12 partitions",
        test_todo_5_query
    )

    print(f"\n  {passed} passed, {failed} remaining\n")
