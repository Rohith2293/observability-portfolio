"""checkout-service: a tiny instrumented service for the demo stack.

Writes JSON logs (with trace.id for log-trace correlation) and a few legacy
plain-text lines, sends traces via OpenTelemetry, and generates its own traffic
so the dashboards have data a minute after `docker compose up`.
"""
import json
import logging
import os
import random
import threading
import time
import urllib.request
from datetime import datetime, timezone

from flask import Flask, jsonify
from opentelemetry import trace

ERROR_RATE = float(os.getenv("ERROR_RATE", "0.05"))
LOG_DIR = "/var/log/app"
os.makedirs(LOG_DIR, exist_ok=True)

app = Flask(__name__)
tracer = trace.get_tracer("checkout-service")
logging.getLogger("werkzeug").setLevel(logging.WARNING)
_lock = threading.Lock()


def write(line, file="checkout.log"):
    with _lock, open(os.path.join(LOG_DIR, file), "a") as f:
        f.write(line + "\n")


def log_json(level, msg, status, duration_ms):
    ctx = trace.get_current_span().get_span_context()
    write(json.dumps({
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "service": "checkout-service",
        "trace_id": format(ctx.trace_id, "032x") if ctx.is_valid else None,
        "status": status,
        "duration_ms": round(duration_ms, 1),
        "msg": msg,
    }))


@app.route("/checkout")
def checkout():
    start = time.perf_counter()
    with tracer.start_as_current_span("price-cart"):
        time.sleep(random.uniform(0.01, 0.05))
    with tracer.start_as_current_span("charge-card") as span:
        slow = random.random() < 0.08
        time.sleep(random.uniform(0.4, 1.2) if slow else random.uniform(0.02, 0.12))
        failed = random.random() < ERROR_RATE
        span.set_attribute("payment.slow", slow)
    ms = (time.perf_counter() - start) * 1000
    if failed:
        log_json("error", "payment gateway returned 502", 502, ms)
        return jsonify(error="payment failed"), 502
    log_json("info", "order placed", 200, ms)
    return jsonify(ok=True)


@app.route("/health")
def health():
    return "ok"


def traffic():
    """Self-load: ~5 req/s, plus an occasional legacy-format line for the grok path."""
    time.sleep(5)
    while True:
        try:
            urllib.request.urlopen("http://localhost:8080/checkout", timeout=5).read()
        except Exception:
            pass
        if random.random() < 0.02:
            stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
            write(f"{stamp} ERROR [payments-legacy] timeout after {random.choice([3000, 5000])}ms "
                  f"order={random.randint(10000, 99999)}", "legacy.log")
        time.sleep(0.2)


if __name__ == "__main__":
    threading.Thread(target=traffic, daemon=True).start()
    app.run(host="0.0.0.0", port=8080)
