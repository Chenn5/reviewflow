#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/build_macos_app.sh [options]

Options:
  --portable                 Bundle Python backend source and a Python runtime into the app.
  --with-playwright-browsers  Explicitly bundle Playwright Chromium for a fully self-contained app.
  --without-playwright-browsers
                             Do not bundle Playwright Chromium. This is the portable default and is preferred
                             for local /Applications updates. Browser fallback uses local Chrome/Playwright.
  --output PATH              Output .app path. Defaults:
                                dev:      macos/ReviewFlowMac/.build/ReviewFlowMac.app
                                portable: /Applications/ReviewFlow.app
  --configuration debug|release
                             Swift build configuration. Default: debug.
  --python-runtime uv|venv   Runtime strategy for portable builds. Default: uv.
                             uv bundles a relocatable standalone Python.
                             venv is mainly for local developer bundles.
  --uv-python VERSION        Python version for uv runtime. Default: 3.12.
  --python PATH              Python used to create the bundled venv. Default: python3.
  --sign-identity ID         codesign identity. Default: ad-hoc "-".
  --no-pip-install           Create/copy backend but skip pip install for portable builds.
  --skip-smoke-test          Skip portable backend import/CLI smoke tests.
  -h, --help                 Show this help.

Examples:
  scripts/build_macos_app.sh
  scripts/build_macos_app.sh --portable
  scripts/build_macos_app.sh --portable --configuration release
  scripts/build_macos_app.sh --portable --with-playwright-browsers --configuration release
EOF
}

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SWIFT_PACKAGE_DIR="$PROJECT_ROOT/macos/ReviewFlowMac"
CONFIGURATION="debug"
PORTABLE=0
WITH_PLAYWRIGHT_BROWSERS=0
OUTPUT_APP=""
PYTHON_BIN="${PYTHON_BIN:-python3}"
PYTHON_RUNTIME="${PYTHON_RUNTIME:-uv}"
UV_PYTHON_VERSION="${UV_PYTHON_VERSION:-3.12}"
SIGN_IDENTITY="-"
PIP_INSTALL=1
SMOKE_TEST=1

write_reviewflow_entrypoint_wrappers() {
  local bin_dir="$1"
  local name module
  while read -r name module; do
    [[ -n "$name" && -n "$module" ]] || continue
    cat > "$bin_dir/$name" <<EOF
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")" && pwd)"
exec "\$SCRIPT_DIR/python3" -m $module "\$@"
EOF
    chmod +x "$bin_dir/$name"
  done <<'EOF'
reviewflow-step06 reviewflow.step10.cli
reviewflow-step10 reviewflow.step10.cli
reviewflow-stage5 reviewflow.stage5.cli
reviewflow-step07 reviewflow.step07.cli
reviewflow-gui reviewflow.gui.app
reviewflow-elsevier reviewflow.elsevier.cli
reviewflow-research-mcp reviewflow.mcp.research_gateway
reviewflow-library-ops reviewflow.library_ops.cli
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --portable)
      PORTABLE=1
      shift
      ;;
    --with-playwright-browsers)
      WITH_PLAYWRIGHT_BROWSERS=1
      PORTABLE=1
      shift
      ;;
    --without-playwright-browsers)
      WITH_PLAYWRIGHT_BROWSERS=0
      PORTABLE=1
      shift
      ;;
    --output)
      OUTPUT_APP="${2:?Missing value for --output}"
      shift 2
      ;;
    --configuration)
      CONFIGURATION="${2:?Missing value for --configuration}"
      shift 2
      ;;
    --python)
      PYTHON_BIN="${2:?Missing value for --python}"
      shift 2
      ;;
    --python-runtime)
      PYTHON_RUNTIME="${2:?Missing value for --python-runtime}"
      shift 2
      ;;
    --uv-python)
      UV_PYTHON_VERSION="${2:?Missing value for --uv-python}"
      shift 2
      ;;
    --sign-identity)
      SIGN_IDENTITY="${2:?Missing value for --sign-identity}"
      shift 2
      ;;
    --no-pip-install)
      PIP_INSTALL=0
      shift
      ;;
    --skip-smoke-test)
      SMOKE_TEST=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$CONFIGURATION" in
  debug|release) ;;
  *)
    echo "ERROR: --configuration must be debug or release" >&2
    exit 2
    ;;
esac

case "$PYTHON_RUNTIME" in
  uv|venv) ;;
  *)
    echo "ERROR: --python-runtime must be uv or venv" >&2
    exit 2
    ;;
esac

if [[ -z "$OUTPUT_APP" ]]; then
  if [[ "$PORTABLE" -eq 1 ]]; then
    OUTPUT_APP="/Applications/ReviewFlow.app"
  else
    OUTPUT_APP="$SWIFT_PACKAGE_DIR/.build/ReviewFlowMac.app"
  fi
fi

echo "==> Building Swift app ($CONFIGURATION)"
(
  cd "$SWIFT_PACKAGE_DIR"
  swift build -c "$CONFIGURATION"
)
BIN_PATH="$(cd "$SWIFT_PACKAGE_DIR" && swift build -c "$CONFIGURATION" --show-bin-path)"
EXECUTABLE="$BIN_PATH/ReviewFlowMac"
RESOURCE_BUNDLE="$BIN_PATH/ReviewFlowMac_ReviewFlowMac.bundle"

if [[ ! -x "$EXECUTABLE" ]]; then
  echo "ERROR: Swift executable not found: $EXECUTABLE" >&2
  exit 1
fi

echo "==> Creating app bundle: $OUTPUT_APP"
rm -rf "$OUTPUT_APP"
mkdir -p "$OUTPUT_APP/Contents/MacOS" "$OUTPUT_APP/Contents/Resources"
cp "$EXECUTABLE" "$OUTPUT_APP/Contents/MacOS/ReviewFlowMac"
chmod +x "$OUTPUT_APP/Contents/MacOS/ReviewFlowMac"

if [[ -d "$RESOURCE_BUNDLE" ]]; then
  cp -R "$RESOURCE_BUNDLE" "$OUTPUT_APP/Contents/Resources/ReviewFlowMac_ReviewFlowMac.bundle"
fi
if [[ -f "$RESOURCE_BUNDLE/ReviewFlowAppIcon.icns" ]]; then
  cp "$RESOURCE_BUNDLE/ReviewFlowAppIcon.icns" "$OUTPUT_APP/Contents/Resources/ReviewFlowAppIcon.icns"
fi

cat > "$OUTPUT_APP/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleDisplayName</key>
  <string>ReviewFlow</string>
  <key>CFBundleExecutable</key>
  <string>ReviewFlowMac</string>
  <key>CFBundleIconFile</key>
  <string>ReviewFlowAppIcon.icns</string>
  <key>CFBundleIdentifier</key>
  <string>local.reviewflow.mac</string>
  <key>CFBundleName</key>
  <string>ReviewFlowMac</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleShortVersionString</key>
  <string>0.1.0</string>
  <key>CFBundleVersion</key>
  <string>1</string>
  <key>LSApplicationCategoryType</key>
  <string>public.app-category.productivity</string>
  <key>LSMinimumSystemVersion</key>
  <string>13.0</string>
  <key>NSHighResolutionCapable</key>
  <true/>
</dict>
</plist>
EOF
printf 'APPL????' > "$OUTPUT_APP/Contents/PkgInfo"

if [[ "$PORTABLE" -eq 1 ]]; then
  BACKEND_DIR="$OUTPUT_APP/Contents/Resources/reviewflow-backend"
  PYTHON_DIR="$BACKEND_DIR/reviewflow-python"
  echo "==> Bundling Python backend: $BACKEND_DIR"
  mkdir -p "$BACKEND_DIR"
  rsync -a --delete \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '*.egg-info/' \
    "$PROJECT_ROOT/src" "$BACKEND_DIR/"
  rsync -a \
    --exclude '.DS_Store' \
    "$PROJECT_ROOT/scripts" "$BACKEND_DIR/"
  cp "$PROJECT_ROOT/pyproject.toml" "$BACKEND_DIR/pyproject.toml"
  cp "$PROJECT_ROOT/requirements.txt" "$BACKEND_DIR/requirements.txt"
  cp "$PROJECT_ROOT/requirements-mcp.txt" "$BACKEND_DIR/requirements-mcp.txt"
  [[ -f "$PROJECT_ROOT/.env.local.example" ]] && cp "$PROJECT_ROOT/.env.local.example" "$BACKEND_DIR/.env.local.example"
  [[ -f "$PROJECT_ROOT/configs/config.example.yaml" ]] && mkdir -p "$BACKEND_DIR/configs" && cp "$PROJECT_ROOT/configs/config.example.yaml" "$BACKEND_DIR/configs/config.example.yaml"

  find "$BACKEND_DIR" -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$BACKEND_DIR" -name '*.pyc' -delete

  if [[ "$PIP_INSTALL" -eq 1 ]]; then
    if [[ "$PYTHON_RUNTIME" == "uv" ]]; then
      if ! command -v uv >/dev/null 2>&1; then
        echo "ERROR: uv is required for --python-runtime uv. Install uv, or pass --python-runtime venv for a local-only developer bundle." >&2
        exit 1
      fi
      echo "==> Installing standalone Python runtime with uv ($UV_PYTHON_VERSION)"
      UV_INSTALL_DIR="$BACKEND_DIR/.uv-python-install"
      uv python install "$UV_PYTHON_VERSION" --install-dir "$UV_INSTALL_DIR" --no-bin
      INSTALLED_PYTHON_DIR=""
      for candidate in "$UV_INSTALL_DIR"/*; do
        if [[ -x "$candidate/bin/python3" ]]; then
          INSTALLED_PYTHON_DIR="$candidate"
          break
        fi
      done
      if [[ -z "$INSTALLED_PYTHON_DIR" || ! -x "$INSTALLED_PYTHON_DIR/bin/python3" ]]; then
        echo "ERROR: uv did not install a usable Python runtime in $UV_INSTALL_DIR" >&2
        exit 1
      fi
      mv "$INSTALLED_PYTHON_DIR" "$PYTHON_DIR"
      rm -rf "$UV_INSTALL_DIR"
    else
      echo "==> Creating bundled Python venv"
      "$PYTHON_BIN" -m venv --copies "$PYTHON_DIR"
    fi
    PIP_BREAK_SYSTEM_PACKAGES=1 PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m pip install --upgrade pip setuptools wheel
    PIP_BREAK_SYSTEM_PACKAGES=1 PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m pip install -r "$BACKEND_DIR/requirements.txt" -r "$BACKEND_DIR/requirements-mcp.txt"
    PIP_BREAK_SYSTEM_PACKAGES=1 PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m pip install --no-deps "$BACKEND_DIR"
    write_reviewflow_entrypoint_wrappers "$PYTHON_DIR/bin"

    if [[ "$WITH_PLAYWRIGHT_BROWSERS" -eq 1 ]]; then
      echo "==> Installing Playwright Chromium into app bundle"
      PYTHONNOUSERSITE=1 PLAYWRIGHT_BROWSERS_PATH="$OUTPUT_APP/Contents/Resources/ms-playwright" \
        "$PYTHON_DIR/bin/python3" -m playwright install chromium
      PYTHONNOUSERSITE=1 PLAYWRIGHT_BROWSERS_PATH="$OUTPUT_APP/Contents/Resources/ms-playwright" \
        "$PYTHON_DIR/bin/python3" - <<'PY'
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    executable = Path(p.chromium.executable_path)
    if not executable.exists():
        raise SystemExit(f"Playwright Chromium executable not found: {executable}")
    print(f"Bundled Chromium: {executable}")
PY
    fi

    if [[ "$SMOKE_TEST" -eq 1 ]]; then
      echo "==> Smoke testing bundled ReviewFlow backend"
      PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" - <<'PY'
from reviewflow.step07.stage4_mcp_io import stage4_status_summary
from reviewflow.mcp.research_gateway import create_server

assert stage4_status_summary()["write_tools_available"] is True
assert create_server("public") is not None
PY
      PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m reviewflow.step07.cli --help >/dev/null
      PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m reviewflow.mcp.research_gateway --help >/dev/null
      PYTHONNOUSERSITE=1 "$PYTHON_DIR/bin/python3" -m reviewflow.library_ops.cli --help >/dev/null
    fi
  else
    echo "==> Skipping pip install (--no-pip-install)"
  fi

  find "$BACKEND_DIR" -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$BACKEND_DIR" -name '*.pyc' -delete
fi

echo "==> Codesigning"
codesign --force --deep --sign "$SIGN_IDENTITY" "$OUTPUT_APP"
codesign --verify --deep --strict --verbose=2 "$OUTPUT_APP"
touch "$OUTPUT_APP"

echo "==> Done"
echo "$OUTPUT_APP"
if [[ "$PORTABLE" -eq 1 && "$WITH_PLAYWRIGHT_BROWSERS" -eq 0 ]]; then
  echo "NOTE: Playwright browser binaries are not bundled. Browser fallback features may require:"
  echo "      Google Chrome on this Mac, or:"
  echo "      PLAYWRIGHT_BROWSERS_PATH=~/Library/Caches/ms-playwright \"$OUTPUT_APP/Contents/Resources/reviewflow-backend/reviewflow-python/bin/python3\" -m playwright install chromium"
elif [[ "$PORTABLE" -eq 1 && "$WITH_PLAYWRIGHT_BROWSERS" -eq 1 ]]; then
  echo "NOTE: Playwright Chromium is bundled at:"
  echo "      $OUTPUT_APP/Contents/Resources/ms-playwright"
fi
