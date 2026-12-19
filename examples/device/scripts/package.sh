#!/usr/bin/env bash
# Device packaging script, identical in every device repository. Do not edit it: a board changes board.toml
# ([package], [arch], [os_overrides] and the sections it names), never this file.
# Steps (run by "unixnu release"): deps, preflight, patches, build, pack, verify.
# Documentation: docs/porting/packaging.md in the UniXNU repository.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: scripts/package.sh [OPTIONS] [-- EXTRA_UNIXNU_ARGS...]

Options:
  --os <macos|macos-27|27|26|17|PROFILE>
                          Target OS profile (default: board.toml [board] os_profile).
                          "macos" aliases "macos-27".
  --page-size <16k|4k>    CPU page size (default: 16k for macos/27, 4k for 26/17).
                          GPU SMMU always uses 4 KiB pages (16K/4K hybrid on 16k).
  --gpu-backend <native|m2v>
                          Metal GPU backend (default: native [NativeMetal];
                          m2v selects the deprecated AdrenoMetal fallback).
  --unixnu <path>         Path to UniXNU checkout (overrides UNIXNU_ROOT and board.toml).
  --uefi <path>           Path to the board UEFI checkout (forwarded to unixnu).
  --init-data             Create a new installation Data seed if none exists (forwarded).
  --vendor-source <path>  Optional vendor firmware dump path for scripts/extract-files.py.
  --skip-extract          Skip scripts/extract-files.py and allow missing optional firmware
                          (sets UNIXNU_ALLOW_MISSING_FIRMWARE=1 for clean OSS CI).
  --dry-run               Print resolved paths, defconfig and command without building.
  -h, --help              Show this help text and exit.

Environment overrides:
  UNIXNU_UNIQUE_CHIP_ID   8-hex-digit platform seed (default: 00000001).
  UNIXNU_DATA_GIB         Optional Data partition size in GiB.

Any other options (such as --no-deps, --check, --unique-chip-id, --data-ramdisk, --ipsw)
are forwarded directly to "unixnu release".
EOF
}

DEVICE=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OS_RAW=""
UNIXNU_ARG="${UNIXNU_ROOT:-}"
PAGE_SIZE_RAW=""
GPU_BACKEND="${UNIXNU_GPU_BACKEND:-native}"
UEFI_ARG="${UNIXNU_UEFI:-}"
INIT_DATA=0
SKIP_EXTRACT=0
VENDOR_SOURCE="${UNIXNU_VENDOR_SOURCE:-}"
DRY_RUN=0
NO_DEPS=0
EXTRA_ARGS=()

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --os)
      [ $# -ge 2 ] || { echo "error: --os requires a value" >&2; exit 2; }
      OS_RAW="$2"; shift 2
      ;;
    --os=*)
      OS_RAW="${1#*=}"; shift
      ;;
    --unixnu)
      [ $# -ge 2 ] || { echo "error: --unixnu requires a path" >&2; exit 2; }
      UNIXNU_ARG="$2"; shift 2
      ;;
    --unixnu=*)
      UNIXNU_ARG="${1#*=}"; shift
      ;;
    --page-size)
      [ $# -ge 2 ] || { echo "error: --page-size requires 16k or 4k" >&2; exit 2; }
      PAGE_SIZE_RAW="$2"; shift 2
      ;;
    --page-size=*)
      PAGE_SIZE_RAW="${1#*=}"; shift
      ;;
    --gpu-backend)
      [ $# -ge 2 ] || { echo "error: --gpu-backend requires native or m2v" >&2; exit 2; }
      GPU_BACKEND="$2"; shift 2
      ;;
    --gpu-backend=*)
      GPU_BACKEND="${1#*=}"; shift
      ;;
    --uefi)
      [ $# -ge 2 ] || { echo "error: --uefi requires a path" >&2; exit 2; }
      UEFI_ARG="$2"; shift 2
      ;;
    --uefi=*)
      UEFI_ARG="${1#*=}"; shift
      ;;
    --init-data)
      INIT_DATA=1; shift
      ;;
    --skip-extract)
      SKIP_EXTRACT=1; shift
      ;;
    --vendor-source)
      [ $# -ge 2 ] || { echo "error: --vendor-source requires a path" >&2; exit 2; }
      VENDOR_SOURCE="$2"; shift 2
      ;;
    --vendor-source=*)
      VENDOR_SOURCE="${1#*=}"; shift
      ;;
    --dry-run)
      DRY_RUN=1; shift
      ;;
    --no-deps)
      NO_DEPS=1
      EXTRA_ARGS+=("$1"); shift
      ;;
    --)
      shift
      EXTRA_ARGS+=("$@")
      break
      ;;
    *)
      EXTRA_ARGS+=("$1"); shift
      ;;
  esac
done

BOARD_INFO=$(python3 - "$DEVICE/board.toml" <<'PY'
import sys, tomllib
data = tomllib.load(open(sys.argv[1], 'rb'))
board = data.get('board', {})
arch = data.get('arch', {})
pkg = data.get('package', {})
os_profile = board.get('os_profile', '')
page_size = arch.get('page_size', 16384)
unixnu = pkg.get('unixnu', '')
print(os_profile)
print(page_size)
print(unixnu)
PY
)

BOARD_OS_PROFILE=$(printf '%s\n' "$BOARD_INFO" | sed -n '1p')
BOARD_PAGE_BYTES=$(printf '%s\n' "$BOARD_INFO" | sed -n '2p')
BOARD_UNIXNU=$(printf '%s\n' "$BOARD_INFO" | sed -n '3p')

if [ "$BOARD_PAGE_BYTES" = "4096" ]; then
  BOARD_PAGE_SIZE="4k"
else
  BOARD_PAGE_SIZE="16k"
fi

OS_EFFECTIVE="${OS_RAW:-$BOARD_OS_PROFILE}"
if [ -z "$OS_EFFECTIVE" ]; then
  echo "error: no OS profile specified and board.toml has no [board] os_profile" >&2
  exit 2
fi

case "$OS_EFFECTIVE" in
  macos|macos-27|macos-27.3-26C5035r)
    OS_ARG="macos-27"
    OS_PROFILE="macos-27.3-26C5035r"
    DEFAULT_PAGE_SIZE="16k"
    ;;
  27|ipados-27|ipados-27.0.1-24A446)
    OS_ARG="27"
    OS_PROFILE="ipados-27.0.1-24A446"
    DEFAULT_PAGE_SIZE="16k"
    ;;
  26|ipados-26|ipados-26.5.2-23F84)
    OS_ARG="26"
    OS_PROFILE="ipados-26.5.2-23F84"
    DEFAULT_PAGE_SIZE="4k"
    ;;
  17|ipados-17|ipados-17.7.11-21H461)
    OS_ARG="17"
    OS_PROFILE="ipados-17.7.11-21H461"
    DEFAULT_PAGE_SIZE="4k"
    ;;
  *)
    OS_ARG="$OS_EFFECTIVE"
    OS_PROFILE="$OS_EFFECTIVE"
    DEFAULT_PAGE_SIZE="$BOARD_PAGE_SIZE"
    ;;
esac

case "${PAGE_SIZE_RAW:-$DEFAULT_PAGE_SIZE}" in
  16k|16K|16384)
    PAGE_SIZE_LABEL="16k"
    PAGE_SIZE_BYTES="16384"
    ;;
  4k|4K|4096)
    PAGE_SIZE_LABEL="4k"
    PAGE_SIZE_BYTES="4096"
    ;;
  *)
    echo "error: unsupported --page-size '${PAGE_SIZE_RAW}' (expected 16k or 4k)" >&2
    exit 2
    ;;
esac

case "$GPU_BACKEND" in
  native|m2v) ;;
  *)
    echo "error: unsupported --gpu-backend '${GPU_BACKEND}' (expected native or m2v)" >&2
    exit 2
    ;;
esac

if [ "$OS_ARG" = "17" ] || [ "$OS_ARG" = "26" ]; then
  if [ "$PAGE_SIZE_LABEL" = "16k" ]; then
    echo "error: --page-size 16k is only supported for macOS 27 and iPadOS 27 (got --os ${OS_ARG})" >&2
    exit 2
  fi
fi

# Resolve optional *_4k_defconfig override when selecting 4 KiB CPU on a 16 KiB-default profile.
DEFCONFIG_OVERRIDE=""
if [ "$PAGE_SIZE_LABEL" = "4k" ] && [ "$DEFAULT_PAGE_SIZE" = "16k" ]; then
  BASE_DEFCONFIG=$(python3 - "$DEVICE/board.toml" "$OS_PROFILE" <<'PY'
import sys, tomllib
data = tomllib.load(open(sys.argv[1], 'rb'))
os_profile = sys.argv[2]
pkg_def = data.get('package', {}).get('defconfig', {}).get(os_profile)
ovr_def = data.get('os_overrides', {}).get(os_profile, {}).get('kernel', {}).get('defconfig')
ker_def = data.get('kernel', {}).get('defconfig', '')
print(pkg_def or ovr_def or ker_def)
PY
  )
  if [ -n "$BASE_DEFCONFIG" ] && [[ "$BASE_DEFCONFIG" != *_4k_defconfig ]]; then
    CANDIDATE="${BASE_DEFCONFIG%_defconfig}_4k_defconfig"
    if [ -f "$DEVICE/configs/$CANDIDATE" ]; then
      DEFCONFIG_OVERRIDE="$CANDIDATE"
    elif [ -n "$PAGE_SIZE_RAW" ]; then
      echo "error: --page-size 4k requested, but $DEVICE/configs/$CANDIDATE was not found" >&2
      exit 2
    fi
  fi
fi

if [ -n "$UNIXNU_ARG" ]; then
  UNIXNU="$UNIXNU_ARG"
elif [ -n "$BOARD_UNIXNU" ]; then
  UNIXNU="$BOARD_UNIXNU"
else
  echo 'error: board.toml needs [package] unixnu = "<path of the UniXNU checkout, relative to this repository>" (or pass --unixnu)' >&2
  exit 2
fi

case "$UNIXNU" in
  /*) ROOT="$UNIXNU" ;;
  *) ROOT=$(cd "$DEVICE/$UNIXNU" && pwd) ;;
esac
[ -f "$ROOT/unixnu" ] || { echo "error: UniXNU entrypoint not found at $ROOT/unixnu" >&2; exit 1; }

export UNIXNU_PAGE_SIZE="$PAGE_SIZE_BYTES"
export UNIXNU_GPU_BACKEND="$GPU_BACKEND"
export UNIXNU_UNIQUE_CHIP_ID="${UNIXNU_UNIQUE_CHIP_ID:-00000001}"
if [ "$SKIP_EXTRACT" = 1 ]; then
  export UNIXNU_ALLOW_MISSING_FIRMWARE=1
fi

RELEASE_ARGS=(release -D "$DEVICE" --os "$OS_ARG" --gpu-backend "$GPU_BACKEND")
[ -n "$UEFI_ARG" ] && RELEASE_ARGS+=(--uefi "$UEFI_ARG")
[ "$INIT_DATA" = 1 ] && RELEASE_ARGS+=(--init-data)
[ ${#EXTRA_ARGS[@]} -gt 0 ] && RELEASE_ARGS+=("${EXTRA_ARGS[@]}")

if [ "$DRY_RUN" = 1 ]; then
  echo "device:        $DEVICE"
  echo "unixnu:        $ROOT"
  echo "os:            $OS_ARG ($OS_PROFILE)"
  echo "page_size:     $PAGE_SIZE_LABEL ($PAGE_SIZE_BYTES bytes)"
  echo "gpu_backend:   $GPU_BACKEND"
  echo "defconfig:     ${DEFCONFIG_OVERRIDE:-<board.toml default>}"
  echo "skip_extract:  $SKIP_EXTRACT"
  echo "command:       python3 $ROOT/unixnu ${RELEASE_ARGS[*]}"
  exit 0
fi

# Prepare Ath12kWifi upstream Linux driver sources when present in the device repository.
WIFI_FETCH="$DEVICE/drivers/Ath12kWifi/tools/fetch-sources.py"
if [ "$NO_DEPS" = 0 ] && [ -f "$WIFI_FETCH" ] && [ ! -d "$DEVICE/drivers/Ath12kWifi/deps/linux" ]; then
  python3 "$WIFI_FETCH"
fi

# Run board proprietary firmware extraction (uses @fetch entries when VENDOR_SOURCE is unset).
if [ "$SKIP_EXTRACT" = 0 ] && [ -f "$DEVICE/scripts/extract-files.py" ]; then
  if [ -n "$VENDOR_SOURCE" ]; then
    python3 "$DEVICE/scripts/extract-files.py" "$VENDOR_SOURCE" --device "$DEVICE"
  else
    python3 "$DEVICE/scripts/extract-files.py" --device "$DEVICE"
  fi
fi

if [ -n "$DEFCONFIG_OVERRIDE" ]; then
  exec python3 - "$ROOT" "$DEVICE" "$OS_PROFILE" "$DEFCONFIG_OVERRIDE" "${RELEASE_ARGS[@]}" <<'PY'
import sys
from pathlib import Path

root, device, os_profile, defconfig, *argv = sys.argv[1:]
sys.path.insert(0, str(Path(root) / 'scripts'))
from unixnu import cli, config as cfg

board_path = (Path(device) / 'board.toml').resolve()
orig_load_toml = cfg.load_toml


def patched_load_toml(path):
    data = orig_load_toml(path)
    if Path(path).resolve() == board_path:
        data.setdefault('package', {}).setdefault('defconfig', {})[os_profile] = defconfig
        data.setdefault('kernel', {})['defconfig'] = defconfig
        override = data.get('os_overrides', {}).get(os_profile)
        if isinstance(override, dict) and isinstance(override.get('kernel'), dict):
            override['kernel']['defconfig'] = defconfig
    return data


cfg.load_toml = patched_load_toml
cli.main(argv)
PY
fi

exec python3 "$ROOT/unixnu" "${RELEASE_ARGS[@]}"
