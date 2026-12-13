# Runbook: cluster YELLOW/RED with unassigned shards after a node loss

Representative scenario, written as a runbook. No employer data.

## 1. Detect
Watcher (or the health-check script) reports `status: yellow`, `unassigned_shards > 0`.
PagerDuty pages on RED only; YELLOW opens a ticket, because replicas missing is
degraded, not down.

## 2. Triage
```
GET _cluster/health?filter_path=status,number_of_nodes,unassigned_shards
GET _cat/nodes?v&h=name,node.role,heap.percent,disk.used_percent
GET _cat/shards?v&h=index,shard,prirep,state,unassigned.reason&s=state
GET _cluster/allocation/explain
```
Typical findings and what they mean:
- `NODE_LEFT`: an EC2 instance was replaced or failed a health check.
- `the node is above the high watermark`: remaining nodes are too full to take replicas.
- `max_retry`: allocation failed 5 times; the cluster has stopped trying.

## 3. Fix
- Node coming back soon (planned restart): leave the default
  `index.unassigned.node_left.delayed_timeout` (1m) or raise it during maintenance
  so the cluster does not copy terabytes for a short outage.
- Node gone for good: let replicas rebuild on the remaining nodes; replace the node.
- Disk watermark: free space (delete expired indices, move data to warm) before
  allocation can continue; do not raise the watermark as the first move.
- After fixing the cause of `max_retry`:
  `POST _cluster/reroute?retry_failed=true`
- RED with a lost primary and no replica: restore that index from the latest
  snapshot (`POST _snapshot/<repo>/<snap>/_restore` with `indices`).

## 4. Prevent
- Shard allocation awareness across availability zones
  (`cluster.routing.allocation.awareness.attributes: zone`) so a primary and its
  replica never sit in the same AZ.
- Capacity alert at 75% disk, well before the 85% low watermark.
- SLM snapshots verified by a periodic test restore.
