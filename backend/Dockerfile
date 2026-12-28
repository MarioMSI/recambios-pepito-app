# Se construye desde la raíz del repositorio. docker build -f backend/Dockerfile .
FROM ghcr.io/astral-sh/uv:0.13-python3.12-trixie-slim AS dependencias
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app/backend
# Primero solo las dependencias. Así un cambio de código no las vuelve a instalar.
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY backend/pepito ./pepito
RUN uv sync --locked --no-dev

FROM python:3.12-slim-trixie
LABEL org.opencontainers.image.authors="José Manuel Cañadas Berga"
RUN useradd --uid 10001 --create-home pepito && install -d -o pepito /app/datos
WORKDIR /app/backend
COPY --from=dependencias /app/backend /app/backend
ENV PATH="/app/backend/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER pepito
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/api/salud', timeout=2)"]
CMD ["uvicorn", "pepito.api:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
