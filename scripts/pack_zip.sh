#!/usr/bin/env bash
set -euo pipefail

# Ir a la raíz del repositorio aunque se ejecute desde scripts/
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

REPO_NAME="$(basename "$REPO_ROOT")"

RELEASE_VERSION="$(sed -nE 's/^PWA_VERSION = "(v[0-9]+)"$/\1/p' backend/main.py)"
VERSION="${1:-$RELEASE_VERSION}"
if [[ ! "$VERSION" =~ ^v[0-9]+$ || "$VERSION" != "$RELEASE_VERSION" ]]; then
  echo "El ZIP debe coincidir con la versión interna: $RELEASE_VERSION" >&2
  exit 1
fi

if ! grep -Fq ">$VERSION</span>" frontend/index.html ||
   ! grep -Fq "'walk-tracker-shell-$VERSION'" frontend/sw.js; then
  echo "La cabecera y la caché web deben coincidir con $VERSION" >&2
  exit 1
fi

OUT_DIR="$(dirname "$REPO_ROOT")"
ZIP_NAME="${REPO_NAME}-${VERSION}.zip"
ZIP_PATH="${OUT_DIR}/${ZIP_NAME}"

# Eliminar zip previo con el mismo nombre si existiera
rm -f "$ZIP_PATH"

echo "Empaquetando '${REPO_NAME}' (${VERSION}) en: ${ZIP_PATH}"

# Crear ZIP autocontenido excluyendo artefactos locales, git, entornos virtuales y builds
zip -rq "$ZIP_PATH" . \
  -x ".env" \
  -x ".git/*" \
  -x ".DS_Store" \
  -x "*/.DS_Store" \
  -x "__pycache__/*" \
  -x "*/__pycache__/*" \
  -x "*.pyc" \
  -x ".venv/*" \
  -x "venv/*" \
  -x "env/*" \
  -x ".pytest_cache/*" \
  -x "*.sqlite" \
  -x "*.sqlite3" \
  -x "*.db" \
  -x "data/*" \
  -x "build/*" \
  -x "DerivedData/*" \
  -x "*.xcodeproj/*" \
  -x "*.xcworkspace/*" \
  -x "*.ipa" \
  -x "*.zip"

echo "Listo: ${ZIP_PATH} ($(du -h "$ZIP_PATH" | cut -f1))"
