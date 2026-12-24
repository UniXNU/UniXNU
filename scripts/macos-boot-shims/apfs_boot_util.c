// SPDX-License-Identifier: MIT
// Owner replacement of apfs.fs/Contents/Resources/apfs_boot_util for a macOS root on a read-only container.
//
// launchd's boot tasks mount-phase-1 and mount-phase-2 (RequireSuccess) run `mount -P N`, which runs
// apfs_boot_util N to mount the role volumes of the root container: VM (created when missing), Preboot, Update,
// xART, Hardware. Here the root container is the unchanged, owner-verified OS image: it holds the System volume
// only and cannot be written, so creating the VM volume fails and launchd stops the boot. The kernel mounts the
// Data volume itself (/System/Volumes/Data) and shows the OS cryptex at /System/Volumes/Preboot/Cryptexes/OS;
// the other role volumes do not exist on this layout, and the system runs without swap. Every phase therefore
// has nothing to mount and succeeds. The kernel shows this file over the original only with apfs-boot-shim=1.
//
// Before opendirectoryd starts, also ensure local users (uid >= 500) carry ;DisabledTags;SecureToken and remove
// any orphaned secureaccesstoken.plist: UniXNU's software AKS has no SEP-backed APFS volume keybag, so without
// that tag opendirectoryd tries to create a first SEP/APFS unlock record during password change, fails with
// EILSEQ in APFSVolumeSetUnlockRecord, and rolls back the ShadowHash update.
#include <CoreFoundation/CoreFoundation.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define DEFAULT_DSLOCAL_DIR "/System/Volumes/Data/private/var/db/dslocal/nodes/Default"
#define MAX_PLIST_BYTES (4u * 1024u * 1024u)

static bool
has_suffix(const char *s, const char *suffix)
{
	size_t slen = strlen(s), suflen = strlen(suffix);
	return slen >= suflen && strcmp(s + slen - suflen, suffix) == 0;
}

static bool
disabled_tags_contains_token(const char *entry, const char *token)
{
	static const char prefix[] = ";DisabledTags;";
	size_t plen = sizeof(prefix) - 1;
	size_t tlen = strlen(token);
	if (strncmp(entry, prefix, plen) != 0)
		return false;
	const char *p = entry + plen;
	while (*p) {
		const char *sep = strchr(p, ';');
		size_t len = sep ? (size_t)(sep - p) : strlen(p);
		if (len == tlen && memcmp(p, token, tlen) == 0)
			return true;
		if (!sep)
			break;
		p = sep + 1;
	}
	return false;
}

static bool
read_file_all(const char *path, uint8_t **out_buf, size_t *out_len)
{
	int fd = open(path, O_RDONLY | O_NOFOLLOW);
	if (fd < 0)
		return false;
	struct stat st;
	if (fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0 ||
	    (uint64_t)st.st_size > MAX_PLIST_BYTES) {
		close(fd);
		return false;
	}
	size_t total = (size_t)st.st_size;
	uint8_t *buf = malloc(total);
	if (!buf) {
		close(fd);
		return false;
	}
	size_t got = 0;
	while (got < total) {
		ssize_t n = read(fd, buf + got, total - got);
		if (n <= 0) {
			if (n < 0 && errno == EINTR)
				continue;
			free(buf);
			close(fd);
			return false;
		}
		got += (size_t)n;
	}
	close(fd);
	*out_buf = buf;
	*out_len = total;
	return true;
}

static bool
write_file_atomic(const char *dir, const char *filename, const char *dst_path,
                  const uint8_t *buf, size_t len)
{
	char tmp_path[PATH_MAX];
	int n = snprintf(tmp_path, sizeof(tmp_path), "%s/.%s.unixnu.tmp", dir, filename);
	if (n < 0 || (size_t)n >= sizeof(tmp_path))
		return false;

	int fd = open(tmp_path, O_WRONLY | O_CREAT | O_TRUNC | O_NOFOLLOW, 0600);
	if (fd < 0)
		return false;

	size_t off = 0;
	while (off < len) {
		ssize_t w = write(fd, buf + off, len - off);
		if (w <= 0) {
			if (w < 0 && errno == EINTR)
				continue;
			close(fd);
			unlink(tmp_path);
			return false;
		}
		off += (size_t)w;
	}
	(void)fchmod(fd, 0600);
	if (geteuid() == 0)
		(void)fchown(fd, 0, 0);
	(void)fsync(fd);
	if (close(fd) != 0) {
		unlink(tmp_path);
		return false;
	}
	if (rename(tmp_path, dst_path) != 0) {
		unlink(tmp_path);
		return false;
	}
	return true;
}

static bool
parse_uid_array(CFDictionaryRef dict, long *out_uid)
{
	CFTypeRef uid_val = CFDictionaryGetValue(dict, CFSTR("uid"));
	if (!uid_val || CFGetTypeID(uid_val) != CFArrayGetTypeID())
		return false;
	CFArrayRef arr = (CFArrayRef)uid_val;
	if (CFArrayGetCount(arr) < 1)
		return false;
	CFTypeRef first = CFArrayGetValueAtIndex(arr, 0);
	if (!first || CFGetTypeID(first) != CFStringGetTypeID())
		return false;
	char buf[32];
	if (!CFStringGetCString((CFStringRef)first, buf, sizeof(buf), kCFStringEncodingUTF8))
		return false;
	char *end = NULL;
	errno = 0;
	long uid = strtol(buf, &end, 10);
	if (errno != 0 || !end || end == buf || *end != '\0')
		return false;
	*out_uid = uid;
	return true;
}

static void
process_user_plist(const char *users_dir, const char *filename, bool *any_active_sep_token)
{
	char path[PATH_MAX];
	int n = snprintf(path, sizeof(path), "%s/%s", users_dir, filename);
	if (n < 0 || (size_t)n >= sizeof(path))
		return;

	uint8_t *raw = NULL;
	size_t raw_len = 0;
	if (!read_file_all(path, &raw, &raw_len))
		return;

	CFDataRef data = CFDataCreateWithBytesNoCopy(
	    kCFAllocatorDefault, raw, (CFIndex)raw_len, kCFAllocatorNull);
	if (!data) {
		free(raw);
		return;
	}

	CFPropertyListFormat fmt = kCFPropertyListBinaryFormat_v1_0;
	CFPropertyListRef plist = CFPropertyListCreateWithData(
	    kCFAllocatorDefault, data, kCFPropertyListMutableContainersAndLeaves, &fmt, NULL);
	CFRelease(data);
	free(raw);

	if (!plist)
		return;
	if (CFGetTypeID(plist) != CFDictionaryGetTypeID()) {
		CFRelease(plist);
		return;
	}

	CFMutableDictionaryRef dict = (CFMutableDictionaryRef)plist;
	long uid = -1;
	if (!parse_uid_array(dict, &uid) || uid < 500) {
		CFRelease(plist);
		return;
	}

	CFTypeRef auth_val = CFDictionaryGetValue(dict, CFSTR("authentication_authority"));
	if (!auth_val || CFGetTypeID(auth_val) != CFArrayGetTypeID()) {
		CFRelease(plist);
		return;
	}

	CFMutableArrayRef auth = (CFMutableArrayRef)auth_val;
	CFIndex count = CFArrayGetCount(auth);
	bool has_disabled_securetoken = false;
	bool has_active_sep = false;

	for (CFIndex i = 0; i < count; ++i) {
		CFTypeRef item = CFArrayGetValueAtIndex(auth, i);
		if (!item || CFGetTypeID(item) != CFStringGetTypeID())
			continue;
		char buf[512];
		if (!CFStringGetCString((CFStringRef)item, buf, sizeof(buf), kCFStringEncodingUTF8))
			continue;
		if (strncmp(buf, ";SecureToken;", 13) == 0 || strncmp(buf, ";OTI;", 5) == 0) {
			has_active_sep = true;
			*any_active_sep_token = true;
		} else if (disabled_tags_contains_token(buf, "SecureToken")) {
			has_disabled_securetoken = true;
		}
	}

	if (has_active_sep || has_disabled_securetoken) {
		CFRelease(plist);
		return;
	}

	CFArrayAppendValue(auth, CFSTR(";DisabledTags;SecureToken"));
	CFPropertyListFormat out_fmt =
	    (fmt == kCFPropertyListXMLFormat_v1_0) ? kCFPropertyListXMLFormat_v1_0
	                                           : kCFPropertyListBinaryFormat_v1_0;
	CFDataRef out_data = CFPropertyListCreateData(kCFAllocatorDefault, plist, out_fmt, 0, NULL);
	CFRelease(plist);
	if (!out_data)
		return;

	if (write_file_atomic(users_dir, filename, path,
	                      CFDataGetBytePtr(out_data), (size_t)CFDataGetLength(out_data))) {
		fprintf(stderr, "apfs_boot_util (owner): disabled SecureToken on %s\n", filename);
	}
	CFRelease(out_data);
}

static void
disable_securetoken_on_dslocal(const char *dslocal_dir)
{
	char users_dir[PATH_MAX];
	int n = snprintf(users_dir, sizeof(users_dir), "%s/users", dslocal_dir);
	if (n < 0 || (size_t)n >= sizeof(users_dir))
		return;

	DIR *d = opendir(users_dir);
	if (!d)
		return;

	bool any_active_sep_token = false;
	struct dirent *ent;
	while ((ent = readdir(d)) != NULL) {
		const char *name = ent->d_name;
		if (name[0] == '.' || name[0] == '_' || !has_suffix(name, ".plist"))
			continue;
		process_user_plist(users_dir, name, &any_active_sep_token);
	}
	closedir(d);

	if (!any_active_sep_token) {
		char token_path[PATH_MAX];
		int tn = snprintf(token_path, sizeof(token_path), "%s/secureaccesstoken.plist", dslocal_dir);
		if (tn > 0 && (size_t)tn < sizeof(token_path)) {
			if (unlink(token_path) == 0)
				fprintf(stderr, "apfs_boot_util (owner): removed stale secureaccesstoken.plist\n");
		}
	}
}

int
main(int argc, char **argv)
{
	const char *dslocal_dir = DEFAULT_DSLOCAL_DIR;
#ifdef UNIXNU_APFS_BOOT_UTIL_TEST
	const char *override = getenv("UNIXNU_TEST_DSLOCAL_DIR");
	if (override && override[0])
		dslocal_dir = override;
#endif
	disable_securetoken_on_dslocal(dslocal_dir);
	fprintf(stderr, "apfs_boot_util (owner): phase %s: Data is mounted by the kernel; the read-only root container "
	    "has no other role volumes\n", argc > 1 ? argv[1] : "?");
	return 0;
}
