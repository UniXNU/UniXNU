#!/usr/bin/env python3
"""Run the actual bridge C ABI on a Vulkan ICD after preparing its Cargo manifest.

VK_DRIVER_FILES selects the device. The ordinary runtime readback regression in
NativeMetalDepthStencil.rs checks values; this test covers frontend handle
lifetime, the refusal-to-emulation transition and encoder end dispatch.
"""
from pathlib import Path
import os
import subprocess
import tempfile

core = Path(__file__).resolve().parents[1]
build = core / 'build/adreno-metal-bridge'
source = r'''
use adreno_metal_bridge::objects::*;
use std::ffi::{CStr,CString};
fn why() -> String {unsafe {CStr::from_ptr(nmb_last_error())}.to_string_lossy().into_owned()}
#[test]
fn separate_attachments_survive_cabi_fallback_bindings_and_early_frontend_release() {
    let cache=std::env::temp_dir().join(format!("nmb-ds-cabi-{}",std::process::id()));
    std::fs::create_dir_all(&cache).unwrap();
    let device=unsafe {nmb_device_open(c"libvulkan.so.1".as_ptr(),CString::new(cache.to_str().unwrap()).unwrap().as_ptr())};
    assert!(!device.is_null(),"{}",why());
    let queue=nmb_queue_new(device);assert!(!queue.is_null(),"{}",why());
    for _cycle in 0..16 {
        let make=|format| {
            let d=NmbTextureDescriptor {kind:2,format,width:32,height:32,depth:1,levels:1,samples:1,
                array_length:1,usage:5,options:32,rotation:0,framebuffer_only:0,is_drawable:0,swizzle:0,allow_gpu_optimized_contents:1};
            let t=nmb_texture_new(device,&d);assert!(!t.is_null(),"{}",why());t
        };
        let depth=make(252);let stencil=make(253);
        let command=nmb_command_buffer_new(queue);assert!(!command.is_null(),"{}",why());
        // The descriptor contains only integer, pointer and floating-point fields.
        let mut pass:NmbRenderPassDescriptor=unsafe {std::mem::zeroed()};
        pass.depth.texture=depth;pass.depth.load=2;pass.depth.store=1;pass.depth.clear[0]=0.5;
        pass.stencil.texture=stencil;pass.stencil.load=2;pass.stencil.store=1;pass.stencil.clear[0]=0x5a as f64;
        for _ in 0..3 {
        let encoder=nmb_render_encoder_new(command,&pass);
        assert!(!encoder.is_null(),"{}",why());
        assert!(nmb_encoder_set_texture(encoder,2,depth,0),"{}",why());
        assert!(nmb_encoder_set_texture(encoder,2,stencil,1),"{}",why());
        assert!(nmb_encoder_end(encoder),"{}",why());
        pass.depth.load=1;pass.stencil.load=1;
        }
        let mut stats=[0u64;3];
        assert!(nmb_command_buffer_depth_stencil_stats(command,stats.as_mut_ptr()));
        let reference=std::env::var("NATIVE_METAL_DS_PRUNE").as_deref()==Ok("0");
        let eager=std::env::var("NATIVE_METAL_DS_CONTINUE").as_deref()==Ok("0");
        let before=if eager {if reference {[24,61440,0]} else {[20,51200,0]}} else {[0,0,2]};
        assert_eq!(stats,before,"before materialization");
        // A blit observer must materialize the pending result before recording its work.
        let observer=nmb_blit_encoder_new(command);assert!(!observer.is_null(),"{}",why());
        assert!(nmb_encoder_end(observer),"{}",why());
        assert!(nmb_command_buffer_depth_stencil_stats(command,stats.as_mut_ptr()));
        let observed=if eager {before} else {[4,32*32*5*2,2]};
        assert_eq!(stats,observed);
        // A pending full clear is also flushed by commit, and a late store update
        // suppresses the stencil copy without dropping the depth result.
        pass.depth.load=2;pass.stencil.load=2;pass.depth.store=4;pass.stencil.store=4;
        let last=nmb_render_encoder_new(command,&pass);assert!(!last.is_null(),"{}",why());
        assert!(nmb_render_set_depth_store_action(last,1),"{}",why());
        assert!(nmb_render_set_stencil_store_action(last,0),"{}",why());
        assert!(nmb_encoder_end(last),"{}",why());
        nmb_texture_release(depth);nmb_texture_release(stencil);
        assert!(nmb_command_buffer_commit(command),"{}",why());
        assert!(nmb_command_buffer_depth_stencil_stats(command,stats.as_mut_ptr()));
        assert_eq!(stats[0],observed[0]+if reference {8}else{2});
        if _cycle==15 { println!("DS_COMPARE copies={} bytes={} reused={}",stats[0],stats[1],stats[2]); }
        assert_eq!(nmb_command_buffer_wait(command,10000),0,"{}",why());
        assert_eq!(nmb_command_buffer_status(command),4,"{}",why());
        nmb_command_buffer_release(command);
    }
    nmb_queue_release(queue);nmb_device_release(device);
    let _=std::fs::remove_dir_all(cache);
}
'''
with tempfile.TemporaryDirectory(prefix='nmb-ds-cabi-') as temporary:
    directory=Path(temporary)
    manifest=(build/'Cargo.toml').read_text().replace('crate-type = ["staticlib"]','crate-type = ["rlib"]')
    (directory/'Cargo.toml').write_text(manifest)
    (directory/'Cargo.lock').write_bytes((build/'Cargo.lock').read_bytes())
    (directory/'tests').mkdir()
    (directory/'tests/separate.rs').write_text(source)
    env=dict(os.environ,NMB_COMPONENT_ID='cabi-test',NMB_RUNTIME_ID='cabi-test',NATIVE_METAL_DS_SHARED='0')
    for key,name in [('NMB_FIXTURE_AIR','runtime_examples.air'),('NMB_FC_AIR','function_constant.air'),
                     ('NMB_SCANOUT_AIR','scanout_convert.air'),('NMB_YCBCR_AIR','ycbcr_convert.air')]:
        env[key]=str(build/name)
    subprocess.run(['cargo','+1.98.0','test','--offline','--manifest-path',str(directory/'Cargo.toml'),
        '--target-dir',str(core/'build/uke-video-bridge-tests'),'--test','separate','--','--nocapture'],
        cwd=core,env=env,check=True,timeout=180)
print('PASS: C ABI continuations, observer/commit flush, late stores, early handle release and 16 completions')
