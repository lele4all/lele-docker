# Sign and verify images

A digest guarantees that you get the content you asked for. It does not say **who** made it. If an attacker can push to
your registry and change the digest in your deployment file, everything still matches. A signature closes that gap: it
can only be made with a key the attacker does not have.

## Learning objectives

- Sign an image by digest with `cosign`, and verify it.
- Read the two different failures: no signature, and the wrong signer.
- Compare a key pair with keyless signing, and choose one for a team.
- Say what a signature does not prove.

## Explanation

[`cosign`](https://github.com/sigstore/cosign), from the Sigstore project, signs the **digest** and stores the signature
in the registry next to the image. The image itself does not change.

```mermaid
sequenceDiagram
    participant CI as Release job
    participant R as Registry
    participant S as Server
    CI->>R: push image (digest D)
    CI->>R: push signature of D, made with the private key
    S->>R: fetch signature of D
    S->>S: check it with the public key
    alt valid
        S->>R: pull and run D
    else missing or wrong
        S->>S: refuse
    end
```

Because the signed digest is the one of the index, the signature covers every platform **and** the SBOM and provenance
from lesson 3. That is what turns them from claims into evidence.

### Two ways to sign

| | Key pair | Keyless |
| --- | --- | --- |
| Identity | Whoever holds the private key | An account, for example one GitHub Actions workflow |
| How | `cosign.key` signs, `cosign.pub` verifies | Sigstore checks the login, issues a certificate for minutes, and logs the signature publicly |
| What you must protect | The key, for years. If it leaks, replace it everywhere | No key. Protect the workflow and the repository |
| Needs | Nothing else; works offline | Sigstore's public services, or your own |
| Privacy | Private | The identity and the image digest are in a public log, forever |

For public images built in CI, keyless is the better default: there is no key to steal. A key pair, ideally inside a key
management service, suits private or offline environments. This lesson uses a key pair because it runs on your machine
without an account.

### What a signature does not prove

- **That the image is safe.** A signed image can be full of vulnerabilities. Scan it as well.
- **That the build was clean.** If an attacker controls the CI job that signs, the malicious image gets a valid signature.
- **Anything, if nobody verifies.** Signing without a check before deployment is decoration.

## Example

You need the registry and `store-hours:1.2.0` from [lesson 3](03-sbom-and-provenance.md#attach-both).

### Install cosign

On Linux and inside WSL2, on x86-64 (for ARM, replace `linux-amd64` with `linux-arm64`; on macOS use `darwin-arm64` or
`darwin-amd64`, and `shasum -a 256` instead of `sha256sum`):

```bash
COSIGN_VERSION=3.1.7
cd "$(mktemp -d)"
curl -sSfLO "https://github.com/sigstore/cosign/releases/download/v${COSIGN_VERSION}/cosign-linux-amd64"
curl -sSfLO "https://github.com/sigstore/cosign/releases/download/v${COSIGN_VERSION}/cosign_checksums.txt"
sha256sum --ignore-missing --check cosign_checksums.txt
mkdir -p ~/.local/bin && install -m 755 cosign-linux-amd64 ~/.local/bin/cosign
cosign version | grep GitVersion
```

```text
cosign-linux-amd64: OK
GitVersion:    v3.1.7
```

### Create a key and sign

```bash
mkdir -p ~/lele-practice/signing && cd ~/lele-practice/signing
export COSIGN_PASSWORD="$(openssl rand -hex 16)"
cosign generate-key-pair
cosign signing-config create --out offline.json
```

```text
Private key written to cosign.key
Public key written to cosign.pub
```

The private key is encrypted with `COSIGN_PASSWORD`, which here lives only in this terminal. `offline.json` is an empty
signing configuration: by default, cosign also records every signature in Sigstore's **public** log, and this practice
image does not belong there.

Always sign a digest. A tag could move between your test and your signature:

```bash
digest="$(docker buildx imagetools inspect localhost:5001/store-hours:1.2.0 --format '{{.Manifest.Digest}}')"
cosign sign --key cosign.key --signing-config offline.json "localhost:5001/store-hours@$digest"
```

### Verify

```bash
cosign verify --key cosign.pub --rekor-threshold=0 "localhost:5001/store-hours@$digest" > /dev/null
echo "exit code: $?"
```

```text
WARNING: Skipping tlog verification is an insecure practice that lacks transparency and auditability verification for the signature.

Verification for localhost:5001/store-hours@sha256:da07... --
The following checks were performed on each of these signatures:
  - The cosign claims were validated
  - Existence of the claims in the transparency log was verified offline
  - The signatures were verified against the specified public key
exit code: 0
```

`--rekor-threshold=0` says "expect no entry in the public log", which matches how you signed. The warning, and the line
about the transparency log, are cosign's fixed text: nothing was logged here. What the log adds is that a stolen key
cannot be used **unnoticed**.

### Two ways to fail

An attacker with push access replaces the tag, and a colleague verifies with the wrong key:

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
docker build -q --build-arg APP_VERSION=1.2.0-evil -t localhost:5001/store-hours:1.2.0 --push .
cd ~/lele-practice/signing
cosign verify --key cosign.pub --rekor-threshold=0 localhost:5001/store-hours:1.2.0
echo "exit code: $?"

mkdir -p other && (cd other && cosign generate-key-pair)
cosign verify --key other/cosign.pub --rekor-threshold=0 "localhost:5001/store-hours@$digest"
echo "exit code: $?"
```

```text
Error: no signatures found
exit code: 10
Error: no matching attestations: failed to verify signature: could not verify envelope: accepted signatures do not match threshold, Found: 0, Expected 1
exit code: 1
```

"No signatures found" means that nobody signed **this content**. The second message means that somebody did, but not the
owner of this key. In a script, treat any exit code other than `0` as "do not deploy".

### Verify, then run the same thing

```bash
image="localhost:5001/store-hours@$digest"
cosign verify --key cosign.pub --rekor-threshold=0 "$image" > /dev/null 2>&1 \
  && docker run -d --name hours -p 8080:8080 "$image"
sleep 1
curl -s localhost:8080/health
docker rm -f hours
```

```text
{"arch":"amd64","status":"ok","version":"1.2.0"}
```

Both commands use the digest. If you verify a **tag** and then run the tag, it can move in between. In a cluster, an
admission controller does this check for every image, so nobody can skip it.

### Verify an image that others signed

Google signs the distroless images keyless. Check the base image of `store-hours` before you build on it. This needs
internet access, but no key and no account:

```bash
base=gcr.io/distroless/static-debian13:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5
cosign verify "$base" \
  --certificate-oidc-issuer https://accounts.google.com \
  --certificate-identity keyless@distroless.iam.gserviceaccount.com > /dev/null
echo "exit code: $?"
cosign verify "$base" \
  --certificate-oidc-issuer https://accounts.google.com \
  --certificate-identity someone@example.com > /dev/null
```

```text
...
  - Existence of the claims in the transparency log was verified offline
  - The code-signing certificate was verified using trusted certificate authority certificates
exit code: 0
Error: no matching signatures: none of the expected identities matched what was in the certificate, got subjects [keyless@distroless.iam.gserviceaccount.com] with issuer https://accounts.google.com
```

Instead of a public key, you state **who** must have signed and **which login service** vouches for them. Take the
expected identity from the project's own documentation, never from the error message: that one only tells you who signed,
not whether you should trust them.

### Clean up

Keep everything if you will do the exercise or the challenge. Otherwise:

```bash
docker rm -f registry
rm -r ~/lele-practice/signing
unset COSIGN_PASSWORD
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--sign-and-verify-images).

## Further reading

- [Signing containers with cosign](https://docs.sigstore.dev/cosign/signing/signing_with_containers/), Sigstore documentation.
- [Keyless signing overview](https://docs.sigstore.dev/cosign/signing/overview/).
- [Trivy security advisory GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23):
  what happens when a release pipeline is taken over.
