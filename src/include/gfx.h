#ifndef GFX_H
#define GFX_H

#include "common.h"

/* VGA mode 13h screen geometry: 320x200, one byte per pixel. Shared by the
 * screen itself and by every screen-sized (320-wide) off-screen buffer.
 * SCREEN_WIDTH and SCREEN_HEIGHT count pixels (bytes per row, rows);
 * SCREEN_PITCH is the distance in bytes between the starts of two
 * consecutive rows, passed as the row-stride argument of the blitters and
 * added to a row pointer to step one row down. */
enum screen_geometry {
    SCREEN_WIDTH  = 0x140,          /* 320 pixels, bytes per row */
    SCREEN_HEIGHT = 0xC8,           /* 200 rows */
    SCREEN_PITCH  = SCREEN_WIDTH    /* row stride of the screen and of 320-wide buffers */
};

/* VGA mode 13h video memory. SCREEN_BASE is the linear address of the visible
 * screen (pixel 0,0); the game reads and writes it directly. SCREEN_SIZE is
 * the byte count of one 320x200 screen: the size of every screen-sized
 * off-screen buffer and the length of every whole-screen copy or fill. */
enum screen_memory {
    SCREEN_BASE = 0xA0000,                      /* linear address of the VGA screen */
    SCREEN_SIZE = SCREEN_WIDTH * SCREEN_HEIGHT  /* 0xFA00 = 64000 bytes */
};

/* Linear address of the pixel at column x of row y in a buffer that starts at
 * base and whose rows are pitch bytes apart, e.g.
 * PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y). */
#define PIXEL_ADDR(base, pitch, x, y) ((base) + (y) * (pitch) + (x))

/* Battle scene geometry. The battlefield is drawn with square tiles of
 * TILE_SIZE pixels. The battle view shows 13 x 8 tiles (BATTLE_VIEW_WIDTH x
 * BATTLE_VIEW_HEIGHT pixels) and sits at column 4 of row 4 of the screen:
 * BATTLE_VIEW_SCREEN_OFFSET bytes into the screen or a screen-sized buffer.
 * The scene is composed in the work area, an off-screen buffer of
 * WORK_AREA_SIZE bytes whose rows are WORK_AREA_PITCH bytes apart; the top
 * left pixel of the view is WORK_AREA_VIEW_OFFSET bytes into it (row 72,
 * column 72). Snapshot and backup copies of the work area share its layout
 * and these constants. */
enum battle_view_geometry {
    TILE_SIZE                 = 0x18,                 /* 24 pixels: width and height of a battle tile, row stride of a packed tile image */
    BATTLE_VIEW_WIDTH         = 13 * TILE_SIZE,       /* 0x138 = 312 pixels, bytes per row */
    BATTLE_VIEW_HEIGHT        = 8 * TILE_SIZE,        /* 0xC0 = 192 rows */
    BATTLE_VIEW_PITCH         = BATTLE_VIEW_WIDTH,    /* row stride of a view-sized (312-wide) buffer */
    BATTLE_VIEW_SCREEN_OFFSET = 4 * SCREEN_PITCH + 4, /* 0x504: top left pixel of the view in a 320-wide buffer */
    WORK_AREA_PITCH           = 19 * TILE_SIZE,       /* 0x1C8 = 456 bytes: row stride of the work area */
    WORK_AREA_SIZE            = WORK_AREA_PITCH * 14 * TILE_SIZE, /* 0x25680 = 153216 bytes (336 rows) */
    WORK_AREA_VIEW_OFFSET     = 3 * TILE_SIZE * WORK_AREA_PITCH + 3 * TILE_SIZE /* 0x8088: top left pixel of the view in the work area */
};

/* Anchors in the work area. The battle view sits at column 4 of row 4 of the
 * screen and at WORK_AREA_VIEW_OFFSET in the work area, so the pixel shown at
 * screen (0,0) corresponds to WORK_AREA_SCREEN_OFFSET. Code that draws into
 * the work area with screen coordinates uses it as its origin:
 * PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, x, y). */
enum work_area_anchor {
    WORK_AREA_SCREEN_OFFSET = WORK_AREA_VIEW_OFFSET - 4 * WORK_AREA_PITCH - 4 /* 0x7964: screen (0,0) in the work area */
};

/* The battle view in tiles, and its top left pixel on the screen
 * (BATTLE_VIEW_SCREEN_OFFSET = BATTLE_VIEW_SCREEN_Y * SCREEN_PITCH +
 * BATTLE_VIEW_SCREEN_X). */
enum battle_view_tiles {
    BATTLE_VIEW_COLS     = BATTLE_VIEW_WIDTH / TILE_SIZE,  /* 13 */
    BATTLE_VIEW_ROWS     = BATTLE_VIEW_HEIGHT / TILE_SIZE, /* 8 */
    BATTLE_VIEW_SCREEN_X = 4,
    BATTLE_VIEW_SCREEN_Y = 4
};

/* Width in pixels, which is also the row stride, of the two-part parallax
 * background that fd2_load_chapter_background_layers builds in
 * data_fd2_graphics_static_bg_buffer_ptr for chapter indices 0x11, 0x15,
 * 0x16 and 0x1B, and that fd2_composite_battle_tile_map copies the battle
 * view out of. The two chapter pairs differ in height as well; only the
 * width is shared within a pair. */
enum parallax_bg_width {
    PARALLAX_BG_WIDTH_CH18_CH28 = 0x1CE, /* 462: chapter indices 0x11 and 0x1B */
    PARALLAX_BG_WIDTH_CH22_CH23 = 0x198  /* 408: chapter indices 0x15 and 0x16 */
};

/* Height in rows of the two-part parallax background that
 * fd2_load_chapter_background_layers builds in
 * data_fd2_graphics_static_bg_buffer_ptr: the buffer is width * height
 * bytes (width from enum parallax_bg_width), the top half sprite is drawn
 * at row 0 and the bottom half at row height / 2. */
enum parallax_bg_height {
    PARALLAX_BG_HEIGHT_CH18 = 0xE2,  /* 226: chapter index 0x11 */
    PARALLAX_BG_HEIGHT_CH22 = 0x114, /* 276: chapter index 0x15 */
    PARALLAX_BG_HEIGHT_CH23 = 0x100, /* 256: chapter index 0x16 */
    PARALLAX_BG_HEIGHT_CH28 = 0xF4   /* 244: chapter index 0x1B */
};

/* Battle character sprites have this many frames per facing. The animation
 * phase cycles 0..3; phase 3 has no frame of its own, so readers either fold
 * it back to frame 1 or hold frame 2. */
enum char_sprite_layout {
    CHAR_SPRITE_FRAMES_PER_FACING = 3
};

/* Render mode of fd2_paint_char_sprite_at_world_with_mode. The callers
 * flash a character by painting it as a silhouette for one frame and then
 * painting it normally again. Any other value paints nothing. */
enum char_sprite_paint_mode {
    CHAR_SPRITE_PAINT_NORMAL     = 0, /* the sprite's own pixels (fd2_tile_blit_24x24_passthrough) */
    CHAR_SPRITE_PAINT_SILHOUETTE = 2  /* every opaque pixel in one colour (fd2_tile_blit_24x24_solid_color) */
};

/* fd2_tick_chapter_palette_animation steps the two chapter animation phases
 * (data_fd2_graphics_chapter_ambient_palette_anim_idx,
 * data_fd2_graphics_chapter_walk_anim_alt_palette_idx) through this many
 * values. */
enum chapter_palette_anim {
    CHAPTER_PALETTE_ANIM_PHASE_COUNT = 4
};

/* Cinematic composite area. The battle, spell, promotion and ending
 * cinematics compose their frames in an off-screen buffer whose rows are
 * COMPOSITE_AREA_PITCH bytes apart: two 320-wide screens side by side, the
 * right one starting SCREEN_WIDTH bytes into each row. Copying a 320x200
 * window out of it at a moving start column slides one screen into the
 * other. COMPOSITE_AREA_SIZE is the byte count of the 640x200 buffer. */
enum composite_area_geometry {
    COMPOSITE_AREA_PITCH = 2 * SCREEN_WIDTH,                    /* 0x280 = 640 bytes: row stride of the composite area */
    COMPOSITE_AREA_SIZE  = COMPOSITE_AREA_PITCH * SCREEN_HEIGHT /* 0x1F400 = 128000 bytes (200 rows) */
};

/* Combat hit shake layout. fd2_execute_combat_hit_cinematic reuses the
 * COMPOSITE_AREA_SIZE composite buffer with rows HIT_SHAKE_AREA_PITCH bytes
 * apart. Each sub-frame copies the 320x200 frame to
 * HIT_SHAKE_AREA_SCREEN_OFFSET (column and row HIT_SHAKE_AREA_MARGIN), draws
 * the attacker there and the defender displaced by the shake tables, and
 * copies the 320x200 window at the same offset back to the screen. The
 * window has HIT_SHAKE_AREA_MARGIN spare columns on each side and
 * HIT_SHAKE_AREA_MARGIN spare rows above it. */
enum hit_shake_area_geometry {
    HIT_SHAKE_AREA_MARGIN        = 0x28,                                     /* 40 pixels */
    HIT_SHAKE_AREA_PITCH         = SCREEN_WIDTH + 2 * HIT_SHAKE_AREA_MARGIN, /* 0x190 = 400 bytes: row stride of the shake layout */
    HIT_SHAKE_AREA_SCREEN_OFFSET = HIT_SHAKE_AREA_MARGIN * HIT_SHAKE_AREA_PITCH
                                   + HIT_SHAKE_AREA_MARGIN                   /* 0x3EA8: screen (0,0) in the shake layout */
};

/* Horizontal extent of the screen-wide panels: WIDE_PANEL_WIDTH bytes per
 * row from column WIDE_PANEL_MARGIN, leaving WIDE_PANEL_MARGIN columns on
 * each side (columns 5..314). Shared by the dialog band and the lower panel
 * of the character status screen. */
enum wide_panel_geometry {
    WIDE_PANEL_MARGIN = 5,                                   /* first column */
    WIDE_PANEL_WIDTH  = SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN /* 0x136 = 310 bytes per row */
};

/* Upper panels of the character status screen, STATUS_PANEL_HEIGHT rows high
 * from row 7: the left panel (fd2_paint_status_panel_layer_left) from column
 * 5, the right panel (fd2_paint_status_panel_layer_right) from column 0x5C. */
enum status_panel_geometry {
    STATUS_PANEL_HEIGHT      = 0x56,  /* 86 rows */
    STATUS_PANEL_LEFT_WIDTH  = 0x56,  /* 86 bytes per row */
    STATUS_PANEL_RIGHT_WIDTH = 0xDF   /* 223 bytes per row: columns 0x5C..0x13A */
};

/* Lower panel of the character status screen: STATUS_PANEL_LOWER_HEIGHT
 * rows of WIDE_PANEL_WIDTH bytes from column WIDE_PANEL_MARGIN, at row 0x5E
 * when in place (fd2_slide_panel_up_partial_step). */
enum status_panel_lower_geometry {
    STATUS_PANEL_LOWER_HEIGHT = 0x66  /* 102 rows */
};

/* Rolling money digits (fd2_blit_money_digit_sprite). The digit images form
 * one strip MONEY_DIGIT_WIDTH bytes wide whose rows are MONEY_DIGIT_WIDTH
 * bytes apart; a sprite index is the first strip row of a digit image, and
 * each blit copies MONEY_DIGIT_HEIGHT rows. */
enum money_digit_geometry {
    MONEY_DIGIT_WIDTH  = 6,  /* pixels, bytes per row and row stride of the strip */
    MONEY_DIGIT_HEIGHT = 9   /* rows */
};

/* Byte stream of the run-encoded images decoded by
 * fd2_decode_dialog_pixel_byte (drawn by fd2_blit_sprite_with_decoded_pixels,
 * fd2_dialog_sprite_blit_normal and fd2_dialog_sprite_blit_mirrored after
 * the image_header). A byte 0..RUN_PIXEL_LITERAL_MAX is one pixel value. A
 * larger byte b is a run tag: the byte after it is the pixel value, drawn
 * (b - RUN_PIXEL_TAG_BASE) + 1 times (1..0x3F pixels). */
enum run_pixel_stream {
    RUN_PIXEL_LITERAL_MAX = 0xC0,                      /* largest byte that is a pixel value */
    RUN_PIXEL_TAG_BASE    = RUN_PIXEL_LITERAL_MAX + 1  /* 0xC1: first run tag; tag - RUN_PIXEL_TAG_BASE = pixels after the first */
};

/* palette_op of fd2_rle_blit_sprite and fd2_blit_indexed_sprite.
 * RLE_PALETTE_OP_PASSTHROUGH copies the sprite's pixel bytes unchanged. Any
 * other value is an encoded operation: when its low 16 bits exceed 0xFF, each
 * pixel becomes ((src + bits 8-15) & 7) + bits 0-7 (tint); otherwise every
 * opaque pixel becomes the byte in bits 0-7 (silhouette). */
enum rle_palette_op {
    RLE_PALETTE_OP_PASSTHROUGH = -1
};

/* Tinted 24x24 tiles (fd2_tile_blit_24x24_with_tint_offset) colour every
 * opaque pixel from a ramp of TINT_RAMP_COLOR_COUNT palette entries:
 * color_base + ((pixel + tint_offset) & (TINT_RAMP_COLOR_COUNT - 1)). */
enum tint_ramp {
    TINT_RAMP_COLOR_COUNT = 8
};

/* Dimmed 24x24 tiles (fd2_tile_blit_24x24_dimmed_grayscale) colour every
 * opaque pixel from the ramp of TINT_RAMP_COLOR_COUNT palette entries that
 * starts at DIMMED_TILE_RAMP_FIRST_COLOR:
 * DIMMED_TILE_RAMP_FIRST_COLOR + (pixel & (TINT_RAMP_COLOR_COUNT - 1)). */
enum dimmed_tile_ramp {
    DIMMED_TILE_RAMP_FIRST_COLOR = 0x18  /* palette entries 0x18..0x1F */
};

/* Combat panel HP bar. fd2_render_combat_hp_bar_segments draws the bar as
 * one-pixel-wide segments, one per column. A bar with n filled segments
 * (n > 0) has its fill in columns 0..n and its right end in column
 * HP_BAR_FULL_SEGMENTS; the callers scale current HP against maximum HP so
 * that full HP gives n = HP_BAR_FULL_SEGMENTS. */
enum hp_bar_geometry {
    HP_BAR_FULL_SEGMENTS = 0x46 /* 70: filled segment count of a full bar, index of the bar's last column */
};

/* Combat panel of fd2_render_combat_combatant_panels: its top left corner is
 * the combatant's combat_bubble_pos (screen coordinates), and its HP bar
 * starts COMBAT_PANEL_HP_BAR_X columns right of and COMBAT_PANEL_HP_BAR_Y
 * rows below that corner. */
enum combat_panel_geometry {
    COMBAT_PANEL_HP_BAR_X = 7, /* first column of the HP bar in the panel */
    COMBAT_PANEL_HP_BAR_Y = 6  /* row of the HP bar in the panel */
};

/* VGA DAC palette: 256 entries, each with 6-bit R, G and B components. */
enum vga_dac {
    VGA_DAC_ENTRY_COUNT   = 0x100, /* palette entries (indices 0..0xFF) */
    VGA_DAC_LAST_INDEX    = 0xFF,  /* last palette index; 0..VGA_DAC_LAST_INDEX is the whole palette */
    VGA_DAC_COMPONENT_MAX = 0x3F,  /* largest value of a 6-bit component */
    VGA_DAC_LEVEL_COUNT   = 0x40   /* levels of a component; as a brightness amount it clamps every component (to 0 when subtracted) */
};

/* VGA DAC I/O ports, the port argument of outp. Writing an index to
 * VGA_DAC_WRITE_INDEX_PORT selects a palette entry; the next three writes to
 * VGA_DAC_DATA_PORT set its R, G and B components in that order. */
enum vga_dac_port {
    VGA_DAC_WRITE_INDEX_PORT = 0x3C8, /* palette entry to write next */
    VGA_DAC_DATA_PORT        = 0x3C9  /* R, G, B of the selected entry, one write each */
};

/* Blend scale of fd2_interpolate_palette_range_toward_color: a blend of
 * PALETTE_BLEND_FULL writes the base palette, a blend of 0 the target colour. */
enum palette_blend {
    PALETTE_BLEND_FULL = 0x28
};

/* Palette-cycle animation of fd2_update_palette_cycle_anim: the frame index
 * data_fd2_animation_palette_cycle_frame_idx wraps to 0 at
 * PALETTE_CYCLE_FRAME_COUNT; every frame rewrites the PALETTE_CYCLE_ENTRY_COUNT
 * palette entries that start at PALETTE_CYCLE_FIRST_INDEX. */
enum palette_cycle {
    PALETTE_CYCLE_FRAME_COUNT = 16,
    PALETTE_CYCLE_FIRST_INDEX = 0xE0, /* first palette index of the cycled range (0xE0..0xEF) */
    PALETTE_CYCLE_ENTRY_COUNT = 16    /* palette entries written per frame */
};

/* Palette-remap tables: FDOTHER.DAT resource 3, pointed to by
 * data_fd2_tile_anim_table_base. A 6-byte header ("LMI1", uint16 table
 * count 23) is followed at +6 by 4-byte offsets from the start of the
 * buffer; entry i locates 256-byte remap table i (palette index to palette
 * index). Tables 0..0x0A brighten toward white; 0x0B..0x0E tint toward red,
 * 0x0F..0x12 toward blue and 0x13..0x16 toward white. Each group runs from
 * strongest to weakest. */
enum palette_remap_ramp {
    PALETTE_REMAP_RED_RAMP   = 0x0B, /* first (strongest) of the 4 red-tint tables */
    PALETTE_REMAP_BLUE_RAMP  = 0x0F, /* first (strongest) of the 4 blue-tint tables */
    PALETTE_REMAP_WHITE_RAMP = 0x13  /* first (strongest) of the 4 white-tint tables */
};

/* Sprite indices of the cursor sprite sheet, FDOTHER.DAT[1]
 * (data_fd2_cursor_highlight_sprite_sheet_ptr), which main loads once: 24x24
 * RLE sprites, each a 3-pixel line drawn on the sides or in the corners of
 * one tile. fd2_paint_cursor_overlay_pattern outlines an effect area with
 * them: a tile on the rim of the area gets the sides that face outside
 * (OPEN_*, EDGES_*), an inner tile gets a 3x3 mark in each corner where the
 * outline turns (CORNERS_*, CORNER_*). Exception: the centre tile of
 * CURSOR_OVERLAY_AREA_2 and CURSOR_OVERLAY_AREA_3 gets CURSOR_SPRITE_BOX.
 * Index 0x13 is blank and unused. */
enum cursor_sprite {
    CURSOR_SPRITE_BRACKETS          = 0x00, /* four corner brackets: the plain cursor (CURSOR_OVERLAY_CURSOR_ONLY) */
    CURSOR_SPRITE_BOX               = 0x01, /* all four sides: CURSOR_OVERLAY_AREA_0, and the centre of areas 2 and 3 */
    CURSOR_SPRITE_OPEN_BOTTOM       = 0x02, /* top, left and right sides: top tip of a diamond */
    CURSOR_SPRITE_OPEN_RIGHT        = 0x03, /* top, left and bottom sides: left tip */
    CURSOR_SPRITE_OPEN_LEFT         = 0x04, /* top, right and bottom sides: right tip */
    CURSOR_SPRITE_OPEN_TOP          = 0x05, /* left, right and bottom sides: bottom tip */
    CURSOR_SPRITE_EDGES_TOP_LEFT    = 0x06, /* top and left sides: upper-left rim */
    CURSOR_SPRITE_EDGES_TOP_RIGHT   = 0x07, /* top and right sides: upper-right rim */
    CURSOR_SPRITE_EDGES_BOTTOM_LEFT = 0x08, /* left and bottom sides: lower-left rim */
    CURSOR_SPRITE_EDGES_BOTTOM_RIGHT = 0x09, /* right and bottom sides: lower-right rim */
    CURSOR_SPRITE_CORNERS_TOP       = 0x0A, /* marks in the top-left and top-right corners */
    CURSOR_SPRITE_CORNERS_LEFT      = 0x0B, /* marks in the top-left and bottom-left corners */
    CURSOR_SPRITE_CORNERS_RIGHT     = 0x0C, /* marks in the top-right and bottom-right corners */
    CURSOR_SPRITE_CORNERS_BOTTOM    = 0x0D, /* marks in the bottom-left and bottom-right corners */
    CURSOR_SPRITE_CORNERS_ALL       = 0x0E, /* marks in all four corners: centre of CURSOR_OVERLAY_AREA_1 */
    CURSOR_SPRITE_CORNER_TOP_LEFT   = 0x0F, /* mark in the top-left corner only */
    CURSOR_SPRITE_CORNER_TOP_RIGHT  = 0x10, /* mark in the top-right corner only */
    CURSOR_SPRITE_CORNER_BOTTOM_LEFT = 0x11, /* mark in the bottom-left corner only */
    CURSOR_SPRITE_CORNER_BOTTOM_RIGHT = 0x12 /* mark in the bottom-right corner only */
};

/* Values of data_fd2_ui_terrain_hud_panel_offset: the x offset in pixels of
 * the terrain-info panel inside the battle view, chosen by
 * fd2_render_terrain_info_hud_panel so the panel does not cover the cursor. */
enum terrain_hud_panel_x {
    TERRAIN_HUD_PANEL_X_LEFT  = 1,
    TERRAIN_HUD_PANEL_X_RIGHT = 0xF2
};

/* fd2_render_terrain_info_hud_panel keeps the terrain-info panel off the
 * battle cursor. The panel is drawn from pixel row 0x9D of the battle view
 * and covers tile rows 6-7; at TERRAIN_HUD_PANEL_X_LEFT it covers tile
 * columns 0-2, at TERRAIN_HUD_PANEL_X_RIGHT (pixel column 0xF2) columns
 * 10-12. Compared with data_fd2_battle_cursor_screen_y and _x. */
enum terrain_hud_cursor_zone {
    TERRAIN_HUD_CLEAR_ROW_LAST             = 5, /* last tile row above the panel */
    TERRAIN_HUD_LEFT_PANEL_COLS            = 3, /* tile columns covered by the panel at the left */
    TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST = 9  /* last tile column left of the panel at the right */
};

/* fd2_render_decimal_number_to_buffer draws digit i of a number
 * i * DECIMAL_DIGIT_ADVANCE pixels right of the start. */
enum decimal_number_geometry {
    DECIMAL_DIGIT_ADVANCE = 6  /* pixels from one digit to the next */
};

/* HP and MP bars drawn by fd2_render_horizontal_bar_segments (character
 * status screen, mini status panel): one-pixel-wide segments, one per
 * column. With n filled segments (n > 0) the fill covers columns 0..n; an
 * empty bar has its right cap in column STAT_BAR_FULL_SEGMENTS. The callers
 * scale the current value against the maximum so that a full value gives
 * n = STAT_BAR_FULL_SEGMENTS. */
enum stat_bar_geometry {
    STAT_BAR_FULL_SEGMENTS = 0x66  /* 102: filled segment count of a full bar, index of the bar's last column */
};

/* highlight_slot of fd2_render_inventory_item_grid: the raw slot index
 * (0-7) whose item name is drawn in the selected text colour, or this value
 * to draw every name in the normal colour. */
enum inventory_grid_highlight {
    INVENTORY_GRID_NO_HIGHLIGHT = -1
};

/* selected_option of fd2_render_title_menu_options: the title main menu
 * option drawn selected, or this value to draw every option unselected (the
 * blink when an option is chosen). */
enum title_menu_highlight {
    TITLE_MENU_NO_HIGHLIGHT = -1
};

/* Sprite indices of the UI sprite sheet FDOTHER.DAT[5]
 * (data_fd2_ui_anim_sprite_sheet_ptr, FDOTHER_UI_ANIM_SPRITES). Colours are
 * those of the FDOTHER.DAT[0] base palette. A digit set holds '0'..'9' from
 * its first sprite on and a "???" sprite at + UI_DIGIT_SET_OVERFLOW, which
 * fd2_render_decimal_number_to_buffer draws for a 3-digit value above 999. */
enum ui_sprite {
    UI_SPRITE_FRAME_CORNER_TOP_LEFT     = 0x01, /* 3x3 corners of the dialog frame (fd2_assemble_dialog_frame_layered) */
    UI_SPRITE_FRAME_CORNER_TOP_RIGHT    = 0x02,
    UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT  = 0x03,
    UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT = 0x04,
    UI_SPRITE_FRAME_TOP_FIRST           = 0x05, /* 16x3: first cell of the top edge */
    UI_SPRITE_FRAME_TOP_LAST            = 0x06, /* 16x3: last cell of the top edge */
    UI_SPRITE_FRAME_BOTTOM_FIRST        = 0x07, /* 16x3: first cell of the bottom edge */
    UI_SPRITE_FRAME_BOTTOM_LAST         = 0x08, /* 16x3: last cell of the bottom edge */
    UI_SPRITE_FRAME_TOP                 = 0x09, /* 16x3: top edge cells between the first and the last */
    UI_SPRITE_FRAME_LEFT                = 0x0A, /* 3x16: left edge rows between the first and the last */
    UI_SPRITE_FRAME_RIGHT               = 0x0B, /* 3x16: right edge rows between the first and the last */
    UI_SPRITE_FRAME_BOTTOM              = 0x0C, /* 16x3: bottom edge cells between the first and the last */
    UI_SPRITE_FRAME_FILL                = 0x0D, /* 16x16: inside of the frame; also erases the prompt arrow */
    UI_SPRITE_FRAME_LEFT_FIRST          = 0x0E, /* 3x16: first row of the left edge */
    UI_SPRITE_FRAME_RIGHT_FIRST         = 0x0F, /* 3x16: first row of the right edge */
    UI_SPRITE_FRAME_LEFT_LAST           = 0x10, /* 3x16: last row of the left edge */
    UI_SPRITE_FRAME_RIGHT_LAST          = 0x11, /* 3x16: last row of the right edge */
    UI_SPRITE_PROMPT_ARROW              = 0x12, /* first of the UI_PROMPT_ARROW_FRAME_COUNT frames of the blinking "more" arrow */
    UI_SPRITE_HP_BAR_START              = 0x17, /* HP bar: left end; + 1 filled middle, + 2 right end of the fill */
    UI_SPRITE_HP_BAR_MIDDLE             = 0x18,
    UI_SPRITE_HP_BAR_END                = 0x19,
    UI_SPRITE_MP_BAR_START              = 0x1A, /* MP bar, same layout as the HP bar: 0x1A..0x1C */
    UI_SPRITE_BAR_EMPTY                 = 0x1D, /* empty segment of an HP or MP bar */
    UI_SPRITE_BAR_EMPTY_END             = 0x1E, /* right end of an HP or MP bar after empty segments */
    UI_SPRITE_DIGITS_WHITE              = 0x1F, /* white digit set: 0x1F..0x28, "???" 0x29 */
    UI_SPRITE_VALUE_UNKNOWN             = 0x29, /* "???" (UI_SPRITE_DIGITS_WHITE + UI_DIGIT_SET_OVERFLOW): an item with no value to show */
    UI_SPRITE_DIGITS_GREEN              = 0x2A, /* green digit set: 0x2A..0x33, "???" 0x34 */
    UI_SPRITE_TEAM_FLAG_ALLY            = 0x35, /* status panel flag of a unit not on TEAM_ENEMY */
    UI_SPRITE_TEAM_FLAG_ENEMY           = 0x36, /* status panel flag of a TEAM_ENEMY unit */
    UI_SPRITE_STATUS_ICON_FIRST         = 0x37, /* icon i (0..2) of status_turns[STATUS_POISON + i] */
    UI_SPRITE_ITEM_BOX_WEAPON           = 0x3B, /* box behind an item of type below ITEM_TYPE_ARMOR_FIRST */
    UI_SPRITE_ITEM_BOX_ARMOR            = 0x3C, /* box behind an item of type below ITEM_TYPE_CONSUMABLE */
    UI_SPRITE_ITEM_BOX_OTHER            = 0x3D, /* box behind any other item */
    UI_SPRITE_ITEM_BOX_WEAPON_EQUIPPED  = 0x3E, /* UI_SPRITE_ITEM_BOX_WEAPON of an equipped slot */
    UI_SPRITE_ITEM_BOX_ARMOR_EQUIPPED   = 0x3F, /* UI_SPRITE_ITEM_BOX_ARMOR of an equipped slot */
    UI_SPRITE_ICON_AP                   = 0x40, /* label before an attack value */
    UI_SPRITE_ICON_DP                   = 0x41, /* label before a defence value */
    UI_SPRITE_ICON_HP                   = 0x42, /* label before an HP amount */
    UI_SPRITE_ICON_MP                   = 0x43, /* label before an MP amount */
    UI_SPRITE_DEATH_ANIM_FIRST          = 0x44, /* frame 0 of the 12-frame death animation (0x44..0x4F) */
    UI_SPRITE_PHASE_BANNER_PLAYER       = 0x50, /* left part of the phase banner at the start of a player phase */
    UI_SPRITE_PHASE_BANNER_RIGHT        = 0x51, /* right part of the phase banner, shared by both phases */
    UI_SPRITE_PHASE_BANNER_ENEMY        = 0x52, /* left part of the phase banner at the start of the enemy phase */
    UI_SPRITE_TURN_BANNER_FIRST         = 0x53, /* frame 0 of the 9-frame turn-number banner */
    UI_SPRITE_TURN_BANNER_LAST          = 0x5B, /* frame 8: the fully drawn turn-number banner */
    UI_SPRITE_SPELL_LIST_MP             = 0x5C, /* label before the MP cost in the spell list */
    UI_SPRITE_TWO_DIGIT_OVERFLOW        = 0x5D, /* green "??" drawn for a 2-digit value above 99 */
    UI_SPRITE_FLOAT_DIGITS_WHITE        = 0x5E, /* white floating digits '0'..'9' 0x5E..0x67, "?" 0x68: damage and permanent item stat raises */
    UI_SPRITE_FLOAT_DIGITS_GREEN        = 0x69, /* green floating digits '0'..'9' 0x69..0x72, "?" 0x73: healing and temporary buffs */
    UI_SPRITE_FLOAT_MISS_M              = 0x74, /* floating "MISS" mark: 'M' (7x7) */
    UI_SPRITE_FLOAT_MISS_I              = 0x75, /* floating "MISS" mark: 'I' (5x7) */
    UI_SPRITE_FLOAT_MISS_S              = 0x76, /* floating "MISS" mark: 'S' (6x7), used for both the third and the fourth glyph */
    UI_SPRITE_DIGITS_YELLOW             = 0x77, /* yellow digit set: 0x77..0x80, "???" 0x81 */
    UI_SPRITE_TERRAIN_HUD_PANEL         = 0x82, /* backdrop of the terrain info panel (fd2_render_terrain_info_hud_panel) */
    UI_SPRITE_SIGN_PLUS                 = 0x83, /* "+" before a non-negative modifier */
    UI_SPRITE_SIGN_MINUS                = 0x84, /* "-" before a negative modifier */
    UI_SPRITE_OVERVIEW_CHAPTER_TURN     = 0x85, /* party overview: header behind the chapter and turn numbers */
    UI_SPRITE_OVERVIEW_CONDITIONS       = 0x86, /* party overview: panel behind the victory and defeat conditions */
    UI_SPRITE_OVERVIEW_TEAM_COUNTS      = 0x87, /* party overview: strip behind the per-team unit counts */
    UI_SPRITE_OVERVIEW_GOLD             = 0x88, /* party overview: box behind the party gold */
    UI_SPRITE_RECRUIT_LEFT_PANEL        = 0x89  /* recruitment screen: 86x86 image in the upper-left panel */
};

/* Distances and frame counts within the UI sprite sheet (enum ui_sprite). */
enum ui_sprite_layout {
    UI_DIGIT_SET_OVERFLOW       = 10, /* "???" sprite after '0'..'9' of a digit set */
    UI_ITEM_BOX_EQUIPPED_OFFSET = UI_SPRITE_ITEM_BOX_WEAPON_EQUIPPED - UI_SPRITE_ITEM_BOX_WEAPON, /* 3: added for an equipped slot */
    UI_PROMPT_ARROW_FRAME_COUNT = 2   /* frames of the blinking prompt arrow */
};

/* Sprite indices of the sheet at data_fd2_resource_portrait_sheet_ptr
 * (FDOTHER.DAT[6], FDOTHER_PORTRAIT_SPRITES) used by the combat panel and
 * fd2_animate_spell_full_screen_flash. */
enum portrait_sheet_sprite {
    PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST = 0x27, /* frame 0 of the 10-frame opening of the combat panel (0x27..0x30) */
    PORTRAIT_SHEET_COMBAT_PANEL            = 0x30, /* the opened combat panel, last frame of the opening */
    PORTRAIT_SHEET_SPELL_FLASH_A           = 0x4A, /* sprite composited on each target for the first flash image */
    PORTRAIT_SHEET_SPELL_FLASH_B           = 0x4B  /* sprite composited on each target for the second flash image */
};

/* Sprite indices of the title main-menu sheet FDOTHER.DAT[7]
 * (FDOTHER_TITLE_MENU_SPRITES). Sprite 0 is the full-screen panel; menu
 * option i (0..2) is drawn with sprite 2i + 1, or 2i + 2 while selected. */
enum title_menu_sprite {
    TITLE_MENU_SPRITE_NEW_GAME                  = 1,
    TITLE_MENU_SPRITE_NEW_GAME_SELECTED         = 2,
    TITLE_MENU_SPRITE_LOAD_SLOT                 = 3,
    TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED        = 4,
    TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE          = 5,
    TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED = 6
};

/* data_fd2_graphics_forced_tile_anim_frame while no frame is forced: the
 * tile-animation frame counter then advances with the BIOS tick. */
enum tile_anim_frame {
    TILE_ANIM_FRAME_NOT_FORCED = -1
};

/* fd2_composite_battle_tile_map advances the free-running tile-animation
 * frame counter once the BIOS tick is more than TILE_ANIM_ADVANCE_TICK_GAP
 * ticks past the last advance (every third tick), or has gone back. */
enum tile_anim_timing {
    TILE_ANIM_ADVANCE_TICK_GAP = 2
};

/* Font glyph geometry. fd2_blit_glyph_1bpp_with_outline draws one glyph of
 * the 1bpp font sheet into a cell GLYPH_WIDTH pixels wide and GLYPH_HEIGHT
 * rows high (one 16-bit word per row, 0x20 bytes per glyph); text renderers
 * advance the output address by GLYPH_WIDTH after each glyph. */
enum font_glyph_geometry {
    GLYPH_WIDTH  = 0x10,  /* 16 pixels: width of a font glyph cell */
    GLYPH_HEIGHT = 0x10   /* 16 rows: height of a font glyph cell */
};

/* Glyph index that fd2_blit_glyph_1bpp_with_outline does not draw: it only
 * fills the background (when bg_color is not 0). The font sheet entry with
 * this index holds an 'A', which this blitter therefore never shows. */
enum font_glyph_index {
    GLYPH_IDX_SKIPPED = 0x0A
};

/* fd2_render_summon_aura_sprite_ring draws a ring of
 * SUMMON_AURA_RING_SLOT_COUNT sprites, one per slot, whose frame counters are
 * data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[7..14]. A
 * slot draws sprite (group start + frame counter) while
 * 0 <= frame counter < SUMMON_AURA_RING_FRAME_COUNT; the two sprite groups
 * start at 0 and SUMMON_AURA_RING_FRAME_COUNT. */
enum summon_aura_ring_layout {
    SUMMON_AURA_RING_SLOT_COUNT  = 8,   /* slots: entries of the two ring tables */
    SUMMON_AURA_RING_FRAME_COUNT = 0xF  /* frames of each sprite group (sprites 0..14, 15..29) */
};

/* Fixed-point source coordinates of the scaled blitters
 * (fd2_blit_scaled_tile_map_view, fd2_blit_scaled_chapter_pose):
 * SCALED_BLIT_FP_PIXEL units are one source pixel, so a scale step of
 * SCALED_BLIT_FP_PIXEL draws at 1:1. */
enum scaled_blit_fixed_point {
    SCALED_BLIT_FP_PIXEL         = 0x80,                                 /* one source pixel */
    SCALED_BLIT_FP_TILE          = TILE_SIZE * SCALED_BLIT_FP_PIXEL,     /* 0xC00: one battle tile */
    SCALED_BLIT_FP_SCREEN_WIDTH  = SCREEN_WIDTH * SCALED_BLIT_FP_PIXEL,  /* 0xA000: width of a 320x200 source bitmap */
    SCALED_BLIT_FP_SCREEN_HEIGHT = SCREEN_HEIGHT * SCALED_BLIT_FP_PIXEL  /* 0x6400: height of a 320x200 source bitmap */
};

/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as
 * tile_data_table: entry y * SCALED_TILE_TABLE_COLS + x points to the
 * unpacked image of map tile (x, y) in the battle scene tile sheet
 * (data_fd2_battle_scene_tile_gfx_ptr). The callers malloc
 * SCALED_TILE_TABLE_SIZE bytes and fill only the entries of the map's tiles. */
enum scaled_tile_table_layout {
    SCALED_TILE_TABLE_COLS = 0x40,  /* entries per row */
    SCALED_TILE_TABLE_ROWS = 0x40,
    SCALED_TILE_TABLE_SIZE = SCALED_TILE_TABLE_COLS * SCALED_TILE_TABLE_ROWS * sizeof(uint32)  /* 0x4000 bytes */
};

#pragma pack(1)

/* glyph_blit_state @ 0x627A3 -- memory operands of the hand-written blitters.
 * fd2_blit_glyph_1bpp_with_outline stores its seven arguments here on entry
 * and reads six of them back (every field but bg_color).
 * fd2_blit_sprite_with_stride_setup stores only pitch, which
 * fd2_blit_sprite_with_stride_loop reads back as its row stride. Nothing else
 * touches the struct. */
typedef struct {
    uint16 pitch;          /* +0  bytes between the starts of two destination rows; shared by the glyph blitter and the stride-blit pair */
    uint8  fill_color;     /* +2  palette index of the glyph body */
    uint8  bg_color;       /* +3  palette index of the background fill (0 = no fill); stored only, the original tests the register copy and never reads it back */
    uint8  outline_color;  /* +4  palette index of the drop shadow */
    uint8 *dst_buf;        /* +5  top-left pixel of the 16x16 destination cell */
    uint8 *font_data;      /* +9  1bpp font sheet base (0x20 bytes per glyph) */
    uint32 glyph_idx;      /* +13 glyph index into the font sheet (GLYPH_IDX_SKIPPED is not drawn) */
} glyph_blit_state;

ASSERT_OFFSET(glyph_blit_state, pitch,         0);
ASSERT_OFFSET(glyph_blit_state, fill_color,    2);
ASSERT_OFFSET(glyph_blit_state, bg_color,      3);
ASSERT_OFFSET(glyph_blit_state, outline_color, 4);
ASSERT_OFFSET(glyph_blit_state, dst_buf,       5);
ASSERT_OFFSET(glyph_blit_state, font_data,     9);
ASSERT_OFFSET(glyph_blit_state, glyph_idx,     13);
ASSERT_SIZE(glyph_blit_state, 17);

/* data_fd2_graphics_sprite_blit_scaler_loop_state @ 0x627BA -- loop state of
 * fd2_blit_sprite_scaled_with_skip, kept in memory across output rows. */
typedef struct {
    uint32 dst_stride;      /* +0  bytes added to the destination per output row */
    uint16 rows_remaining;  /* +4  output rows still to draw (counts down to 0) */
} sprite_scaler_loop_state;

ASSERT_OFFSET(sprite_scaler_loop_state, dst_stride,     0);
ASSERT_OFFSET(sprite_scaler_loop_state, rows_remaining, 4);
ASSERT_SIZE(sprite_scaler_loop_state, 6);

/* One entry of a VGA DAC palette as loaded from FDOTHER.DAT (pointed to by
 * data_fd2_vga_palette_data_ptr): 6-bit components, 0..VGA_DAC_COMPONENT_MAX,
 * written to the DAC data port in this order. */
typedef struct {
    uint8 r;   /* +0 */
    uint8 g;   /* +1 */
    uint8 b;   /* +2 */
} vga_dac_color;

ASSERT_OFFSET(vga_dac_color, r, 0);
ASSERT_OFFSET(vga_dac_color, g, 1);
ASSERT_OFFSET(vga_dac_color, b, 2);
ASSERT_SIZE(vga_dac_color, 3);

/* Header of an image: the pixel data follows at +4, row after row. Raw
 * images (fd2_blit_sprite_raw_with_header, fd2_blit_sprite_with_stride_loop,
 * fd2_blit_sprite_scaled_with_skip), the mask of
 * fd2_blit_palette_remap_with_sprite_mask, the RLE images of
 * fd2_rle_blit_sprite and fd2_rle_blit_with_palette_remap, the run-encoded
 * images of enum run_pixel_stream, the 320x200 chapter backgrounds of
 * fd2_blit_buffer_with_per_row_offset and the money digit strip of
 * fd2_blit_money_digit_sprite all start with it. The hand-written blitters
 * use both fields as 16-bit counters; fd2_blit_indexed_sprite_with_alloc
 * and fd2_alloc_and_blit_indexed_sprite_chunk read them sign-extended. */
typedef struct {
    uint16 width;    /* +0  pixels per row */
    uint16 height;   /* +2  rows */
} image_header;

ASSERT_OFFSET(image_header, width,  0);
ASSERT_OFFSET(image_header, height, 2);
ASSERT_SIZE(image_header, 4);

/* Header of a battle tile sheet. In the FDSHAP.DAT tile sheet it is followed
 * by tile_count 4-byte offsets, one per 24x24 RLE tile, counted from the start
 * of the sheet; fd2_convert_battle_tiles_to_24px builds a sheet with the same
 * header followed by tile_count unpacked TILE_SIZE x TILE_SIZE tiles. */
typedef struct {
    uint16 tile_width;    /* +0  TILE_SIZE */
    uint16 tile_height;   /* +2  TILE_SIZE */
    uint16 tile_count;    /* +4  tiles in the sheet */
} tile_sheet_header;

ASSERT_OFFSET(tile_sheet_header, tile_width,  0);
ASSERT_OFFSET(tile_sheet_header, tile_height, 2);
ASSERT_OFFSET(tile_sheet_header, tile_count,  4);
ASSERT_SIZE(tile_sheet_header, 6);

/* Header of a block saved by fd2_save_screen_block_to_buffer and put back by
 * fd2_restore_screen_block_from_buffer. width * height pixel bytes follow,
 * row by row. */
typedef struct {
    uint16 width;    /* +0  pixels per row */
    uint16 height;   /* +2  rows */
    uint32 offset;   /* +4  byte offset of the block's top left pixel in its surface */
} saved_screen_block_header;

ASSERT_OFFSET(saved_screen_block_header, width,  0);
ASSERT_OFFSET(saved_screen_block_header, height, 2);
ASSERT_OFFSET(saved_screen_block_header, offset, 4);
ASSERT_SIZE(saved_screen_block_header, 8);

#pragma pack()

/* Battle preview screen (fd2_render_battle_scene_with_portrait_grid_layout):
 * tiles of the atlas passed as its first argument. */
enum battle_preview_layout {
    BATTLE_PREVIEW_DIGIT_TILE_BASE   = 0x40, /* tile of decimal digit d = base + d (the chapter number) */
    BATTLE_PREVIEW_PLAYER_TILE_COUNT = 6     /* player tiles drawn in the upper row */
};

/* Divisor of the band half-width of the filled-circle animation
 * (fd2_render_circle_anim_row, FDIV at 0x21A78; the original's literal is the
 * double at 0x501F0). */
#define CIRCLE_ANIM_DIVISOR 10.0
/* Radius factor to half-width scale of the fully filled middle band
 * (fd2_render_filled_circle_band_anim, FMUL at 0x220A3; the original's
 * literal is the double at 0x50208). */
#define CIRCLE_BAND_RADIUS_SCALE 1.6

/* ---- globals ---- */
extern uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;                        /* 0x53A4D  address of FDOTHER.DAT resource 1: uint16 width 24, height 24, sprite count, then one 4-byte offset per 24x24 sprite */

extern uint32 data_fd2_battle_tile_map_anim_frame_counter;              /* 0x53C1F */

extern void *data_fd2_battle_scene_tile_gfx_ptr;                                    /* 0x53A5D  FDSHAP.DAT tile sheet, an unpacked 24px tile sheet, or a work-area sized buffer */

extern uint32 data_fd2_ui_terrain_hud_panel_offset; /* enum terrain_hud_panel_x */ /* 0x51A0C */

extern uint32 data_fd2_graphics_forced_tile_anim_frame;                       /* 0x51A93  never written; not const, see its definition */
extern const uint8 data_fd2_graphics_tile_anim_palette_phase_lookup[20]; /* 0x51A97 */
extern uint32 data_fd2_graphics_bg_animation_frame_idx;                 /* 0x539FC */
/* per-frame BIOS-tick latches owned by fd2_composite_battle_tile_map (mutable) */
extern int32  data_fd2_battle_tile_anim_last_advance_tick;              /* 0x539F4 */
extern int32  data_fd2_battle_bg_anim_last_advance_tick;                /* 0x539F8 */
extern int32  data_fd2_graphics_battle_compose_flip_tick_latch;         /* 0x53A00 */
extern uint32 data_fd2_graphics_bg_anim_flip_flag;                      /* 0x53A40 */
extern uint8  data_fd2_graphics_char_sprite_shake_jitter_bit;          /* 0x53A04 */
extern int32  data_fd2_graphics_char_sprite_paint_jitter_tick_latch;    /* 0x53A08 */
extern uint32 data_fd2_graphics_chapter_walk_anim_alt_palette_idx;      /* 0x53C07 */
extern int32  data_fd2_graphics_chapter_ambient_palette_anim_idx;       /* 0x53C0B  signed: reader@0x121CF SAR/2 idiom */
extern uint32 data_fd2_graphics_chapter_ambient_palette_anim_tick_latch; /* 0x53C0F */
/* blit scratch state (verified game-side WRITE xrefs -> mutable, zero-init) */
extern glyph_blit_state data_fd2_graphics_glyph_blit_state;             /* 0x627A3 */
extern uint16 data_fd2_graphics_sprite_mask_blit_width;                 /* 0x6017B */
extern uint16 data_fd2_graphics_rle_blit_cur_width;                     /* 0x627B4 */
extern uint16 data_fd2_graphics_rle_blit_remaining_rows;                /* 0x627B6 */
extern sprite_scaler_loop_state data_fd2_graphics_sprite_blit_scaler_loop_state; /* 0x627BA */
extern uint16 data_fd2_graphics_sprite_blit_src_width;                  /* 0x627C0 */
extern uint16 data_fd2_graphics_sprite_blit_src_height;                 /* 0x627C2 */
extern uint16 data_fd2_graphics_sprite_blit_scale_num;                  /* 0x627C4 */
extern uint16 data_fd2_graphics_sprite_blit_scale_den;                  /* 0x627C6 */
/* Per-row x displacement table for the background shimmer / heat-haze blit
 * (fd2_blit_buffer_with_per_row_offset); a smooth 0..4..0..1 up/down ramp
 * cycled by row. One reader, no writers -> read-only const.
 * {2,3,3,4,4,4,3,3,2,1,1,0,0,0,1,1} */
extern const uint8 data_fd2_graphics_shimmer_offset_table_16b[16];      /* 0x627C8 */

extern int32  data_fd2_chapter_intro_dialog_anim_frame_idx;             /* 0x54133 */
extern uint32 data_fd2_chapter_intro_dialog_subframe_anim_counter;      /* 0x54153 */

extern vga_dac_color *data_fd2_vga_palette_data_ptr;                     /* 0x53A65  base palette, VGA_DAC_ENTRY_COUNT entries */

extern uint16 data_fd2_animation_palette_cycle_last_tick;               /* 0x60000 */
extern uint8  data_fd2_animation_palette_cycle_frame_idx;               /* 0x60002 */
extern const uint8 data_fd2_animation_palette_cycle_rgb_table[93];      /* 0x60003  93B */

extern uint8 *data_fd2_graphics_work_area_ptr;                         /* 0x53A49  work area the battle scene is composed in (WORK_AREA_SIZE bytes) */

extern uint32 data_fd2_ui_anim_sprite_sheet_ptr;                        /* 0x53A81 */

extern uint32 data_fd2_tile_anim_table_base;                            /* 0x53A6D  palette-remap tables (enum palette_remap_ramp) */

extern const char data_fd2_string_ui_render_decimal_format_template[6]; /* 0x51EBF  "%0.5d" */

extern uint32 data_fd2_resource_portrait_sheet_ptr;                     /* 0x53AD1 */

/* ---- src/gfx/blitspr.c ---- */
void fd2_blit_palette_remap_with_sprite_mask(uint8 *dst, uint16 *sprite_mask, uint32 stride, uint32 remap_table);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_blit_palette_remap_with_sprite_mask modify [eax ebx ecx edx];
void fd2_blit_indexed_sprite(uint32 sheet_ptr, uint32 frame_idx, uint32 dst_buf,
                             int32 dst_stride, uint32 palette_op);
void fd2_blit_battle_view_mosaic(uint32 block_size, void *dst_buf, const void *src_buf);
#pragma aux fd2_blit_battle_view_mosaic modify [eax ebx ecx edx];
void fd2_rle_blit_sprite(uint32 rle_stream, int32 dst_x, int32 dst_y,
                         uint32 dst_buf, int32 stride, uint32 palette_op);
#pragma aux fd2_rle_blit_sprite modify [eax ebx ecx edx];
void fd2_blit_glyph_1bpp_with_outline(uint32 font_data, uint32 glyph_idx, uint32 dst_buf, uint32 pitch, uint32 fill_color, uint32 outline_color, uint32 bg_color);
#pragma aux fd2_blit_glyph_1bpp_with_outline modify [eax ebx ecx edx];
void fd2_dialog_sprite_blit_normal(uint32 dst, uint32 sprite_hdr, uint32 stride);
#pragma aux fd2_dialog_sprite_blit_normal modify [eax ebx ecx edx];
void fd2_dialog_sprite_blit_mirrored(uint32 dst, uint32 sprite_hdr, uint32 stride);
#pragma aux fd2_dialog_sprite_blit_mirrored modify [eax ebx ecx edx];
void fd2_blit_sprite_raw_with_header(uint32 dst, uint32 sprite_hdr, uint32 stride);
#pragma aux fd2_blit_sprite_raw_with_header modify [eax ebx ecx edx];
void fd2_blit_sheet_sprite_at_offset(uint32 dst, uint32 dst_pitch, uint32 sheet, uint32 sprite_idx);
void fd2_blit_indexed_sprite_rle(uint32 dst, uint32 dst_pitch, uint32 sheet, uint32 sprite_idx);
void fd2_fill_screen_rect_with_byte(uint32 x, uint32 y, uint32 color, uint32 size);
void fd2_rle_blit_with_palette_remap(uint16 *rle_stream, int32 dst_x, int32 dst_y,
                                     int32 dst_buf, int32 stride, int32 palette_remap);
#pragma aux fd2_rle_blit_with_palette_remap modify [eax ebx ecx edx];
void fd2_blit_rectangle(uint32 dst, uint32 dst_pitch, uint32 src, uint32 src_pitch, uint32 row_bytes,
                        int32 row_count);
void fd2_blit_money_digit_sprite(uint32 dst_buf, uint32 dst_stride, uint32 sprite_idx);
uint32 fd2_alloc_and_blit_indexed_sprite_chunk(uint32 sheet_base, uint32 dst, uint32 surface_pitch, uint32 col_offset, uint32 row_idx, uint32 sprite_idx);
void fd2_restore_screen_block_from_buffer(uint32 saved_block, uint32 dst, uint32 stride);
#pragma aux fd2_restore_screen_block_from_buffer modify [eax ebx ecx edx];
void fd2_restore_block_loop(uint32 dst, uint32 src, uint32 stride);
/* The original body changes ECX, EDX, ESI and EDI without restoring them (ADR 0001; both
   versions in gfx/blitspr.c); the only caller restores them with POPAD. */
#pragma aux fd2_restore_block_loop modify [eax ecx edx esi edi];
void fd2_save_block_loop(uint32 src, uint32 dst, uint32 stride);
/* The original body changes ECX, EDX, ESI and EDI without restoring them (ADR 0001; both
   versions in gfx/blitspr.c); the only caller restores them with POPAD. */
#pragma aux fd2_save_block_loop modify [eax ecx edx esi edi];
void fd2_blit_sprite_with_stride_setup(uint32 dst, uint32 sprite_hdr, uint32 stride);
#pragma aux fd2_blit_sprite_with_stride_setup modify [eax ebx ecx edx];
void fd2_blit_sprite_with_stride_loop(uint32 dst_buf, uint32 sprite_hdr);
/* The original body changes EBX, ESI, EDI and BP without restoring them (ADR 0001; both versions
   in gfx/blitspr.c). EBP cannot be listed in modify; the only caller restores it with POPAD. */
#pragma aux fd2_blit_sprite_with_stride_loop modify [eax ebx ecx edx esi edi];
void fd2_blit_sprite_scaled_with_skip(uint32 sprite_hdr, uint32 dst_buf, uint32 stride, uint32 scale_num, uint32 scale_den);
void fd2_blit_buffer_with_per_row_offset(uint32 src_buf, uint32 *dst_buf, uint32 offset_idx);
#pragma aux fd2_blit_buffer_with_per_row_offset modify [eax ebx ecx edx];
void fd2_blit_sprite_with_decoded_pixels(uint32 dst, uint32 sprite_hdr, uint32 stride);
#pragma aux fd2_blit_sprite_with_decoded_pixels modify [eax ebx ecx edx];
uint16 fd2_decode_dialog_pixel_byte(uint16 state, uint8 **stream);
/* The original body advances its stream cursor in ESI without restoring it (ADR 0001; both
   versions in gfx/blitspr.c). */
#pragma aux fd2_decode_dialog_pixel_byte modify [eax ecx edx esi];
void fd2_save_screen_block_to_buffer(uint32 out_buf, uint32 width, uint32 height,
                                     uint32 src_base, uint32 src_offset, uint32 stride);
#pragma aux fd2_save_screen_block_to_buffer modify [eax ebx ecx edx];
saved_screen_block_header *fd2_blit_indexed_sprite_with_alloc(
    uint32 sprite_hdr, uint32 dst, uint32 dst_pitch, uint32 x, uint32 y);

/* ---- src/gfx/blittile.c ---- */
void fd2_blit_24x24_at_window_relative_pos(uint32 world_x, uint32 world_y, uint32 /* enum cursor_sprite */ sprite_idx);
void fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride);
#pragma aux fd2_tile_blit_24x24_passthrough modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_dimmed_grayscale(uint32 src, uint32 dst, uint32 stride);
#pragma aux fd2_tile_blit_24x24_dimmed_grayscale modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_with_remap_table(uint32 src, uint32 dst, uint32 stride, uint32 remap_table);
#pragma aux fd2_tile_blit_24x24_with_remap_table modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_solid_color(uint32 src, uint32 dst, uint32 color_or_stride, uint32 unused_color);
#pragma aux fd2_tile_blit_24x24_solid_color modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_with_tint_offset(uint32 rle_stream, uint32 dst_buf, uint32 stride, uint32 color_base, uint32 tint_offset);
#pragma aux fd2_tile_blit_24x24_with_tint_offset modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_remap(uint32 rle_stream, uint32 dst_buf, uint32 stride, uint32 palette_remap);
#pragma aux fd2_tile_blit_24x24_remap modify [eax ebx ecx edx];
void fd2_tile_blit_24x24_with_dialog_bg_fill(uint32 rle_stream, uint32 dst_buf, uint32 stride);
#pragma aux fd2_tile_blit_24x24_with_dialog_bg_fill modify [eax ebx ecx edx];
void fd2_blit_animated_tile_at_pos(uint32 buf, int32 tile_x, int32 tile_y);
void fd2_blit_scaled_tile_map_view(uint32 src_cx_fp, uint32 src_cy_fp, uint32 scale, uint32 tile_data_table);
void fd2_blit_scaled_chapter_pose(uint32 src_cx, uint32 src_cy, uint32 src_bitmap, int32 scale_fp_step);
void fd2_blit_24x24_tile_to_battle_grid_position(uint32 atlas_base, uint32 tile_index, uint32 dst_buffer, uint32 dst_row_stride, uint32 dst_x, uint32 dst_y);

/* ---- src/gfx/palette.c ---- */
void fd2_set_vga_palette_range(uint32 start_idx, uint32 end_idx, uint32 brightness_subtract);
void fd2_set_vga_palette_range_with_add(uint32 start_idx, uint32 end_idx, uint32 brightness_add);
void fd2_set_full_vga_palette_to_color(uint32 r, uint32 g, uint32 b);
void fd2_palette_overbright_settle_step_loop(uint32 start_intensity, uint32 step_delay_ms);
void fd2_interpolate_palette_range_toward_color(uint32 start_idx, uint32 end_idx, uint32 blend, uint32 target_r, uint32 target_g, uint32 target_b);
void fd2_apply_palette_remap_run(uint32 remap_table, uint32 byte_count, uint8 *buf);
#pragma aux fd2_apply_palette_remap_run modify [eax ebx ecx edx];
void fd2_fill_palette_blink_pattern_6byte(int input_index, uint32 output_buffer_addr);
void fd2_tick_chapter_palette_animation(void);
void fd2_update_palette_cycle_anim(void);
#pragma aux fd2_update_palette_cycle_anim modify [eax ebx ecx edx];
void fd2_play_palette_fade_in(void);
void fd2_play_palette_fade_to_black(void);

/* ---- src/gfx/rndmenu.c ---- */
void fd2_render_save_slot_grid(uint32 highlight_slot, uint32 surface_offset, uint8 *sav_decrypted_buf);
void fd2_render_chapter_intro_overlay(void);
void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 /* enum menu_panel_mode */ mode);
void fd2_render_shop_item_grid(uint32 item_count, uint8 *item_id_array, uint32 highlight_slot, int32 surface_offset, int32 sell_mode_flag);
void fd2_render_party_roster_grid(uint32 highlight_idx, uint32 surface_offset);
void fd2_render_party_roster_with_item_stat_preview(uint32 candidate_count, uint32 candidate_array_ptr, uint32 item_id, int32 highlight_idx, int32 surface_offset);
void fd2_render_promote_members_grid(uint32 candidate_count, uint32 surface_offset, uint32 highlight_idx, uint8 *candidate_idx_list);
void fd2_render_promote_candidates_grid(uint32 candidate_count, uint32 surface_offset, uint32 highlight_idx, uint8 *candidate_idx_list, uint8 *target_form_list);
void fd2_render_recruitment_select_screen(uint32 panel_buf, int32 required_count, uint32 sel_state, int32 cursor_idx);
void fd2_render_battle_scene_with_portrait_grid_layout(uint32 tile_atlas_base, uint32 src_framebuffer, uint32 chapter_id, uint8 *player_tiles, int32 enemy_count, uint8 *enemy_tiles, int32 cursor_slot);

/* ---- src/gfx/rndscene.c ---- */
void fd2_composite_battle_frame(int skip_palette_cycle);
int fd2_render_summon_aura_sprite_ring(int caster_unit_id, int sprite_sheet, int dst_buf_base, int row_stride, uint8 phase);
void fd2_render_circle_anim_row(int cx, int cy, int r, int scale_num, int start_row, int end_row, uint8 *palette_remap_src);
void fd2_render_filled_circle_band_anim(uint32 col_center, uint32 bottom_row, uint32 radius_factor, int top_row, int row_loop_end, int palette_remap_src);
void fd2_render_combatant_hp_bar_proportional(uint32 d, uint32 s, uint32 ci, uint32 st);
void fd2_render_combat_hp_bar_segments(uint32 dst_addr, uint32 stride, uint32 filled_count);
void fd2_render_combat_combatant_panels(uint32 xy_array_ptr, uint32 attacker_idx, uint32 defender_idx);
void fd2_paint_char_sprite_at_world_with_mode(uint32 ws, uint32 stride, uint32 ci, uint32 /* enum char_sprite_paint_mode */ mode, uint32 color);
void fd2_mark_opposing_unit_tiles(uint32 acting_team);
void fd2_render_phase_banner_frame(uint32 x_offset, uint32 banner_sprite_id);
void fd2_composite_battle_tile_map(uint32 dst_buf, uint32 dst_stride, uint32 n_cols, uint32 n_rows, uint32 win_origin_x, uint32 win_origin_y);
void fd2_composite_chars_with_spell_effect_overlay(uint32 dst_buf, uint32 n_targets, uint32 target_array, int fx_sprite_idx);
void fd2_paint_cursor_overlay_pattern(void);
void fd2_composite_all_chars_overlay(void);
void fd2_paint_char_sprite_at_world_pos(uint32 char_idx);
void fd2_redraw_terrain_tiles_under_chars(void);

/* ---- src/gfx/rndstat.c ---- */
void fd2_render_mini_char_status_panel(uint32 buf, uint32 stride, uint32 char_idx);
void fd2_render_party_status_overview_content(uint32 dst_surface, uint32 stride);
void fd2_paint_status_panel_layer_left(uint32 x_offset, uint32 dst_workspace, uint32 src_buffer);
void fd2_paint_status_panel_layer_right(uint32 y_offset, uint32 dst_workspace, uint32 src_buffer);
void fd2_render_status_screen_static_layout(uint32 char_idx, uint32 overlay_buffer);
void fd2_render_full_char_stat_panel(uint32 char_idx, uint32 overlay_buffer);
void fd2_render_inventory_item_grid(uint32 char_idx, int highlight_slot, uint32 dst_buf);
void fd2_paint_portrait_to_dialog_area(uint32 frame);
void fd2_render_horizontal_bar_segments(uint32 dst_offset, uint32 dst_pitch, uint32 filled_count, uint32 sprite_base);
void fd2_render_title_menu_options(uint32 sheet, int32 selected_option, int32 option_count);
void fd2_render_terrain_info_hud_panel(uint32 buf, uint32 stride);
void fd2_render_decimal_number_to_buffer(uint32 dst, uint32 dst_pitch, int32 value, uint32 digit_set, int32 digit_count);
void fd2_render_hp_or_mp_bar_proportional(uint32 dst_off, uint32 pitch, uint32 sprite_base, uint32 current, uint32 max);
void fd2_render_number_white_when_full(uint32 dst_off, uint32 pitch, uint32 current, uint32 max, uint32 digits);
void fd2_render_signed_modifier_with_icon(uint32 dst, uint32 stride, int32 modifier);

#endif /* GFX_H */
