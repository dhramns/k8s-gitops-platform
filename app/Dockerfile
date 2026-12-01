# syntax=docker/dockerfile:1.7
# ---- build: install dependencies into an isolated prefix -------------------
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- runtime: no compilers, no pip cache, non-root -------------------------
FROM python:3.12-slim
LABEL org.opencontainers.image.title="devops-excuses" \
      org.opencontainers.image.description="DevOps Excuses API" \
      org.opencontainers.image.licenses="MIT"

# Pick up OS security fixes published since the base image was built.
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

COPY --from=build /install /usr/local
WORKDIR /app
COPY src/ ./

# Numeric UID so Kubernetes can verify runAsNonRoot without a passwd lookup.
USER 10001:10001
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2).status == 200 else 1)"]

CMD ["uvicorn", "excuses.main:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]
