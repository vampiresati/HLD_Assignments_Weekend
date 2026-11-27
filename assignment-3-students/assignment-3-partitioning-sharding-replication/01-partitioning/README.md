# 01 · Partitioning

**Level:** Easy · **Time:** 30 min · **File:** `Partitioning.java`

## The story

QuickBite's `orders` table has 50 million rows. The finance team runs "orders between April 10 and May 20" every morning, and the query reads the whole table. Before buying more servers, the team splits the table into **partitions** inside the same PostgreSQL database.

## The idea

A partition is a smaller table that holds some of the rows. The **partition key** decides which partition a row goes to. There are three common ways to choose:

```mermaid
flowchart TB
    O["orders table<br/>50M rows"]:::pink
    O -->|"RANGE by month"| R1["orders_2026_01"]:::yellow
    O --> R2["orders_2026_02"]:::yellow
    O --> R3["... orders_2026_12"]:::yellow
    O -->|"LIST by region"| L1["orders_south<br/>Bangalore · Chennai · Hyderabad"]:::lime
    O --> L2["orders_north"]:::lime
    O --> L3["orders_west"]:::lime
    O -->|"HASH by userId % 4"| H1["orders_p0"]:::cyan
    O --> H2["orders_p1 · p2 · p3"]:::cyan

    classDef pink fill:#FF3CAC,stroke:#B0006D,color:#fff,stroke-width:2px
    classDef yellow fill:#FFE600,stroke:#A89600,color:#000,stroke-width:2px
    classDef lime fill:#A3FF12,stroke:#5C9900,color:#000,stroke-width:2px
    classDef cyan fill:#00E5FF,stroke:#008A99,color:#000,stroke-width:2px
```

| Strategy | Good for | Weak at |
|---|---|---|
| **Range** (dates, IDs) | Range queries, dropping old data (`DROP` a month) | New rows all go to the latest partition |
| **List** (region, country) | Data that belongs to a place or category | Uneven sizes if one region is huge |
| **Hash** (userId) | Spreading rows evenly | Range queries must read every partition |

**Partition pruning** is the big win. If the table is range-partitioned by month and you ask for April 10 – May 20, the database only opens `orders_2026_04` and `orders_2026_05` and skips the other ten.

```mermaid
flowchart LR
    Q["WHERE created_at<br/>BETWEEN Apr 10 AND May 20"]:::violet --> P4["orders_2026_04 ✅ scanned"]:::lime
    Q --> P5["orders_2026_05 ✅ scanned"]:::lime
    Q -.-> PX["the other 10 months ❌ skipped"]:::grey

    classDef violet fill:#8F2BFF,stroke:#4E0099,color:#fff,stroke-width:2px
    classDef lime fill:#A3FF12,stroke:#5C9900,color:#000,stroke-width:2px
    classDef grey fill:#E0E0E0,stroke:#9E9E9E,color:#555,stroke-dasharray: 5 5
```

## Your TODOs

| TODO | Method | What it does |
|---|---|---|
| 1 | `rangePartition` | Date → `orders_YYYY_MM` |
| 2 | `listPartition` | City → region partition |
| 3 | `hashPartition` | userId → `orders_p{userId % n}` |
| 4 | `PartitionedTable.insert` | Put a row in its partition |
| 5 | `PartitionedTable.partitionsFor` | Which monthly partitions a date range needs (pruning) |

```bash
java Partitioning.java
```

## Think & answer

1. Finance wants "orders between April 10 and May 20". Which of the three strategies makes this query fast, and why does hash partitioning make it slow?
2. With range partitioning by month, every new order on Diwali night goes into the same partition. Is that a problem for one database? (Hint: think about what happens later when partitions become shards on different machines.)
3. QuickBite must delete orders older than 2 years. Compare `DELETE FROM orders WHERE created_at < ...` with dropping old monthly partitions.
4. Partitioning keeps everything on one server. Name one problem it solves and one problem it does **not** solve.

## In the real world

PostgreSQL supports all three: `PARTITION BY RANGE`, `PARTITION BY LIST`, `PARTITION BY HASH`. MySQL has the same. Both do partition pruning automatically when your `WHERE` uses the partition key.
