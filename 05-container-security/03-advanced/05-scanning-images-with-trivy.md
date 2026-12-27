# Scanning images with Trivy

Hardening the way a container runs does not fix what is inside its image. Images contain operating system packages
and libraries, and new vulnerabilities are published in them every day. A **scanner** compares an image's contents
with vulnerability databases, and it can also find secrets that were baked into a layer by mistake.

LeLe uses the [Trivy](https://github.com/aquasecurity/trivy) CLI, installed at a pinned version with checksum
verification ([ADR-0005](../../docs/adr/0005-container-ci-checks-and-image-scanning.md)).

## Learning objectives

- Install the Trivy CLI at a pinned version and verify the download.
- Scan an image for vulnerabilities, filter the result by severity and fix status, and read it.
- Find a secret that was "deleted" in a later layer.
- Use `--exit-code` to turn a scan into a pass or fail gate, and design a CI job around it.

## Explanation

### How scanning works

```mermaid
flowchart LR
    img["Image layers"] --> t["Trivy: list OS packages<br/>and language libraries"]
    db["Vulnerability database<br/>(downloaded, updated daily)"] --> t
    t --> r["Report: package, CVE, severity,<br/>installed and fixed version"]
```

Trivy does not run the image. It reads the package lists in its layers and looks each version up in its database.
The same image gets **new findings over time** without any change, because new vulnerabilities are published:
pinning a tag makes builds reproducible, but it does not keep them safe. Scan on every build **and** on a schedule.

### Reading a result

| Column | Meaning |
| --- | --- |
| Library | The package that contains the vulnerable code |
| Vulnerability | The CVE identifier |
| Severity | `UNKNOWN`, `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`, from the vendor or NVD |
| Status | `fixed` means a newer package version contains a fix; `affected` means no fix exists yet |
| Installed / Fixed Version | What the image has, and the first version with the fix |

Severity is a starting point, not a verdict. A critical bug in a library your code never loads matters less than a
medium one in your web server. The useful questions are: **is there a fix, and is the vulnerable code reachable?**

### A gate that teams can live with

Failing every build on every finding makes people ignore or disable the scanner. A common, practical rule (and the one
in [ADR-0005](../../docs/adr/0005-container-ci-checks-and-image-scanning.md)): **fail on `CRITICAL` or `HIGH`
vulnerabilities that have a fix** (`--ignore-unfixed`), report the rest, and review accepted findings with a written
reason in a `.trivyignore` file that has an expiry date.

The usual fixes, in order: rebuild on a newer patch version of the base image, update the package or library, switch
to a smaller base image with fewer packages (`02-images`), and only then accept the risk.

### Supply chain: trust the scanner too

A scanner runs with access to your images and, in CI, your secrets. In March 2026 the `trivy-action` GitHub Action was
compromised ([GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)).
That is why LeLe installs the CLI directly, pins its version, and checks it against a checksum. A checksum written into
your own workflow is stronger than one downloaded next to the binary, because an attacker who replaces a release file
can replace the checksum file too. A signature is stronger still: see
[sign and verify images](../../02-images/03-advanced/04-sign-and-verify-images.md).

## Example

### Install the Trivy CLI

On Linux and inside WSL2, on x86-64 (on ARM, replace `Linux-64bit` with `Linux-ARM64`; on macOS, use the
`macOS-64bit` or `macOS-ARM64` archive and `shasum -a 256 --check`):

```bash
TRIVY_VERSION=0.77.0
curl -sSfLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
curl -sSfLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_checksums.txt"
sha256sum --ignore-missing --check "trivy_${TRIVY_VERSION}_checksums.txt"
tar -xzf "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" trivy
mkdir -p ~/.local/bin && mv trivy ~/.local/bin/
rm "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" "trivy_${TRIVY_VERSION}_checksums.txt"
trivy --version
```

```text
trivy_0.77.0_Linux-64bit.tar.gz: OK
Version: 0.77.0
```

If `trivy` is not found, open a new terminal: most distributions add `~/.local/bin` to `PATH` once it exists.
The first scan downloads the vulnerability database to `~/.cache/trivy`.

### Scan an image

Your numbers will differ: they depend on the day you scan. These were taken on 2026-12-20.

```bash
trivy image --quiet nginx:1.30-alpine
```

```text
Report Summary

┌───────────────────────────────────┬────────┬─────────────────┬─────────┐
│              Target               │  Type  │ Vulnerabilities │ Secrets │
├───────────────────────────────────┼────────┼─────────────────┼─────────┤
│ nginx:1.30-alpine (alpine 3.24.4) │ alpine │       19        │    -    │
└───────────────────────────────────┴────────┴─────────────────┴─────────┘
...
nginx:1.30-alpine (alpine 3.24.4)
=================================
Total: 19 (UNKNOWN: 0, LOW: 3, MEDIUM: 7, HIGH: 9, CRITICAL: 0)

┌───────────────┬─────────────────┬──────────┬────────┬───────────────────┬───────────────┬─────────────────────────────...
│    Library    │  Vulnerability  │ Severity │ Status │ Installed Version │ Fixed Version │                           Tit...
├───────────────┼─────────────────┼──────────┼────────┼───────────────────┼───────────────┼─────────────────────────────...
│ busybox       │ CVE-2026-124747 │ HIGH     │ fixed  │ 1.37.0-r31        │ 1.37.0-r35    │ busybox: Heap buffer overflo...
...
```

Two things to notice. The image is based on Alpine 3.24, not 3.25: a version tag tells you the nginx version, not the
base image. And all 9 `HIGH` findings are the same 3 CVEs in BusyBox, counted once per package built from it
(`busybox`, `busybox-binsh`, `ssl_client`). One base image update fixes all of them.

### Filter and gate

```bash
trivy image --quiet --severity HIGH,CRITICAL --ignore-unfixed nginx:1.30-alpine | grep Total
trivy image --quiet --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 nginx:1.30-alpine > /dev/null
echo "exit code: $?"
trivy image --quiet --severity CRITICAL --ignore-unfixed --exit-code 1 nginx:1.30-alpine > /dev/null
echo "exit code: $?"
```

```text
Total: 9 (HIGH: 9, CRITICAL: 0)
exit code: 1
exit code: 0
```

Without `--exit-code`, Trivy exits with `0` whatever it finds, so a CI job would pass. With it, the exit code depends on
whether anything matched the filters.

### Accept a finding, with a reason and an expiry date

When a fix does not exist yet, or the vulnerable code is not reachable, record the decision instead of turning the
gate off. Trivy reads `.trivyignore` from the current folder; `exp:` makes the exception expire:

```bash
cat > .trivyignore <<'EOF'
# BusyBox wget FTP resume overflow: nginx never runs wget. Owner: platform team. Review by the expiry date.
CVE-2026-124747 exp:2027-01-31
EOF
trivy image --quiet --severity HIGH --ignore-unfixed nginx:1.30-alpine | grep Total
rm .trivyignore
```

```text
Total: 6 (HIGH: 6)
```

The three findings for that CVE are gone from the report. Review the file in pull requests like code.

### Find a secret that was "deleted"

Build a throwaway image whose first layer writes a fake AWS-style key (generated at random, so no real secret is in
this text) and whose second layer deletes it:

```bash
docker build -t lele/leaky:1.0 - <<'EOF'
FROM alpine:3.25
RUN echo "aws_access_key_id=AKIA$(tr -dc A-Z2-7 < /dev/urandom | head -c 16)" > /root/credentials
RUN rm /root/credentials
EOF
docker run --rm lele/leaky:1.0 ls -A /root
trivy image --quiet --scanners secret lele/leaky:1.0
```

```text
┌────────────────────────────────┬────────┬─────────┐
│             Target             │  Type  │ Secrets │
├────────────────────────────────┼────────┼─────────┤
│ lele/leaky:1.0 (alpine 3.25.1) │ alpine │    -    │
├────────────────────────────────┼────────┼─────────┤
│ /root/credentials              │  text  │    1    │
└────────────────────────────────┴────────┴─────────┘
...
CRITICAL: AWS (aws-access-key-id)
════════════════════════════════════════
AWS Access Key ID
────────────────────────────────────────
 /root/credentials:1 (offset: 18 bytes) (added by 'RUN /bin/sh -c echo "aws_access_key_id=A')
────────────────────────────────────────
   1 [ aws_access_key_id=********************
```

`ls` shows nothing in `/root`, but the file still exists in the first layer, and anyone who pulls the image can
extract it. Deleting a file in a later layer hides it; it does not remove it. Secrets must never enter a layer: use
build secrets (`02-images`) and runtime secrets instead. If one did, **rotate the secret first**, then rebuild.

```bash
docker rmi lele/leaky:1.0
```

### A software bill of materials

An SBOM lists every package in an image. Keep it with each release, and you can answer "are we affected?" for a new CVE
without pulling old images again:

```bash
trivy image --quiet --format cyclonedx --output nginx.cdx.json nginx:1.30-alpine
trivy sbom --quiet nginx.cdx.json | grep Total
rm nginx.cdx.json
```

```text
Total: 19 (UNKNOWN: 0, LOW: 3, MEDIUM: 7, HIGH: 9, CRITICAL: 0)
```

### In CI

This is the shape of the scan job that the guided project adds to the `containers` workflow
([ADR-0005](../../docs/adr/0005-container-ci-checks-and-image-scanning.md)). The checksum is written into the
workflow, and the scan runs on every pull request and weekly:

```yaml
on:
  pull_request:
  schedule:
    - cron: "0 6 * * 1"

permissions:
  contents: read

jobs:
  scan:
    runs-on: ubuntu-latest
    env:
      TRIVY_VERSION: 0.77.0
      TRIVY_SHA256: c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - name: Install Trivy
        run: |
          curl -sSfLO "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
          echo "${TRIVY_SHA256}  trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" | sha256sum --check
          tar -xzf "trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" trivy
          sudo mv trivy /usr/local/bin/
      - name: Build the image
        run: docker build -t lele-shop/web:ci .
      - name: Scan the image
        run: trivy image --no-progress --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 lele-shop/web:ci
```

The `run` commands were tested on a Linux machine. The complete workflow is published with the guided project:
see [step 6 of the catalog service](../../04-docker-compose/02-intermediate/guided-project/steps/06-continuous-integration.md).

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--scanning-images-with-trivy).

## Further reading

- [Trivy on GitHub](https://github.com/aquasecurity/trivy) and its [releases](https://github.com/aquasecurity/trivy/releases).
- [CycloneDX](https://cyclonedx.org/), the SBOM format used here.
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).
