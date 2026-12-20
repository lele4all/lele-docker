# LeLe Shop catalog service.
#   docker build --target test .   runs the unit tests (the build fails if a test fails)
#   docker build .                 builds the runtime image (the last stage)

# ---- Stage 1: install runtime dependencies into a virtual environment ----
FROM python:3.15-slim AS builder

WORKDIR /app
RUN python -m venv --without-pip /opt/venv
COPY requirements.txt .
RUN pip --python /opt/venv/bin/python install --no-cache-dir -r requirements.txt

# ---- Stage 2: tests. Never shipped: only built when targeted ----
FROM builder AS test

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
COPY requirements-dev.txt .
RUN pip --python /opt/venv/bin/python install --no-cache-dir -r requirements-dev.txt
COPY app/ app/
COPY tests/ tests/
RUN pytest -q tests/unit

# The integration tests run against the Compose stack, from this same image.
CMD ["pytest", "-q", "tests/integration"]

# ---- Stage 3: the runtime image ----
FROM python:3.15-slim AS runtime

ARG APP_VERSION=1.0.0
LABEL org.opencontainers.image.title="catalog-service" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/lele4all/lele-docker"

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION}

# The runtime never installs packages: removing pip removes its vendored libraries from the attack surface
# (Trivy reports a HIGH vulnerability in the setuptools copy that pip vendors). Then an unprivileged user.
RUN python -m pip uninstall --yes --quiet pip \
 && groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY healthcheck.py .
COPY app/ app/

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --start-interval=1s --retries=3 \
  CMD ["python", "healthcheck.py"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
