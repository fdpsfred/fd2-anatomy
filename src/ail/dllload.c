/*
 * dllload.c -- the sound library's support module DLLLOAD.C
 *
 * This file is vendor code, not game code: the Miles sound library (AIL 3)
 * ships it as C source for the application to compile, and declares it in
 * DLL.H ("386FX file & DLL loader functions/equates"). It holds the library's
 * memory functions (the MEM_alloc / MEM_free hooks, DOS memory, page
 * locking), a loader for LX modules and the whole-file read and write
 * functions. The original's 18 functions at 0x36107-0x36AE6 are this module;
 * they stand here in the original's address order and keep the vendor's
 * names for functions, globals, parameters and locals (a local the vendor
 * spells with capitals, LX_hdr, is written in lower case here).
 *
 * The module is compiled the way the original was, not the way the game is:
 *   - stack checking off (no PUSH n / CALL __CHK prologue in any function);
 *   - every function may change EBX (the vendor declares them cdecl; the
 *     prototypes in include/ail.h say so with #pragma aux);
 *   - -4s instead of the build's -3s (tools/fd2_build/build_fd2.py,
 *     FILE_CF): 486 instruction selection.
 * With these the C compiler's output for all 18 functions is the original's,
 * instruction for instruction. The order of the local declarations matters
 * to that too.
 *
 * One setting of the original is not reproduced: the vendor compiled the
 * module for the flat memory model (-mf), which places the two initial values
 * of cword in the code segment in front of the first function (0x360FF and
 * 0x36103). Here they are in the data segment; the instructions that read
 * them are the same.
 *
 * No unit tests: the functions reach DPMI and DOS only through int386() and
 * the C library's file calls, and have no deterministic seam in the DOS/4GW
 * test harness (replacing int386 breaks the extender's interrupt reflection
 * that the C library itself relies on; the real INT 31h allocates real DOS
 * memory and locks real pages). The memory functions and FILE_size /
 * FILE_read are exercised in the real game flow by the sound driver set-up;
 * nothing in the original calls MEM_use_malloc, MEM_use_free, DLL_load, FILE_error,
 * FILE_write or FILE_append, so those and DLL_size, DLL_read never run.
 */

#include "fd2.h"
#include <dos.h>
#include <io.h>
#include <fcntl.h>
#include <sys\types.h>
#include <sys\stat.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>

#pragma off (check_stack)

static int32 disk_err = 0; /* enum file_error */                        /* 0x52754  reason the last FILE_* call failed; FILE_error returns it */

void *(*MEM_alloc)(size_t) = malloc;
void (*MEM_free)(void *) = free;

#undef min
#define min(a,b) ((a) < (b) ? (a) : (b))

static void *DLL_read(uint32 src, uint32 srcoff, uint32 flags /* enum dll_flags */, void *dest, uint32 length);
#pragma aux DLL_read modify [eax ebx ecx edx];

/* ----------------------------------------------------------------
 * DLL_read @ 0x36107
 *
 * Reads length bytes at offset srcoff of the module being loaded into dest,
 * from one of two sources chosen by flags:
 *   - DLLSRC_MEM set: src is the address of the module image in memory and
 *     the bytes are copied with memcpy;
 *   - DLLSRC_MEM clear: src is a file handle; lseek to srcoff, then read.
 * Neither the seek nor the read is checked.
 *
 * Returns srcoff + length, the offset just past what was read, so that
 * callers chain consecutive reads.
 * ---------------------------------------------------------------- */
static void *DLL_read(uint32 src, uint32 srcoff, uint32 flags /* enum dll_flags */, void *dest, uint32 length)
{
    if (flags & DLLSRC_MEM) {
        memcpy(dest, (char *)src + srcoff, length);
        return (void *)(srcoff + length);
    } else {
        lseek(src, srcoff, SEEK_SET);
        read(src, dest, length);
        return (void *)(srcoff + length);
    }
}

/* ----------------------------------------------------------------
 * MEM_use_malloc @ 0x3615E
 *
 * Makes fn the allocator the library allocates through (MEM_alloc) and
 * returns the allocator that was installed before the call. Nothing is
 * validated or called here.
 *
 * MEM_alloc is statically initialised to malloc and this function holds its
 * only write. Nothing in the original calls this function, so the allocator
 * stays malloc for the whole run.
 * ---------------------------------------------------------------- */
void *MEM_use_malloc(void *(*fn)(size_t))
{
    void *old;

    old = (void *)MEM_alloc;
    MEM_alloc = fn;
    return old;
}

/* ----------------------------------------------------------------
 * MEM_use_free @ 0x3616E
 *
 * Makes fn the release function the library frees through (MEM_free) and
 * returns the one that was installed before the call; the counterpart of
 * MEM_use_malloc. MEM_free is statically initialised to free. Nothing in
 * the original calls this function.
 * ---------------------------------------------------------------- */
void *MEM_use_free(void (*fn)(void *))
{
    void *old;

    old = (void *)MEM_free;
    MEM_free = fn;
    return old;
}

/* ----------------------------------------------------------------
 * MEM_alloc_lock @ 0x3617E
 *
 * Allocates size bytes through MEM_alloc and, when that succeeds, locks the
 * block with VMM_lock so that the DPMI host never pages it out. The result
 * of the lock is ignored.
 *
 * Returns the block, or NULL when the allocator returned NULL.
 * ---------------------------------------------------------------- */
void *MEM_alloc_lock(size_t size)
{
    void *ptr;

    ptr = MEM_alloc(size);
    if (ptr != NULL) {
        VMM_lock(ptr, size);
    }
    return ptr;
}

/* ----------------------------------------------------------------
 * MEM_free_lock @ 0x361A5
 *
 * Releases a block obtained from MEM_alloc_lock: unlocks its size bytes with
 * VMM_unlock, then frees it through MEM_free. size must be the size the
 * block was allocated with. Does nothing when ptr is NULL.
 * ---------------------------------------------------------------- */
void MEM_free_lock(void *ptr, size_t size)
{
    if (ptr != NULL) {
        VMM_unlock(ptr, size);
        MEM_free(ptr);
    }
}

/* ----------------------------------------------------------------
 * MEM_alloc_DOS @ 0x361CC
 *
 * Allocates n_paras 16-byte paragraphs of DOS conventional memory with DPMI
 * function 0x0100, for buffers a real-mode driver must reach.
 *
 * On success stores three views of the block:
 *   *protected_ptr   = its linear address (segment * 16);
 *   *segment_far_ptr = its real-mode far pointer, segment << 16, offset 0;
 *   *selector        = the protected-mode selector, needed by MEM_free_DOS;
 * and locks the block with VMM_lock_range.
 * Only eax and ebx of the input register block are written; the other
 * fields keep whatever the stack held, which function 0x0100 does not read.
 *
 * Returns 1 on success, 0 when the host reports failure (carry set); the
 * three outputs are then left unwritten.
 * ---------------------------------------------------------------- */
int32 MEM_alloc_DOS(uint32 n_paras, void **protected_ptr, uint32 *segment_far_ptr, uint32 *selector)
{
    int32 success;
    union REGS inregs, outregs;

    inregs.x.eax = DPMI_ALLOC_DOS_MEMORY;
    inregs.x.ebx = n_paras;
    int386(INT_DPMI, &inregs, &outregs);
    if (outregs.x.cflag != 0) {
        success = 0;
    } else {
        *segment_far_ptr = outregs.x.eax << 16;
        *protected_ptr = (void *)((outregs.x.eax & 0xFFFF) << 4);
        *selector = outregs.x.edx & 0xFFFF;
        success = 1;
    }
    if (success) {
        VMM_lock_range(
            (void *)(*segment_far_ptr >> 12),
            (void *)((n_paras * 16 + (*segment_far_ptr >> 12)) - 1));
    }
    return success;
}

/* ----------------------------------------------------------------
 * MEM_free_DOS @ 0x36255
 *
 * Frees a block obtained from MEM_alloc_DOS with DPMI function 0x0101.
 * Only selector is used; protected_ptr and segment_far_ptr are accepted so
 * that the caller passes back the three values MEM_alloc_DOS gave it, and
 * are not read. Only eax and edx of the input register block are written.
 * The host's result is ignored.
 * ---------------------------------------------------------------- */
void MEM_free_DOS(void *protected_ptr, uint32 segment_far_ptr, uint32 selector)
{
    union REGS inregs, outregs;

    inregs.x.eax = DPMI_FREE_DOS_MEMORY;
    inregs.x.edx = selector & 0xFFFF;
    int386(INT_DPMI, &inregs, &outregs);
}

/* ----------------------------------------------------------------
 * VMM_lock_range @ 0x36284
 *
 * Locks a linear memory region with DPMI function 0x0600 so that the host
 * never pages it out.
 *
 * p1, p2: linear byte addresses of the two ends of the region, both
 *     inclusive, in either order (compared unsigned).
 *
 * The lower end is the base and the length is (higher end - lower end) + 1
 * bytes. The call takes the base in BX:CX and the length in SI:DI. Only
 * eax, ebx, ecx, esi and edi of the input register block are written; edx
 * and cflag keep whatever the stack held, which function 0x0600 does not
 * read.
 *
 * Returns 1 when the host reports success (carry clear), 0 on failure.
 *
 * In the original, VMM_unlock_range jumps into this function at 0x362A7 and
 * shares everything after the function number.
 * ---------------------------------------------------------------- */
int32 VMM_lock_range(void *p1, void *p2)
{
    union REGS inregs, outregs;
    uint32 linear;
    uint32 len;

    linear = ((uint32)p1 < (uint32)p2) ? (uint32)p1 : (uint32)p2;
    len = (((uint32)p1 >= (uint32)p2) ? (uint32)p1 : (uint32)p2)
        - linear + 1;
    inregs.x.eax = DPMI_LOCK_LINEAR_REGION;
    inregs.x.ebx = linear >> 16;
    inregs.x.ecx = linear & 0xFFFF;
    inregs.x.esi = len >> 16;
    inregs.x.edi = len & 0xFFFF;
    int386(INT_DPMI, &inregs, &outregs);
    return outregs.x.cflag == 0;
}

/* ----------------------------------------------------------------
 * VMM_unlock_range @ 0x362F1
 *
 * Unlocks a linear memory region with DPMI function 0x0601; the counterpart
 * of VMM_lock_range, with the same parameters, the same base and length
 * arithmetic (both ends inclusive, either order) and the same input
 * register block, of which edx and cflag are left unwritten.
 *
 * Returns 1 when the host reports success (carry clear), 0 on failure.
 *
 * The original computes the base and length, stores the function number at
 * 0x3630D and then jumps to 0x362A7 inside VMM_lock_range for the rest.
 * ---------------------------------------------------------------- */
int32 VMM_unlock_range(void *p1, void *p2)
{
    union REGS inregs, outregs;
    uint32 linear;
    uint32 len;

    linear = ((uint32)p1 < (uint32)p2) ? (uint32)p1 : (uint32)p2;
    len = (((uint32)p1 >= (uint32)p2) ? (uint32)p1 : (uint32)p2)
        - linear + 1;
    inregs.x.eax = DPMI_UNLOCK_LINEAR_REGION;
    inregs.x.ebx = linear >> 16;
    inregs.x.ecx = linear & 0xFFFF;
    inregs.x.esi = len >> 16;
    inregs.x.edi = len & 0xFFFF;
    int386(INT_DPMI, &inregs, &outregs);
    return outregs.x.cflag == 0;
}

/* ----------------------------------------------------------------
 * VMM_lock @ 0x36316
 *
 * Locks the size bytes at start: VMM_lock_range(start, start + size). Both
 * ends of a range are inclusive, so size + 1 bytes are locked.
 *
 * Returns what VMM_lock_range returns: 1 on success, 0 on failure.
 * ---------------------------------------------------------------- */
int32 VMM_lock(void *start, uint32 size)
{
    return VMM_lock_range(start, (char *)start + size);
}

/* ----------------------------------------------------------------
 * VMM_unlock @ 0x3632D
 *
 * Unlocks the size bytes at start: VMM_unlock_range(start, start + size);
 * the counterpart of VMM_lock, covering the same size + 1 bytes.
 *
 * Returns what VMM_unlock_range returns: 1 on success, 0 on failure.
 * ---------------------------------------------------------------- */
int32 VMM_unlock(void *start, uint32 size)
{
    return VMM_unlock_range(start, (char *)start + size);
}

/* ----------------------------------------------------------------
 * DLL_size @ 0x36344
 *
 * Returns the number of bytes DLL_load needs for the output block of an LX
 * module: the sum of the virtual sizes of its objects plus 15 bytes of
 * alignment slack per object. Returns 0 when the file cannot be opened or
 * the module does not carry the LX signature.
 *
 * source, flags: with DLLSRC_MEM set, source is the address of the module
 *     image in memory; otherwise it is a file name, opened read-only in
 *     binary mode.
 *
 * Steps:
 *   1. Read the 4-byte offset of the LX header at 0x3C of the MZ header (the
 *      MZ signature is not checked).
 *   2. Read 2 bytes there into cword, which starts as two spaces and two
 *      zero bytes, and compare it with "LX" as a string. On a mismatch the
 *      handle is closed without testing DLLSRC_MEM (with a memory source the
 *      image address is passed to close) and 0 is returned.
 *   3. Read the whole header, then every entry of the object table, adding
 *      up virtual_size.
 *   4. Close the file when the source is a file.
 * ---------------------------------------------------------------- */
uint32 DLL_size(void *source, uint32 flags /* enum dll_flags */)
{
    char cword[] = "  \0";
    void *src_ptr;
    lx_header lx_hdr;
    lx_object_table_entry object_table;
    uint32 lx;
    uint32 i;
    uint32 lx_offset;
    uint32 module_size = 0;

    if (flags & DLLSRC_MEM) {
        lx = (uint32)source;
    } else {
        lx = open((char *)source, O_RDONLY | O_BINARY);
        if (lx == -1) {
            return 0;
        }
    }

    src_ptr = DLL_read(lx, LX_HEADER_OFFSET_POS, flags, &lx_offset, 4);

    src_ptr = DLL_read(lx, lx_offset, flags, cword, 2);
    if (strcmp(cword, "LX")) {
        close(lx);
        return 0;
    }

    src_ptr = DLL_read(lx, lx_offset, flags, &lx_hdr, sizeof(lx_hdr));

    src_ptr = (void *)(lx_offset + lx_hdr.object_table_off);

    for (i = 0; i < lx_hdr.num_objects_in_module; i++) {
        src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &object_table, sizeof(object_table));
        module_size += object_table.virtual_size;
    }

    if (!(flags & DLLSRC_MEM)) {
        close(lx);
    }

    module_size += lx_hdr.num_objects_in_module * DLL_OBJECT_SLACK;
    return module_size;
}

/* ----------------------------------------------------------------
 * DLL_load @ 0x3647B
 *
 * Loads an LX module into one memory block and applies its
 * fixups, so that the block can be called at the module's entry point.
 * Nothing in the original calls this function.
 *
 * source, flags: as for DLL_size.
 * dll: the output block, when flags has DLLMEM_ALLOC clear. With
 *     DLLMEM_ALLOC set it is ignored and the block is allocated through
 *     MEM_alloc with the size DLL_size returns.
 *
 * Returns the output block, or NULL when the file cannot be opened, the
 * allocation fails, the LX signature is missing or a fixup record is of a
 * kind the loader does not apply. On every failure after the open, the file
 * is closed when the source is a file; a block allocated here is not freed.
 *
 * Steps:
 *   1. Clear the block (DLL_size bytes) and read the LX header as DLL_size
 *      does.
 *   2. For every object, read its pages one after another into the block. The
 *      page table is read from its first entry for every object, not from the
 *      object's own first page (0x365DD-0x365E4), so a second object gets the
 *      pages of the first.
 *      At the first page of an object that is both readable and writable
 *      and is not the first object, the write position is moved up when it
 *      is not on a 16-byte boundary; the amount is 16 minus the low 4 bits
 *      of the block's own address, not of the write position. Each page
 *      contributes its data_size bytes, or what remains of the object's
 *      virtual size when that is less. The start of every object and of
 *      every page is recorded: the start of object number n in entry n of
 *      a 10-entry table (objects count from 1, so 9 objects fit) and 100
 *      pages at most; neither limit is checked.
 *   3. Walk the fixup page table. For each page with fixup records, read
 *      the records until the next page's records begin: source type, target
 *      flags, 16-bit source offset, 8-bit target object number and 16-bit
 *      target offset. A record whose source type has none of the low
 *      three bits set, that has an additive value which is not 32 bits wide,
 *      or that carries a source list ends the load with NULL. Otherwise the dword at (page start + source offset) receives
 *      (start of the target object + target offset), unless the source
 *      offset is greater than the page size. A 32-bit additive value is neither
 *      added nor skipped (0x3680B-0x36851), so the next record is misread.
 * ---------------------------------------------------------------- */
void *DLL_load(void *source, uint32 flags /* enum dll_flags */, void *dll)
{
    lx_header lx_hdr;
    void *src_ptr;
    void *object_table_pos, *object_page_table_pos, *fixup_page_table_pos;
    lx_object_table_entry object_table;
    lx_object_page_table_entry object_page_table;
    char cword[] = "  \0";
    uint8 *dll_ptr;
    uint8 *object_ptr[DLL_MAX_OBJECTS], *page_ptr[DLL_MAX_PAGES];
    uint8 src, fix_flags, f_object;
    uint8 *trg_val;
    uint16 srcoff, trgoff;
    uint32 read_size, dll_size;
    uint32 i, j, lx, page_count = 0;
    uint32 lx_offset;
    uint32 *fix_src_ptr;
    uint32 page_offset, next_page_offset;

    if (flags & DLLSRC_MEM) {
        lx = (uint32)source;
    } else {
        lx = open((char *)source, O_RDONLY | O_BINARY);
        if (lx == -1) {
            return NULL;
        }
    }

    dll_size = DLL_size(source, flags);

    if (flags & DLLMEM_ALLOC) {
        dll = MEM_alloc(dll_size);

        if (dll == NULL) {
            if (!(flags & DLLSRC_MEM)) {
                close(lx);
            }
            return NULL;
        }
    }

    memset(dll, 0, dll_size);

    dll_ptr = dll;

    src_ptr = DLL_read(lx, LX_HEADER_OFFSET_POS, flags, &lx_offset, 4);

    src_ptr = DLL_read(lx, lx_offset, flags, cword, 2);
    if (strcmp(cword, "LX")) {
        if (!(flags & DLLSRC_MEM)) {
            close(lx);
        }
        return NULL;
    }

    src_ptr = DLL_read(lx, lx_offset, flags, &lx_hdr, sizeof(lx_hdr));

    src_ptr = (void *)(lx_offset + lx_hdr.object_table_off);

    for (i = 0; i < lx_hdr.num_objects_in_module; i++) {
        src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &object_table, sizeof(object_table));

        object_table_pos = src_ptr;

        src_ptr = (void *)(lx_offset + lx_hdr.object_page_table_off);
        for (j = 0; j < object_table.num_page_table_entries; j++) {
            src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &object_page_table, sizeof(object_page_table));

            if (j == 0) {
                if (object_table.object_flags & LX_OBJECT_WRITABLE &&
                    object_table.object_flags & LX_OBJECT_READABLE) {
                    if (((uint32)dll_ptr & (DLL_OBJECT_ALIGN - 1)) && i) {
                        dll_ptr += (DLL_OBJECT_ALIGN - ((uint32)dll & (DLL_OBJECT_ALIGN - 1)));
                    }
                }
                object_ptr[i + 1] = dll_ptr;
            }

            page_ptr[page_count++] = dll_ptr;
            object_page_table_pos = src_ptr;

            read_size = min(object_table.virtual_size - (dll_ptr - object_ptr[i + 1]),
                            object_page_table.data_size);

            src_ptr = (void *)((object_page_table.page_data_offset << lx_hdr.page_offset_shift)
                               + lx_hdr.data_pages_off);
            src_ptr = DLL_read(lx, (uint32)src_ptr, flags, dll_ptr, read_size);

            dll_ptr += read_size;

            src_ptr = (void *)object_page_table_pos;
        }

        src_ptr = (void *)object_table_pos;
    }

    src_ptr = (void *)(lx_offset + lx_hdr.fixup_page_table_off);
    src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &page_offset, sizeof(page_offset));

    for (i = 0; i < lx_hdr.module_num_of_pages; i++) {
        src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &next_page_offset, sizeof(next_page_offset));

        if (page_offset != next_page_offset) {
            fixup_page_table_pos = src_ptr;

            src_ptr = (void *)(page_offset + lx_offset + lx_hdr.fixup_record_table_off);
            do {
                src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &src, 1);
                src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &fix_flags, 1);

                if (!(src & BIT32_OFFSET)) {
                    if (!(flags & DLLSRC_MEM)) {
                        close(lx);
                    }
                    return NULL;
                }

                if ((fix_flags & ADDITIVE_FIXUP) && !(fix_flags & BIT32_ADDITIVE)) {
                    if (!(flags & DLLSRC_MEM)) {
                        close(lx);
                    }
                    return NULL;
                }

                if (src & SRC_LIST_FLAG) {
                    if (!(flags & DLLSRC_MEM)) {
                        close(lx);
                    }
                    return NULL;
                } else {
                    src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &srcoff, 2);
                    src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &f_object, 1);
                    src_ptr = DLL_read(lx, (uint32)src_ptr, flags, &trgoff, 2);

                    if ((uint32)srcoff <= lx_hdr.page_size) {
                        fix_src_ptr = (uint32 *)(page_ptr[i] + srcoff);
                        trg_val = object_ptr[f_object] + trgoff;

                        *fix_src_ptr = (uint32)trg_val;
                    }
                }
            } while (src_ptr < (void *)(next_page_offset + lx_offset + lx_hdr.fixup_record_table_off));

            src_ptr = (void *)fixup_page_table_pos;
        }

        page_offset = next_page_offset;
    }

    if (!(flags & DLLSRC_MEM)) {
        close(lx);
    }

    return dll;
}

/* ----------------------------------------------------------------
 * FILE_error @ 0x368FA
 *
 * Returns why the last FILE_size, FILE_read, FILE_write or FILE_append call
 * failed (enum file_error); FILE_NO_ERROR when it succeeded.
 * ---------------------------------------------------------------- */
int32 /* enum file_error */ FILE_error(void)
{
    return disk_err;
}

/* ----------------------------------------------------------------
 * FILE_size @ 0x36900
 *
 * Returns the length in bytes of the file named filename, or -1 when it
 * cannot be opened (error FILE_NOT_FOUND) or its length cannot be read
 * (error FILE_CANT_READ_FILE).
 * ---------------------------------------------------------------- */
int32 FILE_size(char *filename)
{
    int32 handle;
    int32 len;

    disk_err = FILE_NO_ERROR;

    handle = open(filename, O_RDONLY | O_BINARY);
    if (handle == -1) {
        disk_err = FILE_NOT_FOUND;
        return -1L;
    }

    len = filelength(handle);
    if (len == -1L) disk_err = FILE_CANT_READ_FILE;

    close(handle);
    return len;
}

/* ----------------------------------------------------------------
 * FILE_read @ 0x36955
 *
 * Reads the whole file named filename into memory.
 *
 * dest: the buffer to read into, which must hold the whole file; or NULL to
 *     have a buffer of the file's length allocated through MEM_alloc.
 *
 * Returns the buffer, or NULL on failure, with the reason left for
 * FILE_error: FILE_NOT_FOUND when FILE_size fails (also when it failed
 * reading the length) or the file cannot be opened,
 * FILE_OUT_OF_MEMORY when the allocation fails, FILE_CANT_READ_FILE when
 * fewer bytes than the file's length are read. When the second open or the
 * read fails the buffer is released through MEM_free even if the caller
 * supplied it; after a short read the file is left open.
 * ---------------------------------------------------------------- */
void *FILE_read(char *filename, void *dest)
{
    int32 i, handle;
    int32 len;
    char *buf, *mem;

    disk_err = FILE_NO_ERROR;

    len = FILE_size(filename);
    if (len == -1L) {
        disk_err = FILE_NOT_FOUND;
        return NULL;
    }

    buf = mem = (dest == NULL) ? MEM_alloc(len) : dest;

    if (buf == NULL) {
        disk_err = FILE_OUT_OF_MEMORY;
        return NULL;
    }

    handle = open(filename, O_RDONLY | O_BINARY);
    if (handle == -1) {
        MEM_free(mem);
        disk_err = FILE_NOT_FOUND;
        return NULL;
    }

    i = read(handle, buf, len);

    if (i != len) {
        MEM_free(mem);
        disk_err = FILE_CANT_READ_FILE;
        return NULL;
    }

    close(handle);
    return mem;
}

/* ----------------------------------------------------------------
 * FILE_write @ 0x36A02
 *
 * Writes the len bytes at buf to the file named filename, creating it or
 * replacing its contents.
 *
 * Returns 1 on success, 0 on failure, with the reason left for FILE_error:
 * FILE_CANT_WRITE_FILE when the file cannot be created or the write fails,
 * FILE_DISK_FULL when fewer than len bytes are written. After a failed or
 * short write the file is left open.
 * ---------------------------------------------------------------- */
int32 FILE_write(char *filename, void *buf, uint32 len)
{
    int32 i, handle;

    disk_err = FILE_NO_ERROR;

    handle = open(filename, O_CREAT | O_RDWR | O_TRUNC | O_BINARY, S_IREAD | S_IWRITE);
    if (handle == -1) {
        disk_err = FILE_CANT_WRITE_FILE;
        return 0;
    }

    i = write(handle, buf, len);
    if (i == -1) {
        disk_err = FILE_CANT_WRITE_FILE;
        return 0;
    }

    if (i != len) {
        disk_err = FILE_DISK_FULL;
        return 0;
    }

    close(handle);

    return 1;
}

/* ----------------------------------------------------------------
 * FILE_append @ 0x36A71
 *
 * Appends the len bytes at buf to the existing file named filename.
 *
 * Returns 1 on success, 0 on failure, with the reason left for FILE_error:
 * FILE_NOT_FOUND when the file cannot be opened, FILE_CANT_WRITE_FILE when
 * the write fails, FILE_DISK_FULL when fewer than len bytes are written.
 * After a failed or short write the file is left open.
 * ---------------------------------------------------------------- */
int32 FILE_append(char *filename, void *buf, uint32 len)
{
    int32 i, handle;

    disk_err = FILE_NO_ERROR;

    handle = open(filename, O_APPEND | O_RDWR | O_BINARY);
    if (handle == -1) {
        disk_err = FILE_NOT_FOUND;
        return 0;
    }

    i = write(handle, buf, len);
    if (i == -1) {
        disk_err = FILE_CANT_WRITE_FILE;
        return 0;
    }

    if (i != len) {
        disk_err = FILE_DISK_FULL;
        return 0;
    }

    close(handle);

    return 1;
}
