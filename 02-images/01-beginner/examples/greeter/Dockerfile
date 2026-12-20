FROM python:3.15-slim

# Build-time variable: set with --build-arg APP_VERSION=... (default below).
ARG APP_VERSION=0.1.0

# Metadata stored in the image, readable with docker image inspect.
LABEL org.opencontainers.image.title="greeter" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/lele4all/lele-docker"

# Runtime variables: visible to the application, can be overridden with docker run -e.
ENV APP_VERSION=${APP_VERSION} \
    GREETING_LANGUAGE=en

WORKDIR /app
COPY greet.py .

# ENTRYPOINT is the fixed executable; CMD holds default arguments that docker run can replace.
ENTRYPOINT ["python", "greet.py"]
CMD ["World"]
