#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/../sources"
# Download on an approved internet-connected host, not directly inside an isolated network.
fetch() {
  local name="$1" url="$2" tmp
  tmp=$(mktemp "./${name}.XXXXXX")
  if ! curl --fail --show-error --silent --location --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 180 --retry 2 --output "$tmp" "$url"; then
    rm -f -- "$tmp"; return 1
  fi
  if [[ "$(head -c 5 "$tmp")" != '%PDF-' ]]; then
    echo "Not a PDF: $name" >&2; rm -f -- "$tmp"; return 1
  fi
  mv -- "$tmp" "$name"
}
fetch NIST.SP.800-207.pdf 'https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf'
fetch NIST.SP.800-207A.pdf 'https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207A.pdf'
sha256sum NIST.SP.800-207.pdf NIST.SP.800-207A.pdf > SHA256SUMS
sha256sum --check SHA256SUMS
