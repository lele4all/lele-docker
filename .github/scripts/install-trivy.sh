#!/usr/bin/env bash
# Installs the pinned Trivy CLI, verified by checksum (ADR-0005). Used by every workflow that scans an image.
set -euo pipefail

TRIVY_VERSION="0.77.0"
TRIVY_SHA256="c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6"

archive="trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
cd "$(mktemp -d)"
curl -sSfLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/${archive}"
echo "${TRIVY_SHA256}  ${archive}" | sha256sum --check
tar -xzf "$archive" trivy
sudo mv trivy /usr/local/bin/
