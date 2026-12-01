#!/usr/bin/env python3
"""Exercise the production Darwin watcher spawn with host pthread mocks."""
from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'.cache/mesa-work/src/freedreno/vulkan/tu_knl_darwin.cc').read_text()
a=source.index('static int\ndarwin_start_fence_watcher(');b=source.index('\nstatic void *\ndarwin_fence_watcher_main',a)
helper=source[a:b]
preamble=r'''
#include <cassert>
#include <cstdio>
#include <cstddef>
using pthread_t=unsigned long;struct pthread_attr_t{unsigned qos;int relative;};using qos_class_t=unsigned;
static constexpr unsigned QOS_CLASS_UNSPECIFIED=0;
static int getResult=0,initResult=0,createResult=0,setResult=0,relative=0,creates=0,destroys=0,sets=0;static unsigned qos=0,seenQos=0;static int seenRelative=0;static bool usedAttr=false;
static int pthread_attr_init(pthread_attr_t *a){*a={0,0};return initResult;}
static int pthread_attr_destroy(pthread_attr_t*){++destroys;return 0;}
static pthread_t pthread_self(){return 1;}
static int pthread_get_qos_class_np(pthread_t,qos_class_t *q,int *r){*q=qos;*r=relative;return getResult;}
static int pthread_attr_set_qos_class_np(pthread_attr_t *a,unsigned q,int r){++sets;if(!setResult)*a={q,r};return setResult;}
static void *entry(void *p){return p;}
static int pthread_create(pthread_t *t,const pthread_attr_t *a,void *(*fn)(void *),void *arg){++creates;assert(fn==entry&&arg==(void*)0x1234);usedAttr=a;seenQos=a?a->qos:0;seenRelative=a?a->relative:0;*t=9;return createResult;}
static void reset(){getResult=initResult=createResult=setResult=relative=creates=destroys=sets=0;qos=seenQos=0;seenRelative=0;usedAttr=false;}
'''
tests=r'''
int main(){pthread_t t;
for(unsigned q:{0x21u,0x19u,0x09u}){reset();qos=q;relative=-2;assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==0);assert(creates==1&&destroys==1&&sets==1&&usedAttr&&seenQos==q&&seenRelative==-2);}
reset();assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==0);assert(creates==1&&destroys==1&&sets==0&&seenQos==0);
reset();initResult=12;assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==0);assert(creates==1&&destroys==0&&!usedAttr);
reset();qos=0x21;createResult=11;assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==11);assert(creates==1&&destroys==1);
reset();getResult=22;qos=0x21;assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==0);assert(creates==1&&destroys==1&&sets==0);
reset();qos=0x21;setResult=22;assert(darwin_start_fence_watcher(&t,entry,(void*)0x1234)==0);assert(creates==1&&destroys==1&&seenQos==0);
puts("PASS: watcher inherits UI/background QoS and relative priority; unspecified class, attribute failure, setter failure and creation failure");}
'''
with tempfile.TemporaryDirectory(prefix='gpu-worker-qos-') as d:
 p=Path(d);(p/'watcher.cpp').write_text(preamble+'\n'+helper+'\n'+tests)
 subprocess.run(['c++','-std=c++17','-D__APPLE__','-include','initializer_list','-O2','-Wall','-Wextra','-Werror',str(p/'watcher.cpp'),'-o',str(p/'watcher')],check=True)
 subprocess.run([str(p/'watcher')],check=True)
