FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY triage triage
COPY static static
COPY tests tests
ENV MLFLOW_DISABLE_TELEMETRY=true
RUN useradd -m app && mkdir -p models logs data tracking && chown -R app /app
USER app
EXPOSE 8000
CMD ["uvicorn", "triage.api:app", "--host", "0.0.0.0", "--port", "8000"]
