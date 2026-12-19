#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Stage user-provided Android Apple Music AArch64 FairPlay ELF libraries locally.

Proprietary binaries are NEVER committed to any repository. This script enforces
that the output directory is gitignored (default: UniXNU/.cache/corefp), verifies
ELF64 AArch64 headers, writes a local SHA-256 manifest, and optionally runs a
live offline smoke check against the pure-arm64 unixnu-corefp-helper daemon.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shlex
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "UniXNU/.cache/corefp"
HELPER_BUILD = ROOT / "UniXNU/scripts/corefp-helper/build.py"
DEFAULT_REMOTE_DIR = "/private/var/db/unixnu-corefp/lib"
DEFAULT_HELPER_SOCKET = "/private/var/run/unixnu-corefp-helper.sock"

COREFP_LIBS = (
    "libCoreFP.so",
    "libCoreADI.so",
    "libFPDIFor3P.so",
    "libCoreLSKD.so",
    "libstoreapi.so",
    "libc++_shared.so",
)


def assert_gitignored(dest: Path) -> None:
    """Refuse to stage proprietary blobs into any git-tracked location."""
    dest = dest.resolve()
    for repo in (ROOT / "UniXNU", ROOT / "UniXNU-sheng", ROOT):
        try:
            rel = dest.relative_to(repo.resolve())
        except ValueError:
            continue
        res = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "-q", str(rel)],
            check=False,
        )
        if res.returncode != 0:
            raise SystemExit(
                f"refusing to write proprietary libraries to non-ignored path {dest} (inside {repo})"
            )
        return


def verify_elf64_aarch64(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    if len(data) < 64 or data[:4] != b"\x7fELF":
        raise SystemExit(f"{path.name}: not an ELF file")
    ei_class, ei_data = data[4], data[5]
    e_type, e_machine = struct.unpack_from("<HH", data, 16)
    if (ei_class, ei_data, e_type, e_machine) != (2, 1, 3, 183):
        raise SystemExit(
            f"{path.name}: expected ELF64 LSB ET_DYN EM_AARCH64, got "
            f"(class={ei_class}, data={ei_data}, type={e_type}, machine={e_machine})"
        )
    return {
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def stage_from_adb(out_dir: Path, package: str, serial: str | None) -> list[Path]:
    adb = ["adb"]
    if serial:
        adb.extend(["-s", serial])
    pm = subprocess.check_output(adb + ["shell", "pm", "path", package], text=True).strip()
    apk_lines = [line.removeprefix("package:").strip() for line in pm.splitlines() if line.startswith("package:")]
    if not apk_lines:
        raise SystemExit(f"package {package} not found on connected Android device")
    app_dir = str(Path(apk_lines[0]).parent)
    lib_dir = f"{app_dir}/lib/arm64"
    staged: list[Path] = []
    for name in COREFP_LIBS:
        remote = f"{lib_dir}/{name}"
        dst = out_dir / name
        res = subprocess.run(adb + ["pull", remote, str(dst)], capture_output=True, text=True)
        if res.returncode == 0 and dst.is_file():
            staged.append(dst)
        elif name == "libCoreFP.so":
            raise SystemExit(f"failed to pull required {remote}: {res.stderr.strip()}")
    return staged


def stage_from_apk(out_dir: Path, apk_path: Path) -> list[Path]:
    if not apk_path.is_file():
        raise SystemExit(f"APK not found: {apk_path}")
    staged: list[Path] = []
    with zipfile.ZipFile(apk_path, "r") as zf:
        names = set(zf.namelist())
        for lib in COREFP_LIBS:
            entry = f"lib/arm64-v8a/{lib}"
            if entry in names:
                dst = out_dir / lib
                dst.write_bytes(zf.read(entry))
                staged.append(dst)
            elif lib == "libCoreFP.so":
                raise SystemExit(f"required {entry} not found inside {apk_path}")
    return staged


def ipc_call(sock_path: Path, opcode: int, session_id: int = 0, payload: bytes = b"") -> tuple[int, int, bytes]:
    hdr = struct.pack("<IHHIIII", 0x43465031, 1, opcode, 0, session_id, len(payload), 0)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.connect(str(sock_path))
        s.sendall(hdr + payload)
        rh = b""
        while len(rh) < 24:
            chunk = s.recv(24 - len(rh))
            if not chunk:
                raise RuntimeError("truncated IPC response header")
            rh += chunk
        magic, ver, _op, status, rsid, rlen, _ = struct.unpack("<IHHIIII", rh)
        if magic != 0x43465031 or ver != 1:
            raise RuntimeError(f"bad IPC response header: magic={magic:#x} ver={ver}")
        body = b""
        while len(body) < rlen:
            chunk = s.recv(rlen - len(body))
            if not chunk:
                raise RuntimeError("truncated IPC response payload")
            body += chunk
        return status, rsid, body


def verify_with_helper(out_dir: Path) -> dict[str, object]:
    lib_path = (out_dir / "libCoreFP.so").resolve()
    if not lib_path.is_file():
        raise SystemExit(f"missing {lib_path}")
    with tempfile.TemporaryDirectory(prefix="corefp-verify-") as td_s:
        td = Path(td_s)
        subprocess.run([sys.executable, str(HELPER_BUILD), str(td / "staged"), "host"], check=True)
        helper = td / "staged/bin/unixnu-corefp-helper"
        sock_path = td / "corefp.sock"
        adi_root = td / "adi"
        adi_root.mkdir()
        proc = subprocess.Popen(
            [str(helper), "--socket", str(sock_path), "--lib", str(lib_path), "--adi-root", str(adi_root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            for _ in range(80):
                if sock_path.exists() or proc.poll() is not None:
                    break
                time.sleep(0.05)
            if proc.poll() is not None:
                out, err = proc.communicate()
                raise SystemExit(f"helper exited early ({proc.returncode}): {err or out}")

            st, _, body = ipc_call(sock_path, 2)  # COREFP_OP_STATUS
            if st != 0:
                raise SystemExit(f"STATUS failed: {st}")
            status_json = json.loads(body.decode("utf-8"))
            if not status_json.get("lib_loaded"):
                raise SystemExit(f"libCoreFP.so failed to load: {status_json}")

            sock_mode = stat.S_IMODE(sock_path.stat().st_mode)
            result: dict[str, object] = {
                "status": status_json,
                "socket_mode": f"{sock_mode:04o}",
            }
            mods = status_json.get("apple_modules", {})
            if mods.get("sap"):
                st_i, sid, _ = ipc_call(sock_path, 9)  # COREFP_OP_SAP_INIT
                if st_i != 0 or sid == 0:
                    raise SystemExit(f"SAP_INIT failed: status={st_i}")
                st_t, _, _ = ipc_call(sock_path, 12, session_id=sid)  # COREFP_OP_SAP_TEARDOWN
                if st_t != 0:
                    raise SystemExit(f"SAP_TEARDOWN failed: status={st_t}")
                result["sap_init_teardown"] = "ok"
            if mods.get("fpdi_lifecycle"):
                st_fc, fsid, fbody = ipc_call(sock_path, 24)  # COREFP_OP_FPDI_CREATE
                if st_fc != 0 or fsid == 0 or len(fbody) == 0:
                    raise SystemExit(f"FPDI_CREATE failed: status={st_fc} len={len(fbody)}")
                st_fd, _, _ = ipc_call(sock_path, 28, session_id=fsid)  # COREFP_OP_FPDI_DESTROY
                if st_fd != 0:
                    raise SystemExit(f"FPDI_DESTROY failed: status={st_fd}")
                result["fpdi_create_bytes"] = len(fbody)
            if mods.get("adi"):
                st_a, _, body_a = ipc_call(sock_path, 14, payload=struct.pack("<Q", 0))  # COREFP_OP_ADI_STATUS
                if st_a != 0 or len(body_a) != 4:
                    raise SystemExit(f"ADI_STATUS failed: status={st_a}")
                result["adi_status_code"] = struct.unpack("<i", body_a)[0]
            return result
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def build_remote_install_script(
    remote_tmp: str,
    remote_dir: str,
    manifest: dict[str, dict[str, object]],
    restart_ids: bool,
) -> str:
    """Build a fail-fast POSIX shell script to verify, atomically stage, and reload on target."""
    q_tmp = shlex.quote(remote_tmp)
    q_dir = shlex.quote(remote_dir)
    q_parent = shlex.quote(str(Path(remote_dir).parent))
    lines = [
        "set -eu",
        f'cleanup() {{ rm -rf {q_tmp}; }}',
        "trap cleanup EXIT",
    ]
    for name, info in manifest.items():
        expected = str(info["sha256"])
        q_file = shlex.quote(f"{remote_tmp}/{name}")
        lines.append(
            f'actual=$(shasum -a 256 {q_file} | awk \'{{print $1}}\'); '
            f'if [ "$actual" != "{expected}" ]; then '
            f'echo "sha256 mismatch for {name}" >&2; exit 1; fi'
        )
    lines.extend([
        'SUDO=""',
        'if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi',
        f"$SUDO install -d -m 0755 {q_parent} {q_dir}",
    ])
    for name in manifest:
        q_src = shlex.quote(f"{remote_tmp}/{name}")
        q_dst = shlex.quote(f"{remote_dir}/{name}")
        lines.append(f"$SUDO install -m 0644 {q_src} {q_dst}")
    lines.extend([
        "$SUDO launchctl kickstart -k system/org.unixnu.corefp-helper 2>/dev/null "
        "|| $SUDO launchctl load -w /Library/LaunchDaemons/org.unixnu.corefp-helper.plist",
        "sleep 1",
        "python3 - <<'PYSTATUS'\n"
        "import json, socket, struct\n"
        f"sock_path = {DEFAULT_HELPER_SOCKET!r}\n"
        "hdr = struct.pack('<IHHIIII', 0x43465031, 1, 2, 0, 0, 0, 0)\n"
        "with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:\n"
        "    s.settimeout(5.0)\n"
        "    s.connect(sock_path)\n"
        "    s.sendall(hdr)\n"
        "    rh = s.recv(24)\n"
        "    magic, ver, op, st, sid, rlen, _ = struct.unpack('<IHHIIII', rh)\n"
        "    body = b''\n"
        "    while len(body) < rlen:\n"
        "        chunk = s.recv(rlen - len(body))\n"
        "        if not chunk:\n"
        "            break\n"
        "        body += chunk\n"
        "data = json.loads(body.decode('utf-8'))\n"
        "print(json.dumps(data, indent=2))\n"
        "if st != 0 or not data.get('lib_loaded'):\n"
        "    raise SystemExit('unixnu-corefp-helper did not load libCoreFP.so')\n"
        "PYSTATUS",
    ])
    if restart_ids:
        lines.append("$SUDO killall -TERM identityservicesd rapportd 2>/dev/null || true")
    return "\n".join(lines) + "\n"


def deploy_via_ssh(
    out_dir: Path,
    manifest: dict[str, dict[str, object]],
    ssh_target: str | None,
    ssh_key: Path | None,
    ssh_port: int | None,
    remote_dir: str,
    restart_ids: bool,
    execute: bool,
) -> None:
    if "libCoreFP.so" not in manifest:
        raise SystemExit("cannot deploy: required libCoreFP.so is not staged")
    if not remote_dir.startswith("/") or any(c in remote_dir for c in ("\n", "\r", "\0")):
        raise SystemExit(f"invalid --remote-dir: {remote_dir!r}")

    staged_files = [out_dir / name for name in manifest]
    target_label = ssh_target or "<user>@<tablet-host>"
    ssh_opts = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
    scp_opts = ["-O", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
    if ssh_key is not None:
        ssh_opts.extend(["-i", str(ssh_key)])
        scp_opts.extend(["-i", str(ssh_key)])
    if ssh_port is not None:
        ssh_opts.extend(["-p", str(ssh_port)])
        scp_opts.extend(["-P", str(ssh_port)])

    if not execute:
        print("\n[DRY-RUN] --deploy-ssh plan (no SSH/SCP commands executed; pass --execute after user consent):")
        print(f"  Target:      {target_label}")
        print(f"  Remote dir:  {remote_dir}")
        print(f"  Files ({len(staged_files)}):")
        for name, info in manifest.items():
            print(f"    {name:18s} {info['size']:>10d} B  sha256={str(info['sha256'])[:16]}...")
        print(f"  Restart IDS: {'yes (identityservicesd + rapportd)' if restart_ids else 'no (helper only)'}")
        print("  Remote steps:")
        print("    1. Verify remote SHA-256 of every uploaded ELF64 AArch64 library")
        print(f"    2. Atomically install into {remote_dir} (mode 0644)")
        print("    3. Kickstart system/org.unixnu.corefp-helper")
        print(f"    4. Probe COREFP_OP_STATUS on {DEFAULT_HELPER_SOCKET} and assert lib_loaded=true")
        if restart_ids:
            print("    5. Send SIGTERM to identityservicesd and rapportd for clean reload")
        return

    if not ssh_target:
        raise SystemExit("--deploy-ssh --execute requires explicit --ssh-target <user@host>")

    remote_tmp = subprocess.check_output(
        ["ssh", *ssh_opts, ssh_target, "mktemp -d /tmp/unixnu-corefp-stage.XXXXXX"],
        text=True,
    ).strip()
    if not remote_tmp.startswith("/tmp/unixnu-corefp-stage."):
        raise SystemExit(f"unexpected remote staging directory: {remote_tmp!r}")

    try:
        subprocess.run(
            ["scp", *scp_opts, *[str(p) for p in staged_files], f"{ssh_target}:{remote_tmp}/"],
            check=True,
        )
        exec_script = build_remote_install_script(remote_tmp, remote_dir, manifest, restart_ids)
        subprocess.run(
            ["ssh", *ssh_opts, ssh_target, "sh -s"],
            input=exec_script,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        subprocess.run(
            ["ssh", *ssh_opts, ssh_target, f"rm -rf {shlex.quote(remote_tmp)}"],
            check=False,
        )
        raise SystemExit(f"SSH deployment failed (rc={exc.returncode})") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--from-adb", action="store_true", help="Pull libraries from connected Android device")
    src.add_argument("--from-apk", type=Path, help="Extract libraries from a local Apple Music ARM64 APK")
    parser.add_argument("--package", default="com.apple.android.music", help="Android package name (with --from-adb)")
    parser.add_argument("--adb-serial", default=None, help="Optional ADB serial if multiple devices are attached")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Gitignored staging directory")
    parser.add_argument("--verify", action="store_true", help="Run live offline smoke test with unixnu-corefp-helper")
    parser.add_argument(
        "--deploy-ssh",
        action="store_true",
        help="Plan (dry-run default) or execute SSH deployment to persistent tablet storage",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually run SSH/SCP commands for --deploy-ssh (requires explicit user consent and --ssh-target)",
    )
    parser.add_argument("--ssh-target", default=None, help="Target SSH destination (<user@host>) for --deploy-ssh")
    parser.add_argument("--ssh-key", type=Path, default=None, help="Optional SSH identity key path for --deploy-ssh")
    parser.add_argument("--ssh-port", type=int, default=None, help="Optional SSH port for --deploy-ssh")
    parser.add_argument(
        "--remote-dir",
        default=DEFAULT_REMOTE_DIR,
        help=f"Remote library directory on tablet (default: {DEFAULT_REMOTE_DIR})",
    )
    parser.add_argument(
        "--restart-ids",
        action="store_true",
        help="Also restart identityservicesd and rapportd after helper reload (--deploy-ssh)",
    )
    args = parser.parse_args()

    out_dir = args.out.resolve()
    assert_gitignored(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.from_adb:
        staged = stage_from_adb(out_dir, args.package, args.adb_serial)
    elif args.from_apk:
        staged = stage_from_apk(out_dir, args.from_apk)
    else:
        staged = [out_dir / name for name in COREFP_LIBS if (out_dir / name).is_file()]
        if not staged:
            raise SystemExit("no libraries staged yet; pass --from-adb or --from-apk <path>")

    manifest = {name: verify_elf64_aarch64(path) for path in staged for name in (path.name,)}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Staged {len(manifest)} verified ELF64 AArch64 libraries in {out_dir}:")
    for name, info in manifest.items():
        print(f"  {name:18s} {info['size']:>10d} B  sha256={info['sha256'][:16]}...")

    if args.verify:
        res = verify_with_helper(out_dir)
        print("Live unixnu-corefp-helper offline smoke test PASS:")
        print(json.dumps(res, indent=2))

    if args.deploy_ssh:
        deploy_via_ssh(
            out_dir=out_dir,
            manifest=manifest,
            ssh_target=args.ssh_target,
            ssh_key=args.ssh_key,
            ssh_port=args.ssh_port,
            remote_dir=args.remote_dir,
            restart_ids=args.restart_ids,
            execute=args.execute,
        )


if __name__ == "__main__":
    main()
