#!/usr/bin/env python3
"""Build payload runtime inputs from a pinned IPSW and the selected sources.

Invoked by unixnu.runtime with a JSON request; no device ID or private binary is
stored in source control. Existing Data seeds are copied into no writable mount.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from mesa_patch_identity import validate_recorded_patches


def run(*command, **kwargs):
    subprocess.run([str(part) for part in command], check=True, **kwargs)


def script(name, *args, **kwargs):
    run(sys.executable, ROOT / 'scripts' / name, *args, **kwargs)


@contextlib.contextmanager
def os_mount(image, work):
    # A developer may already have this exact OS mounted for inspection. Reuse
    # only a read-only attachment, and leave its lifetime with its owner.
    info = plistlib.loads(subprocess.check_output(['hdiutil', 'info', '-plist']))
    for entry in info.get('images', []):
        if Path(entry.get('image-path', '')).resolve() != Path(image).resolve():
            continue
        if entry.get('writeable', True):
            raise SystemExit('The IPSW OS image is already attached writable; require an unchanged read-only input')
        mounts = [Path(item['mount-point']) for item in entry.get('system-entities', [])
                  if item.get('mount-point') and (Path(item['mount-point']) / 'sbin/launchd').is_file()]
        if len(mounts) == 1:
            yield mounts[0]
            return
    mount = work / 'os-mount'
    mount.mkdir()
    attached = plistlib.loads(subprocess.check_output(['hdiutil', 'attach', '-readonly', '-nobrowse',
                                                       '-noverify', '-nomount', '-plist', str(image)]))
    volume = next((item.get('dev-entry') for item in attached.get('system-entities', [])
                   if item.get('potentially-mountable') and item.get('dev-entry')), None)
    device = attached['system-entities'][0]['dev-entry']
    if not volume:
        subprocess.run(['hdiutil', 'detach', device, '-force'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise SystemExit(f'{image}: no mountable APFS volume in OS image')
    try:
        subprocess.run(['diskutil', 'mount', 'readOnly', '-mountPoint', str(mount), str(volume)],
                       check=True, stdout=subprocess.DEVNULL)
        yield mount
    finally:
        subprocess.run(['diskutil', 'unmount', str(mount), 'force'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(['hdiutil', 'detach', device, '-force'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def checkout(path, pin):
    if not path.exists():
        path.mkdir(parents=True)
        run('git', 'init', '-q', path)
        run('git', '-C', path, 'fetch', '--depth=1', pin.get('mirror', pin['repository']), pin['commit'])
        run('git', '-C', path, 'checkout', '--detach', 'FETCH_HEAD')
        return True
    revision = subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    if revision != pin['commit']:
        raise SystemExit(f'{path}: source revision differs from its pin; preserve and inspect the checkout')
    return False


def make_prime_list(request, work, os_root):
    paths, counts = set(), {}

    def collect(mount, prefix):
        command = [sys.executable, str(ROOT / 'scripts/list-metal-libraries.py'), str(mount), prefix]
        return set(subprocess.check_output(command, text=True).splitlines())

    for image in request['prime_images']:
        if Path(image['image']).resolve() == Path(request['os_image']).resolve():
            found = collect(os_root, image['prefix'])
        else:
            # Use a system mount point when the build output resides on an attached image.
            with tempfile.TemporaryDirectory(prefix=f'unixnu-prime-{image["name"]}-') as scratch:
                with os_mount(image['image'], Path(scratch)) as mount:
                    found = collect(mount, image['prefix'])
        counts[image['name']] = len(found)
        paths.update(found)
    if not paths:
        raise SystemExit('No Metal libraries in the selected runtime images')
    output = ROOT / 'build/prime-list.txt'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text('\n'.join(sorted(paths)) + '\n')
    output.with_suffix('.json').write_text(json.dumps(dict(images=request['prime_images'], counts=counts,
                                                        libraries=len(paths)), indent=2) + '\n')
    print(f'Metal priming inventory: {len(paths)} paths, {counts}', flush=True)
    return output


def resolve_pagesize(request=None):
    raw = (request.get('page_size') if isinstance(request, dict) else None) or os.environ.get('UNIXNU_PAGE_SIZE', '4096')
    size = int(raw)
    if size not in (4096, 16384):
        raise ValueError(f'page_size must be 4096 or 16384, got {raw!r}')
    return size


def build_plugin(target, pagesize=None):
    pagesize = resolve_pagesize({'page_size': pagesize} if pagesize is not None else None)
    translator = json.loads((ROOT / 'scripts/data/gpu-metal-vulkan-inputs.json').read_text())['translator']
    checkout(ROOT / '.cache/gpu-reference/metal2vulkan', translator)
    script('build-adreno-metal-bridge.py', '--target', target, '--manifest-only')
    pins = json.loads((ROOT / 'scripts/data/adreno-compiler-inputs.json').read_text())
    mesa = ROOT / '.cache/mesa-work'
    fresh = checkout(mesa, pins['mesa'])
    if fresh:
        for patch in pins['patches']:
            run('git', '-C', mesa, 'apply', ROOT / patch)
    validate_recorded_patches(ROOT, mesa, pins)
    venv = ROOT / '.cache/mesa-venv'
    if not (venv / 'bin/python').is_file():
        run(sys.executable, '-m', 'venv', venv)
    run(venv / 'bin/python', '-m', 'pip', 'install', '-r', ROOT / 'scripts/requirements-adreno-compiler.txt')
    script('build-turnip-darwin.py', '--target', target)
    # Replay is a diagnostic capture from a host GPU simulation, not a runtime
    # dependency. Do not require unrelated test fixtures in a release build.
    script('build-adreno-metal-plugin.py', '--target', target, '--no-replay', '--reuse-bridge', '--pagesize', str(pagesize))
    return ROOT / 'build' / {'ios27': 'adreno-metal-plugin27', 'macos27': 'adreno-metal-plugin-macos27'}.get(target, 'adreno-metal-plugin')


def build_native_plugin(target='macos27', pagesize=None):
    pagesize = resolve_pagesize({'page_size': pagesize} if pagesize is not None else None)
    out_dir = ROOT / f'build/native-metal-plugin-{target}'
    script('build-native-metal-plugin.py', '--target', target,
           '--out', out_dir / 'NativeAdrenoMetal.bundle', '--pagesize', str(pagesize))
    return out_dir


def build_boot_shims(work, base=None, pagesize=None):
    """macOS on a read-only root container: the owner apfs_boot_util (scripts/macos-boot-shims) below bootshim/ of the addon
    (BASE, or one of its own), which the kernel shows over apfs.fs/Contents/Resources with apfs-boot-shim=1."""
    pagesize = resolve_pagesize({'page_size': pagesize} if pagesize is not None else None)
    tree = work / 'boot-shims'
    (tree / 'bootshim').mkdir(parents=True)
    exe = tree / 'bootshim/apfs_boot_util'
    sdk = subprocess.check_output(['xcrun', '--sdk', 'macosx', '--show-sdk-path'], text=True).strip()
    run('xcrun', '--sdk', 'macosx', 'clang', '-target', 'arm64e-apple-macos27.0', '-isysroot', sdk, '-O2', '-Wall', '-Werror',
        ROOT / 'scripts/macos-boot-shims/apfs_boot_util.c', '-o', exe)
    run('codesign', '--force', '--sign', '-', '--pagesize', str(pagesize), '--identifier', 'org.unixnu.apfs_boot_util', exe)
    if base is None:
        base = work / 'boot-shims-empty.bin'
        base.write_bytes(b'NGPUADD2' + struct.pack('<IIQ', 0, 0, 24))
    addon = work / 'boot-shims.bin'
    script('addon-add-dir.py', base, addon, 'bootshim', tree / 'bootshim')
    return addon


def bundle_cdhash(path, options=()):
    detail = subprocess.run(['codesign', '--display', '--verbose=4', *options, str(path)],
                            check=True, capture_output=True, text=True).stderr
    match = re.search(r'^CDHash=([0-9a-f]{40})$', detail, re.M)
    if not match:
        raise SystemExit('no CDHash for ' + str(path))
    return match[1]


def verified_cdhash(path, detached=None):
    options = ['--detached', str(detached)] if detached else []
    run('codesign', '--verify', '--strict', *options, path)
    return bundle_cdhash(path, options)


def addon_hashes(path, work, system_bundles=(), system_executables=None):
    data = path.read_bytes()
    if data[:8] != b'NGPUADD2' or len(data) < 24 or struct.unpack_from('<Q', data, 16)[0] != len(data):
        raise SystemExit('invalid GPU addon')
    at, executables, system = 24, [], []
    # Unchanged OS bundles keep Apple's signature, which the host's strict check calls obsolete.
    system_prefixes = tuple(f'audio/{name}/' for name in system_bundles)
    for _ in range(struct.unpack_from('<I', data, 8)[0]):
        length, mode, size, packed = struct.unpack_from('<IIQQ', data, at)
        at += 24
        name = data[at:at + length - 1].decode()
        if not 1 < length <= 160 or name.startswith('/') or '..' in Path(name).parts:
            raise SystemExit('invalid addon path')
        at += (length + 7) & ~7
        body = zlib.decompress(data[at:at + packed])
        at += (packed + 7) & ~7
        if len(body) != size:
            raise SystemExit('invalid addon entry size')
        output = work / name
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(body)
        output.chmod(mode & 0o777)
        if body[:4] in (b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe'):
            unchanged = (system_executables or {}).get(name)
            if unchanged and hashlib.sha256(body).hexdigest() != unchanged:
                raise ValueError('original system executable changed in addon: ' + name)
            (system if unchanged or name.startswith(system_prefixes) else executables).append(output)
    if at != len(data) or not executables:
        raise SystemExit('invalid addon length or no executables')
    hashes = [verified_cdhash(executable) for executable in executables]
    hashes += [bundle_cdhash(executable) for executable in system]
    cache = work / 'xpc/launchd.plist'
    if cache.is_file():
        signature = cache.with_suffix('.plist.sig')
        if not signature.is_file():
            raise SystemExit('owner launchd cache requires its detached signature')
        hashes.append(verified_cdhash(cache, signature))
    return sorted(set(hashes))


def merge_launchd_cache(source, daemons, destination, job_environment=None, job_overrides=None):
    """Add owner jobs and board-selected environment values to the OS launchd cache."""
    original = plistlib.loads(source.read_bytes())
    merged = plistlib.loads(source.read_bytes())
    jobs = merged['LaunchDaemons']
    added = []
    for path in sorted(daemons.glob('*.plist')):
        job = plistlib.loads(path.read_bytes())
        if not job['Label'].startswith('org.unixnu.'):
            raise ValueError('owner service label required: ' + str(path))
        key = '/System/Library/LaunchDaemons/' + path.name
        if key in jobs:
            raise ValueError('OS launchd cache already owns ' + key)
        jobs[key] = job
        added.append(key)
    if not added and not job_environment and not job_overrides:
        raise ValueError('no owner launchd jobs or selected OS job changes')
    assert all(merged[key] == value for key, value in original.items() if key != 'LaunchDaemons')
    assert all(jobs[key] == value for key, value in original['LaunchDaemons'].items())
    for label, environment in (job_environment or {}).items():
        matches = [jobs[key] for key, job in original['LaunchDaemons'].items() if job.get('Label') == label]
        if len(matches) != 1:
            raise ValueError(f'expected one OS launchd job for {label}, found {len(matches)}')
        if not isinstance(environment, dict) or not all(isinstance(value, str) for value in environment.values()):
            raise ValueError(f'launchd environment values for {label} must be strings')
        matches[0].setdefault('EnvironmentVariables', {}).update(environment)
    fields = {'UserName': str, 'EnableTransactions': bool, 'EnablePressuredExit': bool,
              'ThrottleInterval': int}
    for label, changes in (job_overrides or {}).items():
        matches = [jobs[key] for key, job in original['LaunchDaemons'].items() if job.get('Label') == label]
        if len(matches) != 1:
            raise ValueError(f'expected one OS launchd job for {label}, found {len(matches)}')
        if not changes or not isinstance(changes, dict) or not set(changes) <= fields.keys():
            raise ValueError('unsupported OS launchd job override: ' + label)
        for key, value in changes.items():
            if type(value) is not fields[key] or (key == 'ThrottleInterval' and value < 0):
                raise ValueError(f'invalid {key} for OS launchd job {label}')
            if key == 'UserName' and not re.fullmatch('[a-z_][a-z0-9_-]*', value):
                raise ValueError('invalid launchd user for ' + label)
        matches[0].update(changes)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # This dictionary is consumed by launchd's private cached-plist parser.
    # Use the platform serializer for its binary representation.
    destination.write_bytes(plistlib.dumps(merged, fmt=plistlib.FMT_XML, sort_keys=False))
    run('plutil', '-convert', 'binary1', destination)
    assert plistlib.loads(destination.read_bytes()) == merged
    return dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                output_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                original_jobs=len(original['LaunchDaemons']), added_jobs=added,
                original_entries_preserved=not job_environment and not job_overrides,
                job_environment=job_environment or {}, job_overrides=job_overrides or {}, serializer='Apple plutil binary1')


def sign_launchd_cache(path, pagesize=None):
    """The unchanged OS cache loader checks this signature and its trust hash."""
    pagesize = resolve_pagesize({'page_size': pagesize} if pagesize is not None else None)
    signature = path.with_suffix('.plist.sig')
    run('codesign', '--force', '--sign', '-', '--pagesize', str(pagesize),
        '--digest-algorithm', 'sha256', '--identifier', 'org.unixnu.wifi.launchd-cache',
        '--detached', signature, path)
    return dict(cdhash=verified_cdhash(path, signature),
                detached_signature_sha256=hashlib.sha256(signature.read_bytes()).hexdigest())


# The manual desktop invalidates rendered icons once per GPU build. The generation
# is recorded only after both stores and service restart requests are handled.
ICON_CACHE_FUNCTION = r"""restart_icon_services() {
    for service in iconservicesd iconservicesagent; do
        status=0
        /usr/bin/pkill -TERM -x "$service" || status=$?
        [ "$status" -le 1 ] || return "$status"
    done
}

clear_stale_icon_caches() (
    root=$1
    build="$root/System/Library/Extensions/NativeAdrenoMetal.bundle/Contents/Resources/gpu-build.json"
    [ -f "$build" ] || build="$root/Library/GPUBundles/NativeAdrenoMetal.bundle/Contents/Resources/gpu-build.json"
    state="$root/private/var/db/unixnu"
    marker="$state/icon-cache-build"
    [ -f "$build" ] || exit 0
    identity=$(/usr/bin/shasum -a 256 < "$build") || exit 1
    [ "$identity" != "$(/bin/cat "$marker" 2>/dev/null)" ] || exit 0
    [ ! -d "$marker" ] || exit 1
    /bin/mkdir -p "$state" || exit 1
    stamp=$(/usr/bin/mktemp "$state/.icon-cache-build.XXXXXXXX") || exit 1
    trap '/bin/rm -f "$stamp"' EXIT
    printf '%s\n' "$identity" > "$stamp" || exit 1

    /bin/rm -rf "$root/Library/Caches/com.apple.iconservices.store" || exit 1
    folders="$root/private/var/folders"
    if [ -d "$folders" ]; then
        for bucket in "$folders"/*; do
            [ -d "$bucket" ] || continue
            [ ! -L "$bucket" ] || continue
            [ "${bucket##*/}" != "zz" ] || continue
            [ -r "$bucket" ] && [ -x "$bucket" ] || exit 1
            for sub in "$bucket"/*; do
                [ -d "$sub" ] || continue
                [ ! -L "$sub" ] || continue
                [ -r "$sub" ] && [ -x "$sub" ] || exit 1
                for target in "$sub/C/com.apple.iconservices" "$sub/C/com.apple.iconservices.store"; do
                    [ -e "$target" ] || [ -L "$target" ] || continue
                    /bin/rm -rf -- "$target" || exit 1
                done
            done
        done
    fi
    restart_icon_services || exit 1
    /bin/mv -f "$stamp" "$marker"
)
"""


def icon_cache_job():
    """Refresh icon stores on a manual desktop boot."""
    command = ICON_CACHE_FUNCTION + (
        '[ "$(/bin/cat /private/var/ngpu/test/share/manual-session 2>/dev/null)" = 1 ] || exit 0\n'
        'clear_stale_icon_caches ""')
    return dict(Label='org.unixnu.icon-cache.generation', RunAtLoad=True, ProgramArguments=['/bin/sh', '-c', command])


def spotlight_off_job():
    """Disable Spotlight indexing by default on macOS boots unless explicitly opted in.

    Opt back in on a device by creating /private/var/db/.unixnu-spotlight-enable
    and running `sudo mdutil -a -i on`. Boards can omit the job at build time
    by setting runtime.spotlight_off = false.
    """
    command = (
        '[ -f /private/var/db/.unixnu-spotlight-enable ] && exit 0\n'
        'for attempt in 1 2 3 4 5; do\n'
        '    /usr/bin/mdutil -a -i off >/dev/null 2>&1 && exit 0\n'
        '    /bin/sleep 2\n'
        'done\n'
        'exit 0'
    )
    return dict(Label='org.unixnu.spotlight-off', RunAtLoad=True, ProgramArguments=['/bin/sh', '-c', command])


def powerlog_after_unlock_job():
    """Restart PerfPowerServices once the console login has unlocked the keybag.

    On automatic login PerfPowerServices starts before loginwindow unlocks the
    keybag, sees KEYBAG: Locked and stays in lite mode without opening the
    PowerLog database.  Wait for the console session, then restart it if it
    does not hold the database open so PowerLogCore records battery and
    screen-on history again.
    """
    command = (
        'while :; do\n'
        '    /usr/bin/who 2>/dev/null | /usr/bin/grep -q " console" && break\n'
        '    /bin/sleep 2\n'
        'done\n'
        'for attempt in 1 2 3; do\n'
        '    /bin/sleep 3\n'
        '    pid=$(/usr/bin/pgrep -x PerfPowerServices)\n'
        '    if [ -n "$pid" ] && /usr/sbin/lsof -p "$pid" 2>/dev/null | '
        '/usr/bin/grep -q "CurrentPowerlog.PLSQL"; then\n'
        '        exit 0\n'
        '    fi\n'
        '    [ -n "$pid" ] && /bin/kill "$pid"\n'
        '    /bin/sleep 5\n'
        'done\n'
        'exit 0'
    )
    return dict(Label='org.unixnu.powerlog-after-unlock', RunAtLoad=True,
                ProgramArguments=['/bin/sh', '-c', command])


def securetoken_disable_job():
    """Disable SecureToken on existing local macOS users (uid >= 500) via opendirectoryd/dscl.

    UniXNU's software AKS has no SEP-backed APFS volume keybag, so opendirectoryd fails
    APFSVolumeSetUnlockRecord with EILSEQ during password changes unless the user carries
    ;DisabledTags;SecureToken. Direct writes to /private/var/db/dslocal are denied by SIP,
    so this one-shot LaunchDaemon updates local user records through Apple-signed dscl once
    opendirectoryd is ready.
    """
    command = (
        'DSCL="${UNIXNU_DSCL:-/usr/bin/dscl}"\n'
        'SLEEP="${UNIXNU_SLEEP:-/bin/sleep}"\n'
        'users=""\n'
        'for attempt in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do\n'
        '    users=$("$DSCL" . -list /Users UniqueID 2>/dev/null) && [ -n "$users" ] && break\n'
        '    "$SLEEP" 2\n'
        'done\n'
        '[ -n "$users" ] || exit 0\n'
        "printf '%s\\n' \"$users\" | while read -r user uid; do\n"
        '    case "$user" in ""|_*|root|daemon|nobody) continue ;; esac\n'
        '    case "$uid" in ""|*[!0-9]*) continue ;; esac\n'
        '    [ "$uid" -ge 500 ] 2>/dev/null || continue\n'
        '    auth=$("$DSCL" . -read "/Users/$user" AuthenticationAuthority 2>/dev/null) || continue\n'
        '    case "$auth" in\n'
        '        *";SecureToken;"*|*";OTI;"*) continue ;;\n'
        '    esac\n'
        "    if printf '%s\\n' \"$auth\" | /usr/bin/grep -qE ';DisabledTags;([^[:space:]]*;)?SecureToken(;|$|[[:space:]])'; then\n"
        '        continue\n'
        '    fi\n'
        '    "$DSCL" . -append "/Users/$user" AuthenticationAuthority ";DisabledTags;SecureToken" >/dev/null 2>&1 || true\n'
        'done\n'
        'exit 0'
    )
    return dict(Label='org.unixnu.securetoken-disable', RunAtLoad=True, ProgramArguments=['/bin/sh', '-c', command])


def airplay_sw_encoder_prefs():
    """System preferences for AirPlay mirroring sender & receiver on macOS boards without Apple AVE / 4:4:4 HEVC HW decode.

    AVConfBasedMirroringSenderAllowAllDevices=false makes APSHasUDPMirroringSenderSupport() return false so
    AirPlayXPCHelper takes classic TCP APEndpointStreamScreen (FigVirtualDisplayProcessor) instead of
    AVConference UDP (VCPRealtimeEncoder, which hardcodes Apple AVE hardware).
    AVConfBasedMirroringReceiverAllowAllDevices=false makes APSHasUDPMirroringReceiverSupport() return false so
    AirPlayReceiver disables AVConference UDP (where VCHardwareSettingsMac unconditionally advertises 4:4:4 HEVC
    '444f' on macOS) and Mac senders fall back to classic TCP APEndpointStreamScreen (single-stream 4:2:0 decoded
    via VideoToolbox / Qualcomm Iris VPU, honoring receiverSupports444=false).
    receiverSupports444=false makes AirPlayReceiver (APReceiverSystemInfoCopyDisplaysInfoForUserVersion) advertise
    4:2:0 instead of 4:4:4 HEVC ('444f' / HEVC_Main444_AutoLevel) on the classic TCP path, avoiding
    kVTVideoDecoderUnsupportedDataFormatErr (-12910) on boards without 4:4:4 HEVC hardware decode.
    In FigVirtualDisplayProcessor (fvdp_initFromPrefs):
    - wirelessdisplay_enable_hw_acc=false passes EnableHardwareAcceleratedVideoEncoder=false to VideoToolbox.
    - wirelessdisplay_encoder_codec_type='avc1' and input/writeback '420f' select AppleH264SW 4:2:0 H.264 instead of
      HEVC 'ftvh' / 4:4:4 '444f' (which have no software encoder in VideoToolbox).
    - wirelessdisplay_encoderusage='facetime' maps to EncoderUsage=1 (zero-lookahead real-time mode in AppleH264SW;
      the default 'airplay'=20 buffers 13 frames before emitting frame 0 and deadlocks against fvdp's pending limit).
    - wirelessdisplay_encodermaxframes=8 provides headroom over fvdp's default 3-frame pending cap.
    """
    return {
        'com.apple.airplay.plist': {
            'AVConfBasedMirroringSenderAllowAllDevices': False,
            'AVConfBasedMirroringReceiverAllowAllDevices': False,
            'receiverSupports444': False,
        },
        'com.apple.coremedia.plist': {
            'wirelessdisplay_enable_hw_acc': False,
            'wirelessdisplay_encoder_codec_type': 'avc1',
            'wirelessdisplay_encoder_input_pixel_format': '420f',
            'wirelessdisplay_writeback_pixel_format': '420f',
            'wirelessdisplay_encoderusage': 'facetime',
            'wirelessdisplay_encodermaxframes': 8,
        },
    }


def build_fingerprint_runtime(request, addon, work, out):
    """Build the selected device fingerprint service into the owner addon; no target installer."""
    if request.get('target') != 'macos27' or addon is None:
        raise ValueError('fingerprint service requires a macOS runtime addon')
    fingerprint = work / 'fingerprint'
    builder = Path(request['device']) / 'scripts/build-fingerprint-app.py'
    if not builder.is_file():
        raise ValueError('selected device has no fingerprint runtime builder')
    firmware = work / 'fingerprint-firmware'
    run(sys.executable, Path(request['device']) / 'scripts/stage-fingerprint-firmware.py', firmware)
    run(sys.executable, builder, fingerprint)
    # sheng Touch ID only: keep the BiometricKit daemon and its /usr/libexec
    # union-mount copy plus the FPC TA firmware. The legacy Finger ID/Xiaomi
    # Fingerprint app, helper, PAM/SecurityAgent plugins and the
    # org.unixnu.sheng-fingerprint LaunchDaemon bootstrap stay out of boot.
    touchid = work / 'fingerprint-touchid'
    touchid.mkdir()
    shutil.copy2(fingerprint / 'sheng-biometricd', touchid / 'sheng-biometricd')
    libexec = work / 'fingerprint-libexec'
    libexec.mkdir()
    shutil.copy2(fingerprint / 'sheng-biometricd', libexec / 'biometrickitd')
    candidate = work / 'fingerprint-addon.bin'
    script('addon-add-dir.py', addon, candidate, 'fingerprint', touchid,
           'libexec', libexec, 'firmware', firmware / 'firmware')
    addon = out / 'fingerprint-addon.bin'
    candidate.replace(addon)
    return addon


def build_power_bridge_runtime(addon, work, out, target='macos27', pagesize=None):
    """Build and stage the event-driven unixnu-power-bridge LaunchDaemon into the macOS runtime addon."""
    if target != 'macos27' or addon is None:
        raise ValueError('power-bridge service requires a macOS runtime addon')
    pagesize = resolve_pagesize({'page_size': pagesize} if pagesize is not None else None)
    power_bridge = work / 'power-bridge'
    script('power-bridge/build.py', power_bridge, target, '--pagesize', str(pagesize))
    report = json.loads((power_bridge / 'report.json').read_text())
    candidate = work / 'power-bridge-addon.bin'
    script('addon-add-dir.py', addon, candidate, 'bin', power_bridge / 'bin',
           'Library/LaunchDaemons', power_bridge / 'daemons')
    staged = out / 'power-bridge-addon.bin'
    candidate.replace(staged)
    (out / 'power-bridge.json').write_bytes((power_bridge / 'report.json').read_bytes())
    return staged, report


def stage_addon_tools(request, addon, work, out):
    """Stage device-provided runtime addon directories through generic device tools."""
    for index, tool in enumerate(request.get('addon_tools', [])):
        if addon is None:
            raise ValueError(f'addon tool {tool} requires a runtime addon')
        stem = f'{index}-{Path(tool).stem}'
        stage = work / ('addon-' + stem)
        stage.mkdir()
        run(sys.executable, Path(request['device']) / tool, stage)
        report_path = stage / 'report.json'
        if not report_path.is_file():
            raise ValueError(f'{tool}: missing report.json')
        addon_report = json.loads(report_path.read_text())
        directories = addon_report.get('directories')
        if not isinstance(directories, dict) or not directories:
            raise ValueError(f'{tool}: report.json needs a non-empty directories map')
        addon_dirs = []
        for prefix, relative in directories.items():
            if (not isinstance(prefix, str) or not isinstance(relative, str) or not prefix or not relative or
                    Path(prefix).is_absolute() or '..' in Path(prefix).parts or
                    Path(relative).is_absolute() or '..' in Path(relative).parts or
                    not (stage / relative).is_dir()):
                raise ValueError(f'invalid addon directory from {tool}')
            addon_dirs += [prefix, stage / relative]
        candidate = work / ('addon-' + stem + '-addon.bin')
        script('addon-add-dir.py', addon, candidate, *addon_dirs)
        addon = out / ('addon-' + stem + '-addon.bin')
        candidate.replace(addon)
        (out / ('addon-' + stem + '.json')).write_bytes(report_path.read_bytes())
    return addon


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, required=True)
    request = json.loads(parser.parse_args().request.read_text())
    out = Path(request['output'])
    seed = Path(request['data_ramdisk'])
    addon = Path(request['gpu_addon']) if request.get('gpu_addon') else None
    trust = Path(request['trust_cache']) if request.get('trust_cache') else None
    want_addon = request.get('gpu_addon_enabled', True)
    pagesize = resolve_pagesize(request)
    os.environ['UNIXNU_PAGE_SIZE'] = str(pagesize)
    with tempfile.TemporaryDirectory(prefix='prepare-', dir=out) as td:
        work = Path(td)
        if not seed.is_file() or (addon is None and want_addon):
            with os_mount(request['os_image'], work) as mount:
                if not seed.is_file():
                    if not request['init_data']:
                        raise SystemExit('refuse to generate Data without --init-data')
                    script('make-data-seed.py', mount, seed, '--gib', str(request['data_gib']),
                           '--build', request['build'], *(['--skip-setup'] if request.get('skip_setup') else []))
                if addon is None and want_addon:
                    gpu_backend = request.get('gpu_backend') or ('native' if request['target'] in ('macos27', 'ios27') else 'm2v')
                    if gpu_backend not in ('native', 'm2v'):
                        raise SystemExit(f'unsupported gpu_backend: {gpu_backend}')
                    prime_list = (make_prime_list(request, work, mount)
                                  if request['target'] == 'macos27' and gpu_backend == 'm2v' else None)
                    plugin = (build_native_plugin(request['target'], pagesize=pagesize)
                              if request['target'] in ('macos27', 'ios27') and gpu_backend == 'native'
                              else build_plugin(request['target'], pagesize=pagesize))
                    extra = []
                    if prime_list is not None:
                        extra += ['--prime-list', prime_list]
                    for profile in request.get('wallpapers', []):
                        destination = work / profile
                        script('make-wallpaper-overlay.py', mount, destination, profile)
                        extra += ['--wallpaper-floating' if profile.endswith('-floating') else '--wallpaper', destination]
                    candidate = work / 'gpuaddon.bin'
                    # macOS: the plugin goes to /Library/GPUBundles (GPUBundles/ files; the kernel writes and protects them).
                    if request['target'] == 'macos27':
                        extra += ['--prefix', 'GPUBundles']
                        if gpu_backend == 'native':
                            extra += ['--allow-no-shader-cache']
                    script('make-gpu-addon.py', '--publish', '--no-daemon', *extra, candidate,
                           env=dict(os.environ, ADRENO_PLUGIN_DIR=str(plugin)))
                    if request.get('boot_shims'):
                        candidate = build_boot_shims(work, candidate, pagesize=pagesize)
                    if request.get('audio_tool'):
                        audio = work / 'audio'
                        run(sys.executable, Path(request['device']) / request['audio_tool'], audio, request['audio_target'])
                        combined = work / 'combined.bin'
                        # macOS: the audio server's own driver directory on Data (Library/ files of the addon).
                        prefix = ('Library/Audio/Plug-Ins/HAL' if request['target'] == 'macos27' else 'audio')
                        audio_drivers = request.get('audio_drivers')
                        if audio_drivers is None:
                            configured = request.get('audio_driver')
                            if configured is not None:
                                audio_drivers = [configured] if configured else []
                            else:
                                discovered = sorted(p.name for p in audio.glob('*.driver') if p.is_dir())
                                audio_drivers = discovered or ['ShengAudio.driver']
                        bundles = []
                        for driver_name in audio_drivers:
                            bundles += [f'{prefix}/{driver_name}', audio / driver_name]
                        # The overlay hides the system's plug-in directory from the audio server's listing,
                        # so a system plug-in the board needs is listed by carrying its unchanged bundle.
                        for name in request.get('audio_system_plugins', []):
                            bundles += [f'audio/{name}', Path(mount) / 'System/Library/Audio/Plug-Ins/HAL' / name]
                        if bundles:
                            script('addon-add-dir.py', candidate, combined, *bundles)
                            candidate = combined
                    addon = out / 'gpuaddon.bin'
                    candidate.replace(addon)
        if addon is None and not want_addon and request.get('boot_shims'):
            addon = out / 'boot-shims.bin'
            build_boot_shims(work, pagesize=pagesize).replace(addon)
        bluetooth_report = None
        if request.get('bluetooth_tool'):
            bluetooth = work / 'bluetooth'
            mount_work = work / 'bluetooth-os'
            mount_work.mkdir()
            with os_mount(request['os_image'], mount_work) as mount:
                component = request.get('bluetooth_component')
                run(sys.executable, Path(request['device']) / request['bluetooth_tool'],
                    bluetooth, request['bluetooth_target'], '--os-root', mount,
                    *(['--component', component] if component else []))
            bluetooth_report = json.loads((bluetooth / 'report.json').read_text())
            directories = []
            for prefix, relative in bluetooth_report['directories'].items():
                if (not prefix or Path(prefix).is_absolute() or '..' in Path(prefix).parts or
                    Path(relative).is_absolute() or '..' in Path(relative).parts):
                    raise ValueError('invalid Bluetooth runtime directory')
                directories += [prefix, bluetooth / relative]
            candidate = work / 'bluetooth-addon.bin'
            script('addon-add-dir.py', addon, candidate, *directories)
            addon = out / 'bluetooth-addon.bin'
            candidate.replace(addon)
            (out / 'bluetooth-service.json').write_bytes((bluetooth / 'report.json').read_bytes())
        apple_auth_report = None
        apple_auth = None
        if request.get('apple_auth_compat', request.get('target') != 'macos27') and request.get('target') != 'macos27' and addon is not None:
            apple_auth = work / 'apple-auth-compat'
            script('apple-auth-compat/build.py', apple_auth, request['target'], '--pagesize', str(pagesize))
            apple_auth_report = json.loads((apple_auth / 'report.json').read_text())
            directories = [arg for prefix, directory in apple_auth_report['directories'].items()
                           for arg in (prefix, apple_auth / directory)]
            candidate = work / 'apple-auth-compat-addon.bin'
            script('addon-add-dir.py', addon, candidate, *directories)
            addon = out / 'apple-auth-compat-addon.bin'
            candidate.replace(addon)
            (out / 'apple-auth-compat.json').write_bytes((apple_auth / 'report.json').read_bytes())
        if request.get('wifi_tool'):
            wifi = work / 'wifi'
            run(sys.executable, Path(request['device']) / request['wifi_tool'], wifi, request['wifi_target'])
            extra = []
            wifi_report = json.loads((wifi / 'report.json').read_text())
            if wifi_report.get('firmware_prefix'):
                extra += [wifi_report['firmware_prefix'], wifi / 'firmware']
            # A Bluetooth runtime without job overrides (macOS: the system's own jobs start it) needs no merged cache.
            if (request.get('wifi_launchd_cache') or
                    (bluetooth_report is not None and bluetooth_report.get('launchd_job_overrides')) or
                    (apple_auth is not None and (apple_auth / 'daemons').is_dir())):
                merged_daemons = work / 'merged-daemons'
                merged_daemons.mkdir(exist_ok=True)
                for src_dir in (wifi / 'daemons', (apple_auth / 'daemons') if apple_auth is not None else None):
                    if src_dir is not None and src_dir.is_dir():
                        for plist_file in sorted(src_dir.glob('*.plist')):
                            shutil.copy2(plist_file, merged_daemons / plist_file.name)
                cache_work = work / 'launchd-cache'
                cache_work.mkdir()
                with os_mount(request['os_image'], cache_work) as mount:
                    cache_report = merge_launchd_cache(mount / 'System/Library/xpc/launchd.plist',
                        merged_daemons, wifi / 'xpc/launchd.plist', request.get('launchd_job_environment'),
                        bluetooth_report['launchd_job_overrides'] if bluetooth_report else None)
                cache_report.update(sign_launchd_cache(wifi / 'xpc/launchd.plist', pagesize=pagesize))
                extra += ['xpc', wifi / 'xpc']
                (out / 'wifi-launchd-cache.json').write_text(json.dumps(cache_report, indent=2) + '\n')
            candidate = work / 'wifi-addon.bin'
            script('addon-add-dir.py', addon, candidate, request.get('wifi_bin_prefix', 'bin'), wifi / 'bin',
                   'etc/wifi', wifi / 'etc/wifi', wifi_report.get('daemons_prefix', 'daemons'), wifi / 'daemons', *extra)
            addon = out / 'wifi-addon.bin'
            candidate.replace(addon)
            (out / 'wifi-service.json').write_bytes((wifi / 'report.json').read_bytes())
        elif ((bluetooth_report is not None and bluetooth_report.get('launchd_job_overrides')) or
              (apple_auth is not None and (apple_auth / 'daemons').is_dir())):
            daemons = work / 'merged-daemons'
            daemons.mkdir(exist_ok=True)
            if apple_auth is not None and (apple_auth / 'daemons').is_dir():
                for plist_file in sorted((apple_auth / 'daemons').glob('*.plist')):
                    shutil.copy2(plist_file, daemons / plist_file.name)
            cache_work = work / 'bluetooth-cache'
            cache_work.mkdir()
            cache = work / 'bluetooth-xpc/launchd.plist'
            with os_mount(request['os_image'], cache_work) as mount:
                cache_report = merge_launchd_cache(mount / 'System/Library/xpc/launchd.plist',
                    daemons, cache, request.get('launchd_job_environment'),
                    bluetooth_report['launchd_job_overrides'] if bluetooth_report else None)
            cache_report.update(sign_launchd_cache(cache, pagesize=pagesize))
            candidate = work / 'bluetooth-cache-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'xpc', cache.parent)
            addon = out / 'bluetooth-addon.bin'
            candidate.replace(addon)
            (out / 'bluetooth-launchd-cache.json').write_text(json.dumps(cache_report, indent=2) + '\n')
        # Firmware tools stage device firmware the board extracted beforehand (data, not executables) under one firmware/ prefix
        # of the Data addon; they read local inputs only.
        for tool in request.get('firmware_tools', []):
            stem = Path(tool).stem
            stage = work / ('firmware-' + stem)
            run(sys.executable, Path(request['device']) / tool, stage)
            staged = json.loads((stage / 'report.json').read_text())
            prefix, directory = staged['firmware_prefix'], staged['directory']
            if (Path(prefix).parts[:1] != ('firmware',) or '..' in Path(prefix).parts or Path(directory).is_absolute() or
                    '..' in Path(directory).parts):
                raise ValueError(f'invalid firmware directory from {tool}')
            candidate = work / ('firmware-' + stem + '-addon.bin')
            script('addon-add-dir.py', addon, candidate, prefix, stage / directory)
            addon = out / ('firmware-' + stem + '-addon.bin')
            candidate.replace(addon)
            (out / ('firmware-' + stem + '.json')).write_bytes((stage / 'report.json').read_bytes())
        addon = stage_addon_tools(request, addon, work, out)
        appsync_report = None
        if request.get('appsync'):
            if (request.get('target'), request.get('build')) != ('ios27', '24A446'):
                raise ValueError('AppSync requires iPadOS 27 build 24A446')
            appsync = work / 'appsync'
            mount_work = work / 'appsync-os'
            mount_work.mkdir()
            with os_mount(request['os_image'], mount_work) as mount:
                script('appsync/build.py', '--os-root', mount, '--output', appsync, '--pagesize', str(pagesize))
            appsync_report = json.loads((appsync / 'report.json').read_text())
            directories = [arg for prefix, directory in appsync_report['directories'].items()
                           for arg in (prefix, appsync / directory)]
            candidate = work / 'appsync-addon.bin'
            script('addon-add-dir.py', addon, candidate, *directories)
            addon = out / 'appsync-addon.bin'
            candidate.replace(addon)
            (out / 'appsync-service.json').write_bytes((appsync / 'report.json').read_bytes())
        absent_report = None
        music_report = None
        ids_report = None
        airdrop_report = None
        corefp_report = None
        power_bridge_report = None
        if request.get('target') == 'macos27' and addon is not None:
            # macOS: the stand-in the kernel runs in place of a daemon on its deny-exec list (scripts/absent-service), at
            # /private/var/ngpu/bin/unixnu-absentd; its hash joins the owner trust with the addon's other executables.
            absent = work / 'absent'
            script('absent-service/build.py', absent, 'macos27', '--pagesize', str(pagesize))
            absent_report = json.loads((absent / 'report.json').read_text())
            candidate = work / 'absent-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'bin', absent / 'bin')
            addon = out / 'absent-addon.bin'
            candidate.replace(addon)
            (out / 'absent-service.json').write_bytes((absent / 'report.json').read_bytes())
            # macOS: owner Music.app in-process EME+MSE playback bridge (/usr/lib/libunixnu_music_bridge.dylib)
            # and disabled LaunchAgent stub overriding legacy persistent Data org.unixnu.music-sidecar.plist.
            music = work / 'music-bridge'
            script('music-bridge/build.py', music, 'macos27', '--pagesize', str(pagesize))
            music_report = json.loads((music / 'report.json').read_text())
            candidate = work / 'music-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'lib', music / 'lib',
                   'Library/LaunchAgents', music / 'agents')
            addon = out / 'music-addon.bin'
            candidate.replace(addon)
            (out / 'music-bridge.json').write_bytes((music / 'report.json').read_bytes())
            # macOS: owner identityservicesd MessageProtection P-256 software fallback (/usr/lib/libunixnu_ids_compat.dylib).
            ids = work / 'ids-compat'
            script('ids-compat/build.py', ids, 'macos27', '--pagesize', str(pagesize))
            ids_report = json.loads((ids / 'report.json').read_text())
            candidate = work / 'ids-compat-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'lib', ids / 'lib')
            addon = out / 'ids-compat-addon.bin'
            candidate.replace(addon)
            (out / 'ids-compat.json').write_bytes((ids / 'report.json').read_bytes())
            # macOS: owner rapportd same-Apple-ID AirDrop pairing compatibility (/usr/lib/libunixnu_airdrop_compat.dylib).
            airdrop = work / 'airdrop-compat'
            script('airdrop-compat/build.py', airdrop, 'macos27', '--pagesize', str(pagesize))
            airdrop_report = json.loads((airdrop / 'report.json').read_text())
            candidate = work / 'airdrop-compat-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'lib', airdrop / 'lib')
            addon = out / 'airdrop-compat-addon.bin'
            candidate.replace(addon)
            (out / 'airdrop-compat.json').write_bytes((airdrop / 'report.json').read_bytes())
            # macOS: pure-arm64 (non-arm64e) software FairPlay helper daemon (/private/var/ngpu/bin/unixnu-corefp-helper)
            # + LaunchDaemon. Proprietary libCoreFP.so is never bundled by default; helper runs in not_configured state
            # until the user stages local blobs to /private/var/db/unixnu-corefp/lib/ (or sets UNIXNU_COREFP_LOCAL_DIR).
            corefp = work / 'corefp-helper'
            script('corefp-helper/build.py', corefp, 'macos27', '--pagesize', str(pagesize))
            corefp_report = json.loads((corefp / 'report.json').read_text())
            corefp_args = ['bin', corefp / 'bin', 'Library/LaunchDaemons', corefp / 'daemons']
            local_corefp_dir = os.environ.get('UNIXNU_COREFP_LOCAL_DIR')
            if local_corefp_dir and (Path(local_corefp_dir) / 'libCoreFP.so').is_file():
                corefp_args += ['lib/corefp', Path(local_corefp_dir)]
            candidate = work / 'corefp-helper-addon.bin'
            script('addon-add-dir.py', addon, candidate, *corefp_args)
            addon = out / 'corefp-helper-addon.bin'
            candidate.replace(addon)
            (out / 'corefp-helper.json').write_bytes((corefp / 'report.json').read_bytes())
            # macOS: event-driven Low/High Power Mode bridge daemon (/private/var/ngpu/bin/unixnu-power-bridge) + LaunchDaemon.
            if request.get('power_bridge', True):
                addon, power_bridge_report = build_power_bridge_runtime(addon, work, out, request['target'], pagesize=pagesize)
            # macOS: .skipbuddy in the Data volume's user template (/Library/User Template/Non_localized, which createhomedir copies
            # into every new home). A new account's first login otherwise runs Setup Assistant's MiniBuddy (MiniLauncherPlugin sets
            # MiniBuddyLaunch unless the home holds .skipbuddy), which keeps loginwindow from starting the Dock and Finder; this
            # board has no activation or Apple account setup to offer there (macOS run42/run44). macOS-DroidVM makes each home
            # with the marker from a boot job; a job in /Library/LaunchDaemons starts only when loginwindow has launched, too late
            # for an automatic login (run44: 1.5 s after loginwindow had made the home).
            template = work / 'user-template'
            template.mkdir()
            (template / '.skipbuddy').write_bytes(b'\n')
            candidate = work / 'template-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'Library/User Template/Non_localized', template)
            addon = out / 'template-addon.bin'
            candidate.replace(addon)
            # macOS: unpack AirPlay TCP + software-encoder defaults into /Library/Preferences before launchd/cfprefsd
            # start (APSHasUDPMirroringSenderSupport caches its value via dispatch_once inside root AirPlayXPCHelper).
            # Boards that later enable a hardware VideoToolbox encoder can opt out with runtime.airplay_sw_encoder=false.
            if request.get('airplay_sw_encoder', True):
                airplay_prefs = work / 'airplay-sw-prefs'
                airplay_prefs.mkdir()
                for pref_name, pref_body in airplay_sw_encoder_prefs().items():
                    (airplay_prefs / pref_name).write_bytes(plistlib.dumps(pref_body, fmt=plistlib.FMT_XML))
                candidate = work / 'airplay-sw-prefs-addon.bin'
                script('addon-add-dir.py', addon, candidate, 'Library/Preferences', airplay_prefs)
                addon = out / 'airplay-sw-prefs-addon.bin'
                candidate.replace(addon)
        test_scripts = os.environ.get('UNIXNU_MACOS_TEST')
        if request.get('target') == 'macos27' and addon is not None:
            jobs = work / 'desktop-jobs'
            jobs.mkdir()
            command = ("source='/Library/GPUBundles/Shader Cache.app'; "
                       "destination='/Applications/Shader Cache.app'; "
                       'if [ ! -d "$source" ]; then [ -L "$destination" ] && /bin/rm -f "$destination"; exit 0; fi; '
                       '/bin/mkdir -p /Applications; '
                       'if [ -L "$destination" ] || [ ! -e "$destination" ]; then '
                       '/bin/ln -sfn "$source" "$destination"; fi')
            (jobs / 'org.unixnu.shader-cache.install.plist').write_bytes(plistlib.dumps(dict(
                Label='org.unixnu.shader-cache.install', RunAtLoad=True,
                ProgramArguments=['/bin/sh', '-c', command]), fmt=plistlib.FMT_XML))
            if not test_scripts:
                (jobs / 'org.unixnu.icon-cache.generation.plist').write_bytes(
                    plistlib.dumps(icon_cache_job(), fmt=plistlib.FMT_XML))
            (jobs / 'org.unixnu.securetoken-disable.plist').write_bytes(
                plistlib.dumps(securetoken_disable_job(), fmt=plistlib.FMT_XML))
            if request.get('spotlight_off', True):
                (jobs / 'org.unixnu.spotlight-off.plist').write_bytes(
                    plistlib.dumps(spotlight_off_job(), fmt=plistlib.FMT_XML))
            (jobs / 'org.unixnu.powerlog-after-unlock.plist').write_bytes(
                plistlib.dumps(powerlog_after_unlock_job(), fmt=plistlib.FMT_XML))
            directories = ['Library/LaunchDaemons', jobs]
            manual = work / 'desktop-share'
            manual.mkdir()
            (manual / 'manual-session').write_text('0\n' if test_scripts else '1\n')
            directories += ['test/share', manual]
            candidate = work / 'desktop-addon.bin'
            script('addon-add-dir.py', addon, candidate, *directories)
            addon = out / 'desktop-addon.bin'
            candidate.replace(addon)
        if request.get('target') == 'macos27' and addon is not None and test_scripts:
            # Unattended testing only (never set for a release): UNIXNU_MACOS_TEST names a directory with daemon.sh (run as root at
            # boot) and/or agent.sh (run in the user's session after login). They go to /private/var/ngpu/test with a launchd job
            # each, and write to /Users/Shared/unixnu-test, which the log reader mirrors afterwards.
            source = Path(test_scripts)
            staged, jobs_d, jobs_a = work / 'test', work / 'test-daemons', work / 'test-agents'
            for directory in (staged, jobs_d, jobs_a):
                directory.mkdir()
            for name, jobs, extra in (('daemon', jobs_d, {}), ('agent', jobs_a, {'LimitLoadToSessionType': 'Aqua'})):
                script_file = source / (name + '.sh')
                if not script_file.is_file():
                    continue
                (staged / (name + '.sh')).write_bytes(script_file.read_bytes())
                command = (f'/bin/mkdir -p /Users/Shared/unixnu-test; exec /bin/sh /private/var/ngpu/test/{name}.sh '
                           f'>> /Users/Shared/unixnu-test/{name}.log 2>&1')
                (jobs / f'org.unixnu.test.{name}.plist').write_bytes(plistlib.dumps(dict(
                    Label=f'org.unixnu.test.{name}', RunAtLoad=True, ProgramArguments=['/bin/sh', '-c', command], **extra),
                    fmt=plistlib.FMT_XML))
            candidate = work / 'test-addon.bin'
            script('addon-add-dir.py', addon, candidate, 'test', staged, 'Library/LaunchDaemons', jobs_d,
                   'Library/LaunchAgents', jobs_a)
            addon = out / 'test-addon.bin'
            candidate.replace(addon)
        if request.get('fingerprint'):
            addon = build_fingerprint_runtime(request, addon, work, out)
        if trust is not None and (request.get('wifi_tool') or bluetooth_report is not None or appsync_report is not None
                                  or apple_auth_report is not None
                                  or absent_report is not None or music_report is not None or ids_report is not None
                                  or airdrop_report is not None or corefp_report is not None
                                  or power_bridge_report is not None
                                  or request.get('fingerprint')):
            # Keep every original module intact. Append only absent hashes;
            # rebuilding from a previously integrated addon stays idempotent.
            hashes = addon_hashes(addon, work / 'signed-addon', request.get('audio_system_plugins', ()),
                                  appsync_report['system_executables'] if appsync_report else None)
            data = trust.read_bytes()
            count = struct.unpack_from('<I', data)[0]
            offsets = list(struct.unpack_from(f'<{count}I', data, 4)) + [len(data)]
            known = set()
            for index in range(count):
                module = data[offsets[index]:offsets[index + 1]]
                version, _, entries = struct.unpack_from('<I16sI', module)
                stride = {0: 20, 1: 22, 2: 24}.get(version)
                if stride is None or len(module) != 24 + entries * stride:
                    raise SystemExit('invalid original trust module')
                known.update(module[24 + i * stride:44 + i * stride].hex() for i in range(entries))
            missing = sorted(set(hashes) - known)
            if missing:
                candidate = work / 'runtime-trust.bundle'
                script('trust-append-module.py', trust, candidate, *missing)
                trust = out / ('appsync-owner-trust.bundle' if appsync_report else
                               'bluetooth-owner-trust.bundle' if bluetooth_report else 'wifi-owner-trust.bundle')
                candidate.replace(trust)
        if trust is None:
            original = work / 'apple-trust.bundle'
            script('bundle-ipsw-trust.py', original, *request['trust_modules'])
            hashes = addon_hashes(addon, work / 'addon', request.get('audio_system_plugins', ()),
                                  appsync_report['system_executables'] if appsync_report else None) if addon else []
            candidate = work / 'owner-trust.bundle'
            if hashes:
                script('trust-append-module.py', original, candidate, *hashes)
            else:
                original.replace(candidate)
            trust = out / 'owner-trust.bundle'
            candidate.replace(trust)
        (out / 'generated.json').write_text(json.dumps(dict(data_ramdisk=str(seed), gpu_addon=str(addon) if addon else None,
                                                          trust_cache=str(trust)), indent=2) + '\n')


if __name__ == '__main__':
    main()
