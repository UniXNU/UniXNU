#!/usr/bin/env python3
"""Compare exact depth/stencil pixels, shadow traffic and host ICD timestamps.

Prepare the normal bridge Cargo manifest first. VK_DRIVER_FILES selects the ICD.
Each mode runs in a fresh process; modes alternate to reduce ordering bias.
Host timestamps describe this synthetic workload, not Uke frame times.
"""
from pathlib import Path
import argparse
import json
import os
import re
import statistics
import subprocess

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--runs',type=int,default=5)
args=parser.parse_args()
if args.runs<1:parser.error('--runs must be positive')
core=Path(__file__).resolve().parents[1]
build=core/'build/adreno-metal-bridge'
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,NMB_COMPONENT_ID='depth-stencil-compare',NMB_RUNTIME_ID='depth-stencil-compare')
for key,name in [('NMB_FIXTURE_AIR','runtime_examples.air'),('NMB_FC_AIR','function_constant.air'),
                 ('NMB_SCANOUT_AIR','scanout_convert.air'),('NMB_YCBCR_AIR','ycbcr_convert.air')]:
    env[key]=str(build/name)
command=['cargo','+1.98.0','test','--offline','--manifest-path',str(build/'Cargo.toml'),
         '--target-dir',str(core/'build/uke-video-bridge-tests'),'--lib','--no-run','--message-format=json']
result=subprocess.run(command,cwd=core,env=env,text=True,capture_output=True,check=True)
(out/'compile.log').write_text(result.stderr)
artifacts=[json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
executable=next(a['executable'] for a in artifacts if a.get('reason')=='compiler-artifact' and a.get('executable'))
modes=[('shadow','0','1'),('native-dynamic','1','1'),('native-static','1','0')]
rows=[]
pattern=re.compile(r'DS_FEEDBACK stencil=(false|true) native=(\d) copies=(\d+) bytes=(\d+) barriers=(\d+) gpu_ns=(\d+) sha256=([0-9a-f]{64})')
for run in range(args.runs):
    for name,native,dynamic in modes:
        current=dict(env,NATIVE_METAL_DS_FEEDBACK=native,METAL2VULKAN_DYN_FEEDBACK_LOOP=dynamic,
                     NATIVE_METAL_DS_PRUNE='1',NATIVE_METAL_DS_CONTINUE='1')
        result=subprocess.run([executable,'gpu_separate_planes','--ignored','--nocapture'],
                              cwd=core,env=current,text=True,capture_output=True,timeout=120)
        text=result.stdout+result.stderr
        (out/f'{run:02}-{name}.log').write_text(text)
        if result.returncode or re.search(r'Validation Error|VUID-|SYNC-HAZARD',text):
            raise SystemExit(f'{name} failed; see {out}')
        matches=pattern.findall(text)
        if len(matches)!=2:raise SystemExit(f'missing feedback measurements: {name}')
        for stencil,selected,copies,size,barriers,gpu_ns,pixel_hash in matches:
            expected=0 if native=='1' else 2
            assert int(copies)==expected,(name,copies,expected)
            assert int(size)==(0 if native=='1' else 64*48*5*2),(name,size)
            rows.append(dict(run=run,mode=name,stencil=stencil=='true',shadow_areas=int(copies),
                             shadow_payload_bytes=int(size),barriers=int(barriers),gpu_ns=int(gpu_ns),pixels='passed',pixel_sha256=pixel_hash))
for stencil in [False,True]:
    assert len({r["pixel_sha256"] for r in rows if r["stencil"]==stencil})==1,"pixel mismatch across modes"
summary=[]
for name,_,_ in modes:
    for stencil in [False,True]:
        group=[r for r in rows if r['mode']==name and r['stencil']==stencil]
        summary.append(dict(mode=name,aspect='stencil' if stencil else 'depth',
                            shadow_areas=group[0]['shadow_areas'],shadow_payload_bytes=group[0]['shadow_payload_bytes'],
                            barriers=group[0]['barriers'],host_gpu_ns_median=statistics.median(r['gpu_ns'] for r in group)))
report=dict(scope='Linux ICD synthetic 64x48 read-clear/write/barrier/cross-pixel-read; fresh processes',
            driver_files=env.get('VK_DRIVER_FILES'),validation_layers=env.get('VK_INSTANCE_LAYERS'),
            synchronization_validation_requested=env.get('VK_LAYER_VALIDATE_SYNC'),runs=args.runs,hardware_tested=False,pixels='passed',
            summary=summary,samples=rows)
(out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
