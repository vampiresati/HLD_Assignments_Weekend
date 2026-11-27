# 02 · Hash sharding (`hash % N`)

**Level:** Easy · **Time:** 30 min · **File:** `HashSharding.java`

## The story

Partitioning helped, but QuickBite now has 40 million user profiles and one server cannot hold them or keep up with the reads. The team puts users on **4 database servers**. Every request needs to know which server holds `user:42`. That job belongs to the **router**.

## The idea

```mermaid
flowchart LR
    K["user:42"]:::pink --> H["hash(user:42)"]:::orange --> M["% 4 = 0"]:::yellow
    M --> S0["shard 0 ✅"]:::lime
    M -.-> S1["shard 1"]:::grey
    M -.-> S2["shard 2"]:::grey
    M -.-> S3["shard 3"]:::grey

    classDef pink fill:#FF3CAC,stroke:#B0006D,color:#fff,stroke-width:2px
    classDef orange fill:#FF9F1C,stroke:#B35F00,color:#000,stroke-width:2px
    classDef yellow fill:#FFE600,stroke:#A89600,color:#000,stroke-width:2px
    classDef lime fill:#A3FF12,stroke:#5C9900,color:#000,stroke-width:2px
    classDef grey fill:#E0E0E0,stroke:#9E9E9E,color:#555
```

`shard = hash(key) % N` is simple and spreads keys evenly. Every `get` goes to exactly one server.

**The catch.** The sale is coming, so the team adds a 5th server. Now it is `hash(key) % 5`, and most keys get a different answer:

```mermaid
flowchart LR
    subgraph before["4 shards"]
        A0["hash=13 → 13 % 4 = 1"]:::cyan
    end
    subgraph after["5 shards"]
        B0["hash=13 → 13 % 5 = 3"]:::red
    end
    before -->|"add 1 server"| after

    classDef cyan fill:#00E5FF,stroke:#008A99,color:#000,stroke-width:2px
    classDef red fill:#FF2E4D,stroke:#A3001A,color:#fff,stroke-width:2px
```

Every key whose shard number changed must be copied to another server while the app is live. You will measure how many.

## Your TODOs

| TODO | Method | What it does |
|---|---|---|
| 1 | `shardFor` | Key → shard number with `stableHash` and `floorMod` |
| 2 | `ShardedStore.put` | Write to the owning shard |
| 3 | `ShardedStore.get` | Read from the owning shard only |
| 4 | `countMovedKeys` | How many keys change shard when N changes |

```bash
java HashSharding.java
```

## Think & answer

1. Your checker printed the percentage of keys that moved for 4 → 5 and for 4 → 8. Write both numbers down. Why does doubling move fewer keys than adding one server?
2. Why do we use `stableHash` instead of Java's `String.hashCode()` or `Object.hashCode()`? What could go wrong if two app servers computed different hashes for the same key?
3. Partitioning (exercise 01) vs sharding: in one sentence each, what is the difference?
4. During resharding, a user updates their address. The key is halfway through being copied from shard 1 to shard 3. Which shard should the write go to? Describe one simple way to handle this.

## In the real world

Many companies start with `hash % N` (or a fixed number of "logical shards" that is much bigger than the number of servers, for example 1024, so a server can be added by moving whole logical shards). Exercise 03 shows the other common fix.
