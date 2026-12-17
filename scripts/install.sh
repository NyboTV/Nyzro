#!/usr/bin/env sh
set -eu

REPO="NyboTV/Nyzro"
VERSION=""
PREFIX="${HOME}/.local"

usage() {
  cat <<'EOF'
Install Nyzro CLI, NyzroStudio, and libnyzro_sdk for Linux x64 or macOS ARM64.

Usage:
  install.sh [--version vX.Y.Z] [--prefix /path]

Options:
  --version   Release tag to install (default: latest release on GitHub)
  --prefix    Install root directory (default: $HOME/.local)
  -h, --help  Show this help message
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --version)
      [ "$#" -ge 2 ] || { echo "Missing value for --version" >&2; exit 1; }
      VERSION="$2"
      shift 2
      ;;
    --prefix)
      [ "$#" -ge 2 ] || { echo "Missing value for --prefix" >&2; exit 1; }
      PREFIX="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

command -v curl >/dev/null 2>&1 || { echo "Error: curl is required." >&2; exit 1; }
command -v tar >/dev/null 2>&1 || { echo "Error: tar is required." >&2; exit 1; }

OS="$(uname -s)"
ARCH="$(uname -m)"

case "${OS}:${ARCH}" in
  Linux:x86_64|Linux:amd64)
    TARGET="Linux-x64"
    LIB_NAME="libnyzro_sdk.so"
    ;;
  Darwin:arm64|Darwin:aarch64)
    TARGET="macOS-arm64"
    LIB_NAME="libnyzro_sdk.dylib"
    ;;
  *)
    echo "Unsupported platform ${OS}/${ARCH}. Prebuilt bundles cover Linux x86_64 and macOS arm64." >&2
    exit 1
    ;;
esac

if [ -z "${VERSION}" ]; then
  VERSION="$(curl -fsSL "https://api.github.com/repos/${REPO}/releases/latest" \
    | sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
    | head -n 1)"
fi

if [ -z "${VERSION}" ]; then
  echo "Error: Could not resolve latest release tag from GitHub." >&2
  exit 1
fi

case "${VERSION}" in
  v*) TAG="${VERSION}"; VER_NO_V="${VERSION#v}" ;;
  *) TAG="v${VERSION}"; VER_NO_V="${VERSION}" ;;
esac

ARCHIVE="Nyzro-${VER_NO_V}-${TARGET}.tar.gz"
BASE_URL="https://github.com/${REPO}/releases/download/${TAG}"

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "${TMP_DIR}"
}
trap cleanup EXIT INT TERM

echo "Downloading ${ARCHIVE} (${TAG})..."
curl -fsSL -o "${TMP_DIR}/${ARCHIVE}" "${BASE_URL}/${ARCHIVE}"
curl -fsSL -o "${TMP_DIR}/SHA256SUMS.txt" "${BASE_URL}/SHA256SUMS.txt"

EXPECTED_HASH="$(awk -v f="${ARCHIVE}" '{gsub(/^\*/, "", $2); if ($2 == f) {print tolower($1); exit}}' "${TMP_DIR}/SHA256SUMS.txt")"
if [ -z "${EXPECTED_HASH}" ]; then
  echo "Error: ${ARCHIVE} checksum entry missing in SHA256SUMS.txt" >&2
  exit 1
fi

if command -v sha256sum >/dev/null 2>&1; then
  ACTUAL_HASH="$(sha256sum "${TMP_DIR}/${ARCHIVE}" | awk '{print tolower($1)}')"
elif command -v shasum >/dev/null 2>&1; then
  ACTUAL_HASH="$(shasum -a 256 "${TMP_DIR}/${ARCHIVE}" | awk '{print tolower($1)}')"
else
  echo "Error: sha256sum or shasum is required for integrity verification." >&2
  exit 1
fi

if [ "${EXPECTED_HASH}" != "${ACTUAL_HASH}" ]; then
  echo "Checksum mismatch for ${ARCHIVE}: expected ${EXPECTED_HASH}, got ${ACTUAL_HASH}" >&2
  exit 1
fi
echo "SHA-256 verified (${ACTUAL_HASH})."

mkdir -p "${TMP_DIR}/extract" "${PREFIX}/bin" "${PREFIX}/lib" "${PREFIX}/share/nyzro"
tar -xzf "${TMP_DIR}/${ARCHIVE}" -C "${TMP_DIR}/extract"

if [ -f "${TMP_DIR}/extract/nyzro" ]; then
  PKG_DIR="${TMP_DIR}/extract"
else
  PKG_DIR="${TMP_DIR}/extract/Nyzro-${VER_NO_V}"
  if [ ! -d "${PKG_DIR}" ]; then
    PKG_DIR="$(find "${TMP_DIR}/extract" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  fi
fi

install -m 755 "${PKG_DIR}/nyzro" "${PREFIX}/bin/nyzro"
install -m 755 "${PKG_DIR}/NyzroStudio" "${PREFIX}/bin/NyzroStudio"
install -m 755 "${PKG_DIR}/${LIB_NAME}" "${PREFIX}/lib/${LIB_NAME}"
if [ -f "${PKG_DIR}/LICENSE.md" ]; then
  install -m 644 "${PKG_DIR}/LICENSE.md" "${PREFIX}/share/nyzro/LICENSE.md"
fi
if [ -f "${PKG_DIR}/THIRD_PARTY_NOTICES.md" ]; then
  install -m 644 "${PKG_DIR}/THIRD_PARTY_NOTICES.md" "${PREFIX}/share/nyzro/THIRD_PARTY_NOTICES.md"
fi

echo "Installed Nyzro (${TAG}) to ${PREFIX}/bin:"
"${PREFIX}/bin/nyzro" --version || true

case ":${PATH}:" in
  *":${PREFIX}/bin:"*) ;;
  *)
    echo ""
    echo "Note: ${PREFIX}/bin is not on your PATH. Add it with:"
    echo "  export PATH=\"${PREFIX}/bin:\$PATH\""
    ;;
esac
