#!/usr/bin/env python3
"""Check macOS 27.3 owner volume-group parity and credential manager profile settings."""
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / 'profiles/os/macos-27.3-26C5035r'
sys.path.insert(0, str(ROOT / 'kits/XnuPrelink'))


class Macos27SystemIntegrationTest(unittest.TestCase):
    def test_owner_volume_group_patch_is_in_series_and_complete(self):
        series_path = PROFILE_DIR / 'patches/xnu/series'
        entries = [
            line.strip()
            for line in series_path.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        patch_entry = '../xnu-12377/macos-owner-volume-group.patch'
        self.assertIn(patch_entry, entries)
        self.assertGreater(
            entries.index(patch_entry),
            entries.index('../xnu-12377/macos-droidvm-k27-parity.patch'),
        )
        self.assertGreater(
            entries.index(patch_entry),
            entries.index('../xnu-12377/macos-union-shutdown.patch'),
        )

        patch_path = PROFILE_DIR / 'patches/xnu-12377/macos-owner-volume-group.patch'
        self.assertTrue(patch_path.is_file(), f'missing patch: {patch_path}')
        text = patch_path.read_text()

        for marker in (
            '--- a/bsd/kern/kern_exec.c',
            '--- a/iokit/bsddev/IOKitBSDInit.cpp',
            '--- a/bsd/vfs/vfs_subr.c',
            '--- a/bsd/vfs/vfs_syscalls.c',
            '--- a/bsd/vfs/vfs_attrlist.c',
            'native_owner_macos_data_device_internal',
            'native_owner_data_volfsid',
            'native_union_export_ino',
            'native_union_export_parent_ino',
            'native_union_get_paired_bsd_names',
            'vfs_setmntsystemdata(data_mount)',
            'VOL_CAP_FMT_VOL_GROUPS',
            'native_rosv_copy_property',
            'native_rosv_needs_properties',
            'native_rosv_override_properties',
            'native_rosv_wrap_child_iterator',
            'native_rosv_is_empty_whole_io_media',
            'native_rosv_entry_is_system_phys_store',
            'native_rosv_skip_recursive_enter',
            'native_rosv_rewrite_matching_alias',
            'native_rosv_bsd_slice_suffix',
            'native_rosv_uuid_object_nonzero',
            'IORegistryIterator::getNextObjectFlat',
            '"VolGroupUUID"',
            '"RoleValue"',
            '"VolGroupMntFromName"',
            'kIOBSDNameKey',
            '"Physical Interconnect Location"',
            '"Virtual Interface"',
            'native_is_owner_data_mount',
            'native_owner_root_space',
            'native_owner_root_vfsattr',
        ):
            self.assertIn(marker, text)

        # Separate APFS containers have independent overlapping inode numbers (both start at ino 2).
        # The cross-container volume group advertises translated inode numbers and virtual physical
        # disks/APFS container volumes, while MNT_DONTBROWSE must not hide the synthesized system volume.
        diff_body = text[text.index('diff --git'):]
        self.assertNotIn('MNT_DONTBROWSE', diff_body)
        for obsolete in (
            'native_owner_macos_volume_group',
            'native_set_apfs_volume_group_props',
            'attachToParent(gIOServicePlane)',
        ):
            self.assertFalse(
                any(line.startswith('+') and obsolete in line for line in text.splitlines()),
                obsolete,
            )

    def test_credential_manager_prelink_and_in_kernel_engine_defaults(self):
        profile = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())
        roots = profile['kernel']['prelink']['roots']
        self.assertIn('com.apple.driver.AppleCredentialManager', roots)
        self.assertIn('!com.apple.driver.AppleSEPManager', roots)
        defaults_u32 = profile.get('adt', {}).get('defaults', {}).get('u32', {})
        self.assertEqual(defaults_u32.get('insecure_hpr'), 1)

    def test_fairplay_identity_properties_from_the_k114c_device_tree(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        from unixnu.devicetree import typed_properties

        adt = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())['adt']
        defaults = dict(typed_properties({k: v for k, v in adt['defaults'].items() if k in ('u32', 'bytes')}))
        product = dict(typed_properties({k: v for k, v in adt['product'].items() if k in ('u32', 'bytes')}))
        self.assertEqual(defaults.get('fp-identity-scrambler-version'), (2).to_bytes(4, 'little'))
        # Not product-id: with it, Photos turns on full HDR and asks CAMetalLayer for an extended-range format it refuses.
        self.assertNotIn('product-id', product)

    def test_device_tree_property_miss_report_patch(self):
        series = [
            line.strip()
            for line in (PROFILE_DIR / 'patches/xnu/series').read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        entry = '../xnu-12377/iokit-dt-property-miss-report.patch'
        self.assertIn(entry, series)
        text = (PROFILE_DIR / 'patches/xnu-12377/iokit-dt-property-miss-report.patch').read_text()
        added = '\n'.join(line[1:] for line in text.splitlines() if line.startswith('+') and not line.startswith('+++'))
        self.assertIn('+++ b/iokit/Kernel/IORegistryEntry.cpp', text)
        # The ring the board's kern.unixnu_dt_miss reads (DtMissExport.h has the same 64-byte layout).
        for marker in ('struct unixnu_dt_miss unixnu_dt_misses[64];', 'uint32_t unixnu_dt_miss_seq;',
                       'static_assert(sizeof(struct unixnu_dt_miss) == 64',
                       'static_assert(offsetof(struct unixnu_dt_miss, key) == 32'):
            self.assertIn(marker, added)
        # Only a miss of the by-name lookup is noted, after the symbol is released, with the caller's stripped address, and
        # then offered to the board; the default answers nothing and is weak, so a board's strong definition replaces it.
        self.assertIn('if (!obj && aKey) {\n'
                      '\t\tconst void * caller = ptrauth_strip(__builtin_return_address(0), ptrauth_key_return_address);\n\n'
                      '\t\tunixnu_note_dt_miss(this, aKey, caller);\n'
                      '\t\tobj = unixnu_dt_property_fallback(this, aKey, caller);\n\t}', added)
        self.assertIn('extern "C" __attribute__((weak)) OSObject *\nunixnu_dt_property_fallback(', added)
        self.assertIn('\treturn NULL;\n}', added)
        # The writer clears seq before the fields and publishes it last.
        clear, fence, publish = (added.index('os_atomic_store(&slot->seq, 0u, relaxed);'),
                                 added.index('os_atomic_thread_fence(release);'),
                                 added.index('os_atomic_store(&slot->seq, seq, release);'))
        self.assertLess(clear, fence)
        self.assertLess(fence, publish)

    def test_fairplay_user_client_call_report_patch(self):
        series = [
            line.strip()
            for line in (PROFILE_DIR / 'patches/xnu/series').read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        entry = '../xnu-12377/iokit-fairplay-uc-call-report.patch'
        self.assertIn(entry, series)
        # After the common IOUserClient.cpp patches it was made against, before the device's.
        self.assertGreater(series.index(entry), series.index('../xnu-12377/iokit-dt-property-miss-report.patch'))
        text = (PROFILE_DIR / 'patches/xnu-12377/iokit-fairplay-uc-call-report.patch').read_text()
        added = '\n'.join(line[1:] for line in text.splitlines() if line.startswith('+') and not line.startswith('+++'))
        self.assertIn('+++ b/iokit/Kernel/IOUserClient.cpp', text)
        # The arrays the board's kern.unixnu_fp_calls reads (FpCallExport.h has the same 40-byte layout).
        for marker in ('struct unixnu_uc_call unixnu_uc_calls[64];', 'uint32_t unixnu_uc_seq;',
                       'uint32_t unixnu_uc_other_selectors;', 'uint32_t unixnu_uc_sel_calls[64];',
                       'uint32_t unixnu_uc_sel_failures[64];', 'int32_t unixnu_uc_sel_last_failure[64];',
                       'static_assert(sizeof(struct unixnu_uc_call) == 40',
                       'static const char prefix[] = "com_apple_driver_FairPlayIOKit";'):
            self.assertIn(marker, added)
        # Noted after the method returned and the IPC lock was left, for every path into callExternalMethod.
        self.assertIn(' \tipcExit(defaultLocking ? (defaultLockingSingleThreadExternalMethod ? kIPCLockWrite : kIPCLockRead) : '
                      'kIPCLockNone);\n+\tunixnu_note_uc_call(this, selector, args, ret);\n \n \treturn ret;', text)
        # IOUserClient.cpp has no <machine/atomic.h>, so the compiler's own atomics (os_atomic_* did not build, cd45).
        self.assertNotIn('os_atomic_', added)
        clear, fence, publish = (added.index('__atomic_store_n(&slot->seq, 0u, __ATOMIC_RELAXED);'),
                                 added.index('__atomic_thread_fence(__ATOMIC_RELEASE);'),
                                 added.index('__atomic_store_n(&slot->seq, seq, __ATOMIC_RELEASE);'))
        self.assertLess(clear, fence)
        self.assertLess(fence, publish)

    def test_apple_key_store_state_catalog_and_submodule_alignment(self):
        catalog = tomllib.loads((ROOT / 'components.toml').read_text())
        by_id = {c['id']: c for c in catalog['component']}
        self.assertIn('AppleKeyStoreState', by_id)
        aks = by_id['AppleKeyStoreState']
        self.assertIn('macos-27.3-26C5035r', aks['os_abi'])
        submod = ROOT / aks['path']
        if not (submod / '.git').exists():
            self.skipTest(f'submodule not initialized: {submod}')
        head = subprocess.check_output(
            ['git', '-C', str(submod), 'rev-parse', 'HEAD'],
            text=True,
        ).strip()
        self.assertEqual(aks['revision'], head)

    def test_fairplay_iokit_prelink_and_vmm_present_filter_patch(self):
        profile = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())
        roots = profile['kernel']['prelink']['roots']
        self.assertIn('com.apple.driver.FairPlayIOKit', roots)

        series_path = PROFILE_DIR / 'patches/xnu/series'
        entries = [
            line.strip()
            for line in series_path.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        patch_entry = '../xnu-12377/macos-vmm-present-proc-filter.patch'
        self.assertIn(patch_entry, entries)

        patch_path = PROFILE_DIR / 'patches/xnu-12377/macos-vmm-present-proc-filter.patch'
        self.assertTrue(patch_path.is_file(), f'missing patch: {patch_path}')
        text = patch_path.read_text()
        for marker in (
            '--- a/bsd/kern/hvg_sysctl.c',
            '+++ b/bsd/kern/hvg_sysctl.c',
            'native_vmm_hide_hits',
            'native_vmm_present_hidden_in_list(',
            'PE_parse_boot_arg_str("vmm-hide"',
            'proc_best_name(req->p)',
        ):
            self.assertIn(marker, text)
        diff_body = text[text.index('diff --git'):]
        for forbidden in ('p_comm', 'proc_name_address'):
            self.assertNotIn(forbidden, diff_body)

        kc_path = Path('/Volumes/UniXNUBuild/unixnu-out/ipsw/26C5035r/kernelcache.decompressed')
        if kc_path.is_file():
            from kc_image import Image
            cache = Image(kc_path.read_bytes())
            self.assertIn('com.apple.driver.FairPlayIOKit', cache.entries)

    def test_vmm_hide_matcher_host_execution(self):
        patch_path = PROFILE_DIR / 'patches/xnu-12377/macos-vmm-present-proc-filter.patch'
        self.assertTrue(patch_path.is_file(), f'missing patch: {patch_path}')
        added_lines = [
            line[1:]
            for line in patch_path.read_text().splitlines()
            if line.startswith('+') and not line.startswith('+++')
        ]
        added_src = '\n'.join(added_lines)
        start = added_src.index('static bool\nnative_vmm_present_hidden_in_list(')
        end = added_src.index('\n}\n', start) + 3
        fn_src = added_src[start:end]

        c_driver = (
            '#include <assert.h>\n'
            '#include <stdbool.h>\n'
            '#include <stddef.h>\n'
            '#include <stdio.h>\n'
            '#include <string.h>\n\n'
            + fn_src
            + r'''
int main(void) {
  const char *def = "adid,fairplayd,fairplaydeviceidentityd,akd";
  assert(native_vmm_present_hidden_in_list(def, "adid"));
  assert(native_vmm_present_hidden_in_list(def, "fairplayd"));
  assert(native_vmm_present_hidden_in_list(def, "fairplaydeviceidentityd"));
  assert(native_vmm_present_hidden_in_list(def, "akd"));

  const char *ext = "adid,fairplayd,fairplaydeviceidentityd,akd,appstored,storeaccountd,apsd,identityservicesd";
  assert(native_vmm_present_hidden_in_list(ext, "identityservicesd"));
  assert(native_vmm_present_hidden_in_list(ext, "storeaccountd"));

  assert(!native_vmm_present_hidden_in_list(def, "pakd"));
  assert(!native_vmm_present_hidden_in_list(def, "akd2"));
  assert(!native_vmm_present_hidden_in_list(def, "fairplay"));
  assert(!native_vmm_present_hidden_in_list(def, "fairplaydeviceid"));
  assert(!native_vmm_present_hidden_in_list(def, "myadid"));
  assert(!native_vmm_present_hidden_in_list(def, "watchdogd"));
  assert(!native_vmm_present_hidden_in_list(def, "WindowServer"));
  assert(!native_vmm_present_hidden_in_list(def, ""));
  assert(!native_vmm_present_hidden_in_list(def, NULL));

  assert(!native_vmm_present_hidden_in_list("", "adid"));
  assert(!native_vmm_present_hidden_in_list("0", "adid"));
  assert(!native_vmm_present_hidden_in_list("none", "akd"));
  assert(!native_vmm_present_hidden_in_list(NULL, "adid"));

  const char *commas = ",adid,,akd,";
  assert(!native_vmm_present_hidden_in_list(commas, ""));
  assert(native_vmm_present_hidden_in_list(commas, "adid"));
  assert(native_vmm_present_hidden_in_list(commas, "akd"));
  assert(!native_vmm_present_hidden_in_list(commas, ","));

  puts("PASS: vmm-hide matcher");
  return 0;
}
'''
        )
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'matcher.c'
            exe = Path(tmp) / 'matcher'
            src.write_text(c_driver)
            build = subprocess.run(
                ['clang', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror',
                 '-fsanitize=address,undefined', str(src), '-o', str(exe)],
                capture_output=True, text=True,
            )
            self.assertEqual(build.returncode, 0, f'compile failed:\n{build.stderr}')
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f'run failed:\n{run.stderr}')
            self.assertIn('PASS: vmm-hide matcher', run.stdout)


    def test_darwin26_pipe2_sets_retval_registers_and_compiles(self):
        series_path = PROFILE_DIR / 'patches/xnu/series'
        entries = [
            line.strip()
            for line in series_path.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        self.assertIn('arch:../../../patches/xnu-12377/darwin26-syscalls.patch', entries)

        patch_path = ROOT / 'patches/xnu-12377/darwin26-syscalls.patch'
        text = patch_path.read_text()
        self.assertIn('pipe2(proc_t p, struct pipe2_args *uap, int32_t *retval)', text)
        self.assertIn('+\tretval[0] = fds[0];\n+\tretval[1] = fds[1];\n+\treturn 0;', text)

        # Extract pipe2() from the patch and verify arm64e __pipe2 register contract on host.
        sys_pipe_section = text.split('diff --git a/bsd/kern/sys_pipe.c b/bsd/kern/sys_pipe.c', 1)[1]
        sys_pipe_section = sys_pipe_section.split('diff --git ', 1)[0]
        added = '\n'.join(
            line[1:]
            for line in sys_pipe_section.splitlines()
            if line.startswith('+') and not line.startswith('+++')
        )
        start = added.index('int\npipe2(proc_t p,')
        end = added.index('\n}\n', start) + 3
        pipe2_src = added[start:end]

        c_driver = (
            '#include <assert.h>\n'
            '#include <errno.h>\n'
            '#include <stdint.h>\n'
            '#include <stdio.h>\n'
            '#include <string.h>\n'
            '#define O_NONBLOCK 0x0004\n'
            '#define O_CLOEXEC  0x01000000\n'
            '#define O_CLOFORK  0x08000000\n'
            'typedef void *proc_t;\n'
            'typedef void *kauth_cred_t;\n'
            'struct pipe2_args { int32_t *fildes; int flags; };\n'
            'static int copyout_err;\n'
            'static int closed_fds[2];\n'
            'static int closed_cnt;\n'
            'static int pipe_common(proc_t p, int flags, int32_t *retval) {\n'
            '  (void)p; (void)flags;\n'
            '  retval[0] = 11; retval[1] = 12;\n'
            '  return 0;\n'
            '}\n'
            'static int copyout(const void *kaddr, int32_t *uaddr, size_t len) {\n'
            '  if (copyout_err) return copyout_err;\n'
            '  memcpy(uaddr, kaddr, len);\n'
            '  return 0;\n'
            '}\n'
            'static kauth_cred_t current_cached_proc_cred(proc_t p) { return p; }\n'
            'static int close_nocancel(proc_t p, kauth_cred_t c, int fd) {\n'
            '  (void)p; (void)c;\n'
            '  if (closed_cnt < 2) closed_fds[closed_cnt++] = fd;\n'
            '  return 0;\n'
            '}\n\n'
            + pipe2_src
            + r'''
int main(void) {
  int32_t user_fds[2] = {-1, -1};
  int32_t retval[2] = {0, 0};
  struct pipe2_args args = { .fildes = user_fds, .flags = O_CLOEXEC | O_NONBLOCK };

  /* Success: both user_fds and retval[0..1] (x0/x1) receive the allocated descriptors. */
  assert(pipe2(NULL, &args, retval) == 0);
  assert(user_fds[0] == 11 && user_fds[1] == 12);
  assert(retval[0] == 11 && retval[1] == 12);

  /* Invalid flags: rejected with EINVAL without touching retval. */
  retval[0] = 77; retval[1] = 88;
  args.flags = 0x40000000;
  assert(pipe2(NULL, &args, retval) == EINVAL);
  assert(retval[0] == 77 && retval[1] == 88);

  /* copyout fault: closes leaked descriptors and leaves retval untouched. */
  copyout_err = EFAULT;
  closed_cnt = 0;
  args.flags = O_CLOEXEC;
  retval[0] = 0; retval[1] = 0;
  assert(pipe2(NULL, &args, retval) == EFAULT);
  assert(closed_cnt == 2 && closed_fds[0] == 11 && closed_fds[1] == 12);
  assert(retval[0] == 0 && retval[1] == 0);

  puts("PASS: pipe2 retval registers");
  return 0;
}
'''
        )
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'pipe2_test.c'
            exe = Path(tmp) / 'pipe2_test'
            src.write_text(c_driver)
            build = subprocess.run(
                ['clang', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror',
                 '-fsanitize=address,undefined', str(src), '-o', str(exe)],
                capture_output=True, text=True,
            )
            self.assertEqual(build.returncode, 0, f'compile failed:\n{build.stderr}')
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f'run failed:\n{run.stderr}')
            self.assertIn('PASS: pipe2 retval registers', run.stdout)

    def test_apple_topcase_v2_trackpad_personalities_prelinked(self):
        profile = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())
        roots = profile['kernel']['prelink']['roots']
        self.assertIn('com.apple.driver.AppleTopCaseDriverV2', roots)
        self.assertNotIn('com.apple.driver.AppleActuatorDriver', roots)

        kc_path = Path('/Volumes/UniXNUBuild/unixnu-out/ipsw/26C5035r/kernelcache.decompressed')
        if kc_path.is_file():
            from fileset_emit import dependency_closure, prelink_info, rebase_collection
            from kc_image import Image
            cache = Image(kc_path.read_bytes())
            closure = dependency_closure(cache, roots)
            rebased, _, _ = rebase_collection(cache, cache.base, closure=closure, roots=roots)
            _, meta = prelink_info(rebased)
            entries = {e['CFBundleIdentifier']: e for e in meta['_PrelinkInfoDictionary']}
            self.assertIn('com.apple.driver.AppleTopCaseDriverV2', entries)
            personalities = entries['com.apple.driver.AppleTopCaseDriverV2'].get('IOKitPersonalities', {})
            self.assertIn('Mac MTP MT - Mac17,11', personalities)
            self.assertIn('Mac MTP MT - TopCase - MTP', personalities)
            for name, item in personalities.items():
                target = item.get('CFBundleIdentifierKernel') or item.get('CFBundleIdentifier')
                self.assertNotIn(
                    target,
                    ('com.apple.driver.AppleActuatorDriver', 'com.apple.driver.AppleUSBTopCaseDriver'),
                    f'dangling personality {name} -> {target} was not pruned',
                )

    def test_gpu_bundles_sandbox_map_patch_is_in_series_and_complete(self):
        series_path = PROFILE_DIR / 'patches/xnu/series'
        entries = [
            line.strip()
            for line in series_path.read_text().splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]
        patch_entry = '../xnu-12377/macos-gpu-bundles-sandbox-map.patch'
        self.assertIn(patch_entry, entries)
        self.assertGreater(entries.index(patch_entry), entries.index('../xnu-12377/macos-gpu-bundles.patch'))
        self.assertGreater(
            entries.index(patch_entry),
            entries.index('../xnu-12377/macos-gpu-bundle-stale-dylib-cleanup.patch'),
        )

        patch_path = PROFILE_DIR / 'patches/xnu-12377/macos-gpu-bundles-sandbox-map.patch'
        self.assertTrue(patch_path.is_file(), f'missing patch: {patch_path}')
        text = patch_path.read_text()
        for marker in (
            '--- a/security/mac_internal.h',
            '--- a/security/mac_file.c',
            '--- a/security/mac_vfs.c',
            'MAC_CHECK_SKIP_SANDBOX',
            'native_macos_gpu_bundle_vnode_allowed',
            'native_macos_gpu_bundle_vnode_verify_slow',
            'strcmp(mpc->mpc_name, "Sandbox") != 0',
            '(prot & ~(PROT_READ | PROT_WRITE | PROT_EXEC)) == 0',
            'SF_RESTRICTED',
            'PE_parse_boot_argn("gpu-bundle-mmap"',
            'name_cache_lock_shared()',
            'zalloc(ZV_NAMEI)',
        ):
            self.assertIn(marker, text)
        self.assertNotIn('mac_vnode_check_read(', text)
        self.assertNotIn('vnode_check_read,', text)

    def test_gpu_bundles_sandbox_map_host_execution(self):
        patch_path = PROFILE_DIR / 'patches/xnu-12377/macos-gpu-bundles-sandbox-map.patch'
        text = patch_path.read_text()

        def added_section(file_hdr):
            sec = text.split(f'diff --git a/{file_hdr} b/{file_hdr}', 1)[1]
            sec = sec.split('diff --git ', 1)[0]
            return '\n'.join(
                line[1:]
                for line in sec.splitlines()
                if line.startswith('+') and not line.startswith('+++')
            )

        mi_added = added_section('security/mac_internal.h')
        mv_added = added_section('security/mac_vfs.c')
        mf_added = added_section('security/mac_file.c')

        macro_start = mi_added.index('#define MAC_CHECK_SKIP_SANDBOX(')
        macro_end = mi_added.index('#endif /* XNU_TARGET_OS_OSX */', macro_start)
        skip_macro_src = mi_added[macro_start:macro_end]

        fn_start = mv_added.index('extern volatile int native_gpu_addon_stage;')
        fn_end = mv_added.index('\n#endif /* XNU_TARGET_OS_OSX */', fn_start)
        helper_src = mv_added[fn_start:fn_end]

        self.assertIn('(prot & ~(PROT_READ | PROT_WRITE | PROT_EXEC)) == 0', mf_added)
        self.assertIn('!((prot & PROT_WRITE) != 0 && (flags & MAP_SHARED) != 0)', mf_added)
        self.assertNotIn('(prot & PROT_EXEC) != 0', mf_added)

        c_driver = (
            '#include <assert.h>\n'
            '#include <errno.h>\n'
            '#include <stdbool.h>\n'
            '#include <stddef.h>\n'
            '#include <stdint.h>\n'
            '#include <stdio.h>\n'
            '#include <stdlib.h>\n'
            '#include <string.h>\n'
            '#include <sys/fcntl.h>\n'
            '#include <sys/mman.h>\n'
            '#include <sys/stat.h>\n\n'
            '#define MAXPATHLEN 1024\n'
            '#define MNT_ROOTFS 0x00004000\n'
            '#define MNT_UNION  0x00000020\n'
            '#define DTYPE_VNODE 1\n'
            '#define DTYPE_SOCKET 2\n'
            '#define VREAD  000400\n'
            '#define VWRITE 000200\n'
            '#define VEXEC  000100\n'
            '#define ZV_NAMEI 1\n'
            '#define Z_WAITOK 0x0001\n'
            '#define Z_ZERO   0x0004\n'
            '#define CONFIG_FIRMLINKS 1\n'
            '#define VROOT         0x00000001u\n'
            '#define VISHARDLINK   0x00100000u\n'
            '#define VFMLINKTARGET 0x20000000u\n'
            '#define VNODE_LOOKUP_NOFOLLOW 0x01\n'
            'struct vfsstatfs { char f_mntonname[64]; };\n'
            'struct mount { uint32_t mnt_flag; struct vfsstatfs mnt_vfsstat; };\n'
            'struct vnode {\n'
            '  struct mount *v_mount;\n'
            '  struct vnode *v_parent;\n'
            '  struct vnode *v_fmlink;\n'
            '  uint32_t v_flag;\n'
            '  const char *path;\n'
            '  bool is_reg;\n'
            '  bool is_dir;\n'
            '  uint32_t flags;\n'
            '  uint32_t uid;\n'
            '  uint16_t mode;\n'
            '  int getattr_err;\n'
            '};\n'
            'typedef struct vnode *vnode_t;\n'
            '#define NULLVP ((vnode_t)0)\n'
            'struct fileglob { int dtype; void *data; };\n'
            'struct vnode_attr {\n'
            '  uint32_t va_flags;\n'
            '  uint32_t va_uid;\n'
            '  uint16_t va_mode;\n'
            '  uint32_t supported;\n'
            '};\n'
            '#define VATTR_INIT(va) memset((va), 0, sizeof(*(va)))\n'
            '#define VATTR_WANTED(va, f) ((void)0)\n'
            '#define VATTR_IS_SUPPORTED(va, f) (((va)->supported) != 0)\n'
            'volatile int native_gpu_addon_stage = 5;\n'
            'static int g_zalloc_calls = 0;\n'
            'static int g_vn_getpath_calls = 0;\n'
            'static int g_vnode_getattr_calls = 0;\n'
            'static int g_vnode_lookup_calls = 0;\n'
            'static int g_nc_lock_balance = 0;\n'
            'static vnode_t g_lookup_gpubundles_vp = NULLVP;\n'
            'static void *vfs_context_kernel(void) { return NULL; }\n'
            'static bool vnode_isreg(struct vnode *vp) { return vp->is_reg; }\n'
            'static bool vnode_isdir(struct vnode *vp) { return vp->is_dir; }\n'
            'static int vnode_ref(vnode_t vp) { (void)vp; return 0; }\n'
            'static int vnode_put(vnode_t vp) { (void)vp; return 0; }\n'
            'static int vnode_lookup(const char *p, int flags, vnode_t *vpp, void *ctx) {\n'
            '  (void)flags; (void)ctx;\n'
            '  g_vnode_lookup_calls++;\n'
            '  if (strcmp(p, "/Library/GPUBundles") == 0 && g_lookup_gpubundles_vp != NULLVP) {\n'
            '    *vpp = g_lookup_gpubundles_vp;\n'
            '    return 0;\n'
            '  }\n'
            '  return ENOENT;\n'
            '}\n'
            'static void name_cache_lock_shared(void) { g_nc_lock_balance++; }\n'
            'static void name_cache_unlock(void) { g_nc_lock_balance--; }\n'
            'static int FILEGLOB_DTYPE(struct fileglob *fg) { return fg->dtype; }\n'
            'static void *fg_get_data(struct fileglob *fg) { return fg->data; }\n'
            'static char *zalloc(int z) { (void)z; g_zalloc_calls++; return calloc(1, MAXPATHLEN); }\n'
            'static void zfree(int z, void *p) { (void)z; free(p); }\n'
            'static void *kalloc_data(size_t sz, int flags) { (void)flags; return calloc(1, sz); }\n'
            'static void kfree_data(void *p, size_t sz) { (void)sz; free(p); }\n'
            'static int vn_getpath(struct vnode *vp, char *buf, int *len) {\n'
            '  g_vn_getpath_calls++;\n'
            '  if (!vp->path) return ENOENT;\n'
            '  size_t n = strlen(vp->path) + 1;\n'
            '  if ((int)n > *len) return ENAMETOOLONG;\n'
            '  memcpy(buf, vp->path, n);\n'
            '  *len = (int)n;\n'
            '  return 0;\n'
            '}\n'
            'static int vnode_getattr(struct vnode *vp, struct vnode_attr *va, void *ctx) {\n'
            '  (void)ctx;\n'
            '  g_vnode_getattr_calls++;\n'
            '  if (vp->getattr_err) return vp->getattr_err;\n'
            '  va->va_flags = vp->flags;\n'
            '  va->va_uid = vp->uid;\n'
            '  va->va_mode = vp->mode;\n'
            '  va->supported = 1;\n'
            '  return 0;\n'
            '}\n'
            'static int g_boot_arg_present = 0;\n'
            'static uint32_t g_boot_arg_val = 1;\n'
            'static int g_gpu_addon_present = 1;\n'
            'static uint32_t g_gpu_addon_val = 1;\n'
            'static bool PE_parse_boot_argn(const char *name, void *val, int size) {\n'
            '  if (strcmp(name, "gpu-bundle-mmap") == 0 && g_boot_arg_present && size == 4) {\n'
            '    memcpy(val, &g_boot_arg_val, 4);\n'
            '    return true;\n'
            '  }\n'
            '  if (strcmp(name, "gpu-addon") == 0 && g_gpu_addon_present && size == 4) {\n'
            '    memcpy(val, &g_gpu_addon_val, 4);\n'
            '    return true;\n'
            '  }\n'
            '  return false;\n'
            '}\n'
            'typedef int (*mmap_hook_t)(void *, struct fileglob *, void *, int, int, uint64_t, int *);\n'
            'typedef int (*open_hook_t)(void *, struct vnode *, void *, int);\n'
            'struct mac_policy_ops {\n'
            '  mmap_hook_t mpo_file_check_mmap;\n'
            '  open_hook_t mpo_vnode_check_open;\n'
            '};\n'
            'struct mac_policy_conf {\n'
            '  const char *mpc_name;\n'
            '  const struct mac_policy_ops *mpc_ops;\n'
            '};\n'
            'struct mac_policy_entry { struct mac_policy_conf *mpc; };\n'
            'static struct { unsigned int staticmax; unsigned int maxindex; struct mac_policy_entry entries[4]; } mac_policy_list;\n'
            'static int mac_policy_list_conditional_busy(void) { return 0; }\n'
            'static void mac_policy_list_unbusy(void) {}\n'
            'static int mac_error_select(int e1, int e2) { return e1 ? e1 : e2; }\n'
            '#define MAC_CHECK_CALL(c, m) ((void)0)\n'
            '#define MAC_CHECK_RSLT(c, m) ((void)(__step_err))\n'
            '#define MAC_POLICY_ITERATE(...) do { \\\n'
            '  struct mac_policy_conf *mpc; \\\n'
            '  unsigned int i; \\\n'
            '  for (i = 0; i < mac_policy_list.staticmax; i++) { \\\n'
            '    mpc = mac_policy_list.entries[i].mpc; \\\n'
            '    if (mpc == NULL) continue; \\\n'
            '    __VA_ARGS__ \\\n'
            '  } \\\n'
            '  if (mac_policy_list_conditional_busy() != 0) { mac_policy_list_unbusy(); } \\\n'
            '} while (0)\n'
            '#define MAC_CHECK(check, ...) do { \\\n'
            '  error = 0; \\\n'
            '  MAC_POLICY_ITERATE({ \\\n'
            '    if (mpc->mpc_ops->mpo_ ## check != NULL) { \\\n'
            '      int __step_err = mpc->mpc_ops->mpo_ ## check (__VA_ARGS__); \\\n'
            '      error = mac_error_select(__step_err, error); \\\n'
            '    } \\\n'
            '  }); \\\n'
            '} while (0)\n\n'
            + skip_macro_src + '\n'
            + helper_src + '\n'
            + r'''
static int g_amfi_mmap_ret = 0;
static int g_sandbox_mmap_ret = EPERM;
static int g_sandbox_open_ret = EPERM;
static int g_sandbox_calls = 0;
static int g_amfi_calls = 0;

static int amfi_mmap(void *c, struct fileglob *fg, void *l, int prot, int flags, uint64_t off, int *maxp) {
  (void)c; (void)fg; (void)l; (void)prot; (void)flags; (void)off; (void)maxp;
  g_amfi_calls++;
  return g_amfi_mmap_ret;
}
static int sb_mmap(void *c, struct fileglob *fg, void *l, int prot, int flags, uint64_t off, int *maxp) {
  (void)c; (void)fg; (void)l; (void)prot; (void)flags; (void)off;
  g_sandbox_calls++;
  /* Seatbelt strips VM_PROT_EXECUTE from maxprot whenever file-map-executable is denied */
  *maxp &= ~PROT_EXEC;
  return g_sandbox_mmap_ret;
}
static int sb_open(void *c, struct vnode *vp, void *l, int acc_mode) {
  (void)c; (void)vp; (void)l; (void)acc_mode;
  g_sandbox_calls++;
  return g_sandbox_open_ret;
}

static int run_mmap_check(struct fileglob *fg, int prot, int flags, int *maxprot) {
  int error = 0;
  int maxp = *maxprot;
  if ((prot & ~(PROT_READ | PROT_WRITE | PROT_EXEC)) == 0 &&
      !((prot & PROT_WRITE) != 0 && (flags & MAP_SHARED) != 0) &&
      fg != NULL && FILEGLOB_DTYPE(fg) == DTYPE_VNODE &&
      native_macos_gpu_bundle_vnode_allowed((struct vnode *)fg_get_data(fg), false)) {
    MAC_CHECK_SKIP_SANDBOX(file_check_mmap, NULL, fg, NULL, prot, flags, 0, &maxp);
  } else {
    MAC_CHECK(file_check_mmap, NULL, fg, NULL, prot, flags, 0, &maxp);
  }
  assert(g_nc_lock_balance == 0);
  *maxprot = maxp;
  return error;
}

static int run_open_check(struct vnode *vp, int acc_mode) {
  int error = 0;
  if ((acc_mode & (FWRITE | O_APPEND | O_TRUNC)) == 0 &&
      native_macos_gpu_bundle_vnode_allowed(vp, true)) {
    MAC_CHECK_SKIP_SANDBOX(vnode_check_open, NULL, vp, NULL, acc_mode);
  } else {
    MAC_CHECK(vnode_check_open, NULL, vp, NULL, acc_mode);
  }
  assert(g_nc_lock_balance == 0);
  return error;
}

int main(void) {
  struct mac_policy_ops amfi_ops = { .mpo_file_check_mmap = amfi_mmap, .mpo_vnode_check_open = NULL };
  struct mac_policy_ops sb_ops = { .mpo_file_check_mmap = sb_mmap, .mpo_vnode_check_open = sb_open };
  struct mac_policy_conf amfi_conf = { .mpc_name = "AMFI", .mpc_ops = &amfi_ops };
  struct mac_policy_conf sb_conf = { .mpc_name = "Sandbox", .mpc_ops = &sb_ops };
  mac_policy_list.staticmax = 2;
  mac_policy_list.entries[0].mpc = &amfi_conf;
  mac_policy_list.entries[1].mpc = &sb_conf;

  struct mount data_mnt = { .mnt_flag = 0, .mnt_vfsstat = { .f_mntonname = "/System/Volumes/Data" } };
  struct mount root_mnt = { .mnt_flag = MNT_ROOTFS, .mnt_vfsstat = { .f_mntonname = "/" } };
  struct mount union_mnt = { .mnt_flag = MNT_UNION, .mnt_vfsstat = { .f_mntonname = "/System/Library/Extensions" } };

  struct vnode data_root_vp = { .v_mount = &data_mnt, .v_flag = VROOT, .is_dir = true };
  struct vnode library_vp = { .v_mount = &data_mnt, .v_parent = &data_root_vp, .v_flag = VFMLINKTARGET, .is_dir = true };
  struct vnode rootfs_gpubundles_vp = {
    .v_mount = &root_mnt,
    .path = "/Library/GPUBundles",
    .is_dir = true,
    .uid = 0,
    .mode = 0755,
  };
  struct vnode gpubundles_vp = {
    .v_mount = &data_mnt,
    .v_parent = &library_vp,
    .v_fmlink = &rootfs_gpubundles_vp,
    .v_flag = VFMLINKTARGET,
    .path = "/System/Volumes/Data/Library/GPUBundles",
    .is_dir = true,
    .uid = 0,
    .mode = 0755,
  };
  g_lookup_gpubundles_vp = &gpubundles_vp;

  struct vnode bundle_dir_vp = {
    .v_mount = &data_mnt,
    .v_parent = &gpubundles_vp,
    .path = "/Library/GPUBundles/NativeAdrenoMetal.bundle",
    .is_dir = true,
    .flags = SF_RESTRICTED,
    .uid = 0,
    .mode = 0755,
  };
  struct vnode contents_vp = { .v_mount = &data_mnt, .v_parent = &bundle_dir_vp, .is_dir = true, .flags = SF_RESTRICTED, .uid = 0, .mode = 0755 };
  struct vnode macos_vp = { .v_mount = &data_mnt, .v_parent = &contents_vp, .is_dir = true, .flags = SF_RESTRICTED, .uid = 0, .mode = 0755 };
  struct vnode plugin_vp = {
    .v_mount = &data_mnt,
    .v_parent = &macos_vp,
    .path = "/Library/GPUBundles/NativeAdrenoMetal.bundle/Contents/MacOS/NativeAdrenoMetal",
    .is_reg = true,
    .flags = SF_RESTRICTED,
    .uid = 0,
    .mode = 0755,
  };
  struct fileglob fg = { .dtype = DTYPE_VNODE, .data = &plugin_vp };

  /* 1. WebKit.GPU / replayd private PROT_EXEC mmap on SF_RESTRICTED GPUBundle: skips Sandbox, runs AMFI, keeps maxprot. */
  g_sandbox_calls = g_amfi_calls = 0;
  int maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == 0);
  assert(g_amfi_calls == 1 && g_sandbox_calls == 0);
  assert((maxprot & PROT_EXEC) != 0);
  assert(g_vnode_lookup_calls == 1);

  /* 2. talagentd dyld non-__TEXT segments (__DATA_CONST/__DATA PROT_READ|PROT_WRITE MAP_PRIVATE,
   *    __LINKEDIT / .nmir3 PROT_READ MAP_PRIVATE, and PROT_NONE reservation) ALSO skip Sandbox
   *    and preserve VM_PROT_EXECUTE in *maxprot! */
  g_sandbox_calls = g_amfi_calls = 0;
  maxprot = PROT_READ | PROT_WRITE | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_READ | PROT_WRITE, MAP_PRIVATE, &maxprot) == 0);
  assert(g_amfi_calls == 1 && g_sandbox_calls == 0);
  assert((maxprot & PROT_EXEC) != 0);

  g_sandbox_calls = g_amfi_calls = 0;
  maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_READ, MAP_PRIVATE, &maxprot) == 0);
  assert(g_amfi_calls == 1 && g_sandbox_calls == 0);
  assert((maxprot & PROT_EXEC) != 0);

  g_sandbox_calls = g_amfi_calls = 0;
  maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_NONE, MAP_PRIVATE, &maxprot) == 0);
  assert(g_amfi_calls == 1 && g_sandbox_calls == 0);
  assert((maxprot & PROT_EXEC) != 0);

  /* 3. Data-firmlink resolved path works identically without re-running vnode_lookup. */
  plugin_vp.path = "/System/Volumes/Data/Library/GPUBundles/NativeAdrenoMetal.bundle/Contents/MacOS/NativeAdrenoMetal";
  maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == 0);
  assert(g_vnode_lookup_calls == 1);

  /* 4. O(1) parent-chain fast-reject on Data-volume files outside /Library/GPUBundles:
   *    ZERO zalloc(ZV_NAMEI), ZERO vn_getpath, ZERO vnode_getattr! */
  struct vnode users_vp = { .v_mount = &data_mnt, .v_parent = &data_root_vp, .v_flag = VFMLINKTARGET, .is_dir = true };
  struct vnode alice_vp = { .v_mount = &data_mnt, .v_parent = &users_vp, .is_dir = true };
  struct vnode history_vp = {
    .v_mount = &data_mnt,
    .v_parent = &alice_vp,
    .path = "/Users/alice/History.db",
    .is_reg = true,
    .flags = SF_RESTRICTED,
    .uid = 0,
    .mode = 0644,
  };
  struct vnode caches_vp = { .v_mount = &data_mnt, .v_parent = &library_vp, .is_dir = true };
  struct vnode icon_blob_vp = {
    .v_mount = &data_mnt,
    .v_parent = &caches_vp,
    .path = "/Library/Caches/icon.blob",
    .is_reg = true,
    .flags = SF_RESTRICTED,
    .uid = 0,
    .mode = 0644,
  };
  struct vnode deep_chain[14];
  memset(deep_chain, 0, sizeof(deep_chain));
  for (int i = 0; i < 14; i++) {
    deep_chain[i].v_mount = &data_mnt;
    deep_chain[i].v_parent = (i == 0) ? &gpubundles_vp : &deep_chain[i - 1];
    deep_chain[i].is_dir = (i < 13);
    deep_chain[i].is_reg = (i == 13);
  }
  struct vnode rootfs_file_vp = { .v_mount = &root_mnt, .is_reg = true };
  struct vnode union_file_vp = { .v_mount = &union_mnt, .v_parent = &gpubundles_vp, .is_reg = true };

  g_zalloc_calls = g_vn_getpath_calls = g_vnode_getattr_calls = 0;
  assert(run_open_check(&history_vp, FREAD) == EPERM);
  assert(run_open_check(&icon_blob_vp, FREAD) == EPERM);
  assert(run_open_check(&deep_chain[13], FREAD) == EPERM);
  assert(run_open_check(&rootfs_file_vp, FREAD) == EPERM);
  assert(run_open_check(&union_file_vp, FREAD) == EPERM);
  struct fileglob hist_fg = { .dtype = DTYPE_VNODE, .data = &history_vp };
  maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&hist_fg, PROT_READ, MAP_PRIVATE, &maxprot) == EPERM);
  assert((maxprot & PROT_EXEC) == 0);
  assert(g_zalloc_calls == 0 && g_vn_getpath_calls == 0 && g_vnode_getattr_calls == 0);
  assert(g_vnode_lookup_calls == 1);

  /* 5. AMFI trust-cache rejection MUST still reject with EPERM! */
  g_amfi_mmap_ret = EPERM;
  maxprot = PROT_READ | PROT_EXEC;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == EPERM);
  g_amfi_mmap_ret = 0;

  /* 6. Unprotected file (missing SF_RESTRICTED), non-root owner (uid 88), group-writable,
   *    MAP_SHARED|PROT_WRITE, or unknown prot bits MUST run Sandbox & fail! */
  plugin_vp.flags = 0;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == EPERM);
  plugin_vp.flags = SF_RESTRICTED;

  plugin_vp.uid = 88;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == EPERM);
  plugin_vp.uid = 0;

  plugin_vp.mode = 0775;
  assert(run_mmap_check(&fg, PROT_READ | PROT_EXEC, MAP_PRIVATE, &maxprot) == EPERM);
  plugin_vp.mode = 0755;

  assert(run_mmap_check(&fg, PROT_READ | PROT_WRITE, MAP_SHARED, &maxprot) == EPERM);
  assert(run_mmap_check(&fg, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_SHARED, &maxprot) == EPERM);
  assert(run_mmap_check(&fg, PROT_READ | 0x100, MAP_PRIVATE, &maxprot) == EPERM);

  bool is_root = false;
  assert(!native_macos_gpu_bundle_path_allowed("/Library/GPUBundles/../Evil.bundle/MacOS/Evil", false, &is_root));
  assert(!native_macos_gpu_bundle_path_allowed("/Library/GPUBundles", false, &is_root));
  assert(native_macos_gpu_bundle_path_allowed("/Library/GPUBundles", true, &is_root) && is_root);
  assert(!native_macos_gpu_bundle_path_allowed("/Library/Application Support/foo.dylib", true, &is_root));

  /* 7. talagentd read-only open on GPUBundles root (both Data & firmlink source) and bundle dir succeeds;
   *    FWRITE/O_TRUNC/O_APPEND fails! */
  assert(run_open_check(&gpubundles_vp, FREAD) == 0);
  assert(run_open_check(&rootfs_gpubundles_vp, FREAD) == 0);
  assert(run_open_check(&bundle_dir_vp, FREAD) == 0);
  assert(run_open_check(&bundle_dir_vp, FREAD | FWRITE) == EPERM);
  assert(run_open_check(&bundle_dir_vp, FREAD | O_TRUNC) == EPERM);
  assert(run_open_check(&bundle_dir_vp, FREAD | O_APPEND) == EPERM);

  puts("PASS: gpu-bundles-sandbox-map policy");
  return 0;
}
'''
        )
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'gpu_bundle_sb_test.c'
            exe = Path(tmp) / 'gpu_bundle_sb_test'
            src.write_text(c_driver)
            build = subprocess.run(
                ['clang', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror',
                 '-fsanitize=address,undefined', str(src), '-o', str(exe)],
                capture_output=True, text=True,
            )
            self.assertEqual(build.returncode, 0, f'compile failed:\n{build.stderr}')
            res = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f'run failed:\n{res.stderr}')
            self.assertIn('PASS: gpu-bundles-sandbox-map policy', res.stdout)


if __name__ == '__main__':
    unittest.main()
