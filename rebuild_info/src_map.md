# src/ 模組地圖

`src/` 的 `.c` 檔依系統分成 16 個資料夾，本文稱為模組；另一個資料夾 `src/include/` 放 header：每個模組一份同名的 `.h`，
加上共用的 `common.h` 與把它們全部引入的 `fd2.h`。本文列出每個模組有哪些檔案、可以在 Ghidra 中找哪些函式，以及說明它的
`program_info/` 文件。

位址都是 Ghidra 中 `FD2.LE` 的位址，也就是原版的位址，不是重建版的位址。要查名稱時，用 Ghidra MCP 的下列指令；
`name_pattern` 與 `name_substring` 比對的是名稱中的一段文字，不是正規表示式：

```
mcp__ghidra__search_functions(name_pattern="cursor_move")
mcp__ghidra__list_globals(name_substring="_effect_table")
```

## 命名規則

| 規則 | 說明 |
|---|---|
| 8.3 檔名 | `.c` 與 `.h` 的主檔名最多 8 個字元，副檔名最多 3 個字元。原因見 [`toolchain_quirks.md`](build_test/toolchain_quirks.md#檔名只能是-83)。目的檔的名稱由 `tools/fd2_build/build_fd2.py` 的 `src_obj_list()` 決定：主檔名去掉底線後取前 8 個字元，重複時在結尾加數字；唯一的例外是 `life/main.c`，目的檔是 `lifemain.obj`。 |
| 遊戲函式 | 一律以 `fd2_` 開頭。唯一的例外是 C 的進入點 `main`（`src/life/main.c`）：CRT 的 `__CMain` @ 0x45D4B 呼叫的就是這個名稱。 |
| 遊戲的全域資料 | 一律以 `data_fd2_` 開頭，Ghidra 與 `src/` 用同一個名稱；戰鬥的資料用 `data_fd2_battle_`。`src/` 中只在一個檔案內使用的 `static` 變數不一定有這個前綴，Ghidra 的標籤怎麼對上它們見 [`src_conventions.md`](src_conventions.md#ghidra-中寫法不同的資料)。 |
| 音效程式庫與 CRT | 不用 `fd2_`、`data_fd2_`。`AIL_` 是 Miles 音效程式庫；`MEM_`、`VMM_`、`DLL_`、`FILE_` 是它隨附的支援模組 `DLLLOAD.C`（`src/ail/dllload.c`），這個檔的函式、全域（`MEM_alloc`、`MEM_free`、`disk_err`）、參數與區域變數都沿用原廠名稱，只有含大寫的區域變數改成小寫。CRT 的函式用 Watcom 的原名或 `crt_` 開頭的名稱，見 [`symbol_inventory.md`](crt/symbol_inventory.md#crt-命名約定)。 |
| 其他識別字 | struct、欄位、參數、區域變數、常數與 enum 的命名，以及型別、常數、header 的寫法見 [`src_conventions.md`](src_conventions.md)。 |

Ghidra 中的每個函式依名稱歸入 `ail`、`crt`、`fd2`、`binary_artifact` 四類之一，見 [`pool_classification.md`](equivalence/pool_classification.md)。

## 模組對照

「Ghidra 中的代表」只挑幾個，不是全部。

| 模組 | `.c` 檔 | Ghidra 中的代表 | 說明文件 |
|---|---|---|---|
| `ail` | dllload | `MEM_alloc_DOS` @ 0x361CC、`VMM_lock` @ 0x36316、`DLL_load` @ 0x3647B、`FILE_read` @ 0x36955；全域 `MEM_alloc` @ 0x52758 | [`ail.md`](../program_info/ail.md)；程式庫本體見 [`ail/`](ail/_index.md)，編譯設定見 [`original_compiler.md`](original_compiler.md#音效程式庫的-dllloadc-模組) |
| `anim` | anicine, anicombt, anidec, aniend, anispell, anisummn, aniui, aniwalk | `fd2_walk_path_animation_loop` @ 0x13488、`fd2_animate_floating_damage_queue` @ 0x1DF58、`fd2_animate_bg_scroll_right_transition` @ 0x29C90 | [`anim.md`](../program_info/anim.md) |
| `audio` | audio | `fd2_set_bgm_track_with_fade` @ 0x25977、`fd2_play_sfx_with_handle` @ 0x25A96 | [`audio.md`](../program_info/audio.md)；底層的音效程式庫見 [`ail/`](ail/_index.md) |
| `battle` | battle, btl_ai, btl_aisc, btl_aitg, btl_init, btl_turn | `fd2_calculate_combat_hit_outcome` @ 0x29F72 | [`battle.md`](../program_info/battle.md) |
| `crt` | crt | 四個 `crt_equivalent_*`，例如 `crt_equivalent_fpe_default_handler` @ 0x3D26E | [`symbol_inventory.md`](crt/symbol_inventory.md#crt_equivalent_-具名清單)；不屬於遊戲系統，`program_info/` 沒有文件 |
| `dialog` | dialog | `fd2_display_dialog_scene` @ 0x15F84 | [`dialog.md`](../program_info/dialog.md) |
| `field` | chinit, chend1, chend2, chpost, chevt1, chevt2, chtrans | 開場 `fd2_chapter_04_init` @ 0x32FB2、結尾 `fd2_chapter_04_end` @ 0x231BC、勝敗判定 `fd2_chapter_02_post_action` @ 0x206C5、劇情事件 `fd2_chapter_event_handler_06__ch2_reinforcement` @ 0x34422、過場走位 `fd2_cutscene_event_trigger` @ 0x1366A | [`field.md`](../program_info/field.md)；各章的內容見 [`chapters/`](../chapters/_index.md)；`chtrans.c` 中章節之間的選單見 [`town_menu.md`](../program_info/town_menu.md) |
| `gfx` | blitspr, blittile, palette, rndmenu, rndscene, rndstat | `fd2_composite_battle_frame` @ 0x11CAC、`fd2_rle_blit_sprite` @ 0x4E63D、`fd2_apply_palette_remap_run` @ 0x4DB9C | [`gfx.md`](../program_info/gfx.md) |
| `input` | input | `fd2_wait_for_input_with_idle` @ 0x11AA8 | [`input.md`](../program_info/input.md) |
| `life` | main | `main` @ 0x25BF4、`fd2_main_menu_dispatcher` @ 0x25EBB | [`overview.md`](../program_info/overview.md) |
| `rsrc` | rsrc | `fd2_load_dat_resource` @ 0x111BA | [`rsrc.md`](../program_info/rsrc.md) |
| `save` | save | `fd2_save_current_state_to_slot` @ 0x30012、`fd2_save_crypt_buffer` @ 0x4DBD8、`fd2_save_compute_checksum` @ 0x4DBB9 | [`save.md`](../program_info/save.md) |
| `spell` | spell, spellcin, spelleff, spellsel | `fd2_cast_*`，例如 `fd2_cast_status_inflict_spell` @ 0x22D1B、`fd2_cast_screen_wide_spell_with_fade` @ 0x24618 | [`spell.md`](../program_info/spell.md)；戰鬥特寫與姿勢動畫見 [`anim.md`](../program_info/anim.md)，傷害公式見 [`battle.md`](../program_info/battle.md) |
| `table` | table, anitab, audtab, btltab, btltab2, btltab3, chtab, chtab2, chtab3, dlgtab, gfxtab, strtab, uitab, orphan | 存取函式 `fd2_get_item_effect_entry` @ 0x4E56C、`fd2_get_spell_effect_entry` @ 0x4E516；資料表 `data_fd2_battle_item_effect_table` @ 0x602AD、`data_fd2_battle_spell_effect_table` @ 0x619FD | [`table.md`](../program_info/table.md)：每張表在哪個檔案與位址、由哪個函式取用；欄位與數值見 [`assets/tables/`](../assets/tables/_index.md) |
| `ui_menu` | menu, menucfg, menufld, cursor, chintro, promote, shop, status | `fd2_game_main_loop` @ 0x117E7、`fd2_player_action_menu_loop` @ 0x18890、`fd2_cursor_move_up` @ 0x11B48 | 戰場上的操作（menu、cursor、menufld、menucfg，與 status 的一部分）見 [`ui_menu.md`](../program_info/ui_menu.md)；城鎮、商店、轉職與角色狀態畫面（chintro、shop、promote、status）見 [`town_menu.md`](../program_info/town_menu.md) |
| `util` | misc, noop, pathfnd | `fd2_delay_400ms` @ 0x353CC、`fd2_check_party_has_char_id` @ 0x33499、`fd2_pathfind_to_destination` @ 0x4E1A6 | [`util.md`](../program_info/util.md)（misc、noop）；移動範圍與尋路見 [`pathfind.md`](../program_info/pathfind.md)（pathfnd） |

原版各段位址放了什麼內容，見 [`le_layout.md`](link/le_layout.md)。
