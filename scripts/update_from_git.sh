#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
TARGET="${OMNILINK_APPIMAGE_TARGET:-${HOME}/Desktop/OMNILInk.AppImage}"
USER_CONFIG="${HOME}/.config/omnilink/settings.json"
TMP_TARGET=""

cleanup() {
  if [[ -n "${TMP_TARGET}" && -f "${TMP_TARGET}" ]]; then
    rm -f -- "${TMP_TARGET}"
  fi
}
trap cleanup EXIT

cd "${ROOT_DIR}"
if [[ "$(git rev-parse --show-toplevel 2>/dev/null)" != "${ROOT_DIR}" ]]; then
  echo "Run this script from an OMNILink Git checkout." >&2
  exit 2
fi
if ! git remote get-url origin >/dev/null 2>&1; then
  echo "Git remote 'origin' is missing." >&2
  exit 2
fi
if [[ -L "${TARGET}" || ( -e "${TARGET}" && ! -f "${TARGET}" ) ]]; then
  echo "Refusing non-regular AppImage target: ${TARGET}" >&2
  exit 2
fi
if [[ -L "${TARGET}.previous" || ( -e "${TARGET}.previous" && ! -f "${TARGET}.previous" ) ]]; then
  echo "Refusing non-regular backup target: ${TARGET}.previous" >&2
  exit 2
fi

# Keep device settings outside Git so future fast-forward updates stay clean.
if ! git diff --quiet --cached; then
  echo "Staged changes exist; commit or save them before updating." >&2
  exit 2
fi
if ! git diff --quiet -- . ':!config/settings.json'; then
  echo "Local source changes exist; commit or save them before updating." >&2
  exit 2
fi
if ! git diff --quiet -- config/settings.json; then
  if [[ -e "${USER_CONFIG}" ]]; then
    echo "Both Git config and ${USER_CONFIG} contain settings; resolve them before updating." >&2
    exit 2
  fi
  mkdir -p "$(dirname "${USER_CONFIG}")"
  install -m 0600 config/settings.json "${USER_CONFIG}"
  git restore -- config/settings.json
  echo "Moved device settings to ${USER_CONFIG}"
elif [[ ! -e "${USER_CONFIG}" ]]; then
  mkdir -p "$(dirname "${USER_CONFIG}")"
  install -m 0600 config/settings.json "${USER_CONFIG}"
fi

echo "Fetching OMNILink from origin/master"
git fetch origin master:refs/remotes/origin/master
current_branch="$(git symbolic-ref --quiet --short HEAD || true)"
if [[ -z "${current_branch}" ]]; then
  if git show-ref --verify --quiet refs/heads/master; then
    git switch master
  else
    git switch --track -c master origin/master
  fi
elif [[ "${current_branch}" != "master" ]]; then
  echo "Current branch is ${current_branch}; switch to master before updating." >&2
  exit 2
fi
git merge --ff-only origin/master

./setup.sh
version="$(git describe --tags --always --dirty)"
VERSION="${version}" ./scripts/build_appimage.sh
case "$(uname -m)" in
  x86_64|amd64) arch=x86_64 ;;
  aarch64|arm64) arch=aarch64 ;;
  *) echo "Unsupported AppImage architecture: $(uname -m)" >&2; exit 2 ;;
esac
built="${ROOT_DIR}/dist/OMNILink-${version}-${arch}.AppImage"
if [[ ! -s "${built}" ]]; then
  echo "Build did not create ${built}" >&2
  exit 1
fi

mkdir -p "$(dirname "${TARGET}")"
TMP_TARGET="$(mktemp "${TARGET}.tmp.XXXXXXXX")"
install -m 0755 "${built}" "${TMP_TARGET}"
if [[ -f "${TARGET}" ]]; then
  cp -p -- "${TARGET}" "${TARGET}.previous"
fi
mv -f -- "${TMP_TARGET}" "${TARGET}"
TMP_TARGET=""
echo "Updated ${TARGET} to ${version}. Restart OMNILink to use the new build."
