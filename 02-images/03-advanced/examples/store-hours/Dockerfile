# LeLe Shop store hours: the example image of 02-images/03-advanced.
# Lesson 1 explains the runtime base, lesson 2 the platform arguments.

# ---- Stage 1: build ----
# BUILDPLATFORM is the machine that builds. The compiler runs natively, even when the target is another platform.
FROM --platform=$BUILDPLATFORM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
# BuildKit sets TARGETOS and TARGETARCH for each platform in --platform.
ARG TARGETOS TARGETARCH
ARG APP_VERSION=dev
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH \
    go build -trimpath -ldflags="-s -w -X main.version=${APP_VERSION}" -o /out/store-hours .

# ---- Stage 2: runtime ----
# Distroless publishes no version tags, so the digest is the only way to pin it.
FROM gcr.io/distroless/static-debian13:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5
ARG APP_VERSION=dev
LABEL org.opencontainers.image.title="store-hours" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/lele4all/lele-docker"
COPY --from=build /out/store-hours /store-hours
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/store-hours"]
