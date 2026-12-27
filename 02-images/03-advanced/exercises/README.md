# Exercises — 03 Advanced

One exercise per lesson. Try each one before you open the solution. Digests, sizes, and scan results on your machine will
differ.

Exercises 2 to 4 need the local registry of [lesson 2](../02-publish-images.md#a-registry-on-your-machine). If you removed
it: `docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3`.

## Exercise 1 — Minimal and distroless bases

Lesson: [Minimal and distroless bases](../01-minimal-and-distroless-bases.md)

1. A colleague adds `HEALTHCHECK CMD wget -qO- localhost:8080/health || exit 1` to the `store-hours` Dockerfile. Build it,
   wait a few seconds, and find out why the container is unhealthy although the service works.
2. Make `store-hours` work on `scratch` for the zone `America/Sao_Paulo`, without distroless. Hint: the
   `golang:1.27-alpine` image has the time zones in `/usr/local/go/lib/time/zoneinfo.zip`, and Go reads the `ZONEINFO`
   variable.
3. Who updates those time zones when a country changes its rules?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
{ cat Dockerfile; echo 'HEALTHCHECK --interval=2s --retries=1 CMD wget -qO- localhost:8080/health || exit 1'; } \
  | docker build -q -t store-hours:shell-check -f - .
docker run -d --name hours store-hours:shell-check
sleep 5
docker inspect hours --format '{{.State.Health.Status}}: {{(index .State.Health.Log 0).Output}}'
docker rm -f hours
```

```text
unhealthy: OCI runtime exec failed: exec failed: unable to start container process: exec: "/bin/sh": stat /bin/sh: no such file or directory
```

The shell form runs `/bin/sh -c`, and there is no shell, and no `wget` either. For a Go service, add a flag to the binary
itself (`/store-hours -healthcheck`) and call it in the exec form, or let the platform check from outside, as Kubernetes
does.

```bash
sed -e 's|^FROM gcr.io.*|FROM scratch|' \
    -e 's|^COPY --from=build .*|&\nCOPY --from=build /usr/local/go/lib/time/zoneinfo.zip /zoneinfo.zip\nENV ZONEINFO=/zoneinfo.zip|' \
  Dockerfile | docker build -q -t store-hours:scratch-tz -f - .
docker run -d --name hours -p 8080:8080 store-hours:scratch-tz
sleep 1
curl -s "localhost:8080/open?zone=America/Sao_Paulo"
docker rm -f hours
```

```text
{"open":true,"time":"10:54","zone":"America/Sao_Paulo"}
```

You do, by rebuilding with a newer Go image. No scanner will remind you, because a copied file belongs to no package. With
distroless, `tzdata` is a Debian package that appears in the SBOM. That is the real difference between the two bases.

</details>

## Exercise 2 — Publish images

Lesson: [Publish images](../02-publish-images.md)

1. Publish `store-hours` version `1.3.0` for both platforms so that the version tag appears only after a test: push it as
   `1.3.0-rc.1`, start it by digest, and then give the **same digest** the tag `1.3.0`, without a second build.
2. Add the moving tags `1.3` and `1` to the same digest. Who should use them, and who should not?
3. The Dockerfile of a Python service has `RUN pip install ...` in its only stage. Can you build it for `arm64` on an
   `amd64` machine the way you built `store-hours`?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
image=localhost:5001/store-hours
docker build -q --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.3.0 -t "$image:1.3.0-rc.1" --push .
digest="$(docker buildx imagetools inspect "$image:1.3.0-rc.1" --format '{{.Manifest.Digest}}')"

docker run -d --name candidate -p 8080:8080 "$image@$digest"
sleep 1
curl -sf localhost:8080/health && docker buildx imagetools create \
  --tag "$image:1.3.0" --tag "$image:1.3" --tag "$image:1" "$image@$digest"
docker rm -f candidate
for tag in 1.3.0 1.3 1; do
  docker buildx imagetools inspect "$image:$tag" --format '{{println .Manifest.Digest}}'
done
```

The three digests are equal. If the check fails, `1.3.0` never exists. The application already calls itself `1.3.0` in the
candidate, because the bytes must not change between the test and the release. The release workflow goes one step further
and pushes without any tag (`push-by-digest`), which needs a separate Buildx builder.

Moving tags suit people who try the image and want patches, such as `FROM python:3.15-slim` on a laptop. Production should
use `1.3.0` with its digest, because `1` can become another program overnight.

For the Python service: no. `RUN pip install` executes `arm64` programs, so it needs QEMU emulation or an `arm64` machine.
Go is different because its compiler produces code for another processor without running it. The catalog service's release
workflow uses `docker/setup-qemu-action` for this reason.

</details>

## Exercise 3 — SBOM and provenance

Lesson: [SBOM and provenance](../03-sbom-and-provenance.md)

A vulnerability is announced in the Go standard library: every version before `go1.27.6` is affected (invented for this
exercise).

1. Publish `store-hours` as `1.4.0` with an SBOM and maximum provenance. Using only the registry, show whether it is
   affected.
2. Using only the registry, find the commit and the exact Go image it was built from.
3. An `update.sh` script downloads a program with `curl` into `/usr/local/bin` during a build. Will the program be in the
   SBOM?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
image=localhost:5001/store-hours:1.4.0
docker build -q --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.4.0 \
  --sbom=true --provenance=mode=max -t "$image" --push .

docker buildx imagetools inspect "$image" --format \
  '{{range (index .SBOM "linux/amd64").SPDX.packages}}{{println .name .versionInfo}}{{end}}' | grep stdlib

docker buildx imagetools inspect "$image" --format \
  '{{json (index .Provenance "linux/amd64").SLSA.buildDefinition}}' > /tmp/provenance.json
grep -m 1 '"vcs:revision"' /tmp/provenance.json
docker buildx imagetools inspect "$image" --format \
  '{{range (index .Provenance "linux/amd64").SLSA.buildDefinition.resolvedDependencies}}{{println .uri .digest.sha256}}{{end}}' \
  | grep golang
```

```text
stdlib go1.27.5
"vcs:revision": "69c54dce8201d4e697d367894e5d5e38924c19cb",
pkg:docker/golang@1.27-alpine?platform=linux%2Famd64 8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa
```

It is affected. The fix is a rebuild with a newer `golang` image: the same commit, a new version, and a new digest. If the
revision ends in `-dirty`, the image was built with uncommitted changes, and the commit does not describe it completely.

The downloaded program is listed only if the tool recognizes it. Go binaries carry their module list, so they often are;
a C program or a script usually is not. Prefer packages, or record the version yourself, for example in a label.

</details>

## Exercise 4 — Sign and verify images

Lesson: [Sign and verify images](../04-sign-and-verify-images.md)

Use the keys in `~/lele-practice/signing`. If your terminal lost `COSIGN_PASSWORD`, delete the two key files and create a
new pair.

1. Write `deploy.sh`, called as `./deploy.sh localhost:5001/store-hours:1.5.0`. It resolves the tag to a digest **once**,
   verifies that digest, and runs exactly that digest. If verification fails, it leaves the running container alone and
   exits with `1`.
2. Publish `1.5.0`, sign it, and deploy it. Publish `1.6.0` without signing it, and try to deploy it.
3. `cosign.key` was in a backup that leaked. What do you do, in which order?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-practice/signing
cat > deploy.sh <<'SH'
#!/usr/bin/env bash
set -euo pipefail

tag="${1:?usage: ./deploy.sh REGISTRY/IMAGE:VERSION}"
digest="$(docker buildx imagetools inspect "$tag" --format '{{.Manifest.Digest}}')"
image="${tag%:*}@$digest"

if ! cosign verify --key cosign.pub --rekor-threshold=0 "$image" > /dev/null 2>&1; then
  echo "refused: $tag ($digest) has no valid signature" >&2
  exit 1
fi

docker pull -q "$image"
docker rm -f hours > /dev/null 2>&1 || true
docker run -d --name hours -p 8080:8080 "$image" > /dev/null
echo "deployed $image"
SH
chmod +x deploy.sh

image=localhost:5001/store-hours
source=~/lele-docker/02-images/03-advanced/examples/store-hours
for version in 1.5.0 1.6.0; do
  docker build -q --build-arg "APP_VERSION=$version" -t "$image:$version" --push "$source"
done
digest="$(docker buildx imagetools inspect "$image:1.5.0" --format '{{.Manifest.Digest}}')"
cosign sign --key cosign.key --signing-config offline.json "$image@$digest"

./deploy.sh "$image:1.5.0"
./deploy.sh "$image:1.6.0"
echo "exit code: $?"
curl -s localhost:8080/health
```

```text
...
deployed localhost:5001/store-hours@sha256:...
refused: localhost:5001/store-hours:1.6.0 (sha256:...) has no valid signature
exit code: 1
{"arch":"amd64","status":"ok","version":"1.5.0"}
```

`${tag%:*}` removes the shortest ending that starts with a colon, so the port in `localhost:5001` stays.

For the leaked key: first make the servers stop trusting it, by replacing `cosign.pub` with the public key of a new pair;
until then, anyone with the old key can sign. Then sign the images you still use with the new key, after comparing their
digests with your release records, because the old signatures no longer mean anything. Finally find out what was signed
while the key was exposed. A public log would show that; this offline setup cannot. This procedure is the main argument
for keyless signing, or for a key that never leaves a key management service.

Clean up:

```bash
docker rm -f hours registry
rm -r ~/lele-practice/signing
unset COSIGN_PASSWORD
```

</details>
