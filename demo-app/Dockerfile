FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && opentelemetry-bootstrap -a install
COPY app.py .
# Auto-instrumentation wraps Flask and urllib; app.py adds the business spans.
CMD ["opentelemetry-instrument", "python", "app.py"]
