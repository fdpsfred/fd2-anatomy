# tests/timing/figani_char_intro.md

判斷者：agent
commit：3793f758c

## L3-3 1:8fbf23ccd1eb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位置與參數 | src src/anim/anicine.c:194 fd2_play_figani_char_intro_animation；ghidra 0x28784, 0x2879F fd2_play_figani_char_intro_animation | 保留 | |
| 每個畫格先合成、推到畫面，再等 `hold_count` 個 tick | ghidra 0x288FD-0x2895C fd2_play_figani_char_intro_animation；src src/anim/anicine.c:243-257 fd2_play_figani_char_intro_animation | 修改 | 範圍原寫到 0x28960，那是迴圈的測試；等待在 0x28957 |
| 等待從當時的 tick 起算，合成的時間直接加進畫格的長度 | ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 修改 | 補上為什麼會直接加進去 |

## L5-5 1:4647d78cf786

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格索引沒有初值，從 0x288FB 跳到測試 0x28960 | ghidra 0x288FB, 0x28960-0x28965 fd2_play_figani_char_intro_animation；src src/anim/anicine.c:206,242-243 fd2_play_figani_char_intro_animation | 保留 | |
| 唯一的呼叫者把目標數放在 `EDI` | ghidra 0x15195, 0x1511C fd2_execute_ai_item_use；run Ghidra 查 0x28784 的引用：只有 0x15195 | 保留 | |
| 經由呼叫者呼叫，驗證重建版的呼叫者同樣留下目標數 | repo tests/timing/figani_char_intro.md；repo tools/timing/spec.md | 保留 | |

## L7-7 1:a4dcd7d7b7fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 待命快照，讀檔設為 `stub`，緩衝區放真實的攻擊姿勢表 | repo tests/timing/figani_char_intro.md；repo tools/timing/spec.md；ghidra 0x28876, 0x2887E fd2_play_figani_char_intro_animation | 保留 | |
| 畫格編號從 0 起算 | ghidra 0x28960-0x28969 fd2_play_figani_char_intro_animation | 修改 | 新增；原來沒有說明第 2、4、6 格怎麼數 |

## L9-10 2:e60e924e0dd4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 直接呼叫時 `EDI` 是 0 | repo tools/timing/spec.md | 保留 | |
| 第 4 筆是形態 1 的攻擊姿勢表，7 格，第 2 格有音效 | data FIGANI.DAT[4]+0x0；ghidra 0x2884C-0x28876 fd2_play_figani_char_intro_animation；run 解出第 4 筆：7 格，只有第 2 格的 `sfx_index` 不是 0 | 保留 | |
| 目標數 4 時從第 4 格播到第 6 格 | ghidra 0x28960-0x28965 fd2_play_figani_char_intro_animation；data FIGANI.DAT[4]+0x0 | 保留 | |
| 第 283 筆是形態 94 的攻擊姿勢表，4 格，一格都不播放 | data FIGANI.DAT[283]+0x0；ghidra 0x28963-0x28965 fd2_play_figani_char_intro_animation | 保留 | |

## L12-12 1:97aa94637d99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具 0x4F 是唯一走直線型路徑的道具 | ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x150CC, 0x1514A-0x15168 fd2_execute_ai_item_use；run 讀 0x602AD 的 215 筆：`cast_range` 不小於 0x10 的只有 0x4F（0x1F）；repo assets/proper_nouns.md:263 | 修改 | 補上道具名稱 |
| `fd2_load_figani_sfx_bank` 照常執行，得到測試緩衝區 1 | ghidra 0x2BCBD-0x2BCDB fd2_load_figani_sfx_bank；data FIGANI.DAT[4]+0x4；data FIGANI.DAT[283]+0x4 | 保留 | |
| 走釋放音效庫的分支；跳過釋放的分支沒有走到 | ghidra 0x28A48-0x28A57 fd2_play_figani_char_intro_animation | 修改 | 補上沒有走到的分支與位址；規格沒有走到的路徑要寫明 |
| 攻擊姿勢表的 `sfx_bank_id` 都不是 0，空的資源除外 | run 解出 FIGANI.DAT 的 136 筆攻擊姿勢表：14 筆是 3 bytes 的 `00 00 0A`，其餘 122 筆的 +0x04 都不是 0 | 保留 | |

## L14-24 11:b52f3fbc0b69

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待與忙等的呼叫位址 | ghidra 0x28957, 0x28A0B fd2_play_figani_char_intro_animation；ghidra 0x15182, 0x1518C, 0x152B2, 0x152D0, 0x15131, 0x151AF, 0x151D0 fd2_execute_ai_item_use；ghidra 0x3DCFB-0x3DD02 | 修改 | 補上呼叫者等 tick 的四處；`delay` 原寫「以 INT 21h 讀時間忙等」，它是反覆呼叫 INT 21h 固定次數，不比較讀到的時間 |
| `malloc` 的三處與用途，得到同一塊不影響路徑 | ghidra 0x287E4, 0x287F9, 0x28803-0x2880E, 0x289D8-0x289E0 fd2_play_figani_char_intro_animation | 修改 | 原寫得像三塊都交給 `memset`；只有背景會，工作區只存進全域 |
| `free` 與 `malloc` 成對 | ghidra 0x287BF, 0x287CD, 0x28993-0x289CB, 0x28A57 fd2_play_figani_char_intro_animation | 保留 | |
| 讀檔得到攻擊姿勢表，其他資源的指標不影響路徑 | ghidra 0x2883C, 0x2885D, 0x28876, 0x28894, 0x289FC-0x28A04 fd2_play_figani_char_intro_animation | 修改 | 原寫戰場圖塊組的指標也交給不執行的函式；它只存進全域 |
| 畫圖的函式不使用回傳值，畫出的內容也不影響路徑 | ghidra 0x288A9, 0x288C6, 0x288F3, 0x28916, 0x28928, 0x2894A, 0x28A2E fd2_play_figani_char_intro_animation | 修改 | 刪去「屬於別的單位，計數各由自己的規格負責」：`fd2_render_mini_char_status_panel_by_team` 與 `fd2_composite_battle_frame` 沒有規格追蹤 |
| 色盤與音效函式不影響路徑 | ghidra 0x28880, 0x28A13, 0x28A5F, 0x28982, 0x28A40 fd2_play_figani_char_intro_animation | 修改 | 刪去「屬於別的單位」，補上回傳值不被使用 |
| `fd2_get_inventory_slot_item_id` 回傳 0x4F | ghidra 0x15083 fd2_execute_ai_item_use；ghidra 0x602AD data_fd2_battle_item_effect_table | 保留 | |
| 掃描直線的函式回傳目標數 4 | ghidra 0x150F1, 0x1511C fd2_execute_ai_item_use；ghidra 0x14B0F fd2_scan_chars_along_line_with_team_filter | 保留 | |
| 呼叫者的其他步驟不影響入口的 `EDI` | ghidra 0x150BA, 0x1511C, 0x1516E, 0x15195, 0x151A2, 0x15287, 0x152F0 fd2_execute_ai_item_use；ghidra 0x1F056, 0x1F0B4, 0x1F0D8 fd2_face_char_toward_target | 修改 | 原以「前四個都不改 `EDI`」為理由；但其中一個在 `EDI` 設定之前呼叫，兩個在這個函式返回之後，只有轉向的函式有關係 |

## L26-28 3:34e71ddccb3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `char_idx`、入口的 `EDI` 與第幾個驅動呼叫，理由 | ghidra 0x2879F, 0x288FB, 0x28960 fd2_play_figani_char_intro_animation；repo tools/timing/spec.md；repo tests/timing/figani_char_intro.md | 保留 | |

## L30-59 30:7a89ae5db177

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、`dat` 與三個驅動呼叫 | repo tools/timing/spec.md；data FIGANI.DAT[4]；data FIGANI.DAT[283]；run `parse_spec` 解析通過 | 保留 | |
| `marker`、`stub` 與效果、`track` 的指紋項 | repo tools/timing/spec.md；repo tests/timing/figani_char_intro.md | 保留 | 與正文的兩張表逐項相同 |
