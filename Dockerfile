FROM ghcr.io/astral-sh/uv:0.8.17 AS uv

FROM python:3.10-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"
WORKDIR /app

COPY --from=uv /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock README.md ./
COPY mask_copy ./mask_copy
RUN uv sync --frozen --no-dev
COPY . .

EXPOSE 8000
CMD ["uvicorn", "mask_copy.iface.web:app", "--host", "0.0.0.0", "--port", "8000"]
