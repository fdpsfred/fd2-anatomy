/*
 * audtab.c -- audio read-only data tables (.object2)
 */

#include "fd2.h"

/* data_fd2_audio_per_chapter_player_turn_bgm_track @ 0x51E63
 *
 * BGM track of the player's turn in each chapter, indexed by
 * data_fd2_chapter_current_chapter_id (CH01 = 0). Values are FDMUS.DAT resource
 * indices, passed to fd2_set_bgm_track_with_fade; enum bgm_track names only some of
 * them.
 *
 * It is started when a battle begins or is loaded and at each new player turn, and
 * keeps playing through the NPC phase. fd2_run_full_turn_cycle fades the music
 * out before the phase banner only when this track differs from the one in
 * data_fd2_audio_per_chapter_enemy_turn_bgm_track (0x1A507-0x1A51D,
 * 0x1A5AB-0x1A5C7). */
const uint8 data_fd2_audio_per_chapter_player_turn_bgm_track[30] = {
    0x13, 0x13, 0x13, 0x13, 0x03, 0x13, 0x13, 0x13, 0x03, 0x04,
    0x13, 0x13, 0x13, 0x13, 0x03, 0x13, 0x04, 0x13, 0x13, 0x03,
    0x13, 0x03, 0x04, 0x13, 0x03, 0x13, 0x04, 0x13, 0x13, 0x08
};

/* data_fd2_audio_per_chapter_enemy_turn_bgm_track @ 0x51E81
 *
 * BGM track of the enemy phase in each chapter, with the same index and values as
 * data_fd2_audio_per_chapter_player_turn_bgm_track. Started by
 * fd2_run_full_turn_cycle after the enemy phase banner (0x1A57A). */
const uint8 data_fd2_audio_per_chapter_enemy_turn_bgm_track[30] = {
    0x0c, 0x0c, 0x01, 0x0c, 0x06, 0x0c, 0x0c, 0x01, 0x06, 0x04,
    0x0c, 0x01, 0x0c, 0x01, 0x06, 0x0c, 0x08, 0x0c, 0x0c, 0x06,
    0x0c, 0x06, 0x08, 0x0c, 0x06, 0x01, 0x08, 0x01, 0x01, 0x08
};

/* 0x525D6-0x525DB (6 bytes) is the initial value of
 * fd2_load_figani_sfx_bank's local array fdother_index. */

/* 0x52618-0x52634 (29 bytes) is the initial value of
 * fd2_tick_walk_step_footstep_sfx's local array cadence_class_by_job. */
