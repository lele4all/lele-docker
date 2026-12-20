# Multi-stage build: compile with the full Go toolchain, ship only the binary.

# ---- Stage 1: build ----
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
# CGO_ENABLED=0 produces a static binary that needs no C library at runtime.
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/hello .

# ---- Stage 2: runtime ----
# scratch is an empty image: no shell, no package manager, nothing but our binary.
FROM scratch
COPY --from=build /out/hello /hello
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["/hello"]
