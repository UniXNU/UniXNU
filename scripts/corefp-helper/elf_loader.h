// SPDX-License-Identifier: BSD-2-Clause-Patent
// Self-contained AArch64 ELF64 shared-object loader for pure-arm64 Darwin hosts.

#ifndef UNIXNU_COREFP_ELF_LOADER_H
#define UNIXNU_COREFP_ELF_LOADER_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Standard ELF64 constants (public System V / AArch64 ELF ABI; macOS SDK has no <elf.h>).
#define COREFP_EI_NIDENT 16u
#define COREFP_ELFMAG0 0x7fu
#define COREFP_ELFMAG1 'E'
#define COREFP_ELFMAG2 'L'
#define COREFP_ELFMAG3 'F'

#define COREFP_ELFCLASS64 2u
#define COREFP_ELFDATA2LSB 1u
#define COREFP_EV_CURRENT 1u
#define COREFP_ET_DYN 3u
#define COREFP_EM_AARCH64 183u

#define COREFP_PT_NULL 0u
#define COREFP_PT_LOAD 1u
#define COREFP_PT_DYNAMIC 2u
#define COREFP_PT_GNU_RELRO 0x6474e552u

#define COREFP_PF_X 0x1u
#define COREFP_PF_W 0x2u
#define COREFP_PF_R 0x4u

#define COREFP_DT_NULL 0
#define COREFP_DT_PLTRELSZ 2
#define COREFP_DT_HASH 4
#define COREFP_DT_STRTAB 5
#define COREFP_DT_SYMTAB 6
#define COREFP_DT_RELA 7
#define COREFP_DT_RELASZ 8
#define COREFP_DT_RELAENT 9
#define COREFP_DT_STRSZ 10
#define COREFP_DT_SYMENT 11
#define COREFP_DT_INIT 12
#define COREFP_DT_FINI 13
#define COREFP_DT_PLTREL 20
#define COREFP_DT_JMPREL 23
#define COREFP_DT_INIT_ARRAY 25
#define COREFP_DT_FINI_ARRAY 26
#define COREFP_DT_INIT_ARRAYSZ 27
#define COREFP_DT_FINI_ARRAYSZ 28
#define COREFP_DT_RELRSZ 35
#define COREFP_DT_RELR 36
#define COREFP_DT_RELRENT 37
#define COREFP_DT_GNU_HASH 0x6ffffef5

#define COREFP_SHN_UNDEF 0u
#define COREFP_STB_LOCAL 0u
#define COREFP_STB_GLOBAL 1u
#define COREFP_STB_WEAK 2u

#define COREFP_R_AARCH64_NONE 0u
#define COREFP_R_AARCH64_ABS64 257u
#define COREFP_R_AARCH64_GLOB_DAT 1025u
#define COREFP_R_AARCH64_JUMP_SLOT 1026u
#define COREFP_R_AARCH64_RELATIVE 1027u

typedef struct {
    uint8_t e_ident[COREFP_EI_NIDENT];
    uint16_t e_type;
    uint16_t e_machine;
    uint32_t e_version;
    uint64_t e_entry;
    uint64_t e_phoff;
    uint64_t e_shoff;
    uint32_t e_flags;
    uint16_t e_ehsize;
    uint16_t e_phentsize;
    uint16_t e_phnum;
    uint16_t e_shentsize;
    uint16_t e_shnum;
    uint16_t e_shstrndx;
} corefp_elf64_ehdr_t;

typedef struct {
    uint32_t p_type;
    uint32_t p_flags;
    uint64_t p_offset;
    uint64_t p_vaddr;
    uint64_t p_paddr;
    uint64_t p_filesz;
    uint64_t p_memsz;
    uint64_t p_align;
} corefp_elf64_phdr_t;

typedef struct {
    int64_t d_tag;
    uint64_t d_val;
} corefp_elf64_dyn_t;

typedef struct {
    uint32_t st_name;
    uint8_t st_info;
    uint8_t st_other;
    uint16_t st_shndx;
    uint64_t st_value;
    uint64_t st_size;
} corefp_elf64_sym_t;

typedef struct {
    uint64_t r_offset;
    uint64_t r_info;
    int64_t r_addend;
} corefp_elf64_rela_t;

_Static_assert(sizeof(corefp_elf64_ehdr_t) == 64, "Elf64_Ehdr must be 64 bytes");
_Static_assert(sizeof(corefp_elf64_phdr_t) == 56, "Elf64_Phdr must be 56 bytes");
_Static_assert(sizeof(corefp_elf64_dyn_t) == 16, "Elf64_Dyn must be 16 bytes");
_Static_assert(sizeof(corefp_elf64_sym_t) == 24, "Elf64_Sym must be 24 bytes");
_Static_assert(sizeof(corefp_elf64_rela_t) == 24, "Elf64_Rela must be 24 bytes");

typedef enum corefp_elf_error {
    COREFP_ELF_OK = 0,
    COREFP_ELF_ERR_INVALID_ARG = -1,
    COREFP_ELF_ERR_IO = -2,
    COREFP_ELF_ERR_NOT_ELF = -3,
    COREFP_ELF_ERR_UNSUPPORTED_ABI = -4,
    COREFP_ELF_ERR_MALFORMED_PHDR = -5,
    COREFP_ELF_ERR_MALFORMED_DYNAMIC = -6,
    COREFP_ELF_ERR_MALFORMED_RELOC = -7,
    COREFP_ELF_ERR_UNRESOLVED_SYMBOL = -8,
    COREFP_ELF_ERR_MMAP_FAILED = -9,
    COREFP_ELF_ERR_WX_CONFLICT = -10,
} corefp_elf_error_t;

typedef void *(*corefp_elf_resolver_fn)(const char *symbol_name, void *user_ctx);

typedef struct corefp_elf_module corefp_elf_module_t;

int corefp_elf_load_from_memory(const uint8_t *data,
                                size_t size,
                                corefp_elf_resolver_fn resolver,
                                void *resolver_ctx,
                                corefp_elf_module_t **out_mod,
                                char *err_buf,
                                size_t err_buf_size);

int corefp_elf_load_from_file(const char *path,
                              corefp_elf_resolver_fn resolver,
                              void *resolver_ctx,
                              corefp_elf_module_t **out_mod,
                              char *err_buf,
                              size_t err_buf_size);

void *corefp_elf_lookup_symbol(const corefp_elf_module_t *mod, const char *name);
void corefp_elf_unload(corefp_elf_module_t *mod);

uintptr_t corefp_elf_module_load_bias(const corefp_elf_module_t *mod);
size_t corefp_elf_module_mapped_size(const corefp_elf_module_t *mod);
const char *corefp_elf_error_string(int err);

#ifdef __cplusplus
}
#endif

#endif  // UNIXNU_COREFP_ELF_LOADER_H
