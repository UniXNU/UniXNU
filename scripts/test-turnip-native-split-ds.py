#!/usr/bin/env python3
"""Run actual native split DS query/begin/cleanup with command transport peers.

Uses public Vulkan types plus narrow state/allocation peers. Verifies the real
private entrypoint's validation, plane selection and command-owned lifetime;
GPU clear/LRZ/GMEM behavior requires the bundled hardware probe.
"""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import tempfile
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();source=a.source.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
s=(source/'src/freedreno/vulkan/tu_cmd_buffer.cc').read_text()
check=s[s.index('VKAPI_ATTR uint32_t VKAPI_CALL\ntu_CheckNativeSplitDSV1('):]
start=s.index('static void\ntu_native_ds_pairs_finish(');end=s.index('\nstatic void',start+1);cleanup=s[start:end]
head=r'''
#include <vulkan/vulkan_core.h>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
constexpr int TILE6_3=3,TILE6_LINEAR=0;
struct fdl_layout {int tile_mode=3;bool ubwc=false;uint32_t offset=0,pitch=1024,stride=65536;};
struct vk_device {};
struct vk_image {VkFormat format;VkImageType image_type=VK_IMAGE_TYPE_2D;VkImageCreateFlags create_flags=0;VkSampleCountFlagBits samples=VK_SAMPLE_COUNT_1_BIT;VkImageTiling tiling=VK_IMAGE_TILING_OPTIMAL;};
struct tu_image {vk_image vk;fdl_layout layout[2];uint64_t iova;bool no_linear_height4_pad=false;};
struct vk_image_view {struct {vk_device*device;}base;VkFormat format,view_format;VkImageAspectFlags aspects;VkImageViewType view_type=VK_IMAGE_VIEW_TYPE_2D;uint32_t base_mip_level=0,level_count=1,base_array_layer=0,layer_count=1;VkExtent3D extent{64,48,1};VkImageUsageFlags usage=VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT;};
struct tu_image_view {vk_image_view vk;tu_image*image;const tu_image_view*native_stencil=nullptr;uint64_t depth_base_addr=0,stencil_base_addr=0;uint32_t depth_pitch=0,depth_layer_size=0,stencil_pitch=0,stencil_layer_size=0;};
struct physical {int dev_id=7;};
struct tu_device {vk_device vk;physical*physical_device;};
struct tu_native_ds_pair {tu_native_ds_pair*next;tu_image_view view;};
struct pool {int alloc;};
struct tu_cmd_buffer {struct {pool*pool;VkResult error=VK_SUCCESS;}vk;tu_device*device;tu_native_ds_pair*native_ds_pairs=nullptr;};
#define VK_FROM_HANDLE(T,N,H) T*N=reinterpret_cast<T*>(H)
static VkDevice tu_device_to_handle(tu_device*d){return reinterpret_cast<VkDevice>(d);}
static VkImageView tu_image_view_to_handle(tu_image_view*v){return reinterpret_cast<VkImageView>(v);}
static int fd_dev_gen(const int*v){return *v;}
static unsigned tu6_plane_index(VkFormat f,VkImageAspectFlags a){return f==VK_FORMAT_D32_SFLOAT_S8_UINT&&a==VK_IMAGE_ASPECT_STENCIL_BIT;}
static uint64_t fdl_surface_offset(const fdl_layout*l,uint32_t mip,uint32_t layer){return l->offset+mip*4096+layer*l->stride;}
static uint32_t fdl_pitch(const fdl_layout*l,uint32_t){return l->pitch;}
static uint32_t fdl_layer_stride(const fdl_layout*l,uint32_t){return l->stride;}
static int allocations=0,frees=0,begins=0;
static void*vk_alloc(int*,size_t n,size_t,VkSystemAllocationScope){allocations++;return malloc(n);}
static void vk_free(int*,void*p){frees++;free(p);}
static void vk_command_buffer_set_error(decltype(tu_cmd_buffer::vk)*c,VkResult e){c->error=e;}
static void record_begin(VkCommandBuffer c,const VkRenderingInfo*i){
 auto*cmd=reinterpret_cast<tu_cmd_buffer*>(c);begins++;
 assert(i->pDepthAttachment->imageView==i->pStencilAttachment->imageView);
 auto*v=reinterpret_cast<tu_image_view*>(i->pDepthAttachment->imageView);
 assert(v==&cmd->native_ds_pairs->view);assert(v->native_stencil);
}
#define TU_CALLX(D,F) record_begin
'''
main=r'''
int main(){
 physical phy;tu_device dev{{},&phy};pool pool{};tu_cmd_buffer cmd{{&pool},&dev};
 tu_image depth{{VK_FORMAT_D32_SFLOAT},{},0x1200000000ull},stencil{{VK_FORMAT_S8_UINT},{},0x3400000000ull};
 depth.layout[0]={3,true,8192,1024,65536};stencil.layout[0]={3,false,16384,256,16384};
 tu_image_view d{{{&dev.vk},VK_FORMAT_D32_SFLOAT,VK_FORMAT_D32_SFLOAT,VK_IMAGE_ASPECT_DEPTH_BIT},&depth};
 tu_image_view s{{{&dev.vk},VK_FORMAT_S8_UINT,VK_FORMAT_S8_UINT,VK_IMAGE_ASPECT_STENCIL_BIT},&stencil};
 VkRenderingAttachmentInfo da{VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO};da.imageView=tu_image_view_to_handle(&d);da.loadOp=VK_ATTACHMENT_LOAD_OP_LOAD;da.storeOp=VK_ATTACHMENT_STORE_OP_STORE;
 VkRenderingAttachmentInfo sa=da;sa.imageView=tu_image_view_to_handle(&s);sa.loadOp=VK_ATTACHMENT_LOAD_OP_CLEAR;sa.clearValue.depthStencil.stencil=0x65;
 VkRenderingInfo info{VK_STRUCTURE_TYPE_RENDERING_INFO};info.layerCount=1;info.renderArea.extent={64,48};info.pDepthAttachment=&da;info.pStencilAttachment=&sa;
 auto device=tu_device_to_handle(&dev);auto command=reinterpret_cast<VkCommandBuffer>(&cmd);
 assert(tu_CheckNativeSplitDSV1(device,&info)==1);
 auto reject=[&](){int old=allocations;assert(tu_CheckNativeSplitDSV1(device,&info)==0);tu_CmdBeginNativeSplitDSV1(command,&info);assert(allocations==old);assert(cmd.vk.error==VK_ERROR_FEATURE_NOT_PRESENT);cmd.vk.error=VK_SUCCESS;};
 info.layerCount=2;reject();info.layerCount=1;
 info.pNext=&info;reject();info.pNext=nullptr;
 sa.resolveMode=VK_RESOLVE_MODE_SAMPLE_ZERO_BIT;reject();sa.resolveMode=VK_RESOLVE_MODE_NONE;
 s.vk.extent.width=63;reject();s.vk.extent.width=64;
 depth.vk.samples=VK_SAMPLE_COUNT_4_BIT;reject();depth.vk.samples=VK_SAMPLE_COUNT_1_BIT;
 stencil.layout[0].ubwc=true;reject();stencil.layout[0].ubwc=false;
 stencil.layout[0].tile_mode=TILE6_LINEAR;reject();stencil.layout[0].tile_mode=TILE6_3;
 vk_device other;s.vk.base.device=&other;reject();s.vk.base.device=&dev.vk;
 info.renderArea.extent.width=65;reject();info.renderArea.extent.width=64;
 phy.dev_id=6;reject();phy.dev_id=7;
 for(uint64_t i=0;i<3;i++){
  stencil.iova=0x3400000000ull+i*0x2200000000ull;stencil.layout[0].pitch=256*(i+1);
  tu_CmdBeginNativeSplitDSV1(command,&info);auto*v=&cmd.native_ds_pairs->view;
  assert(v->image==&depth);assert(v->native_stencil==&s);
  assert(v->depth_base_addr==depth.iova+8192);assert(v->stencil_base_addr==stencil.iova+16384);
  assert(v->depth_pitch==1024);assert(v->stencil_pitch==stencil.layout[0].pitch);
  assert(v->vk.format==VK_FORMAT_D32_SFLOAT_S8_UINT);assert(d.vk.format==VK_FORMAT_D32_SFLOAT);assert(s.vk.format==VK_FORMAT_S8_UINT);
  assert(da.imageView==tu_image_view_to_handle(&d));assert(sa.imageView==tu_image_view_to_handle(&s));
 }
 assert(allocations==3&&begins==3&&frees==0);tu_native_ds_pairs_finish(&cmd);assert(frees==3&&cmd.native_ds_pairs==nullptr);
 puts("PASS: 10 rejected shapes allocate/record nothing; 3 independent-plane begins preserve originals; command cleanup frees all pair metadata");
}
'''
with tempfile.TemporaryDirectory(prefix='native-split-abi-',dir=out) as tmp:
 tmp=Path(tmp);(tmp/'test.cpp').write_text(head+cleanup+check+main)
 subprocess.run([shutil.which('clang++') or 'c++','-std=c++20','-I'+str(source/'include'),'-Wall','-Wextra','-Werror','-Wno-missing-field-initializers',str(tmp/'test.cpp'),'-o',str(tmp/'test')],check=True)
 r=subprocess.run([str(tmp/'test')],check=True,capture_output=True,text=True)
(out/'host-contract.log').write_text(r.stdout)
(out/'host-contract.json').write_text(json.dumps(dict(passed=True,rejected_shapes=10,independent_plane_begins=3,source_images_unchanged=True,command_cleanup=True,gpu_executed=False),indent=2)+'\n')
print(r.stdout,end='')
