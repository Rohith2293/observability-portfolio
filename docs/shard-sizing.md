# Shard and node sizing: worked example

All inputs below are example assumptions, not figures from a specific employer.
Change them to real numbers and the method stays the same.

| Input | Example value |
|---|---|
| Raw ingest | 500 GB/day |
| Index size vs raw (after mappings + `best_compression`) | 1.1x |
| Replicas | 1 |
| Hot retention | 7 days |
| Warm retention | 23 days (days 8-30) |
| Target primary shard size | 30-50 GB |
| Usable disk per hot node (85% watermark headroom) | 2 TB of 2.4 TB |
| Usable disk per warm node | 8 TB of 9.6 TB |

## Hot tier
- Daily primary data: 500 x 1.1 = 550 GB
- Primaries per daily index at ~45 GB: 550 / 45 = 12.2 -> **12 primaries**
  (rollover on `max_primary_shard_size: 50gb` keeps this honest if volume grows)
- Hot storage with one replica: 550 x 2 x 7 = **7.7 TB**
- Hot nodes: 7.7 / 2 = 3.85 -> **4 nodes**; use **6** so 12 primaries spread evenly
  and the cluster still has room when one node is lost

## Warm tier
- Shrink to 1 shard per index, keep 1 replica: 550 x 2 x 23 = **25.3 TB**
- Warm nodes: 25.3 / 8 = 3.2 -> **4 nodes**

## Checks
- Shards per node stay well under the guidance of ~20 shards per GB of heap.
- Losing one hot node must not push the rest over the 85% disk watermark:
  7.7 TB / 5 nodes = 1.54 TB each, under the 2 TB usable. Pass.
- Cold/frozen data beyond 30 days moves to searchable snapshots on S3, which
  is where most of the storage saving comes from (see the ILM policy).
