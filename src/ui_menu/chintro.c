/*
 * chintro.c — Chapter-intro menu input loops
 */

#include <stdlib.h>
#include <string.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_chapter_intro_menu_input_loop @ 0x2D7BD  (3 callers:
 *   fd2_run_chapter_intro_menu_main, fd2_run_chapter_intro_menu_typeB,
 *   fd2_run_chapter_intro_menu_typeC)
 *
 * Option selection of the town facility screens: the four options sit at
 * the corners of the dialog box, and the selected one is
 * data_fd2_ui_menu_cursor_idx (0..FACILITY_OPTION_COUNT - 1). Each pass
 * waits for one key with fd2_wait_input_with_chapter_dialog_blink, which
 * draws the corner cursor and blinks the speaker's eyes while waiting and
 * maps keypad Enter / Insert to Enter and Delete to Esc:
 *   Left         play the cursor sound, select the previous option
 *                (the first one wraps around to the last)
 *   Right        play the cursor sound, select the next option
 *                (the last one wraps around to the first)
 *   Enter, Space confirm
 *   Esc          cancel
 *   other keys   ignored
 * Returns MENU_SELECT_CONFIRMED or MENU_SELECT_CANCELLED; the caller reads
 * the chosen option from data_fd2_ui_menu_cursor_idx. Both wrap tests are
 * signed (JGE 0x2D7F8, JLE 0x2D82A).
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_chapter_intro_menu_input_loop(void)
{
    int result;
    int scancode;

    result = MENU_SELECT_PENDING;
    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_CORNER_CURSOR);
        if (scancode == SCANCODE_LEFT) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 1;
            if (data_fd2_ui_menu_cursor_idx < 0) {
                data_fd2_ui_menu_cursor_idx = FACILITY_OPTION_COUNT - 1;
            }
        } else if (scancode == SCANCODE_RIGHT) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 1;
            if (data_fd2_ui_menu_cursor_idx > FACILITY_OPTION_COUNT - 1) {
                data_fd2_ui_menu_cursor_idx = 0;
            }
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);

    return result;
}

/* ----------------------------------------------------------------
 * fd2_run_chapter_intro_menu_main @ 0x2E341  (1 caller:
 *   fd2_chapter_transition_with_intro @ 0x2D093)
 *
 * Shop screen of the town: the facility in data_fd2_ui_town_menu_cursor
 * picks the FDOTHER.DAT sprite set (TOWN_MENU_ITEM_SHOP and
 * TOWN_MENU_MYSTERY_SHOP have their own, every other value uses
 * FDOTHER_SHOP_MENU_ATLAS), the speaker portrait and, for
 * TOWN_MENU_WEAPON_SHOP, the greeting pages. pose_bitmap is the 320x200
 * town picture the caller composed; it is only read here (the caller frees
 * it).
 *
 * Setup: read the category of the current chapter's
 * chapter_intro_metadata_entry (it selects the row of the pose tables used
 * on exit), load the sprite set into
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, draw its full-screen
 * background (sprite 0), fade in, wait 200 ms and open the speaker
 * portrait. The money panel (sprite 1) and the party gold are drawn both on
 * the screen and into the slide-out background snapshot
 * (data_fd2_ui_slide_bg_snapshot_buf_ptr), so the panel stays when
 * fd2_close_intro_dialog_with_slide_out restores the screen from the
 * snapshot. Then the greeting page is shown.
 *
 * Menu loop: each pass puts the cursor back on the last confirmed option,
 * opens the dialog, runs fd2_chapter_intro_menu_input_loop and closes the
 * dialog. The current chapter's shop item ids are loaded into a local
 * buffer on every pass, confirmed or not, and their count goes to
 * data_fd2_ui_menu_list_item_count. On confirm the chosen option runs
 * (buy gets the item ids), then the portrait and the "anything else" page
 * come back. Esc ends the loop.
 *
 * Exit: redraw the background over the dialog, wait 200 ms, fade to black,
 * then 11 frames (frame 10 down to 0) zoom the screen out of the town
 * picture: the picture's point at the pose-table position of this facility
 * moves towards the screen centre while the scale step grows from
 * SCALED_BLIT_FP_PIXEL - 90 to 1:1, and the palette darkening steps down
 * from 40 to 0. Each frame is composed in data_fd2_graphics_work_area_ptr
 * and copied to the screen. Finally the sprite set is freed.
 *
 * Returns 1 when data_fd2_ui_town_menu_cursor is TOWN_MENU_TAVERN, else 0
 * (0x2E69E).
 *
 * The original ends with JMP 0x2D9F6 into the epilogue of
 * fd2_wait_input_with_chapter_dialog_blink, whose frame has the same size;
 * here it is a plain return.
 * ---------------------------------------------------------------- */
uint32 fd2_run_chapter_intro_menu_main(uint32 pose_bitmap)
{
    /* One variable for three short-lived values, as in the original (ESI):
     * the FDOTHER.DAT resource id (0x2E35C), the address of the money panel
     * sprite (0x2E3ED) and the greeting page (0x2E465, 0x2E566). */
    uint32 scratch;
    uint32 confirmed_option;
    uint8 chapter_category;
    uint8 select_result;
    uint32 return_code;
    uint32 shop_item_count;
    int frame;
    uint8 shop_item_ids[CHAPTER_SHOP_WEAPON_SLOTS];

    confirmed_option = 0;
    return_code = 0;
    scratch = FDOTHER_SHOP_MENU_ATLAS;

    chapter_category = ((const chapter_intro_metadata_entry *)
        fd2_get_chapter_intro_metadata_entry(
            data_fd2_chapter_current_chapter_id))->category;

    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_ITEM_SHOP) {
        scratch = FDOTHER_SHOP_MENU_ATLAS_STATE_3;
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_MYSTERY_SHOP) {
        scratch = FDOTHER_SHOP_MENU_ATLAS_STATE_5;
    }

    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, scratch);
    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH,
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0);
    fd2_play_palette_fade_in();
    delay(200);
    fd2_dialog_open_speaker_portrait(
        data_fd2_chapter_intro_menu_speaker_portrait_id_table[
            data_fd2_ui_town_menu_cursor]);

    /* Sprite 1 of the set: the offset table at +6 holds int32 offsets from
     * the start of the set, entry 1 at +0xA. The original reads the set
     * through the global again here (0x2E3E8). */
    scratch = *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 10);
    scratch += (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
    fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95), scratch, SCREEN_PITCH);
    fd2_render_decimal_number_to_buffer(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99), SCREEN_PITCH,
        data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 5, 95),
        scratch, SCREEN_PITCH);
    fd2_render_decimal_number_to_buffer(
        (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 16, 99), SCREEN_PITCH,
        data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);

    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_WEAPON_SHOP) {
        scratch = GAME_TEXT_SHOP_BUY_GREETING;
    } else {
        scratch = GAME_TEXT_SHOP_WELCOME;
    }
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, scratch,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119), SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);

    data_fd2_ui_menu_saved_cursor_idx = 0;
    data_fd2_ui_menu_saved_scroll_offset = 0;
    do {
        data_fd2_ui_menu_cursor_idx = confirmed_option;
        fd2_animate_chapter_intro_dialog_wings(0);
        /* Only the low byte of the result is kept (0x2E4CA): cancel is 0xFF. */
        select_result = (uint8)fd2_chapter_intro_menu_input_loop();
        if (select_result == MENU_SELECT_CONFIRMED) {
            confirmed_option = data_fd2_ui_menu_cursor_idx;
        }
        fd2_animate_chapter_intro_dialog_wings(1);
        shop_item_count = (uint8)fd2_load_chapter_shop_item_ids(shop_item_ids);
        data_fd2_ui_menu_list_item_count = shop_item_count;
        fd2_close_intro_dialog_with_slide_out();
        if (select_result == MENU_SELECT_CONFIRMED) {
            if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_BUY) {
                fd2_run_buy_item_menu(shop_item_count, shop_item_ids);
            } else if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_SELL) {
                fd2_run_sell_item_menu();
            } else if (data_fd2_ui_menu_cursor_idx == SHOP_OPTION_EQUIP) {
                fd2_run_equip_member_menu();
            } else {
                fd2_run_give_item_menu();
            }
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            if (data_fd2_ui_town_menu_cursor == TOWN_MENU_WEAPON_SHOP) {
                scratch = GAME_TEXT_SHOP_ANYTHING_ELSE;
            } else {
                scratch = GAME_TEXT_SHOP_WELCOME;
            }
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, scratch,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
        }
    } while (select_result == MENU_SELECT_CONFIRMED);

    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH,
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0);
    delay(200);
    fd2_play_palette_fade_to_black();
    for (frame = 10; frame >= 0; frame--) {
        /* The pose tables have one row of six facilities per town picture
         * category. The x table is offset by 0x96 (150), not by the screen
         * centre column (0x2E62F). */
        fd2_blit_scaled_chapter_pose(
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_x_column_table[
                          (int)data_fd2_ui_town_menu_cursor + (int)chapter_category * 6] - 0x96)
                      * frame / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_y_row_table[
                          (int)data_fd2_ui_town_menu_cursor + (int)chapter_category * 6] - (int)(SCREEN_HEIGHT / 2))
                      * frame / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),
            pose_bitmap, SCALED_BLIT_FP_PIXEL - frame * 9);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)(frame << 2));
    }

    free((void *)(uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr);
    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = 0;
    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_TAVERN) {
        return_code = 1;
    }
    return return_code;
}

/* ----------------------------------------------------------------
 * fd2_run_chapter_intro_menu_typeB @ 0x2FC85  (1 caller:
 *   fd2_chapter_transition_with_intro @ 0x2D093)
 *
 * Chapter-intro menu TYPE B — the between-chapters menu used for non-shop
 * (battle-only) chapters, i.e. when chapter_transition_state == 0. Same
 * orchestrator shape as fd2_run_chapter_intro_menu_main but with a fixed
 * BG-image idx and a different 4-way dispatch (Status / Save / Load /
 * Begin-battle). Returns 1 when the player confirms starting the battle
 * (cursor 3 -> "begin battle?" -> yes), else 0.
 *
 * The caller passes snapshot_buf = the previously-allocated 64000-byte
 * backdrop snapshot used by the fade-to-black / scaled-pose outro animation
 * (owned/freed by the caller).
 *
 * Setup: read the chapter-meta byte (chapter category) at entry — captured
 * before the menu loop because the pose tables are indexed by
 * chapter_category*6 + cursor_state in the exit animation; load the fixed
 * FDOTHER BG image (idx 0x0D), fade it in, paint the speaker portrait
 * (portrait_id_table[0]), then show the greeting dialog (idx 0x249).
 *
 * Main loop: restore the saved cursor, play the open animation, run the 4-way
 * input loop, save the cursor, play the outro animation, then unconditionally
 * close the dialog with the slide-out (fd2_close_intro_dialog_with_slide_out,
 * every iteration); on commit dispatch by cursor:
 *   0  fd2_run_status_screen_member_menu()      // member status screen
 *   1  fd2_save_current_state_to_slot(1)         // save slot UI
 *   2  fd2_load_state_from_selected_slot()       // load slot UI (may not return)
 *   3  "begin battle?" confirmation: show portrait[0] + dialog 0x19F, run the
 *      typewriter loop + page-advance collapse; if the typewriter returned a
 *      non-cancel (!= -1) AND the confirm cursor landed on 0 (yes), show the
 *      "battle starting" dialog 0x1A0, delay, slide-out and return 1.
 * After a non-battle action it re-shows the greeting (idx 0x24A). Loops while
 * the input returned commit (1); cancel (-1) exits.
 *
 * Exit: blit the BG image, fade to black, then an 11-frame pose-out animation
 * (iVar5 = 10..0) that nearest-neighbour-scales snapshot_buf via
 * fd2_blit_scaled_chapter_pose, commits each frame from the large game-state
 * buffer, and ramps brightness; finally free the BG atlas and return 0.
 *
 * uint32 __cdecl, 1 stack arg (snapshot_buf), with the __CHK(0x3C) stack-probe
 * prologue (compiler-injected, not part of the source). The chapter-meta byte
 * is read once via EAX-after-CALL (verified against the assembly:
 * CALL fd2_get_chapter_intro_metadata_entry; MOV AL,[EAX]). The pose-out
 * arithmetic is identical to fd2_run_chapter_intro_menu_main: src_cx from the
 * x-column table (-0x96, +0x5000), src_cy from the y-row table (-100, +0x3200),
 * both scaled by iVar5/10*0x80; the pose-table index is cursor_state +
 * chapter_meta_byte*6. The dispatch / cursor-wrap bound tests live in the
 * shared fd2_chapter_intro_menu_input_loop (signed). The "begin battle"
 * sub-prompt reuses data_fd2_ui_menu_cursor_idx as its yes/no cursor (0 = yes).
 * ---------------------------------------------------------------- */
uint32 fd2_run_chapter_intro_menu_typeB(uint32 snapshot_buf)
{
    uint8 *chapter_meta;
    uint8 chapter_meta_byte;
    uint32 atlas;
    uint32 stored_cursor;
    int sel;
    int typewriter_ret;
    int iVar5;
    int table_off;

    chapter_meta = fd2_get_chapter_intro_metadata_entry(
                       data_fd2_chapter_current_chapter_id);
    chapter_meta_byte = *chapter_meta;

    atlas = fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, FDOTHER_CAMP_MENU_ATLAS);
    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = (uint8 *)(atlas);
    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, atlas, 0);
    fd2_play_palette_fade_in();
    delay(200);
    fd2_dialog_open_speaker_portrait(
        data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ASK_BUSINESS,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119), SCREEN_PITCH,
        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);

    stored_cursor = 0;
    do {
        data_fd2_ui_menu_cursor_idx = stored_cursor;
        fd2_animate_chapter_intro_dialog_wings(0);
        sel = fd2_chapter_intro_menu_input_loop();
        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {
            stored_cursor = data_fd2_ui_menu_cursor_idx;
        }
        fd2_animate_chapter_intro_dialog_wings(1);
        fd2_close_intro_dialog_with_slide_out();
        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {
            if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_STATUS) {
                fd2_run_status_screen_member_menu();
            } else if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_SAVE) {
                fd2_save_current_state_to_slot(1);
            } else if (data_fd2_ui_menu_cursor_idx == TAVERN_OPTION_LOAD) {
                fd2_load_state_from_selected_slot();
            } else {
                fd2_dialog_open_speaker_portrait(
                    data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                typewriter_ret = fd2_dialog_yes_no_prompt_loop();
                fd2_animate_dialog_page_advance_collapse();
                if (typewriter_ret != DIALOG_PROMPT_CANCELLED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_REPLY,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 138),
                        SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                    delay(200);
                    fd2_close_intro_dialog_with_slide_out();
                    return 1;
                }
                fd2_close_intro_dialog_with_slide_out();
            }
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ASK_MORE_BUSINESS,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
        }
    } while ((sel & 0xff) == MENU_SELECT_CONFIRMED);

    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH,
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0);
    delay(200);
    fd2_play_palette_fade_to_black();
    for (iVar5 = 10; iVar5 >= 0; iVar5--) {
        table_off = (int)data_fd2_ui_town_menu_cursor +
                    (int)chapter_meta_byte * 6;
        fd2_blit_scaled_chapter_pose(
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_x_column_table[
                          table_off] - 0x96) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_y_row_table[
                          table_off] - (int)(SCREEN_HEIGHT / 2)) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),
            snapshot_buf, iVar5 * -9 + SCALED_BLIT_FP_PIXEL);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)(iVar5 << 2));
    }

    free((void *)(uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr);
    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = 0;
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_run_chapter_intro_menu_typeC @ 0x3072F  (1 caller:
 *   fd2_chapter_transition_with_intro @ 0x2D093)
 *
 * Chapter-intro menu TYPE C — the "town" chapter services menu, used when
 * chapter_transition_state == 4 (mid-game checkpoint towns). Same orchestrator
 * shape as fd2_run_chapter_intro_menu_main / typeB but with a fixed BG-image
 * idx (FDOTHER 0x0E) and a 4-way dispatch of pure services:
 *   0  fd2_run_status_screen_member_menu()    // 状態 member status screen
 *   1  fd2_run_give_item_menu()               // 贈   give item between members
 *   2  fd2_run_revive_menu_main()             // 復活 church revive (clear bFlags,
 *                                                     HP_current = HP_max, per-fee)
 *   3  fd2_run_class_promotion_menu_main()    // 轉職 class change (per-class fee,
 *                                                     level >= 0x14 + key item)
 * There is no "begin battle" branch — typeC is a pure-services menu and always
 * returns 0 (exits only via cancel back to the chapter-transition flow).
 *
 * The caller passes pose_bitmap = the previously-allocated 64000-byte backdrop
 * snapshot used by the fade-to-black / scaled-pose outro animation (owned/freed
 * by the caller).
 *
 * Setup: read the chapter-meta byte (chapter category) at entry — captured
 * before the menu loop because the pose tables are indexed by
 * chapter_category*6 + cursor_state in the exit animation; load the fixed
 * FDOTHER BG image (idx 0x0E), fade it in, paint the speaker portrait
 * (portrait_id_table[4]); then render the money panel both live (panel sprite
 * at atlas[+0x0A], blit to 0xA76C5 + decimal at 0xA7BD0) and into the
 * slide-snapshot shadow buffer (render_workspace_b + 0x76C5 / + 0x7BD0), then
 * show the greeting dialog (idx 0x249). Both decimal renders use x=0x1F, 8
 * digits.
 *
 * Main loop: restore the saved cursor, play the open animation, run the shared
 * 4-way input loop, save the cursor on commit, play the outro animation, then
 * unconditionally close the dialog with the slide-out
 * (fd2_close_intro_dialog_with_slide_out, every iteration); on commit dispatch
 * by cursor (0=status, 1=give, 2=revive, 3=promote) and re-show the greeting
 * (idx 0x24A). Loops while the input returned commit (1); cancel (-1) exits.
 *
 * Exit: blit the BG image, fade to black, then an 11-frame pose-out animation
 * (iVar5 = 10..0) that nearest-neighbour-scales pose_bitmap via
 * fd2_blit_scaled_chapter_pose, commits each frame from the large game-state
 * buffer, and ramps brightness; finally free the BG atlas and return 0.
 *
 * uint32 __cdecl, 1 stack arg (pose_bitmap), with the __CHK(0x3C) stack-probe
 * prologue (compiler-injected, not part of the source). The chapter-meta byte
 * is read once via EAX-after-CALL (verified against the assembly:
 * CALL fd2_get_chapter_intro_metadata_entry; MOV AL,[EAX]). The dispatch's
 * cursor==1 test is emitted from CMP EAX,[cursor] where EAX holds the committed
 * result constant 1 (verified against the assembly; identical to _main's sell
 * branch). The pose-out arithmetic is byte-for-byte identical to
 * fd2_run_chapter_intro_menu_main: src_cx from the x-column table (-0x96, +0x5000),
 * src_cy from the y-row table (-100, +0x3200), both scaled by iVar5/10*0x80;
 * the pose-table index is cursor_state + chapter_meta_byte*6. The cursor-wrap /
 * commit / cancel decision logic lives in the shared
 * fd2_chapter_intro_menu_input_loop (signed bound tests). Tail-jumps into the
 * shared stack-cleanup epilogue inside fd2_run_chapter_intro_menu_typeB (at
 * 0x2FF84: free atlas; atlas = NULL; return 0); emitted here as the equivalent
 * explicit free + return 0 (Watcom regenerates the epilogue).
 * ---------------------------------------------------------------- */
uint32 fd2_run_chapter_intro_menu_typeC(uint32 pose_bitmap)
{
    uint8 *chapter_meta;
    uint8 chapter_meta_byte;
    uint32 atlas;
    uint8 *money_panel_sprite;
    uint32 stored_cursor;
    int sel;
    int iVar5;
    int table_off;

    chapter_meta = fd2_get_chapter_intro_metadata_entry(
                       data_fd2_chapter_current_chapter_id);
    chapter_meta_byte = *chapter_meta;

    atlas = fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, FDOTHER_TOWN_MENU_ATLAS);
    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = (uint8 *)(atlas);
    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, atlas, 0);
    fd2_play_palette_fade_in();
    delay(200);
    fd2_dialog_open_speaker_portrait(
        data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);

    money_panel_sprite = (uint8 *)(*(int32 *)(atlas + 10) + atlas);
    fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95), (uint32)money_panel_sprite, SCREEN_PITCH);
    fd2_render_decimal_number_to_buffer(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99), SCREEN_PITCH,
        data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 5, 95),
        (uint32)money_panel_sprite, SCREEN_PITCH);
    fd2_render_decimal_number_to_buffer(
        (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 16, 99), SCREEN_PITCH,
        data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);

    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ASK_BUSINESS,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119), SCREEN_PITCH,
        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);

    stored_cursor = 0;
    do {
        data_fd2_ui_menu_cursor_idx = stored_cursor;
        fd2_animate_chapter_intro_dialog_wings(0);
        sel = fd2_chapter_intro_menu_input_loop();
        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {
            stored_cursor = data_fd2_ui_menu_cursor_idx;
        }
        fd2_animate_chapter_intro_dialog_wings(1);
        fd2_close_intro_dialog_with_slide_out();
        if ((sel & 0xff) == MENU_SELECT_CONFIRMED) {
            if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_STATUS) {
                fd2_run_status_screen_member_menu();
            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_GIVE) {
                fd2_run_give_item_menu();
            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_REVIVE) {
                fd2_run_revive_menu_main();
            } else if (data_fd2_ui_menu_cursor_idx == CHURCH_OPTION_PROMOTE) {
                fd2_run_class_promotion_menu_main();
            }
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ASK_MORE_BUSINESS,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
        }
    } while ((sel & 0xff) == MENU_SELECT_CONFIRMED);

    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH,
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0);
    delay(200);
    fd2_play_palette_fade_to_black();
    for (iVar5 = 10; iVar5 >= 0; iVar5--) {
        table_off = (int)data_fd2_ui_town_menu_cursor +
                    (int)chapter_meta_byte * 6;
        fd2_blit_scaled_chapter_pose(
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_x_column_table[
                          table_off] - 0x96) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),
            (uint32)((((int)data_fd2_chapter_intro_portrait_pose_y_row_table[
                          table_off] - (int)(SCREEN_HEIGHT / 2)) * iVar5 / 10) * SCALED_BLIT_FP_PIXEL + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),
            pose_bitmap, iVar5 * -9 + SCALED_BLIT_FP_PIXEL);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)(iVar5 << 2));
    }

    free((void *)(uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr);
    data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = 0;
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_party_roster_single_select_loop @ 0x2E6B8
 *
 * Party roster selection loop: slides in the 2-column x 3-row roster grid
 * panel and lets the player pick one member. Returns a menu_select_result:
 *   MENU_SELECT_CONFIRMED (1)  Enter or Space; the picked roster slot is
 *                              left in data_fd2_ui_menu_cursor_idx
 *   MENU_SELECT_CANCELLED (-1) Esc
 *
 * Callers (6 call sites in 5 functions): fd2_run_buy_item_menu @ 0x2F33B,
 * fd2_run_sell_item_menu @ 0x2F714, fd2_run_equip_member_menu @ 0x2F898,
 * fd2_run_give_item_menu @ 0x2F9F6 and 0x2FAD4,
 * fd2_run_status_screen_member_menu @ 0x2FFBC. Each caller then calls
 * fd2_close_intro_dialog_with_slide_out, which slides the panel out and
 * frees the three slide buffers allocated here.
 *
 * Opening the panel:
 *  - allocate the three SCREEN_SIZE slide buffers (accumulator, background
 *    snapshot, composed target); the malloc results are not checked;
 *  - copy the screen into the background snapshot and the snapshot into the
 *    composed target, so the panel is composed over the current screen;
 *  - reset the scroll offset and the cursor to the first slot;
 *  - draw the roster panel sprite (offset table entry at atlas +0x46 of the
 *    menu sprite atlas) into the composed target at row
 *    DIALOG_FRAME_BOTTOM_ROW, column WIDE_PANEL_MARGIN, and render the grid
 *    into it;
 *  - slide the panel in over 6 frames, frame 5 down to 0, with its top row
 *    at frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW.
 *
 * Input loop (fd2_wait_input_with_chapter_dialog_blink in mode
 * MENU_PANEL_ROSTER_GRID), until the result is no longer
 * MENU_SELECT_PENDING:
 *  - Right / Left move the cursor by one slot, Down / Up by one row of
 *    MENU_GRID_COLUMNS slots, staying within the
 *    data_fd2_shared_menu_party_member_count members; a key that cannot
 *    move does nothing. A move plays the cursor sound, scrolls the view by
 *    one row when the cursor leaves the MENU_GRID_VISIBLE_CELLS visible
 *    slots (fd2_animate_scroll_up_in_shop_dialog past the bottom,
 *    fd2_animate_scroll_down_in_shop_dialog above the top), and redraws the
 *    grid on screen.
 *  - Right and Down share the bottom-edge test (0x2E7CE), Left and Up the
 *    top-edge test (0x2E82C); all four share the redraw (0x2E7EA). The
 *    gotos below reproduce these shared tails.
 *  - Enter / Space confirm, Esc cancels.
 *
 * The cursor, scroll offset and member count are int32, so the edge tests
 * are signed (0x2E7DC JL, 0x2E837 JGE, 0x2E853 JL, 0x2E887 JLE); the Right
 * and Left tests are equality tests.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_party_roster_single_select_loop(void)
{
    int result;
    int scancode;
    int frame_iter;

    result = MENU_SELECT_PENDING;
    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, (void *)SCREEN_BASE,
            SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    data_fd2_ui_menu_scroll_offset = 0;
    data_fd2_ui_menu_cursor_idx = 0;
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
            *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46),
        SCREEN_PITCH);
    fd2_render_party_roster_grid(data_fd2_ui_menu_cursor_idx,
                                 (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    for (frame_iter = 5; frame_iter >= 0; frame_iter--) {
        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_ROSTER_GRID);
        if (scancode == SCANCODE_RIGHT) {
            if (data_fd2_shared_menu_party_member_count - 1 !=
                data_fd2_ui_menu_cursor_idx) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 1;
check_bottom_edge:
                /* Cursor below the visible slots: the grid moves up one row. */
                if (data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >
                    MENU_GRID_VISIBLE_CELLS - 1) {
                    data_fd2_ui_menu_scroll_offset =
                        data_fd2_ui_menu_scroll_offset + MENU_GRID_COLUMNS;
                    fd2_animate_scroll_up_in_shop_dialog();
                }
redraw_grid:
                fd2_render_party_roster_grid(data_fd2_ui_menu_cursor_idx,
                                             SCREEN_BASE);
            }
        } else if (scancode == SCANCODE_LEFT) {
            if (data_fd2_ui_menu_cursor_idx != 0) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 1;
check_top_edge:
                /* Cursor above the visible slots: the grid moves down one row. */
                if (data_fd2_ui_menu_cursor_idx < data_fd2_ui_menu_scroll_offset) {
                    data_fd2_ui_menu_scroll_offset =
                        data_fd2_ui_menu_scroll_offset - MENU_GRID_COLUMNS;
                    fd2_animate_scroll_down_in_shop_dialog();
                }
                goto redraw_grid;
            }
        } else if (scancode == SCANCODE_UP) {
            if (data_fd2_ui_menu_cursor_idx > MENU_GRID_COLUMNS - 1) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - MENU_GRID_COLUMNS;
                goto check_top_edge;
            }
        } else if (scancode == SCANCODE_DOWN) {
            if (data_fd2_ui_menu_cursor_idx <
                data_fd2_shared_menu_party_member_count - MENU_GRID_COLUMNS) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + MENU_GRID_COLUMNS;
                goto check_bottom_edge;
            }
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);

    return result;
}

/* ----------------------------------------------------------------
 * fd2_party_roster_class_select_loop @ 0x2E8CF  (1 caller:
 *   fd2_run_buy_item_menu @ 0x2F0B0)
 *
 * Recipient picker for a piece of equipment bought in a shop. Slides in a
 * one-column roster panel that lists only the candidate members (those who
 * can equip the item), each row previewing the AP / DP / hit / evade the
 * member would have with the item equipped, and lets the player move the
 * cursor until a confirm or cancel key ends the loop. Returns an
 * enum menu_select_result: MENU_SELECT_CONFIRMED for Enter or Space,
 * MENU_SELECT_CANCELLED for Esc; the chosen row is left in
 * data_fd2_ui_menu_cursor_idx (an index into the candidate array).
 *
 * candidate_count is the number of candidates, candidate_array_ptr the
 * address of the caller's candidate byte array (runtime character indices)
 * and item_id the item being bought. All three are passed unchanged to
 * fd2_render_party_roster_with_item_stat_preview on every redraw;
 * candidate_count also bounds the cursor.
 *
 * Setup: allocates the three shared screen-sized slide buffers
 * (accumulator, background snapshot, composed target), snapshots the VGA
 * screen into the background buffer and copies it into the composed
 * target, resets the scroll offset and cursor to 0, draws the panel frame
 * (sprite at atlas offset-table entry +0x46) and the first page of the
 * roster into the composed target, and slides the panel in over six frames
 * (panel top row DIALOG_FRAME_BOTTOM_ROW + frame * DIALOG_SLIDE_ROWS_PER_FRAME,
 * frame 5 down to 0).
 *
 * Input loop (fd2_wait_input_with_chapter_dialog_blink in
 * MENU_PANEL_PORTRAIT_ROW mode): Down moves the cursor one row unless it is
 * on the last candidate, Up one row unless it is on the first; each move
 * plays the cursor sound, scrolls the visible window of
 * MENU_PORTRAIT_ROW_VISIBLE_CELLS rows by one row (with the shop dialog
 * scroll animation) when the cursor leaves it, and redraws the roster
 * straight to the screen. Enter / Space confirm, Esc cancels, every other
 * key is ignored.
 *
 * The function does not free the three buffers: the caller closes the panel
 * with fd2_close_intro_dialog_with_slide_out, which uses and frees them.
 * The original ends with JMP 0x2D3F8 into the register-restore tail of
 * fd2_load_chapter_shop_item_ids (MOV EAX,ESI; POP ...; RET); that shared
 * tail is the compiler merging identical epilogues, so a plain return is
 * written here.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_party_roster_class_select_loop(uint32 candidate_count,
                                       uint32 candidate_array_ptr, uint32 item_id)
{
    int result;
    int scancode;
    int frame_iter;
    uint32 panel_sprite;

    result = MENU_SELECT_PENDING;
    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, (void *)SCREEN_BASE,
            SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    data_fd2_ui_menu_scroll_offset = 0;
    data_fd2_ui_menu_cursor_idx = 0;

    /* Panel frame: the atlas sprite whose byte offset is stored at
     * atlas + 0x46 (entry 0x10 of the offset table at +6). Kept in a
     * local: the original computes the sprite address before pushing the
     * pitch argument (0x2E95A-0x2E967); written inline in the call, the
     * pitch is pushed first. */
    panel_sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
        *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        panel_sprite, SCREEN_PITCH);
    fd2_render_party_roster_with_item_stat_preview(
        candidate_count, candidate_array_ptr, item_id,
        data_fd2_ui_menu_cursor_idx,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    for (frame_iter = 5; frame_iter >= 0; frame_iter--) {
        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW);
        if (scancode == SCANCODE_DOWN) {
            if (candidate_count - 1 != data_fd2_ui_menu_cursor_idx) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx++;
                if (data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset
                        >= MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
                    data_fd2_ui_menu_scroll_offset++;
                    fd2_animate_scroll_up_in_shop_dialog();
                }
                /* The Up branch jumps here too (0x2EA59, 0x2EA66). */
redraw_roster:
                fd2_render_party_roster_with_item_stat_preview(
                    candidate_count, candidate_array_ptr, item_id,
                    data_fd2_ui_menu_cursor_idx, SCREEN_BASE);
            }
        } else if (scancode == SCANCODE_UP) {
            if (data_fd2_ui_menu_cursor_idx != 0) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx--;
                if (data_fd2_ui_menu_cursor_idx < data_fd2_ui_menu_scroll_offset) {
                    data_fd2_ui_menu_scroll_offset--;
                    fd2_animate_scroll_down_in_shop_dialog();
                }
                goto redraw_roster;
            }
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);

    return result;
}

/* ----------------------------------------------------------------
 * Global state owned by this translation unit.
 *
 * data_fd2_ui_menu_cursor_idx @ 0x53C57 (int32, 4 bytes, zero-init)
 *   Shared current-selection cursor index for the active modal menu
 *   (field command menu, options, settings, shop/inventory/spell/promote
 *   pickers, chapter-intro menu, etc). Runtime state: every menu-open
 *   site stores 0 here first, then key handlers bump it (e.g.
 *   fd2_settings_menu_input_step writes 0/1/2/3 for Home/Up/Left/Down,
 *   accessed as dword), and dispatch code reads it back. Never preset in
 *   the image; the linker places it in BSS (load-time zeroed).
 * ---------------------------------------------------------------- */
int32 data_fd2_ui_menu_cursor_idx; /* cursor of the current menu: a menu_slot in cross menus, a dialog_choice after a yes/no prompt */

/* ----------------------------------------------------------------
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr @ 0x54147
 *   (uint8 * heap pointer, 4 bytes, zero-init)
 *
 *   Pointer to the chapter-intro / menu sprite atlas buffer loaded on
 *   demand from FDOTHER.DAT. The CONTINUE / chapter-intro /
 *   chapter-transition flows assign it the malloc'd buffer returned by
 *   fd2_load_dat_resource(FDOTHER, ..., entry), then later free() it and
 *   store 0 back. The atlas entry index depends on the screen: the CONTINUE
 *   dispatcher and chapter-transition menu use 0x0D; the chapter-intro menus
 *   reuse this same pointer with their own entries (main: 0x0C/0x1D/0x3F by
 *   cursor state, typeB: 0x0D, typeC: 0x0E). Write/free sites
 *   (e.g. fd2_main_menu_dispatcher @ 0x25F5D /
 *   0x260CF, fd2_chapter_transition_menu @ 0x2CCAF,
 *   fd2_run_chapter_intro_menu_main @ 0x2E3A7 / 0x2E694,
 *   fd2_run_chapter_intro_menu_typeB @ 0x2FCC1 / 0x2FF92,
 *   fd2_run_chapter_intro_menu_typeC @ 0x3076B).
 *
 *   Many render helpers read it as a base pointer and parse the atlas
 *   header (e.g. fd2_blit_money_digit_sprite @ 0x2D636:
 *   MOV EBX,[0x54147]; ADD EBX,[EBX+0x0E]; ADD EBX,4 -- sprite-record
 *   offset table at +0x0E). Cast to void * at the malloc/free sites;
 *   never preset in the image, so the linker places it in BSS
 *   (load-time zeroed).
 * ---------------------------------------------------------------- */
uint8 *data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_ui_menu_saved_cursor_idx @ 0x5414B (uint32, 4 bytes, zero-init)
 *   Persisted shop-menu cursor index, the saved companion to the live
 *   data_fd2_ui_menu_cursor_idx (0x53C57). fd2_run_buy_item_menu copies
 *   it into the live cursor before each panel re-open and snapshots the
 *   live cursor back into it after the input loop, so the highlight
 *   survives across the open/select/close dialog round trips
 *   (0x2F1B0: MOV EAX,[0x5414B]; MOV [0x53C57],EAX  and the reverse at
 *   0x2F1E9). The saved index is then used to fetch the chosen item id
 *   from the shop item-id array, e.g. 0x2F206:
 *   MOV EAX,[0x5414B]; MOVZX EBX,byte ptr [EAX+EBP*1] -- accessed as a
 *   full dword and treated as an unsigned offset into the byte array.
 *   fd2_run_chapter_intro_menu_main resets it on menu entry
 *   (0x2E4A1: MOV dword ptr [0x5414B],0x0). Never preset in the image,
 *   so the linker places it in BSS (load-time zeroed).
 * ---------------------------------------------------------------- */
uint32 data_fd2_ui_menu_saved_cursor_idx;

/* ----------------------------------------------------------------
 * data_fd2_ui_menu_saved_scroll_offset @ 0x5414F (int32, 4 bytes, zero-init)
 *   Persisted shop-menu scroll offset, the saved companion to the live
 *   data_fd2_ui_menu_scroll_offset (0x5412F). It pairs with the saved
 *   cursor index above: fd2_run_buy_item_menu copies it into the live
 *   scroll offset before each panel re-open and snapshots the live
 *   offset back into it after the input loop, so the visible scroll
 *   window survives across the open/select/close dialog round trips
 *   (0x2F1BA: MOV EAX,[0x5414F]; MOV [0x5412F],EAX  and the reverse at
 *   0x2F1F3: MOV EAX,[0x5412F]; MOV [0x5414F],EAX -- accessed as a full
 *   dword in every reference, never a byte/word slice).
 *   fd2_run_chapter_intro_menu_main resets it on menu entry alongside the
 *   saved cursor (0x2E4AB: MOV dword ptr [0x5414F],0x0). Never preset in
 *   the image, so the linker places it in BSS (load-time zeroed).
 * ---------------------------------------------------------------- */
int32 data_fd2_ui_menu_saved_scroll_offset;
