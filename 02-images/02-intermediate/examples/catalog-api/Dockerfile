# LeLe Shop catalog API: the final image of 02-images/02-intermediate.
# Every lesson of the level explains one part of this file.

# ---- Stage 1: install dependencies into a virtual environment ----
FROM python:3.15-slim AS builder

WORKDIR /app

# A virtual environment without its own copy of pip: the base image's pip installs into it.
RUN python -m venv --without-pip /opt/venv

# Copy only the dependency list first: this layer and the next stay cached until requirements.txt changes.
COPY requirements.txt .
RUN pip --python /opt/venv/bin/python install --no-cache-dir -r requirements.txt

# ---- Stage 2: the runtime image ----
FROM python:3.15-slim AS runtime

ARG APP_VERSION=0.1.0
LABEL org.opencontainers.image.title="catalog-api" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/lele4all/lele-docker"

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION}

# An unprivileged user with a fixed ID. The application never needs root.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

# Only the installed packages travel from the builder stage, not pip's work files.
COPY --from=builder /opt/venv /opt/venv

# Application code changes most often, so it is copied last.
COPY healthcheck.py .
COPY app/ app/

# Numeric IDs let Kubernetes verify "runAsNonRoot" without reading /etc/passwd.
USER 10001:10001

EXPOSE 8000

# Docker runs this command inside the container to decide if it is healthy. No curl needed.
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "healthcheck.py"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
