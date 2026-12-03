#ifndef AIL_H
#define AIL_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/ail/ subsystem: the
 * sound library's support module DLLLOAD.C (vendor header DLL.H, "386FX file
 * & DLL loader functions/equates"). The module is vendor code that the vendor
 * ships as C source, so it is compiled here instead of being linked from
 * ailv3.lib; its functions, globals and parameters keep the vendor's names.
 * The rest of the library is declared in ailv3.h. */

/* DPMI (INT 31h) function numbers, written into AX before int386(INT_DPMI, ...)
 * by the memory functions of src/ail/dllload.c. */
enum dpmi_function {
    DPMI_ALLOC_DOS_MEMORY     = 0x0100, /* allocate a DOS memory block: BX = paragraphs; returns AX = real-mode segment, DX = selector */
    DPMI_FREE_DOS_MEMORY      = 0x0101, /* free a DOS memory block: DX = selector */
    DPMI_LOCK_LINEAR_REGION   = 0x0600, /* lock a linear region: BX:CX = linear address, SI:DI = size in bytes */
    DPMI_UNLOCK_LINEAR_REGION = 0x0601  /* unlock a linear region: same registers as DPMI_LOCK_LINEAR_REGION */
};

/* Value of FILE_error: why the last FILE_size, FILE_read, FILE_write or
 * FILE_append failed. */
enum file_error {
    FILE_NO_ERROR        = 0, /* the last call succeeded */
    FILE_IO_ERROR        = 1, /* never stored by this module */
    FILE_OUT_OF_MEMORY   = 2, /* FILE_read could not allocate the buffer */
    FILE_NOT_FOUND       = 3, /* the file could not be opened for reading or appending */
    FILE_CANT_WRITE_FILE = 4, /* the file could not be created, or write() failed */
    FILE_CANT_READ_FILE  = 5, /* the length could not be read, or read() returned short */
    FILE_DISK_FULL       = 6  /* write() wrote fewer bytes than asked */
};

/* The flags argument of DLL_size and DLL_load. */
enum dll_flags {
    DLLSRC_FILE  = 0, /* source is a file name string */
    DLLSRC_MEM   = 1, /* source points to the module image in memory */
    DLLMEM_USER  = 2, /* dll points to an output block the caller allocated */
    DLLMEM_ALLOC = 4  /* dll is ignored; the output block is allocated with MEM_alloc and returned */
};

/* Bits of the source-type byte of an LX fixup record. */
enum lx_fixup_source {
    BIT32_OFFSET  = 0x07, /* 32-bit offset fixup; DLL_load refuses a record with none of these three bits set */
    SRC_LIST_FLAG = 0x20  /* the record carries a list of source offsets (not supported) */
};

/* Bits of the target-flags byte of an LX fixup record. */
enum lx_fixup_flags {
    ADDITIVE_FIXUP = 0x04, /* an additive value follows */
    BIT32_ADDITIVE = 0x20  /* the additive value is 32 bits wide */
};

/* Bits of lx_object_table_entry.object_flags tested by DLL_load. */
enum lx_object_flags {
    LX_OBJECT_READABLE = 0x01,
    LX_OBJECT_WRITABLE = 0x02
};

enum dllload_const {
    LX_HEADER_OFFSET_POS   = 0x3C, /* offset in the MZ header of the 4-byte offset of the LX header */
    DLL_OBJECT_SLACK       = 15,   /* bytes DLL_size adds per object for paragraph alignment */
    DLL_OBJECT_ALIGN       = 0x10, /* objects after the first start on a paragraph boundary */
    DLL_MAX_OBJECTS        = 10,   /* entries of DLL_load's object start table */
    DLL_MAX_PAGES          = 100   /* entries of DLL_load's page start table */
};

#pragma pack(1)

/* Header of an LX module, without the tables that follow it. */
typedef struct {
    uint32 lxbw;                       /* +0x00  signature "LX" and byte / word order */
    uint32 format_level;               /* +0x04 */
    uint32 cpu_os_type;                /* +0x08 */
    uint32 module_version;             /* +0x0C */
    uint32 module_flags;               /* +0x10 */
    uint32 module_num_of_pages;        /* +0x14 */
    uint32 eip_object_num;             /* +0x18 */
    uint32 eip;                        /* +0x1C */
    uint32 esp_object_num;             /* +0x20 */
    uint32 esp;                        /* +0x24 */
    uint32 page_size;                  /* +0x28 */
    uint32 page_offset_shift;          /* +0x2C */
    uint32 fixup_section_size;         /* +0x30 */
    uint32 fixup_section_chksum;       /* +0x34 */
    uint32 loader_section_size;        /* +0x38 */
    uint32 loader_section_chksum;      /* +0x3C */
    uint32 object_table_off;           /* +0x40 */
    uint32 num_objects_in_module;      /* +0x44 */
    uint32 object_page_table_off;      /* +0x48 */
    uint32 object_iter_pages_off;      /* +0x4C */
    uint32 resource_table_off;         /* +0x50 */
    uint32 num_resource_table_entries; /* +0x54 */
    uint32 resident_name_table_off;    /* +0x58 */
    uint32 entry_table_off;            /* +0x5C */
    uint32 module_directives_off;      /* +0x60 */
    uint32 num_module_directives;      /* +0x64 */
    uint32 fixup_page_table_off;       /* +0x68 */
    uint32 fixup_record_table_off;     /* +0x6C */
    uint32 import_module_table_off;    /* +0x70 */
    uint32 num_import_mod_entries;     /* +0x74 */
    uint32 import_proc_table_off;      /* +0x78 */
    uint32 per_page_chksum_off;        /* +0x7C */
    uint32 data_pages_off;             /* +0x80 */
    uint32 num_preload_pages;          /* +0x84 */
    uint32 nonres_name_table_off;      /* +0x88 */
    uint32 nonres_name_table_len;      /* +0x8C */
    uint32 nonres_name_table_chksum;   /* +0x90 */
    uint32 auto_ds_object_num;         /* +0x94 */
    uint32 debug_info_off;             /* +0x98 */
    uint32 debug_info_len;             /* +0x9C */
    uint32 numinstance_preload;        /* +0xA0 */
    uint32 numinstance_demand;         /* +0xA4 */
    uint32 heapsize;                   /* +0xA8 */
} lx_header;

ASSERT_OFFSET(lx_header, lxbw,                       0x00);
ASSERT_OFFSET(lx_header, format_level,               0x04);
ASSERT_OFFSET(lx_header, cpu_os_type,                0x08);
ASSERT_OFFSET(lx_header, module_version,             0x0C);
ASSERT_OFFSET(lx_header, module_flags,               0x10);
ASSERT_OFFSET(lx_header, module_num_of_pages,        0x14);
ASSERT_OFFSET(lx_header, eip_object_num,             0x18);
ASSERT_OFFSET(lx_header, eip,                        0x1C);
ASSERT_OFFSET(lx_header, esp_object_num,             0x20);
ASSERT_OFFSET(lx_header, esp,                        0x24);
ASSERT_OFFSET(lx_header, page_size,                  0x28);
ASSERT_OFFSET(lx_header, page_offset_shift,          0x2C);
ASSERT_OFFSET(lx_header, fixup_section_size,         0x30);
ASSERT_OFFSET(lx_header, fixup_section_chksum,       0x34);
ASSERT_OFFSET(lx_header, loader_section_size,        0x38);
ASSERT_OFFSET(lx_header, loader_section_chksum,      0x3C);
ASSERT_OFFSET(lx_header, object_table_off,           0x40);
ASSERT_OFFSET(lx_header, num_objects_in_module,      0x44);
ASSERT_OFFSET(lx_header, object_page_table_off,      0x48);
ASSERT_OFFSET(lx_header, object_iter_pages_off,      0x4C);
ASSERT_OFFSET(lx_header, resource_table_off,         0x50);
ASSERT_OFFSET(lx_header, num_resource_table_entries, 0x54);
ASSERT_OFFSET(lx_header, resident_name_table_off,    0x58);
ASSERT_OFFSET(lx_header, entry_table_off,            0x5C);
ASSERT_OFFSET(lx_header, module_directives_off,      0x60);
ASSERT_OFFSET(lx_header, num_module_directives,      0x64);
ASSERT_OFFSET(lx_header, fixup_page_table_off,       0x68);
ASSERT_OFFSET(lx_header, fixup_record_table_off,     0x6C);
ASSERT_OFFSET(lx_header, import_module_table_off,    0x70);
ASSERT_OFFSET(lx_header, num_import_mod_entries,     0x74);
ASSERT_OFFSET(lx_header, import_proc_table_off,      0x78);
ASSERT_OFFSET(lx_header, per_page_chksum_off,        0x7C);
ASSERT_OFFSET(lx_header, data_pages_off,             0x80);
ASSERT_OFFSET(lx_header, num_preload_pages,          0x84);
ASSERT_OFFSET(lx_header, nonres_name_table_off,      0x88);
ASSERT_OFFSET(lx_header, nonres_name_table_len,      0x8C);
ASSERT_OFFSET(lx_header, nonres_name_table_chksum,   0x90);
ASSERT_OFFSET(lx_header, auto_ds_object_num,         0x94);
ASSERT_OFFSET(lx_header, debug_info_off,             0x98);
ASSERT_OFFSET(lx_header, debug_info_len,             0x9C);
ASSERT_OFFSET(lx_header, numinstance_preload,        0xA0);
ASSERT_OFFSET(lx_header, numinstance_demand,         0xA4);
ASSERT_OFFSET(lx_header, heapsize,                   0xA8);
ASSERT_SIZE(lx_header, 0xAC);

/* One entry of an LX module's object table. */
typedef struct {
    uint32 virtual_size;           /* +0x00  bytes the object occupies once loaded */
    uint32 reloc_base_addr;        /* +0x04 */
    uint32 object_flags;           /* +0x08 */ /* enum lx_object_flags */
    uint32 page_table_index;       /* +0x0C */
    uint32 num_page_table_entries; /* +0x10  pages of the object */
    uint32 reserved_space;         /* +0x14 */
} lx_object_table_entry;

ASSERT_OFFSET(lx_object_table_entry, virtual_size,           0x00);
ASSERT_OFFSET(lx_object_table_entry, reloc_base_addr,        0x04);
ASSERT_OFFSET(lx_object_table_entry, object_flags,           0x08);
ASSERT_OFFSET(lx_object_table_entry, page_table_index,       0x0C);
ASSERT_OFFSET(lx_object_table_entry, num_page_table_entries, 0x10);
ASSERT_OFFSET(lx_object_table_entry, reserved_space,         0x14);
ASSERT_SIZE(lx_object_table_entry, 0x18);

/* One entry of an LX module's object page table. */
typedef struct {
    uint32 page_data_offset; /* +0  page number in the data pages; shifted left by lx_header.page_offset_shift */
    uint16 data_size;        /* +4  bytes of the page stored in the file */
    uint16 flags;            /* +6 */
} lx_object_page_table_entry;

ASSERT_OFFSET(lx_object_page_table_entry, page_data_offset, 0);
ASSERT_OFFSET(lx_object_page_table_entry, data_size,        4);
ASSERT_OFFSET(lx_object_page_table_entry, flags,            6);
ASSERT_SIZE(lx_object_page_table_entry, 8);

#pragma pack()

/* ---- globals ---- */
extern void *(*MEM_alloc)(size_t);                                      /* 0x52758  allocator the library and this module allocate through; malloc unless MEM_use_malloc replaces it */
extern void (*MEM_free)(void *);                                        /* 0x5275C  release function paired with MEM_alloc; free unless MEM_use_free replaces it */

/* ---- src/ail/dllload.c ---- */
/* The vendor declares every function of this module cdecl and compiles the
   module with stack checking off. In the original they are the compiler's output
   for such functions, which do not save EBX. The prototypes therefore let the
   callee change EAX, EBX, ECX and EDX, which also makes the definitions compile
   without saving EBX; the cdecl keyword itself is not used because it changes
   the symbol names (rebuild_info/original_compiler.md). */
void *MEM_use_malloc(void *(*fn)(size_t));
#pragma aux MEM_use_malloc modify [eax ebx ecx edx];
void *MEM_use_free(void (*fn)(void *));
#pragma aux MEM_use_free modify [eax ebx ecx edx];
void *MEM_alloc_lock(size_t size);
#pragma aux MEM_alloc_lock modify [eax ebx ecx edx];
void MEM_free_lock(void *ptr, size_t size);
#pragma aux MEM_free_lock modify [eax ebx ecx edx];
int32 MEM_alloc_DOS(uint32 n_paras, void **protected_ptr, uint32 *segment_far_ptr, uint32 *selector);
#pragma aux MEM_alloc_DOS modify [eax ebx ecx edx];
void MEM_free_DOS(void *protected_ptr, uint32 segment_far_ptr, uint32 selector);
#pragma aux MEM_free_DOS modify [eax ebx ecx edx];
int32 VMM_lock_range(void *p1, void *p2);
#pragma aux VMM_lock_range modify [eax ebx ecx edx];
int32 VMM_unlock_range(void *p1, void *p2);
#pragma aux VMM_unlock_range modify [eax ebx ecx edx];
int32 VMM_lock(void *start, uint32 size);
#pragma aux VMM_lock modify [eax ebx ecx edx];
int32 VMM_unlock(void *start, uint32 size);
#pragma aux VMM_unlock modify [eax ebx ecx edx];
uint32 DLL_size(void *source, uint32 flags /* enum dll_flags */);
#pragma aux DLL_size modify [eax ebx ecx edx];
void *DLL_load(void *source, uint32 flags /* enum dll_flags */, void *dll);
#pragma aux DLL_load modify [eax ebx ecx edx];
int32 /* enum file_error */ FILE_error(void);
#pragma aux FILE_error modify [eax ebx ecx edx];
int32 FILE_size(char *filename);
#pragma aux FILE_size modify [eax ebx ecx edx];
void *FILE_read(char *filename, void *dest);
#pragma aux FILE_read modify [eax ebx ecx edx];
int32 FILE_write(char *filename, void *buf, uint32 len);
#pragma aux FILE_write modify [eax ebx ecx edx];
int32 FILE_append(char *filename, void *buf, uint32 len);
#pragma aux FILE_append modify [eax ebx ecx edx];

#endif /* AIL_H */
