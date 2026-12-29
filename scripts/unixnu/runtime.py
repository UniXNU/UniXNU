"""Prepare reproducible runtime inputs before compiling the kernel.

The board supplies a builder. An existing Data seed is immutable: generating a
replacement is an explicit first-install operation, never a cache-miss fallback.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

from .config import active_page_size
from .ipsw import Ipsw
from .util import Error, log, run, sha256_file


def seed_uuid(tree, path):
    spec = importlib.util.spec_from_file_location('runtime_packed_ramdisk', tree / 'drivers/DarwinBoot/Test/packed_ramdisk.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _, extents = module.regions(path.read_bytes())
    identities = set()
    for _, data in extents:
        for at in range(0, len(data), 4096):
            block = data[at:at + 4096]
            if block[32:36] == b'APSB':
                identities.add(str(uuid.UUID(bytes=bytes(block[240:256]))).upper())
    if len(identities) != 1:
        raise Error(f'{path}: require a packed APFS seed with exactly one volume UUID')
    return identities.pop()


def bind_seed(ctx, seed, kernel_build=False):
    """Bind the compiled Data UUID to the selected installation seed."""
    identity = seed_uuid(ctx.tree, seed)
    config = ctx.need_config()
    if identity != config.get('XNU_OWNER_DATA_VOLUME_UUID'):
        if not kernel_build:
            raise Error('Data seed UUID differs from the compiled configuration; rebuild the kernel with this seed')
        text = ctx.config_path.read_text()
        text, count = re.subn(r'^CONFIG_XNU_OWNER_DATA_VOLUME_UUID=.*$',
                             f'CONFIG_XNU_OWNER_DATA_VOLUME_UUID="{identity}"', text, flags=re.M)
        if count != 1:
            raise Error('runtime Data requires exactly one CONFIG_XNU_OWNER_DATA_VOLUME_UUID')
        ctx.config_path.write_text(text)
        ctx.need_config()
    return identity


def resolve_gpu_backend(args, spec, environ=None):
    """Select userspace Metal GPU backend: --gpu-backend > UNIXNU_GPU_BACKEND > board.toml > target default."""
    env = os.environ if environ is None else environ
    target = spec.get('target', '')
    default = 'native' if target in ('macos27', 'ios27') else 'm2v'
    raw = getattr(args, 'gpu_backend', None) or env.get('UNIXNU_GPU_BACKEND') or spec.get('gpu_backend') or default
    backend = str(raw).strip().lower()
    if backend not in ('native', 'm2v'):
        raise Error(f'gpu_backend must be native or m2v, got {raw!r}')
    if backend == 'native' and target not in ('macos27', 'ios27'):
        raise Error(f'gpu_backend = "native" requires target macos27 or ios27, got {target!r}')
    return backend


def prepare(ctx, kernel_build=False):
    spec = ctx.board.get('payload', {}).get('runtime')
    if not spec or not spec.get('enabled', True):
        from .payload import check_data_input
        check_data_input(ctx, getattr(ctx.args, 'data_ramdisk', None))
        return
    if getattr(ctx, '_runtime_prepared', False):
        return
    args = ctx.args
    out = ctx.work / 'runtime'
    out.mkdir(parents=True, exist_ok=True)
    seed = Path(args.data_ramdisk).expanduser().resolve() if args.data_ramdisk else out / 'data.dbr'
    init = bool(getattr(args, 'init_data', False))
    if init and args.data_ramdisk:
        raise Error('--init-data cannot replace --data-ramdisk; use one first-install seed or reuse the original')
    if init and not kernel_build:
        raise Error('--init-data needs a kernel build to bind its new Data volume UUID')
    seed_tool = spec.get('data_seed_tool')
    if not seed.is_file() and seed_tool:
        data_gib_raw = os.environ.get('UNIXNU_DATA_GIB', '').strip()
        if data_gib_raw:
            if not data_gib_raw.isdigit() or int(data_gib_raw) <= 0:
                raise Error(f'UNIXNU_DATA_GIB must be a positive integer GiB, got {data_gib_raw!r}')
            data_gib = int(data_gib_raw)
        else:
            data_gib = spec['data_gib']
        # This seed keeps file owners, which only root can write.
        os_image = Ipsw(ctx).disk_image('OS')
        seed_cmd = [sys.executable, ctx.tree / seed_tool, os_image, seed, '--gib', str(data_gib)]
        if spec.get('skip_setup'):
            seed_cmd.append('--skip-setup')
        lab_password = os.environ.get('UNIXNU_LAB_PASSWORD', '') or 'password'
        seed_input = None
        if spec.get('skip_setup'):
            lab_user = os.environ.get('UNIXNU_LAB_USER', 'unixnu')
            seed_cmd.extend(['--user-stdin', '--auto-login'])
            seed_input = json.dumps({'name': lab_user, 'password': lab_password}) + '\n'
        if init and os.geteuid() == 0:
            subprocess.run(seed_cmd, cwd=ctx.tree, input=seed_input, text=True, check=True)
        elif init and subprocess.run(['sudo', '-n', 'true'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            subprocess.run(['sudo', '-n', *seed_cmd], cwd=ctx.tree, input=seed_input, text=True, check=True)
            run(['sudo', '-n', 'chown', str(os.getuid()), seed], cwd=ctx.tree, log_file=ctx.logs / 'runtime-seed.log')
        else:
            raise Error(f'No Data seed. Create the first-install seed as root, then build again:\n'
                        f'  sudo python3 {ctx.tree / seed_tool} {os_image} {seed} --gib {data_gib}'
                        + (' --skip-setup' if spec.get('skip_setup') else '')
                        + (' [--user-stdin --auto-login with UNIXNU_LAB_PASSWORD]' if spec.get('skip_setup') else ''))
    if not seed.is_file() and not init:
        raise Error('No preserved Data seed. Pass --data-ramdisk FILE for an existing installation, '
                    'or --init-data for a FIRST installation; a missing cache never regenerates Data automatically')
    previous = out / 'inputs.json'
    if not args.data_ramdisk and seed.is_file() and previous.is_file():
        expected = json.loads(previous.read_text())['inputs']['data_ramdisk']['sha256']
        if sha256_file(seed) != expected:
            raise Error('Saved Data seed differs from its recorded SHA-256; restore the original installation seed')
    owner = getattr(args, 'owner_trust_cache', None)
    trust = owner or getattr(args, 'trust_cache', None)
    addon = getattr(args, 'gpu_addon', None)
    want_addon = spec.get('gpu_addon', True)
    if addon and not want_addon:
        raise Error('this OS profile builds no GPU addon ([payload.runtime] gpu_addon = false)')
    for name, path in [('Data seed', args.data_ramdisk), ('trust bundle', trust), ('GPU addon', addon)]:
        if path and not Path(path).expanduser().is_file():
            raise Error(f'{name} not found: {path}')
    # Preserve explicit inputs. A source-built addon must be paired with newly
    # collected CDHashes, so an explicit trust bundle alone is not sufficient.
    if trust and not addon and want_addon:
        raise Error('Pass both --gpu-addon and its --owner-trust-cache, or omit both to build them from source')
    gpu_backend = resolve_gpu_backend(args, spec) if want_addon else None
    want_apple_auth = bool(spec.get('apple_auth_compat', spec.get('target') != 'macos27'))
    page_size = active_page_size(ctx)
    request = dict(spec, tree=str(ctx.tree), device=str(ctx.device), output=str(out),
                   data_ramdisk=str(seed), init_data=init, gpu_addon_enabled=want_addon,
                   gpu_backend=gpu_backend, page_size=page_size, apple_auth_compat=want_apple_auth,
                   gpu_addon=str(Path(addon).expanduser().resolve()) if addon else None,
                   trust_cache=str(Path(trust).expanduser().resolve()) if trust else None)
    if spec.get('appsync'):
        if spec.get('target') != 'ios27' or spec.get('build') != '24A446':
            raise Error('AppSync currently requires the inspected iPadOS 27 build 24A446')
    bluetooth = getattr(ctx, 'modules', {}).get(('driver', 'QcaBluetooth'))
    if spec.get('bluetooth_tool') and bluetooth is not None:
        if bluetooth.path is None:
            raise Error('QcaBluetooth source missing; run unixnu fetch')
        request['bluetooth_component'] = str(bluetooth.path.resolve())
    if (not seed.is_file() or not trust or (want_addon and not addon) or spec.get('wifi_tool') or spec.get('bluetooth_tool') or spec.get('appsync') or
            spec.get('firmware_tools') or spec.get('addon_tools') or spec.get('fingerprint') or want_apple_auth):
        source = Ipsw(ctx)
        if not seed.is_file() or (want_addon and not addon) or spec.get('wifi_launchd_cache') or spec.get('bluetooth_tool') or spec.get('appsync') or want_apple_auth:
            request['os_image'] = str(source.disk_image('OS'))
        if want_addon and not addon and spec.get('target') == 'macos27' and gpu_backend == 'm2v':
            prefixes = {'OS': '/', 'SystemOS': '/System/Cryptexes/OS', 'App': '/System/Cryptexes/App'}
            request['prime_images'] = [dict(name=window['name'], image=str(source.disk_image(window['component'])),
                                          prefix=prefixes[window['name']])
                                       for window in ctx.board['userdata']['windows']]
        if not trust:
            request['trust_modules'] = [str(source.extract(name)) for name in spec['trust_components']]
        request_path = out / 'request.json'
        request_path.write_text(json.dumps(request, indent=2) + '\n')
        report = out / 'generated.json'
        report.unlink(missing_ok=True)
        raw_tool = spec['tool']
        tool_path = ctx.device / raw_tool[len('device:'):] if raw_tool.startswith('device:') else ctx.tree / raw_tool
        run([sys.executable, tool_path, '--request', request_path], cwd=ctx.tree,
            env=dict(os.environ, UNIXNU_DEVICE=str(ctx.device), UNIXNU_PAGE_SIZE=str(page_size)),
            log_file=ctx.logs / 'runtime.log')
        if not report.is_file():
            raise Error('runtime builder did not produce generated.json')
        generated = json.loads(report.read_text())
        seed = Path(generated['data_ramdisk'])
        trust, addon = generated['trust_cache'], generated['gpu_addon']
        owner = trust
    identity = bind_seed(ctx, seed, kernel_build)
    args.data_ramdisk, args.gpu_addon = str(seed), (str(addon) if addon else None)
    if owner:
        args.owner_trust_cache = str(trust)
    else:
        args.trust_cache = str(trust)
    inputs = {name: {'path': str(path), 'sha256': sha256_file(Path(path))}
              for name, path in [('data_ramdisk', seed), ('trust_cache', trust), ('gpu_addon', addon)] if path}
    (out / 'inputs.json').write_text(json.dumps(dict(inputs=inputs, data_volume_uuid=identity), indent=2) + '\n')
    log(f'runtime: Data UUID {identity}; preserved seed sha256 {inputs["data_ramdisk"]["sha256"]}')
    ctx._runtime_prepared = True
