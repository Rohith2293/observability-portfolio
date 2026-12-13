# Observability portfolio: Elastic Stack, OpenTelemetry, Dynatrace, AWS

Working samples from my day-to-day ELK/ESS platform work, rebuilt on synthetic
data. Nothing here comes from an employer's systems.

## Run it in 5 minutes

Needs Docker with about 4 GB of memory free.

```bash
git clone <this repo> && cd observability-portfolio
docker compose up -d --build
docker compose ps            # wait until elasticsearch is healthy and bootstrap exited 0
```

Then:

| What | Where |
|---|---|
| Kibana | http://localhost:5601 |
| Logs | Kibana > Discover > data view `logs-app-*` |
| Traces and service map | Kibana > Observability > APM > `checkout-service` |
| Demo service | http://localhost:8080/checkout |
| Cluster health report | `python3 scripts/es_health_check.py --url http://localhost:9200` |

The demo service sends itself about 5 requests a second with ~5% errors and
some slow payment calls, so data appears within a minute. Click a slow
transaction in APM, copy its trace ID, and search `trace.id : "<id>"` in
Discover to see the matching log lines.

Stop with `docker compose down` (add `-v` to delete the data).

## What's inside

| Folder | Sample | Shows |
|---|---|---|
| `logstash/` | Intake + two pipelines (JSON and legacy grok) | ECS normalisation, pipeline-to-pipeline routing, DLQ, persistent queue, data streams |
| `elasticsearch/` | ILM policy, index template, SLM policy, S3 repository | Hot/warm/cold/frozen lifecycle, rollover, retention and storage cost control |
| `alerting/` | Watcher -> PagerDuty Events API v2 webhook | Actionable alert with threshold, throttle and dedup key to limit alert fatigue |
| `scripts/` | `es_health_check.py`, `bootstrap.sh` | CAT APIs, allocation explain, exit codes for cron/Jenkins |
| `otel/` + `demo-app/` | OpenTelemetry Collector -> Elastic APM, instrumented Flask service | Distributed tracing, log-trace correlation via `trace.id` |
| `synthetics/` | Elastic Synthetics Playwright journey | Customer login check with a response-time budget |
| `rum/` | Elastic RUM agent setup | Real user monitoring linked to backend traces |
| `dynatrace/` | SLO definition, OneAgent rollout and Smartscape triage notes | Dynatrace practice next to Elastic |
| `deploy/` | Terraform (ECK operator, secrets) + Elastic Agent DaemonSet and RBAC | Running collection on EKS / OpenShift |
| `docs/` | Shard sizing, unassigned-shards runbook, production notes | How I size, operate and harden the platform |

## Demo vs production
Security is off in the demo so it starts with one command. See
`docs/production-notes.md` for TLS, RBAC, API keys, tiers and S3 snapshots.

Synthetics, RUM, Dynatrace and the Kubernetes files are reference samples. They
need a Kibana/Fleet endpoint, a Dynatrace tenant or a cluster to run against,
so they are not part of `docker compose up`.

## Candidate dashboard
`index.html` (also in `dashboard/`) is a single-page summary of this work,
including a simulated fault-injection lab. Open it in a browser, or turn on
GitHub Pages (Settings > Pages > Deploy from a branch > main > / root) to
serve it at `https://<username>.github.io/observability-portfolio/`.
