#!/usr/bin/env python3
"""Build/inspect selected fingerprint addon and trust hashes; never deploy."""
import importlib.util,tempfile,struct,sys,json,plistlib,zlib
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--device',required=True,type=Path);device=parser.parse_args().device.resolve()
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'scripts'))
s=importlib.util.spec_from_file_location('runtime_builder',r/'scripts/build-boot-runtime.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
with tempfile.TemporaryDirectory(prefix='fp-runtime-',dir='/private/tmp') as td:
 w=Path(td);base=w/'empty.bin';base.write_bytes(b'NGPUADD2'+struct.pack('<IIQ',0,0,24));(w/'out').mkdir()
 addon=m.build_fingerprint_runtime(dict(target='macos27',device=str(device)),base,w,w/'out')
 hashes=m.addon_hashes(addon,w/'verify');assert len(hashes)==1,len(hashes)
 b=addon.read_bytes();at=24;files={}
 for i in range(struct.unpack_from('<I',b,8)[0]):
  n,mode,size,packed=struct.unpack_from('<IIQQ',b,at);at+=24;name=b[at:at+n-1].decode();at+=(n+7)&~7;files[name]=zlib.decompress(b[at:at+packed]);at+=(packed+7)&~7
 assert sorted(k for k in files if k.startswith('fingerprint/'))==['fingerprint/sheng-biometricd']
 assert 'libexec/biometrickitd' in files
 assert 'firmware/qcom/sm8550/sheng/fpcsheng.mbn' in files
 assert 'firmware/qcom/sm8550/sheng/keymint.mbn' in files
 assert not any(k.startswith('Library/LaunchDaemons/') for k in files)
 for target in ['ios27', 'other']:
  try:m.build_fingerprint_runtime(dict(target=target),base,w,w/'out')
  except ValueError:pass
  else:raise AssertionError('unsupported OS accepted')
 print('PASS Touch ID-only fingerprint addon: daemon/libexec/firmware signatures, 1 CDHash, legacy app/bootstrap excluded, unsupported targets rejected')
