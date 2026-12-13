#!/usr/bin/env python3
"""Elasticsearch health check for on-call use.

Pulls cluster health, node heap/disk and unassigned shards from the CAT and
cluster APIs, explains why shards are unassigned, and prints a short report.
Exit code: 0 green, 1 yellow, 2 red or unreachable - so it can run from cron,
Jenkins or a Kubernetes CronJob and fail loudly.

Usage:
    python3 es_health_check.py --url http://localhost:9200 [--api-key KEY]
                               [--heap-warn 85] [--disk-warn 80]
Standard library only.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request


def call(base, path, api_key=None, method="GET", body=None):
    req = urllib.request.Request(base.rstrip("/") + path, method=method)
    req.add_header("Accept", "application/json")
    if api_key:
        req.add_header("Authorization", f"ApiKey {api_key}")
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, data=data, timeout=15) as resp:
        return json.loads(resp.read() or b"null")


def explain(base, api_key, shard):
    """Ask the cluster why one specific shard is unassigned."""
    try:
        res = call(base, "/_cluster/allocation/explain", api_key, "POST",
                   {"index": shard["index"], "shard": int(shard["shard"]),
                    "primary": shard["prirep"] == "p"})
        return res.get("allocate_explanation") or res.get("unassigned_info", {}).get("reason", "unknown")
    except urllib.error.HTTPError as e:
        return f"explain failed: HTTP {e.code}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:9200")
    ap.add_argument("--api-key")
    ap.add_argument("--heap-warn", type=int, default=85)
    ap.add_argument("--disk-warn", type=int, default=80)
    a = ap.parse_args()

    try:
        health = call(a.url, "/_cluster/health", a.api_key)
        nodes = call(a.url, "/_cat/nodes?format=json&h=name,node.role,heap.percent,disk.used_percent,cpu", a.api_key)
        shards = call(a.url, "/_cat/shards?format=json&h=index,shard,prirep,state,unassigned.reason", a.api_key)
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"CRITICAL: cannot reach {a.url}: {e}")
        return 2

    status = health["status"]
    print(f"Cluster {health['cluster_name']}: {status.upper()} | nodes {health['number_of_nodes']} | "
          f"active shards {health['active_shards_percent_as_number']:.1f}% | "
          f"unassigned {health['unassigned_shards']} | pending tasks {health['number_of_pending_tasks']}")

    print("\nNodes")
    for n in sorted(nodes, key=lambda n: n["name"]):
        heap = int(n["heap.percent"] or 0)
        disk = float(n["disk.used_percent"] or 0)
        flags = []
        if heap >= a.heap_warn:
            flags.append("HEAP")
        if disk >= a.disk_warn:
            flags.append("DISK")
        print(f"  {n['name']:<24} roles={n['node.role']:<10} heap={heap:>3}% disk={disk:>5.1f}% "
              f"cpu={n['cpu']:>3}% {' '.join('!' + f for f in flags)}")

    unassigned = [s for s in shards if s["state"] == "UNASSIGNED"]
    if unassigned:
        print(f"\nUnassigned shards ({len(unassigned)}) - first 5 explained")
        for s in unassigned[:5]:
            kind = "primary" if s["prirep"] == "p" else "replica"
            print(f"  {s['index']}[{s['shard']}] {kind} reason={s['unassigned.reason']}")
            print(f"    -> {explain(a.url, a.api_key, s)}")

    return {"green": 0, "yellow": 1}.get(status, 2)


if __name__ == "__main__":
    sys.exit(main())
