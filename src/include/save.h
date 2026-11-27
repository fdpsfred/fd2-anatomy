#ifndef SAVE_H
#define SAVE_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/save/ subsystem. */

/* FD2.SAV, the save file. Every reader and writer allocates a buffer of
 * SAVE_FILE_SIZE bytes and transfers the whole file in one fread or fwrite;
 * the file is encrypted on disk by fd2_save_crypt_buffer. Its last four
 * bytes hold a uint32 checksum, the sum of all the bytes before it
 * (fd2_save_compute_checksum). */
enum save_file_layout {
    SAVE_FILE_SIZE            = 0x59CB,            /* 22987 bytes: size of FD2.SAV and of the save buffer */
    SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4 /* 0x59C7: offset of the uint32 checksum, the last 4 bytes */
};

/* Chapter byte (slot record +0xA00) of an empty save slot. Without FD2.SAV
 * the save and load paths fill the whole save buffer with it, so every slot
 * reads as empty. */
enum save_slot_state {
    SAVE_SLOT_EMPTY = 0xFF
};

/* Save slots in the save buffer: the record of slot n starts at
 * SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE; its chapter byte
 * (SAVE_SLOT_EMPTY when unused) is at record +0xA00. */
enum save_slot_layout {
    SAVE_SLOT_AREA_OFFSET = 0x312B, /* offset of the first slot record in the save buffer */
    SAVE_SLOT_SIZE        = 0xA28   /* 2600 bytes: one slot record */
};

/* Number of save slots in the save buffer (enum save_slot_layout). */
enum save_slot_count {
    SAVE_SLOT_COUNT = 4
};

/* ---- src/save/save.c ---- */
void fd2_battle_reset_tile_transient_state(uint32 tile_map);
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size);
/* The original body leaves the sum in EBX without restoring it: callers must not keep a value
   there (ADR 0001; both versions in save/save.c). */
#pragma aux fd2_save_compute_checksum modify [eax ebx ecx edx];
void fd2_save_runtime_char_to_template(void);
void fd2_save_crypt_buffer(uint32 buf, uint32 size);
int fd2_save_slot_selector_ui(uint32 buf, uint32 mode);
void fd2_save_current_state_to_slot(uint32 prompt_flag);
void fd2_load_state_from_selected_slot(void);

#endif /* SAVE_H */
