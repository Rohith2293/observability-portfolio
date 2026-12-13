# Dynatrace notes

## SLO
`slo-checkout-availability.json` is a payload for the classic SLO endpoint
(`POST /api/v2/slo`, token scope `slo.write`). Newer Dynatrace platform tenants
manage SLOs through the Service-Level Objectives app and its own API, so check
which one your tenant uses before applying it.

```bash
curl -X POST "$DT_URL/api/v2/slo" \
  -H "Authorization: Api-Token $DT_TOKEN" \
  -H "Content-Type: application/json" \
  --data @slo-checkout-availability.json
```

Burn-rate alerting on top of the SLO is preferred to a static error-count alert:
it pages when the error budget is being spent fast, not when one minute is noisy.

## OneAgent rollout approach
1. Start with one non-production host group and one service per tier.
2. Confirm process groups and services are detected and named correctly
   (fix naming rules before wider rollout, not after).
3. Roll out by host group, checking Smartscape after each step for missing
   dependencies or duplicate services.
4. On Kubernetes/OpenShift, deploy through the Dynatrace Operator rather than
   baking the agent into images.

## Triage pattern with Smartscape
When an alert fires on a slow service: open the service in Smartscape, walk
downstream to the first dependency whose response time moved at the same
moment, then confirm in the trace (PurePath) and in Elasticsearch logs using
the same time window and trace ID.
