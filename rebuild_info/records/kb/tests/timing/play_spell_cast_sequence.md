# tests/timing/play_spell_cast_sequence.md

判斷者：agent
commit：80db652fb

## L3-3 1:21e78941f614

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位置與四個參數 | src src/anim/anispell.c:568-569 fd2_play_spell_cast_sequence；ghidra 0x2A6D1, 0x2A87F, 0x2AAA9, 0x2AA6C fd2_play_spell_cast_sequence | 保留 | |
| 法術 9 是咒殺術 | src src/include/common.h:615；repo assets/proper_nouns.md:415 | 修改 | 原寫「死亡之咒」，名稱表正名是咒殺術 |
| 滑出 11 個畫格、滑回 8 個畫格，畫格之間沒有等待 | ghidra 0x2AB54-0x2ABE9, 0x2B27A-0x2B309 fd2_play_spell_cast_sequence | 修改 | 滑出範圍原寫到 0x2ABEC，那是 0x2ABE9 的 `JMP` 指令中間；原句也可讀成「滑出與滑回兩段之間沒有等待」，改清楚 |
| 其餘畫格畫完才等 1 個 tick，從當時的 tick 起算 | ghidra 0x2ACBA, 0x2AFC2, 0x2B1E2, 0x2B3F4 fd2_play_spell_cast_sequence；ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 修改 | 補上為什麼會影響畫格長度 |
| 最後一格之後是釋放與重新載入資源，再等 8 個 tick | ghidra 0x2B4C5-0x2B5A6 fd2_play_spell_cast_sequence | 修改 | 原寫其餘「每個」畫格都等 1 個 tick，漏了這個例外 |
| 未命中的路徑由另一份規格負責 | repo tests/timing/play_spell_cast_sequence_miss.md | 保留 | |

## L5-5 1:4b1443d6cae6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫 | repo tests/timing/play_spell_cast_sequence.md；repo tools/timing/spec.md | 保留 | |
| 目標清單借用的全域只有 `fd2_animate_combat_panels_open` 直接引用，其他函式從它回傳的位址讀，這份規格不會呼叫到它；本函式只經由第 4 個參數讀 | ghidra 0x1EB17, 0x1EB4C, 0x1EB68, 0x1EC20 fd2_animate_combat_panels_open；src src/battle/btl_ai.c:210-219；ghidra 0x53A30 data_fd2_battle_combat_panel_pos_pair；run 以 x86 模擬器從原版 CH02 待命快照執行規格的 24 個呼叫並記錄記憶體存取：這個全域沒有被寫入，讀取都在本函式與 `fd2_resolve_terrain_for_aoe_targets` 取目標編號的指令 | 修改 | 原寫「本函式與它呼叫的函式都不讀寫這個全域」，但目標清單就放在裡面，會經由參數讀到；HP 條等函式也會讀這個全域，用的是 `fd2_animate_combat_panels_open` 回傳的位址（0x1EC20） |
| 單位 12、20 是敵方，單位 2 是我方，都在快照中 | run 讀原版 CH02 待命快照的單位陣列：12、20 號的隊伍是 0，2 號是 2，HP 都大於 0 | 修改 | 補上隊伍 |

## L7-12 6:395817880c1b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫的順序、施法者、法術與目標數 | repo tests/timing/play_spell_cast_sequence.md；run 讀快照：1 號的隊伍是 2，11 號是 0 | 修改 | 原來沒有寫第一次呼叫是單位 1 施放法術 0，並改以「我方」說明單位 1 |
| 不是敵方的精靈表編號陣列只設定 0～8 項 | ghidra 0x2A784-0x2A792, 0x2AACB fd2_play_spell_cast_sequence | 保留 | 複製兩個 dword 加一個 byte，共 9 bytes |
| 遊戲中只有敵方單位會用法術 9 | run 掃描 FDFIELD.DAT 三十章的出場紀錄：會法術 9 的只有第 25、26 章的 0x6B 與第 29 章的 0x7F，隊伍都是 0；ghidra 0x626B3；ghidra 0x61DA1 | 保留 | 學會法術的表與角色初始法術都沒有法術 9 |
| 第一次呼叫走改載攻擊姿勢表的分支，之後跳過 | ghidra 0x2AA45-0x2AA5C fd2_play_spell_cast_sequence；data FIGANI.DAT[96]；run 模擬 24 個呼叫：只有第一個執行到 0x2AA4C | 修改 | 只改語句：原寫「走 0x2AA4A 跳過的分支」 |
| 亂數種子影響階段處理函式與震動方向 | ghidra 0x2AF40-0x2AF58 fd2_play_spell_cast_sequence；ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；run 模擬：`fd2_advance_rng_state` 的呼叫次數多於 0x2AF40 執行的次數，其餘來自處理函式 | 保留 | |
| 0x20 以上轉交召喚，0x18 與 0x1C～0x1F 轉交劍技 | ghidra 0x2A7B3-0x2A800 fd2_play_spell_cast_sequence；src src/anim/anispell.c:653-662 fd2_play_spell_cast_sequence | 修改 | 原來只說「兩個轉交分支與它們的邊界」，沒有說各轉交到哪裡 |
| 沒有走到飛行單位改用章節預設地形的分支 | ghidra 0x2A8D4-0x2A8DA fd2_play_spell_cast_sequence；ghidra 0x2B641-0x2B647 fd2_resolve_terrain_for_aoe_targets；ghidra 0x1F1A3-0x1F1C9 fd2_check_char_is_flying；run 模擬 24 個呼叫：命中路徑中本函式只有 0x2A8D8、0x2A8DA 沒有執行到，快照中 21 個單位的種族與職業都不符合飛行條件 | 修改 | 新增；規格沒有走到的路徑要寫明 |
| 炎龍術的效果動畫推進與遊戲中不同 | ghidra 0x2677B-0x26790 fd2_tick_sprite_animation_step；repo tests/timing/play_spell_cast_sequence_miss.md | 改成連結 | 原來沒有寫這項限制 |

## L14-25 11:92882592a493

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待函式的呼叫位址 | ghidra 0x2ACBC, 0x2AFC4, 0x2B1E4, 0x2B3F6, 0x2B5A6, 0x2ABF3 fd2_play_spell_cast_sequence；ghidra 0x2BB19, 0x2BC26 fd2_animate_spell_hit_cinematic；ghidra 0x3DCFB-0x3DD02 | 修改 | 補上換目標演出的兩處；`delay` 是反覆呼叫 INT 21h 固定次數，不是比較讀到的時間 |
| `malloc` 的三處配置，內容的用途 | ghidra 0x2A94E, 0x2A964, 0x2A976, 0x2B56E, 0x2B576 fd2_play_spell_cast_sequence；run 模擬並記錄緩衝區 0 的存取：只有 `memset` | 修改 | 第三塊沒有交給 `memset` 或繪圖函式，只存進全域 |
| 讀檔的位址；本函式只讀施法精靈表的前兩個 byte | ghidra 0x2A91C, 0x2AAE0, 0x2B592, 0x2AA45, 0x2AC02 fd2_play_spell_cast_sequence | 修改 | 第二處原寫 0x2ABFB，那是取指標的指令，讀 byte 的是 0x2AC02 |
| 照常執行的函式也讀精靈表 | ghidra 0x2B9E4, 0x2B9E8, 0x2BA12 fd2_step_figani_pose_animation；ghidra 0x2BA4C fd2_animate_spell_hit_cinematic；ghidra 0x2677B, 0x26785 fd2_tick_sprite_animation_step | 修改 | 新增；它們的分支看精靈表的內容，讀者要知道替身給的是什麼 |
| `cos`、`sin` 的替身 | repo tests/timing/summon_anim_variant_c_radial.md；ghidra 0x26FBB, 0x2700D fd2_tick_cast_anim_thunderclap | 改成連結 | 理由與轟雷術的規格重複，只留那一份 |
| `fd2_calc_magic_damage` 的替身：回傳 40，HP 寫成 1、0、5 | ghidra 0x2B114, 0x2B11C, 0x2B128, 0x2AEDA-0x2AF09 fd2_play_spell_cast_sequence；repo tests/timing/play_spell_cast_sequence.md | 修改 | 位移 0x400、0x680、0xE0 是單位 12、20、2 的 HP；只刪去「它屬於別的單位」 |
| 兩個轉交函式之後就結束 | ghidra 0x2A7CE-0x2A7D6, 0x2A7FB-0x2A800, 0x2B5D6-0x2B5E0 fd2_play_spell_cast_sequence | 修改 | 只刪去「屬於別的單位」 |
| 其餘畫面函式不用回傳值，畫出的內容也不讀 | ghidra 0x2A986, 0x2A9AF, 0x2AA63, 0x2AB12, 0x2AB43, 0x2AB6C, 0x2AB8E, 0x2B371, 0x2B59F, 0x2B5C9, 0x2B5D1 fd2_play_spell_cast_sequence；src src/rsrc/rsrc.c:651-659 fd2_restore_map_sprite_cache_from_tmp；src src/gfx/palette.c:527-535 fd2_play_palette_fade_in | 修改 | 原寫「計數各由自己的規格負責」，但 `fd2_render_mini_char_status_panel_by_team`、`fd2_play_figani_animation_loop`、`fd2_play_palette_fade_in`、`fd2_restore_map_sprite_cache_from_tmp`、`fd2_composite_battle_frame` 都沒有規格追蹤；其中也不全是繪圖函式 |
| 音效函式 | ghidra 0x2B4D7 fd2_play_spell_cast_sequence；run 模擬並記錄替身的呼叫位址：其餘呼叫都在階段處理函式中，十個處理函式都有 | 保留 | |
| 照常執行並計入的函式 | ghidra 0x523B9；ghidra 0x26FF1, 0x2703F fd2_tick_cast_anim_thunderclap；run 模擬 24 個呼叫：列出的函式都執行到，十個階段處理函式全部執行到 | 修改 | 補上漏列的 `fd2_tick_sprite_animation_step`、`__CHP` 與 `__CHK` |

## L27-29 3:8f2ac5a6b0c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個參數決定路徑，第 4 個參數是同一份清單的位址 | ghidra 0x2A6D1, 0x2AAB2-0x2AACB, 0x2AAA9, 0x2B096 fd2_play_spell_cast_sequence | 保留 | |
| 亂數種子與測試緩衝區由 `set`、`dat` 決定，兩邊同一序號相同 | repo tools/timing/spec.md；repo tests/timing/play_spell_cast_sequence.md | 保留 | |

## L31-107 77:81f7adaf5dd3

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、目標清單與 24 個驅動呼叫，每個之前有種子 | repo tools/timing/spec.md；run `parse_spec` 解析通過，24 個 `call`，模擬 24 個呼叫都返回 | 保留 | |
| `dat` 取 FIGANI.DAT 第 96 筆：形態 32，4 個姿勢 | data FIGANI.DAT[96]+0x0；src src/anim/anispell.c:715-720 fd2_play_spell_cast_sequence | 保留 | 每個形態 3 筆，96 = 32 × 3；第一個 byte 是 4 |
| `marker`、`stub` 與它們的效果、`track` 的指紋項 | repo tools/timing/spec.md；ghidra 0x2B107, 0x2B128 fd2_play_spell_cast_sequence | 保留 | 與正文的兩張表逐項相同 |
