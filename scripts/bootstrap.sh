#!/bin/sh
# Loads platform objects into the demo cluster. Safe to re-run (PUTs are idempotent).
set -eu
ES="${ES_URL:-http://elasticsearch:9200}"

put() {  # put <path> <file>
  code=$(curl -s -o /tmp/resp -w '%{http_code}' -X PUT "$ES$1" \
         -H 'Content-Type: application/json' --data-binary @"$2")
  echo "PUT $1 -> $code"
  case "$code" in 2*) ;; *) cat /tmp/resp; echo; exit 1 ;; esac
}

# Snapshot repository on the local volume (production uses s3-repository.json).
code=$(curl -s -o /tmp/resp -w '%{http_code}' -X PUT "$ES/_snapshot/local-fs" \
       -H 'Content-Type: application/json' \
       -d '{"type":"fs","settings":{"location":"/usr/share/elasticsearch/snapshots"}}')
echo "PUT /_snapshot/local-fs -> $code"

put /_ilm/policy/logs-app            /es/ilm-policy-local.json
put /_index_template/logs-app        /es/index-template.json
put /_slm/policy/nightly-snapshots   /es/slm-policy.json
put /_watcher/watch/checkout-5xx-spike /alerting/watch-error-spike.json

echo "bootstrap complete"
