# What changes in production

The demo turns security off so it starts with one command. In production:

- **Security:** TLS on HTTP and transport layers, RBAC roles per team
  (read-only dashboards, ingest-only API keys for Logstash and agents), no
  shared superuser accounts.
- **Topology:** dedicated master-eligible nodes (3), hot and warm data tiers,
  shard allocation awareness across availability zones.
- **Ingest:** Logstash and Elastic Agent authenticate with API keys; Logstash
  runs with persistent queues and the dead-letter queue is reviewed weekly.
- **ILM:** use `elasticsearch/ilm-policy.json` (hot/warm/cold/frozen on S3)
  instead of the single-node demo policy.
- **Snapshots:** S3 repository (`elasticsearch/s3-repository.json`) with an IAM
  role on the nodes, not access keys in the keystore.
- **Alerting:** PagerDuty routing key stored as a secret; pages only for
  customer impact or data loss risk, everything else goes to tickets.
