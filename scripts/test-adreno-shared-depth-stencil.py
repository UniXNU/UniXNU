#!/usr/bin/env python3
"""Exercise actual C ABI shared depth/stencil storage on a Vulkan ICD.

First prepare the standard Cargo manifest with build-adreno-metal-bridge.py.
VK_DRIVER_FILES selects the ICD; VK_INSTANCE_LAYERS may enable validation.
Both native feedback and shadow sampling run in separate processes.
"""
from pathlib import Path
import argparse
import os
import re
import subprocess

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
core=Path(__file__).resolve().parents[1]
build=core/'build/adreno-metal-bridge'
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,NMB_COMPONENT_ID='shared-depth-stencil-test',NMB_RUNTIME_ID='shared-depth-stencil-test',NATIVE_METAL_DS_SHARED='1',NATIVE_METAL_PURGE='0')
for key,name in [('NMB_FIXTURE_AIR','runtime_examples.air'),('NMB_FC_AIR','function_constant.air'),
                 ('NMB_SCANOUT_AIR','scanout_convert.air'),('NMB_YCBCR_AIR','ycbcr_convert.air')]:
    env[key]=str(build/name)
command=['cargo','+1.98.0','test','--offline','--manifest-path',str(build/'Cargo.toml'),
         '--target-dir',str(core/'build/uke-video-bridge-tests'),'--lib','gpu_shared_depth_stencil',
         '--','--include-ignored','--nocapture']
for native in ['0','1']:
    result=subprocess.run(command,cwd=core,env=dict(env,NATIVE_METAL_DS_FEEDBACK=native),
                          text=True,capture_output=True,timeout=600)
    text=result.stdout+result.stderr
    (out/f'native-{native}.log').write_text(text)
    if result.returncode or 'SHARED_DS_PASS' not in text or re.search(r'Validation Error|VUID-|SYNC-HAZARD',text):
        raise SystemExit(f'shared depth/stencil native={native} failed; see {out}')
    print(f'PASS native={native}: C ABI, immutable shared storage, exact plane/read pixels and zero compatibility copies')

# The same sixteen-pass/four-submission workload through B, common storage and
# ordinary combined Metal attachments. Compare exact aspect bytes as well as copies.
rows=[]
for mode,shared in [('legacy','0'),('shared','1'),('normal','0')]:
    cmd=command.copy();cmd[cmd.index('gpu_shared_depth_stencil')]='gpu_depth_stencil_storage_matches_normal'
    result=subprocess.run(cmd,cwd=core,env=dict(env,NATIVE_METAL_DS_FEEDBACK='1',NATIVE_METAL_DS_SHARED=shared,NATIVE_METAL_DS_PRUNE='1',NATIVE_METAL_DS_CONTINUE='1',NMB_DS_BENCH_MODE=mode),text=True,capture_output=True,timeout=600)
    text=result.stdout+result.stderr;(out/f'compare-{mode}.log').write_text(text)
    if result.returncode or re.search(r'Validation Error|VUID-|SYNC-HAZARD',text):raise SystemExit(f'{mode} failed; see {out}')
    found=re.search(r'DS_STORAGE mode=(\S+) passes=(\d+) submissions=(\d+) copies=(\d+) bytes=(\d+) gpu_ns=(\d+) sha256=([0-9a-f]{64})',text)
    if not found:raise SystemExit(f'missing storage result: {mode}')
    name,passes,submissions,copies,size,gpu_ns,checksum=found.groups()
    rows.append(dict(mode=name,passes=int(passes),submissions=int(submissions),copies=int(copies),payload_bytes=int(size),host_gpu_ns=int(gpu_ns),pixel_sha256=checksum))
assert len({r['pixel_sha256'] for r in rows})==1,'aspect pixels differ'
import json
(out/'comparison.json').write_text(json.dumps(dict(passed=True,hardware_tested=False,driver_files=env.get('VK_DRIVER_FILES'),validation_layers=env.get('VK_INSTANCE_LAYERS'),results=rows),indent=2)+'\n')
for row in rows:print(f"PASS {row['mode']}: {row['copies']} copies, {row['payload_bytes']} payload bytes; exact plane pixels match")
