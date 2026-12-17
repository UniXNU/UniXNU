// SPDX-License-Identifier: BSD-2-Clause-Patent
// Self-contained AArch64 ELF64 shared-object loader for pure-arm64 Darwin hosts.

#include "elf_loader.h"
#include "x18_trampoline.h"

#include <errno.h>
#include <fcntl.h>
#include <libkern/OSCacheControl.h>
#if defined(__APPLE__)
#include <pthread.h>
#endif
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

#define COREFP_ELF_MAX_FILE_SIZE (256ULL * 1024ULL * 1024ULL)
#define COREFP_ELF_MAX_SPAN_SIZE (512ULL * 1024ULL * 1024ULL)
#define COREFP_ELF_MAX_PHNUM 256u
#define COREFP_ELF_MAX_LOAD_SEGS 64u
#define COREFP_ELF_MAX_DYN_ENTRIES 4096u

typedef struct {
    uint64_t vaddr;
    uint64_t memsz;
    uint32_t flags;
} corefp_load_seg_t;

struct corefp_elf_module {
    uint8_t *base;
    size_t mapped_size;
    size_t host_page_size;
    uint64_t min_vaddr_aligned;
    uint64_t min_vaddr;
    uint64_t max_vaddr;
    uintptr_t load_bias;

    corefp_load_seg_t segs[COREFP_ELF_MAX_LOAD_SEGS];
    size_t seg_count;

    bool has_relro;
    uint64_t relro_start;
    uint64_t relro_end;

    const corefp_elf64_sym_t *symtab;
    size_t sym_count;
    const char *strtab;
    size_t strsz;

    const uint32_t *sysv_hash;
    uint32_t sysv_nbucket;
    uint32_t sysv_nchain;

    const uint32_t *gnu_hash;
    uint32_t gnu_nbuckets;
    uint32_t gnu_symoffset;
    uint32_t gnu_bloom_size;
    uint32_t gnu_bloom_shift;
    const uint64_t *gnu_bloom;
    const uint32_t *gnu_buckets;
    const uint32_t *gnu_chains;
    size_t gnu_chains_max;

    uint64_t init_vaddr;
    uint64_t fini_vaddr;
    uint64_t init_array_vaddr;
    size_t init_array_count;
    uint64_t fini_array_vaddr;
    size_t fini_array_count;
};

static void set_err(char *buf, size_t buf_sz, const char *fmt, ...) {
    if (!buf || buf_sz == 0) {
        return;
    }
    va_list ap;
    va_start(ap, fmt);
    (void)vsnprintf(buf, buf_sz, fmt, ap);
    va_end(ap);
}

static bool add_u64(uint64_t a, uint64_t b, uint64_t *out) {
    return !__builtin_add_overflow(a, b, out);
}

static bool mul_u64(uint64_t a, uint64_t b, uint64_t *out) {
    return !__builtin_mul_overflow(a, b, out);
}

static bool is_power_of_two(uint64_t x) {
    return x != 0 && (x & (x - 1)) == 0;
}

static bool vaddr_range_in_mapped(const corefp_elf_module_t *mod, uint64_t vaddr, uint64_t len) {
    uint64_t end = 0;
    if (!add_u64(vaddr, len, &end)) {
        return false;
    }
    if (vaddr < mod->min_vaddr_aligned || end > mod->min_vaddr_aligned + mod->mapped_size) {
        return false;
    }
    // Also verify the range is covered by at least one PT_LOAD segment (for non-zero len).
    if (len == 0) {
        return true;
    }
    uint64_t covered = vaddr;
    while (covered < end) {
        bool advanced = false;
        for (size_t i = 0; i < mod->seg_count; ++i) {
            uint64_t s = mod->segs[i].vaddr;
            uint64_t e = s + mod->segs[i].memsz;
            if (covered >= s && covered < e) {
                covered = (e < end) ? e : end;
                advanced = true;
                break;
            }
        }
        if (!advanced) {
            return false;
        }
    }
    return true;
}

static bool vaddr_is_executable(const corefp_elf_module_t *mod, uint64_t vaddr) {
    for (size_t i = 0; i < mod->seg_count; ++i) {
        uint64_t s = mod->segs[i].vaddr;
        uint64_t e = s + mod->segs[i].memsz;
        if (vaddr >= s && vaddr < e && (mod->segs[i].flags & COREFP_PF_X) != 0) {
            return true;
        }
    }
    return false;
}

static uint8_t *vaddr_to_ptr(const corefp_elf_module_t *mod, uint64_t vaddr) {
    return mod->base + (vaddr - mod->min_vaddr_aligned);
}

static uint32_t elf_sysv_hash(const char *name) {
    uint32_t h = 0;
    const uint8_t *p = (const uint8_t *)name;
    while (*p != '\0') {
        h = (h << 4) + *p++;
        uint32_t g = h & 0xf0000000u;
        if (g != 0) {
            h ^= g >> 24;
        }
        h &= ~g;
    }
    return h;
}

static uint32_t elf_gnu_hash(const char *name) {
    uint32_t h = 5381u;
    const uint8_t *p = (const uint8_t *)name;
    while (*p != '\0') {
        h = (h * 33u) + *p++;
    }
    return h;
}

static const char *get_symbol_name(const corefp_elf_module_t *mod, uint32_t st_name) {
    if (!mod->strtab || st_name >= mod->strsz) {
        return NULL;
    }
    const char *s = mod->strtab + st_name;
    size_t max_len = mod->strsz - st_name;
    if (memchr(s, '\0', max_len) == NULL) {
        return NULL;
    }
    return s;
}

static bool parse_sysv_hash(corefp_elf_module_t *mod, uint64_t hash_vaddr, size_t *out_sym_count) {
    if (!vaddr_range_in_mapped(mod, hash_vaddr, 8)) {
        return false;
    }
    uint32_t hdr[2];
    memcpy(hdr, vaddr_to_ptr(mod, hash_vaddr), sizeof(hdr));
    uint32_t nbucket = hdr[0];
    uint32_t nchain = hdr[1];
    if (nbucket == 0 || nchain == 0) {
        return false;
    }
    uint64_t entries = 0;
    uint64_t bytes = 0;
    if (!add_u64(2ULL, nbucket, &entries) || !add_u64(entries, nchain, &entries) ||
        !mul_u64(entries, sizeof(uint32_t), &bytes)) {
        return false;
    }
    if (!vaddr_range_in_mapped(mod, hash_vaddr, bytes)) {
        return false;
    }
    mod->sysv_hash = (const uint32_t *)(const void *)vaddr_to_ptr(mod, hash_vaddr);
    mod->sysv_nbucket = nbucket;
    mod->sysv_nchain = nchain;
    if (out_sym_count && nchain > *out_sym_count) {
        *out_sym_count = nchain;
    }
    return true;
}

static bool parse_gnu_hash(corefp_elf_module_t *mod, uint64_t gnu_vaddr, size_t *out_sym_count) {
    if (!vaddr_range_in_mapped(mod, gnu_vaddr, 16)) {
        return false;
    }
    uint32_t hdr[4];
    memcpy(hdr, vaddr_to_ptr(mod, gnu_vaddr), sizeof(hdr));
    uint32_t nbuckets = hdr[0];
    uint32_t symoffset = hdr[1];
    uint32_t bloom_size = hdr[2];
    uint32_t bloom_shift = hdr[3];
    if (nbuckets == 0 || bloom_size == 0 || bloom_shift >= 64) {
        return false;
    }
    uint64_t bloom_bytes = 0;
    uint64_t buckets_bytes = 0;
    uint64_t buckets_off = 0;
    uint64_t chains_off = 0;
    if (!mul_u64(bloom_size, sizeof(uint64_t), &bloom_bytes) ||
        !add_u64(16ULL, bloom_bytes, &buckets_off) ||
        !mul_u64(nbuckets, sizeof(uint32_t), &buckets_bytes) ||
        !add_u64(buckets_off, buckets_bytes, &chains_off)) {
        return false;
    }
    if (!vaddr_range_in_mapped(mod, gnu_vaddr, chains_off)) {
        return false;
    }

    uint64_t chains_vaddr = 0;
    if (!add_u64(gnu_vaddr, chains_off, &chains_vaddr)) {
        return false;
    }
    uint64_t map_end = mod->min_vaddr_aligned + mod->mapped_size;
    if (chains_vaddr > map_end) {
        return false;
    }
    size_t max_chains = (size_t)((map_end - chains_vaddr) / sizeof(uint32_t));

    const uint8_t *base = vaddr_to_ptr(mod, gnu_vaddr);
    const uint64_t *bloom = (const uint64_t *)(const void *)(base + 16);
    const uint32_t *buckets = (const uint32_t *)(const void *)(base + buckets_off);
    const uint32_t *chains = (const uint32_t *)(const void *)(base + chains_off);

    uint32_t max_sym = symoffset;
    for (uint32_t b = 0; b < nbuckets; ++b) {
        uint32_t idx = 0;
        memcpy(&idx, &buckets[b], sizeof(idx));
        if (idx == 0) {
            continue;
        }
        if (idx < symoffset) {
            return false;
        }
        uint32_t cur = idx;
        size_t steps = 0;
        while (true) {
            uint32_t chain_idx = cur - symoffset;
            if (chain_idx >= max_chains || steps >= max_chains) {
                return false;
            }
            if (!vaddr_range_in_mapped(mod, chains_vaddr + (uint64_t)chain_idx * 4ULL, 4)) {
                return false;
            }
            uint32_t entry = 0;
            memcpy(&entry, &chains[chain_idx], sizeof(entry));
            if (cur + 1u > max_sym) {
                max_sym = cur + 1u;
            }
            if ((entry & 1u) != 0) {
                break;
            }
            cur++;
            steps++;
        }
    }

    mod->gnu_hash = (const uint32_t *)(const void *)base;
    mod->gnu_nbuckets = nbuckets;
    mod->gnu_symoffset = symoffset;
    mod->gnu_bloom_size = bloom_size;
    mod->gnu_bloom_shift = bloom_shift;
    mod->gnu_bloom = bloom;
    mod->gnu_buckets = buckets;
    mod->gnu_chains = chains;
    mod->gnu_chains_max = max_chains;
    if (out_sym_count && max_sym > *out_sym_count) {
        *out_sym_count = max_sym;
    }
    return true;
}

static bool apply_rela_table(corefp_elf_module_t *mod,
                             uint64_t table_vaddr,
                             uint64_t table_sz,
                             corefp_elf_resolver_fn resolver,
                             void *resolver_ctx,
                             int *out_err,
                             char *err_buf,
                             size_t err_buf_size) {
    if (table_sz == 0) {
        return true;
    }
    if ((table_sz % sizeof(corefp_elf64_rela_t)) != 0 || !vaddr_range_in_mapped(mod, table_vaddr, table_sz)) {
        *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
        set_err(err_buf, err_buf_size, "relocation table out of bounds");
        return false;
    }
    size_t count = (size_t)(table_sz / sizeof(corefp_elf64_rela_t));
    const uint8_t *p = vaddr_to_ptr(mod, table_vaddr);
    for (size_t i = 0; i < count; ++i) {
        corefp_elf64_rela_t r;
        memcpy(&r, p + i * sizeof(r), sizeof(r));
        uint32_t type = (uint32_t)(r.r_info & 0xffffffffu);
        uint32_t sym_idx = (uint32_t)(r.r_info >> 32);

        if (type == COREFP_R_AARCH64_NONE) {
            continue;
        }
        if (!vaddr_range_in_mapped(mod, r.r_offset, sizeof(uint64_t))) {
            *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
            set_err(err_buf, err_buf_size, "relocation target 0x%llx out of bounds",
                    (unsigned long long)r.r_offset);
            return false;
        }

        uint64_t value = 0;
        if (type == COREFP_R_AARCH64_RELATIVE) {
            value = (uint64_t)mod->load_bias + (uint64_t)r.r_addend;
        } else if (type == COREFP_R_AARCH64_ABS64 || type == COREFP_R_AARCH64_GLOB_DAT ||
                   type == COREFP_R_AARCH64_JUMP_SLOT) {
            uint64_t sym_addr = 0;
            if (sym_idx != 0) {
                if (!mod->symtab || sym_idx >= mod->sym_count) {
                    *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                    set_err(err_buf, err_buf_size, "relocation symbol index %u out of range (%zu)", sym_idx,
                            mod->sym_count);
                    return false;
                }
                corefp_elf64_sym_t sym;
                memcpy(&sym, &mod->symtab[sym_idx], sizeof(sym));
                if (sym.st_shndx != COREFP_SHN_UNDEF) {
                    if (!vaddr_range_in_mapped(mod, sym.st_value, 0)) {
                        *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                        set_err(err_buf, err_buf_size, "defined symbol %u value 0x%llx out of bounds", sym_idx,
                                (unsigned long long)sym.st_value);
                        return false;
                    }
                    sym_addr = mod->load_bias + sym.st_value;
                } else {
                    const char *name = get_symbol_name(mod, sym.st_name);
                    if (!name) {
                        *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                        set_err(err_buf, err_buf_size, "invalid st_name %u in relocation", sym.st_name);
                        return false;
                    }
                    void *resolved = resolver ? resolver(name, resolver_ctx) : NULL;
                    if (resolved) {
                        sym_addr = (uintptr_t)resolved;
                    } else if ((sym.st_info >> 4) == COREFP_STB_WEAK) {
                        sym_addr = 0;
                    } else {
                        *out_err = COREFP_ELF_ERR_UNRESOLVED_SYMBOL;
                        set_err(err_buf, err_buf_size, "unresolved symbol: %s", name);
                        return false;
                    }
                }
            }
            value = sym_addr + (uint64_t)r.r_addend;
        } else {
            *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
            set_err(err_buf, err_buf_size, "unsupported AArch64 relocation type %u", type);
            return false;
        }

        memcpy(vaddr_to_ptr(mod, r.r_offset), &value, sizeof(value));
    }
    return true;
}

static bool apply_relr_table(corefp_elf_module_t *mod,
                             uint64_t relr_vaddr,
                             uint64_t relr_sz,
                             int *out_err,
                             char *err_buf,
                             size_t err_buf_size) {
    if (relr_sz == 0) {
        return true;
    }
    if ((relr_sz % sizeof(uint64_t)) != 0 || !vaddr_range_in_mapped(mod, relr_vaddr, relr_sz)) {
        *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
        set_err(err_buf, err_buf_size, "DT_RELR table out of bounds");
        return false;
    }
    size_t count = (size_t)(relr_sz / sizeof(uint64_t));
    const uint8_t *p = vaddr_to_ptr(mod, relr_vaddr);
    uint64_t where_vaddr = 0;
    bool have_where = false;

    for (size_t i = 0; i < count; ++i) {
        uint64_t entry = 0;
        memcpy(&entry, p + i * sizeof(uint64_t), sizeof(uint64_t));
        if ((entry & 1ULL) == 0) {
            where_vaddr = entry;
            if (!vaddr_range_in_mapped(mod, where_vaddr, sizeof(uint64_t))) {
                *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                set_err(err_buf, err_buf_size, "DT_RELR target 0x%llx out of bounds",
                        (unsigned long long)where_vaddr);
                return false;
            }
            uint64_t cur = 0;
            memcpy(&cur, vaddr_to_ptr(mod, where_vaddr), sizeof(cur));
            cur += mod->load_bias;
            memcpy(vaddr_to_ptr(mod, where_vaddr), &cur, sizeof(cur));
            if (!add_u64(where_vaddr, sizeof(uint64_t), &where_vaddr)) {
                *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                set_err(err_buf, err_buf_size, "DT_RELR address overflow");
                return false;
            }
            have_where = true;
        } else {
            if (!have_where) {
                *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                set_err(err_buf, err_buf_size, "DT_RELR bitmap before base address");
                return false;
            }
            uint64_t bitmap = entry >> 1;
            for (unsigned bit = 0; bit < 63; ++bit) {
                if ((bitmap & (1ULL << bit)) != 0) {
                    uint64_t slot_vaddr = 0;
                    if (!add_u64(where_vaddr, (uint64_t)bit * sizeof(uint64_t), &slot_vaddr) ||
                        !vaddr_range_in_mapped(mod, slot_vaddr, sizeof(uint64_t))) {
                        *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                        set_err(err_buf, err_buf_size, "DT_RELR bitmap target out of bounds");
                        return false;
                    }
                    uint64_t cur = 0;
                    memcpy(&cur, vaddr_to_ptr(mod, slot_vaddr), sizeof(cur));
                    cur += mod->load_bias;
                    memcpy(vaddr_to_ptr(mod, slot_vaddr), &cur, sizeof(cur));
                }
            }
            if (!add_u64(where_vaddr, 63ULL * sizeof(uint64_t), &where_vaddr)) {
                *out_err = COREFP_ELF_ERR_MALFORMED_RELOC;
                set_err(err_buf, err_buf_size, "DT_RELR advance overflow");
                return false;
            }
        }
    }
    return true;
}

static void mark_page_range_prot(uint8_t *page_prot,
                                 size_t num_pages,
                                 uint64_t min_vaddr_aligned,
                                 size_t host_page,
                                 uint64_t start_vaddr,
                                 uint64_t end_vaddr,
                                 uint8_t prot_bits) {
    if (end_vaddr <= start_vaddr || prot_bits == 0) {
        return;
    }
    uint64_t first_page = (start_vaddr - min_vaddr_aligned) / host_page;
    uint64_t last_page = (end_vaddr - 1ULL - min_vaddr_aligned) / host_page;
    for (uint64_t p = first_page; p <= last_page && p < num_pages; ++p) {
        page_prot[p] |= prot_bits;
    }
}

static int apply_final_page_protections(corefp_elf_module_t *mod, char *err_buf, size_t err_buf_size) {
    size_t host_page = mod->host_page_size;
    size_t num_pages = mod->mapped_size / host_page;
    uint8_t *page_prot = (uint8_t *)calloc(num_pages, sizeof(uint8_t));
    if (!page_prot) {
        set_err(err_buf, err_buf_size, "out of memory allocating page protection table");
        return COREFP_ELF_ERR_MMAP_FAILED;
    }

    for (size_t i = 0; i < mod->seg_count; ++i) {
        uint64_t s = mod->segs[i].vaddr;
        uint64_t e = s + mod->segs[i].memsz;
        uint8_t prot = 0;
        if (mod->segs[i].flags & COREFP_PF_R) prot |= PROT_READ;
        if (mod->segs[i].flags & COREFP_PF_W) prot |= PROT_WRITE;
        if (mod->segs[i].flags & COREFP_PF_X) prot |= PROT_EXEC;

        // If PT_GNU_RELRO overlaps a writable segment, bytes inside [relro_start, relro_end)
        // are read-only now that relocations have finished. Splitting the segment against RELRO
        // allows 4 KiB-aligned ELFs whose RX .text shares a 16 KiB Darwin page with RELRO .got
        // to transition cleanly to PROT_READ | PROT_EXEC without violating W^X.
        if (mod->has_relro && (prot & PROT_WRITE) != 0 && s < mod->relro_end && e > mod->relro_start) {
            uint64_t r_start = (s > mod->relro_start) ? s : mod->relro_start;
            uint64_t r_end = (e < mod->relro_end) ? e : mod->relro_end;
            if (s < r_start) {
                mark_page_range_prot(page_prot, num_pages, mod->min_vaddr_aligned, host_page, s, r_start, prot);
            }
            mark_page_range_prot(page_prot, num_pages, mod->min_vaddr_aligned, host_page, r_start, r_end,
                                 (uint8_t)(prot & ~PROT_WRITE));
            if (r_end < e) {
                mark_page_range_prot(page_prot, num_pages, mod->min_vaddr_aligned, host_page, r_end, e, prot);
            }
        } else {
            mark_page_range_prot(page_prot, num_pages, mod->min_vaddr_aligned, host_page, s, e, prot);
        }
    }

    // Flush instruction cache across the whole mapped image before enabling execution.
    sys_icache_invalidate(mod->base, mod->mapped_size);

    size_t p = 0;
    while (p < num_pages) {
        uint8_t cur_prot = page_prot[p];
        size_t run = 1;
        while (p + run < num_pages && page_prot[p + run] == cur_prot) {
            run++;
        }
        int os_prot = (cur_prot == 0) ? PROT_NONE : (int)cur_prot;
        if ((cur_prot & (PROT_WRITE | PROT_EXEC)) == (PROT_WRITE | PROT_EXEC)) {
            free(page_prot);
            set_err(err_buf, err_buf_size,
                    "W^X conflict on 16 KiB host page at vaddr 0x%llx (writable non-RELRO data shares page with RX code)",
                    (unsigned long long)(mod->min_vaddr_aligned + p * host_page));
            return COREFP_ELF_ERR_WX_CONFLICT;
        }
        if (mprotect(mod->base + p * host_page, run * host_page, os_prot) != 0) {
            int saved = errno;
            free(page_prot);
            set_err(err_buf, err_buf_size, "mprotect(prot=0x%x) failed at page %zu: errno=%d", os_prot, p, saved);
            return COREFP_ELF_ERR_MMAP_FAILED;
        }
        p += run;
    }

    free(page_prot);
    return COREFP_ELF_OK;
}

static bool symbol_matches(const corefp_elf_module_t *mod, uint32_t idx, const char *name, void **out_addr) {
    if (idx == 0 || idx >= mod->sym_count) {
        return false;
    }
    corefp_elf64_sym_t sym;
    memcpy(&sym, &mod->symtab[idx], sizeof(sym));
    if (sym.st_shndx == COREFP_SHN_UNDEF) {
        return false;
    }
    const char *sname = get_symbol_name(mod, sym.st_name);
    if (!sname || strcmp(sname, name) != 0) {
        return false;
    }
    if (!vaddr_range_in_mapped(mod, sym.st_value, 0)) {
        return false;
    }
    *out_addr = (void *)(mod->load_bias + sym.st_value);
    return true;
}

void *corefp_elf_lookup_symbol(const corefp_elf_module_t *mod, const char *name) {
    if (!mod || !name || !mod->symtab || !mod->strtab) {
        return NULL;
    }

    if (mod->gnu_hash) {
        uint32_t h = elf_gnu_hash(name);
        uint64_t word = 0;
        memcpy(&word, &mod->gnu_bloom[(h / 64u) % mod->gnu_bloom_size], sizeof(word));
        uint64_t mask = (1ULL << (h & 63u)) | (1ULL << ((h >> mod->gnu_bloom_shift) & 63u));
        if ((word & mask) != mask) {
            return NULL;
        }
        uint32_t idx = 0;
        memcpy(&idx, &mod->gnu_buckets[h % mod->gnu_nbuckets], sizeof(idx));
        if (idx < mod->gnu_symoffset) {
            return NULL;
        }
        size_t steps = 0;
        while (idx < mod->sym_count && steps < mod->sym_count) {
            uint32_t chain_idx = idx - mod->gnu_symoffset;
            if (chain_idx >= mod->gnu_chains_max) {
                return NULL;
            }
            uint32_t entry = 0;
            memcpy(&entry, &mod->gnu_chains[chain_idx], sizeof(entry));
            if (((entry ^ h) & ~1u) == 0) {
                void *addr = NULL;
                if (symbol_matches(mod, idx, name, &addr)) {
                    return addr;
                }
            }
            if ((entry & 1u) != 0) {
                break;
            }
            idx++;
            steps++;
        }
        return NULL;
    }

    if (mod->sysv_hash) {
        uint32_t h = elf_sysv_hash(name);
        const uint32_t *buckets = mod->sysv_hash + 2;
        const uint32_t *chains = buckets + mod->sysv_nbucket;
        uint32_t idx = 0;
        memcpy(&idx, &buckets[h % mod->sysv_nbucket], sizeof(idx));
        size_t steps = 0;
        while (idx != 0 && idx < mod->sysv_nchain && steps < mod->sysv_nchain) {
            void *addr = NULL;
            if (symbol_matches(mod, idx, name, &addr)) {
                return addr;
            }
            uint32_t next = 0;
            memcpy(&next, &chains[idx], sizeof(next));
            idx = next;
            steps++;
        }
        return NULL;
    }

    // Fallback linear scan if sym_count is bounded without a hash table.
    for (size_t i = 1; i < mod->sym_count; ++i) {
        void *addr = NULL;
        if (symbol_matches(mod, (uint32_t)i, name, &addr)) {
            return addr;
        }
    }
    return NULL;
}

int corefp_elf_load_from_memory(const uint8_t *data,
                                size_t size,
                                corefp_elf_resolver_fn resolver,
                                void *resolver_ctx,
                                corefp_elf_module_t **out_mod,
                                char *err_buf,
                                size_t err_buf_size) {
    if (!data || !out_mod) {
        set_err(err_buf, err_buf_size, "invalid arguments");
        return COREFP_ELF_ERR_INVALID_ARG;
    }
    *out_mod = NULL;
    if (err_buf && err_buf_size > 0) {
        err_buf[0] = '\0';
    }

    if (size < sizeof(corefp_elf64_ehdr_t) || size > COREFP_ELF_MAX_FILE_SIZE) {
        set_err(err_buf, err_buf_size, "ELF size %zu invalid", size);
        return COREFP_ELF_ERR_NOT_ELF;
    }

    corefp_elf64_ehdr_t ehdr;
    memcpy(&ehdr, data, sizeof(ehdr));
    if (ehdr.e_ident[0] != COREFP_ELFMAG0 || ehdr.e_ident[1] != COREFP_ELFMAG1 ||
        ehdr.e_ident[2] != COREFP_ELFMAG2 || ehdr.e_ident[3] != COREFP_ELFMAG3) {
        set_err(err_buf, err_buf_size, "bad ELF magic");
        return COREFP_ELF_ERR_NOT_ELF;
    }
    if (ehdr.e_ident[4] != COREFP_ELFCLASS64 || ehdr.e_ident[5] != COREFP_ELFDATA2LSB ||
        ehdr.e_ident[6] != COREFP_EV_CURRENT || ehdr.e_version != COREFP_EV_CURRENT ||
        ehdr.e_type != COREFP_ET_DYN || ehdr.e_machine != COREFP_EM_AARCH64) {
        set_err(err_buf, err_buf_size, "unsupported ELF ABI (class=%u data=%u type=%u machine=%u)", ehdr.e_ident[4],
                ehdr.e_ident[5], ehdr.e_type, ehdr.e_machine);
        return COREFP_ELF_ERR_UNSUPPORTED_ABI;
    }
    if (ehdr.e_ehsize != sizeof(corefp_elf64_ehdr_t) || ehdr.e_phentsize != sizeof(corefp_elf64_phdr_t) ||
        ehdr.e_phnum == 0 || ehdr.e_phnum > COREFP_ELF_MAX_PHNUM) {
        set_err(err_buf, err_buf_size, "malformed ELF header/phdr table");
        return COREFP_ELF_ERR_MALFORMED_PHDR;
    }
    uint64_t phdr_bytes = 0;
    uint64_t phdr_end = 0;
    if (!mul_u64(ehdr.e_phnum, ehdr.e_phentsize, &phdr_bytes) || !add_u64(ehdr.e_phoff, phdr_bytes, &phdr_end) ||
        phdr_end > size) {
        set_err(err_buf, err_buf_size, "program header table exceeds file size");
        return COREFP_ELF_ERR_MALFORMED_PHDR;
    }

    long ps = sysconf(_SC_PAGESIZE);
    if (ps <= 0 || !is_power_of_two((uint64_t)ps)) {
        set_err(err_buf, err_buf_size, "invalid host page size");
        return COREFP_ELF_ERR_MMAP_FAILED;
    }
    size_t host_page = (size_t)ps;

    corefp_elf_module_t *mod = (corefp_elf_module_t *)calloc(1, sizeof(*mod));
    if (!mod) {
        set_err(err_buf, err_buf_size, "out of memory");
        return COREFP_ELF_ERR_MMAP_FAILED;
    }
    mod->host_page_size = host_page;

    bool have_load = false;
    uint64_t min_vaddr = UINT64_MAX;
    uint64_t max_vaddr = 0;
    bool have_dynamic = false;
    corefp_elf64_phdr_t dyn_phdr;
    memset(&dyn_phdr, 0, sizeof(dyn_phdr));

    for (uint16_t i = 0; i < ehdr.e_phnum; ++i) {
        corefp_elf64_phdr_t ph;
        memcpy(&ph, data + ehdr.e_phoff + (size_t)i * sizeof(ph), sizeof(ph));
        if (ph.p_type == COREFP_PT_LOAD) {
            if (ph.p_memsz == 0) {
                continue;
            }
            if (mod->seg_count >= COREFP_ELF_MAX_LOAD_SEGS) {
                free(mod);
                set_err(err_buf, err_buf_size, "too many PT_LOAD segments");
                return COREFP_ELF_ERR_MALFORMED_PHDR;
            }
            if (ph.p_filesz > ph.p_memsz) {
                free(mod);
                set_err(err_buf, err_buf_size, "PT_LOAD[%u] p_filesz > p_memsz", i);
                return COREFP_ELF_ERR_MALFORMED_PHDR;
            }
            uint64_t file_end = 0;
            uint64_t mem_end = 0;
            if (!add_u64(ph.p_offset, ph.p_filesz, &file_end) || file_end > size ||
                !add_u64(ph.p_vaddr, ph.p_memsz, &mem_end)) {
                free(mod);
                set_err(err_buf, err_buf_size, "PT_LOAD[%u] offset/size overflow or exceeds file", i);
                return COREFP_ELF_ERR_MALFORMED_PHDR;
            }
            if (ph.p_align != 0 && !is_power_of_two(ph.p_align)) {
                free(mod);
                set_err(err_buf, err_buf_size, "PT_LOAD[%u] non-power-of-two p_align", i);
                return COREFP_ELF_ERR_MALFORMED_PHDR;
            }
            if (ph.p_align >= 4096u && ((ph.p_offset & 0xfffULL) != (ph.p_vaddr & 0xfffULL))) {
                free(mod);
                set_err(err_buf, err_buf_size, "PT_LOAD[%u] offset/vaddr not congruent mod 4 KiB", i);
                return COREFP_ELF_ERR_MALFORMED_PHDR;
            }
            mod->segs[mod->seg_count].vaddr = ph.p_vaddr;
            mod->segs[mod->seg_count].memsz = ph.p_memsz;
            mod->segs[mod->seg_count].flags = ph.p_flags;
            mod->seg_count++;
            if (ph.p_vaddr < min_vaddr) min_vaddr = ph.p_vaddr;
            if (mem_end > max_vaddr) max_vaddr = mem_end;
            have_load = true;
        } else if (ph.p_type == COREFP_PT_DYNAMIC) {
            if (have_dynamic) {
                free(mod);
                set_err(err_buf, err_buf_size, "duplicate PT_DYNAMIC");
                return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
            }
            have_dynamic = true;
            dyn_phdr = ph;
        } else if (ph.p_type == COREFP_PT_GNU_RELRO) {
            uint64_t r_end = 0;
            if (ph.p_memsz > 0) {
                if (!add_u64(ph.p_vaddr, ph.p_memsz, &r_end)) {
                    free(mod);
                    set_err(err_buf, err_buf_size, "PT_GNU_RELRO overflow");
                    return COREFP_ELF_ERR_MALFORMED_PHDR;
                }
                mod->has_relro = true;
                mod->relro_start = ph.p_vaddr;
                mod->relro_end = r_end;
            }
        }
    }

    if (!have_load || max_vaddr <= min_vaddr) {
        free(mod);
        set_err(err_buf, err_buf_size, "no loadable PT_LOAD segments");
        return COREFP_ELF_ERR_MALFORMED_PHDR;
    }

    uint64_t min_aligned = min_vaddr & ~((uint64_t)host_page - 1ULL);
    uint64_t max_aligned = 0;
    if (!add_u64(max_vaddr, (uint64_t)host_page - 1ULL, &max_aligned)) {
        free(mod);
        set_err(err_buf, err_buf_size, "virtual span alignment overflow");
        return COREFP_ELF_ERR_MALFORMED_PHDR;
    }
    max_aligned &= ~((uint64_t)host_page - 1ULL);
    uint64_t span = max_aligned - min_aligned;
    if (span == 0 || span > COREFP_ELF_MAX_SPAN_SIZE) {
        free(mod);
        set_err(err_buf, err_buf_size, "virtual span 0x%llx exceeds limit", (unsigned long long)span);
        return COREFP_ELF_ERR_MALFORMED_PHDR;
    }

    // Use MAP_JIT so XNU sets entry->used_for_jit (cs_bypass on instruction fetch)
    // when unixnu-corefp-helper runs as a trustcache platform binary with
    // com.apple.security.cs.allow-jit; fall back to plain MAP_ANON only for
    // unentitled host test binaries that reject MAP_JIT with EPERM/EINVAL.
    bool used_map_jit = false;
#ifdef MAP_JIT
    void *mapped = mmap(NULL, (size_t)span, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON | MAP_JIT, -1, 0);
    if (mapped != MAP_FAILED) {
        used_map_jit = true;
    } else if (errno == EINVAL || errno == EPERM) {
        mapped = mmap(NULL, (size_t)span, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    }
#else
    void *mapped = mmap(NULL, (size_t)span, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
#endif
    if (mapped == MAP_FAILED) {
        int saved = errno;
        free(mod);
        set_err(err_buf, err_buf_size, "mmap(%llu) failed: errno=%d", (unsigned long long)span, saved);
        return COREFP_ELF_ERR_MMAP_FAILED;
    }

    mod->base = (uint8_t *)mapped;
    mod->mapped_size = (size_t)span;
    mod->min_vaddr_aligned = min_aligned;
    mod->min_vaddr = min_vaddr;
    mod->max_vaddr = max_vaddr;
    mod->load_bias = (uintptr_t)mod->base - (uintptr_t)min_aligned;

    // Copy file-backed segment data and explicitly zero .bss tail.
    // On 16 KiB Darwin hosts with APRR / MAP_JIT W^X enforcement, temporarily
    // allow writes to MAP_JIT pages while copying segments, then re-protect.
#if defined(__APPLE__) && defined(MAP_JIT)
    const bool jit_wx = used_map_jit && (pthread_jit_write_protect_supported_np() != 0);
    if (jit_wx) {
        pthread_jit_write_protect_np(0);
    }
#else
    (void)used_map_jit;
#endif
    for (uint16_t i = 0; i < ehdr.e_phnum; ++i) {
        corefp_elf64_phdr_t ph;
        memcpy(&ph, data + ehdr.e_phoff + (size_t)i * sizeof(ph), sizeof(ph));
        if (ph.p_type != COREFP_PT_LOAD || ph.p_memsz == 0) {
            continue;
        }
        uint8_t *dst = vaddr_to_ptr(mod, ph.p_vaddr);
        if (ph.p_filesz > 0) {
            memcpy(dst, data + ph.p_offset, (size_t)ph.p_filesz);
        }
        if (ph.p_memsz > ph.p_filesz) {
            memset(dst + ph.p_filesz, 0, (size_t)(ph.p_memsz - ph.p_filesz));
        }
    }
#if defined(__APPLE__) && defined(MAP_JIT)
    if (jit_wx) {
        pthread_jit_write_protect_np(1);
    }
#endif

    // Parse PT_DYNAMIC if present.
    uint64_t dt_symtab = 0, dt_strtab = 0, dt_strsz = 0, dt_syment = 0;
    uint64_t dt_hash = 0, dt_gnu_hash = 0;
    uint64_t dt_rela = 0, dt_relasz = 0, dt_relaent = 0;
    uint64_t dt_jmprel = 0, dt_pltrelsz = 0, dt_pltrel = 0;
    uint64_t dt_relr = 0, dt_relrsz = 0, dt_relrent = 0;
    uint64_t dt_init = 0, dt_fini = 0;
    uint64_t dt_init_array = 0, dt_init_arraysz = 0;
    uint64_t dt_fini_array = 0, dt_fini_arraysz = 0;
    bool have_symtab = false, have_strtab = false, have_hash = false, have_gnu_hash = false;

    if (have_dynamic) {
        if (dyn_phdr.p_memsz == 0 || (dyn_phdr.p_memsz % sizeof(corefp_elf64_dyn_t)) != 0 ||
            !vaddr_range_in_mapped(mod, dyn_phdr.p_vaddr, dyn_phdr.p_memsz)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "PT_DYNAMIC out of bounds");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        size_t max_dyn = (size_t)(dyn_phdr.p_memsz / sizeof(corefp_elf64_dyn_t));
        if (max_dyn > COREFP_ELF_MAX_DYN_ENTRIES) {
            max_dyn = COREFP_ELF_MAX_DYN_ENTRIES;
        }
        const uint8_t *dp = vaddr_to_ptr(mod, dyn_phdr.p_vaddr);
        bool saw_null = false;
        for (size_t i = 0; i < max_dyn; ++i) {
            corefp_elf64_dyn_t d;
            memcpy(&d, dp + i * sizeof(d), sizeof(d));
            if (d.d_tag == COREFP_DT_NULL) {
                saw_null = true;
                break;
            }
            switch (d.d_tag) {
                case COREFP_DT_SYMTAB: dt_symtab = d.d_val; have_symtab = true; break;
                case COREFP_DT_STRTAB: dt_strtab = d.d_val; have_strtab = true; break;
                case COREFP_DT_STRSZ: dt_strsz = d.d_val; break;
                case COREFP_DT_SYMENT: dt_syment = d.d_val; break;
                case COREFP_DT_HASH: dt_hash = d.d_val; have_hash = true; break;
                case COREFP_DT_GNU_HASH: dt_gnu_hash = d.d_val; have_gnu_hash = true; break;
                case COREFP_DT_RELA: dt_rela = d.d_val; break;
                case COREFP_DT_RELASZ: dt_relasz = d.d_val; break;
                case COREFP_DT_RELAENT: dt_relaent = d.d_val; break;
                case COREFP_DT_JMPREL: dt_jmprel = d.d_val; break;
                case COREFP_DT_PLTRELSZ: dt_pltrelsz = d.d_val; break;
                case COREFP_DT_PLTREL: dt_pltrel = d.d_val; break;
                case COREFP_DT_RELR: dt_relr = d.d_val; break;
                case COREFP_DT_RELRSZ: dt_relrsz = d.d_val; break;
                case COREFP_DT_RELRENT: dt_relrent = d.d_val; break;
                case COREFP_DT_INIT: dt_init = d.d_val; break;
                case COREFP_DT_FINI: dt_fini = d.d_val; break;
                case COREFP_DT_INIT_ARRAY: dt_init_array = d.d_val; break;
                case COREFP_DT_INIT_ARRAYSZ: dt_init_arraysz = d.d_val; break;
                case COREFP_DT_FINI_ARRAY: dt_fini_array = d.d_val; break;
                case COREFP_DT_FINI_ARRAYSZ: dt_fini_arraysz = d.d_val; break;
                default: break;
            }
        }
        if (!saw_null) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "PT_DYNAMIC missing DT_NULL terminator");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
    }

    if (have_strtab) {
        if (dt_strsz == 0 || !vaddr_range_in_mapped(mod, dt_strtab, dt_strsz)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_STRTAB/DT_STRSZ out of bounds");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->strtab = (const char *)vaddr_to_ptr(mod, dt_strtab);
        mod->strsz = (size_t)dt_strsz;
    }

    size_t sym_count = 0;
    if (have_hash) {
        if (!parse_sysv_hash(mod, dt_hash, &sym_count)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "malformed DT_HASH table");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
    }
    if (have_gnu_hash) {
        if (!parse_gnu_hash(mod, dt_gnu_hash, &sym_count)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "malformed DT_GNU_HASH table");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
    }
    if (have_symtab) {
        if (dt_syment != 0 && dt_syment != sizeof(corefp_elf64_sym_t)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "unsupported DT_SYMENT %llu", (unsigned long long)dt_syment);
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        if (sym_count == 0 && have_strtab && dt_strtab > dt_symtab) {
            sym_count = (size_t)((dt_strtab - dt_symtab) / sizeof(corefp_elf64_sym_t));
        }
        uint64_t sym_bytes = 0;
        if (!mul_u64(sym_count, sizeof(corefp_elf64_sym_t), &sym_bytes) ||
            !vaddr_range_in_mapped(mod, dt_symtab, sym_bytes)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_SYMTAB exceeds mapped image");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->symtab = (const corefp_elf64_sym_t *)(const void *)vaddr_to_ptr(mod, dt_symtab);
        mod->sym_count = sym_count;
    }

    if (dt_relasz > 0 && dt_relaent != 0 && dt_relaent != sizeof(corefp_elf64_rela_t)) {
        munmap(mod->base, mod->mapped_size);
        free(mod);
        set_err(err_buf, err_buf_size, "unsupported DT_RELAENT %llu", (unsigned long long)dt_relaent);
        return COREFP_ELF_ERR_MALFORMED_RELOC;
    }
    if (dt_pltrelsz > 0 && dt_pltrel != 0 && dt_pltrel != COREFP_DT_RELA) {
        munmap(mod->base, mod->mapped_size);
        free(mod);
        set_err(err_buf, err_buf_size, "unsupported DT_PLTREL %llu (expected DT_RELA)",
                (unsigned long long)dt_pltrel);
        return COREFP_ELF_ERR_MALFORMED_RELOC;
    }
    if (dt_relrsz > 0 && dt_relrent != 0 && dt_relrent != sizeof(uint64_t)) {
        munmap(mod->base, mod->mapped_size);
        free(mod);
        set_err(err_buf, err_buf_size, "unsupported DT_RELRENT %llu", (unsigned long long)dt_relrent);
        return COREFP_ELF_ERR_MALFORMED_RELOC;
    }

    int rel_err = COREFP_ELF_OK;
#if defined(__APPLE__) && defined(MAP_JIT)
    if (jit_wx) {
        pthread_jit_write_protect_np(0);
    }
#endif
    bool rel_ok = apply_relr_table(mod, dt_relr, dt_relrsz, &rel_err, err_buf, err_buf_size) &&
                  apply_rela_table(mod, dt_rela, dt_relasz, resolver, resolver_ctx, &rel_err, err_buf, err_buf_size) &&
                  apply_rela_table(mod, dt_jmprel, dt_pltrelsz, resolver, resolver_ctx, &rel_err, err_buf, err_buf_size);
#if defined(__APPLE__) && defined(MAP_JIT)
    if (jit_wx) {
        pthread_jit_write_protect_np(1);
    }
#endif
    if (!rel_ok) {
        munmap(mod->base, mod->mapped_size);
        free(mod);
        return rel_err;
    }

    // Validate DT_INIT / DT_FINI / DT_INIT_ARRAY / DT_FINI_ARRAY before executing anything.
    if (dt_init != 0) {
        if (!vaddr_is_executable(mod, dt_init)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_INIT 0x%llx not in executable segment", (unsigned long long)dt_init);
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->init_vaddr = dt_init;
    }
    if (dt_fini != 0) {
        if (!vaddr_is_executable(mod, dt_fini)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_FINI 0x%llx not in executable segment", (unsigned long long)dt_fini);
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->fini_vaddr = dt_fini;
    }
    if (dt_init_arraysz > 0) {
        if ((dt_init_arraysz % sizeof(uint64_t)) != 0 ||
            !vaddr_range_in_mapped(mod, dt_init_array, dt_init_arraysz)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_INIT_ARRAY out of bounds");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->init_array_vaddr = dt_init_array;
        mod->init_array_count = (size_t)(dt_init_arraysz / sizeof(uint64_t));
    }
    if (dt_fini_arraysz > 0) {
        if ((dt_fini_arraysz % sizeof(uint64_t)) != 0 ||
            !vaddr_range_in_mapped(mod, dt_fini_array, dt_fini_arraysz)) {
            munmap(mod->base, mod->mapped_size);
            free(mod);
            set_err(err_buf, err_buf_size, "DT_FINI_ARRAY out of bounds");
            return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
        }
        mod->fini_array_vaddr = dt_fini_array;
        mod->fini_array_count = (size_t)(dt_fini_arraysz / sizeof(uint64_t));
    }

    int prot_rc = apply_final_page_protections(mod, err_buf, err_buf_size);
    if (prot_rc != COREFP_ELF_OK) {
        munmap(mod->base, mod->mapped_size);
        free(mod);
        return prot_rc;
    }

    // Pre-validate all DT_INIT_ARRAY entries before executing DT_INIT or any constructor.
    if (mod->init_array_count > 0) {
        const uint8_t *arr = vaddr_to_ptr(mod, mod->init_array_vaddr);
        for (size_t i = 0; i < mod->init_array_count; ++i) {
            uint64_t fn_ptr = 0;
            memcpy(&fn_ptr, arr + i * sizeof(uint64_t), sizeof(fn_ptr));
            if (fn_ptr == 0 || fn_ptr == UINT64_MAX) {
                continue;
            }
            if (fn_ptr < (uint64_t)(uintptr_t)mod->base ||
                fn_ptr >= (uint64_t)(uintptr_t)mod->base + mod->mapped_size ||
                !vaddr_is_executable(mod, (fn_ptr - (uint64_t)(uintptr_t)mod->base) + mod->min_vaddr_aligned)) {
                munmap(mod->base, mod->mapped_size);
                free(mod);
                set_err(err_buf, err_buf_size, "DT_INIT_ARRAY[%zu] points outside executable segments", i);
                return COREFP_ELF_ERR_MALFORMED_DYNAMIC;
            }
        }
    }

    // Run DT_INIT and DT_INIT_ARRAY through the Darwin x18-preserving trampoline.
    if (mod->init_vaddr != 0) {
        (void)corefp_x18_call0((void *)(mod->load_bias + mod->init_vaddr));
    }
    if (mod->init_array_count > 0) {
        const uint8_t *arr = vaddr_to_ptr(mod, mod->init_array_vaddr);
        for (size_t i = 0; i < mod->init_array_count; ++i) {
            uint64_t fn_ptr = 0;
            memcpy(&fn_ptr, arr + i * sizeof(uint64_t), sizeof(fn_ptr));
            if (fn_ptr == 0 || fn_ptr == UINT64_MAX) {
                continue;
            }
            (void)corefp_x18_call0((void *)(uintptr_t)fn_ptr);
        }
    }

    *out_mod = mod;
    return COREFP_ELF_OK;
}

int corefp_elf_load_from_file(const char *path,
                              corefp_elf_resolver_fn resolver,
                              void *resolver_ctx,
                              corefp_elf_module_t **out_mod,
                              char *err_buf,
                              size_t err_buf_size) {
    if (!path || !out_mod) {
        set_err(err_buf, err_buf_size, "invalid arguments");
        return COREFP_ELF_ERR_INVALID_ARG;
    }
    int fd = open(path, O_RDONLY);
    if (fd < 0) {
        int saved = errno;
        set_err(err_buf, err_buf_size, "open(%s) failed: errno=%d", path, saved);
        return COREFP_ELF_ERR_IO;
    }
    struct stat st;
    if (fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0 ||
        (uint64_t)st.st_size > COREFP_ELF_MAX_FILE_SIZE) {
        close(fd);
        set_err(err_buf, err_buf_size, "invalid ELF file size or type");
        return COREFP_ELF_ERR_IO;
    }
    size_t sz = (size_t)st.st_size;
    uint8_t *buf = (uint8_t *)malloc(sz);
    if (!buf) {
        close(fd);
        set_err(err_buf, err_buf_size, "out of memory reading ELF");
        return COREFP_ELF_ERR_IO;
    }
    size_t off = 0;
    while (off < sz) {
        ssize_t n = read(fd, buf + off, sz - off);
        if (n < 0) {
            if (errno == EINTR) continue;
            free(buf);
            close(fd);
            set_err(err_buf, err_buf_size, "read failed: errno=%d", errno);
            return COREFP_ELF_ERR_IO;
        }
        if (n == 0) {
            free(buf);
            close(fd);
            set_err(err_buf, err_buf_size, "unexpected EOF reading ELF");
            return COREFP_ELF_ERR_IO;
        }
        off += (size_t)n;
    }
    close(fd);

    int rc = corefp_elf_load_from_memory(buf, sz, resolver, resolver_ctx, out_mod, err_buf, err_buf_size);
    free(buf);
    return rc;
}

void corefp_elf_unload(corefp_elf_module_t *mod) {
    if (!mod) {
        return;
    }
    if (mod->fini_array_count > 0) {
        const uint8_t *arr = vaddr_to_ptr(mod, mod->fini_array_vaddr);
        for (size_t idx = mod->fini_array_count; idx > 0; --idx) {
            uint64_t fn_ptr = 0;
            memcpy(&fn_ptr, arr + (idx - 1) * sizeof(uint64_t), sizeof(fn_ptr));
            if (fn_ptr == 0 || fn_ptr == UINT64_MAX) {
                continue;
            }
            if (fn_ptr >= (uint64_t)(uintptr_t)mod->base &&
                fn_ptr < (uint64_t)(uintptr_t)mod->base + mod->mapped_size &&
                vaddr_is_executable(mod, (fn_ptr - (uint64_t)(uintptr_t)mod->base) + mod->min_vaddr_aligned)) {
                (void)corefp_x18_call0((void *)(uintptr_t)fn_ptr);
            }
        }
    }
    if (mod->fini_vaddr != 0 && vaddr_is_executable(mod, mod->fini_vaddr)) {
        (void)corefp_x18_call0((void *)(mod->load_bias + mod->fini_vaddr));
    }
    if (mod->base && mod->mapped_size > 0) {
        munmap(mod->base, mod->mapped_size);
    }
    free(mod);
}

uintptr_t corefp_elf_module_load_bias(const corefp_elf_module_t *mod) {
    return mod ? mod->load_bias : 0;
}

size_t corefp_elf_module_mapped_size(const corefp_elf_module_t *mod) {
    return mod ? mod->mapped_size : 0;
}

const char *corefp_elf_error_string(int err) {
    switch (err) {
        case COREFP_ELF_OK: return "ok";
        case COREFP_ELF_ERR_INVALID_ARG: return "invalid_arg";
        case COREFP_ELF_ERR_IO: return "io_error";
        case COREFP_ELF_ERR_NOT_ELF: return "not_elf";
        case COREFP_ELF_ERR_UNSUPPORTED_ABI: return "unsupported_abi";
        case COREFP_ELF_ERR_MALFORMED_PHDR: return "malformed_phdr";
        case COREFP_ELF_ERR_MALFORMED_DYNAMIC: return "malformed_dynamic";
        case COREFP_ELF_ERR_MALFORMED_RELOC: return "malformed_reloc";
        case COREFP_ELF_ERR_UNRESOLVED_SYMBOL: return "unresolved_symbol";
        case COREFP_ELF_ERR_MMAP_FAILED: return "mmap_failed";
        case COREFP_ELF_ERR_WX_CONFLICT: return "wx_conflict";
        default: return "unknown_error";
    }
}
