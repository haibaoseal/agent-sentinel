FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY apps/api ./apps/api
COPY scripts ./scripts
COPY docs ./docs
COPY AGENTS.md VERSION ./

ENV APP_ENV=docker \
    LOG_LEVEL=info \
    API_HOST=0.0.0.0 \
    API_PORT=8000 \
    DATABASE_URL=sqlite:////data/agent_sentinel.db \
    AGENT_PROVIDER=mock \
    CONNECTOR_MODE=mock \
    ENABLE_REAL_CONNECTORS=false \
    ENABLE_REAL_EXTERNAL_ACTIONS=false \
    ENABLE_REAL_WRITE_ACTIONS=false \
    ENABLE_REAL_DESTRUCTIVE_ACTIONS=false \
    ENABLE_DEMO_MODE=true \
    EVAL_REPORT_DIR=/app/eval_reports

RUN pip install --no-cache-dir -e ".[dev]"

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "apps/api", "--host", "0.0.0.0", "--port", "8000"]
