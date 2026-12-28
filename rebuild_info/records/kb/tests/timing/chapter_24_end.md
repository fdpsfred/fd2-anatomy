# tests/timing/chapter_24_end.md

判斷者：agent
commit：b0790f8ed

## L3-3 1:3098fe7b43e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有參數；檔案與原版位址；時序敏感的一般 C 函式 | src src/field/chend2.c:644-683 fd2_chapter_24_end；ghidra 0x24C1E-0x24D21 fd2_chapter_24_end | 保留 |  |
| 兩組雙層迴圈 8 × 30 格與 5 × 12 格，每格重畫戰場後等 1 個 tick | ghidra 0x24C5A-0x24C8C, 0x24CBF-0x24CFD fd2_chapter_24_end；ghidra 0x17AA9-0x17AEC fd2_wait_n_bios_ticks；run 自寫 Unicorn 腳本依本規格的替身，對原版與重建版的 CH24 待命快照各執行一次 `fd2_chapter_24_end`：重畫與等待各 300 次 | 修改 | 範圍原寫到 0x24C7F 與 0x24CF0，只到外層的條件判斷；設定列數與計數歸 0 的 0x24C81-0x24C8C、0x24CF2-0x24CFD 也在迴圈內 |

## L5-5 1:970bebc1bd63

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只由章節結束處理表的 CH24 項間接呼叫 | ghidra 0x51E45 data_fd2_chapter_end_handler_table；ghidra 0x25E23 main；src src/table/chtab.c:118-150 data_fd2_chapter_end_handler_table | 保留 | 函式的唯一引用是表的第 23 格（0x51DE9 + 23 × 4） |
| 從 CH24 待命快照呼叫一次走完整個本體；四個條件跳躍都是固定次數迴圈，本體沒有分支取決於遊戲狀態 | ghidra 0x24C79, 0x24C7F, 0x24CEA, 0x24CF0 fd2_chapter_24_end；run 自寫 Unicorn 腳本依本規格的替身，對原版與重建版的 CH24 待命快照各執行一次 `fd2_chapter_24_end`：執行到返回，章節編號由 23 變成 24 | 修改 | 補上「本體」兩字：它呼叫的函式有取決於快照內容的分支 |

## L7-7 1:b34692893116

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 捲動函式的參數不為 0，只存下列數 | ghidra 0x24D2E-0x24D40 fd2_scroll_map_bg_down_by_rows；ghidra 0x24C82, 0x24CF3 fd2_chapter_24_end；run 自寫 Unicorn 腳本依本規格的替身，對原版與重建版的 CH24 待命快照各執行一次 `fd2_chapter_24_end`：13 次呼叫的參數依序是 2～14 | 修改 | 補上參數的範圍 2～14 |
| 另外三個函式照常執行並計入 | ghidra 0x24CC9, 0x24D0B, 0x24D13 fd2_chapter_24_end；repo tools/timing/output.md；run 自寫 Unicorn 腳本依本規格的替身，對原版與重建版的 CH24 待命快照各執行一次 `fd2_chapter_24_end`：都執行到 | 保留 |  |

## L9-13 5:f564aa80b8a9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等 tick 的函式是 `marker`，每格一次 | ghidra 0x24C6D, 0x24CDD fd2_chapter_24_end；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 |  |
| 對話函式不能在模擬器執行：讀肖像檔與等按鍵；回傳值不使用；計數在 `dialog_scene.md` | ghidra 0x16246, 0x162A2 fd2_display_dialog_scene；ghidra 0x111BA-0x112A4 fd2_load_dat_resource；ghidra 0x3CD73；ghidra 0x24C51, 0x24CB2 fd2_chapter_24_end；run 自寫腳本讀 CH24 待命快照的第 2、3 頁文字：都以運算碼 −0x12 開頭，不替換這個函式時模擬停在 0x3CD73 的 INT 21h；repo tests/timing/dialog_scene.md | 修改 | 原寫逐字顯示對話並等按鍵、以 INT 讀鍵盤；模擬器先停在開啟肖像檔的 INT 21h，還沒走到等按鍵。計數的出處改成連結 |
| 重畫的工作量隨 tick 與動畫相位改變；沒有回傳值 | ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases；ghidra 0x1209F-0x120B1 fd2_composite_battle_tile_map；ghidra 0x4DFCE-0x4DFDE fd2_update_palette_cycle_anim；src src/gfx/rndscene.c:92-119 fd2_composite_battle_frame | 保留 |  |
| 它畫的內容由哪些規格計數 | repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_battle_frame.md；repo tests/timing/scroll_static_bg_down.md | 修改 | 原寫全部內容由前兩份計數；`composite_battle_frame.md` 只追蹤三個手寫組語繪製函式，圖塊層的規格又不執行捲動函式，所以分開寫明並補上背景捲動的規格，改成連結 |

## L15-17 3:27e1b2f79557

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有參數，本體沒有分支讀取全域，只呼叫一次，所以沒有指紋項 | ghidra 0x24C1E-0x24D21 fd2_chapter_24_end；repo tools/timing/spec.md | 保留 |  |
| 計入的兩個函式有取決於快照內容的分支，但兩邊快照的調色盤、戰場單位與名冊相同 | ghidra 0x11D93-0x11D97, 0x11DBB-0x11DBF, 0x11DE3-0x11DEB fd2_set_vga_palette_range；ghidra 0x11519-0x11570, 0x11572-0x115AC fd2_save_runtime_char_to_template；ghidra 0x114A0-0x114DE fd2_recompute_runtime_char_total_stats；run 自寫腳本比對原版與重建版的 CH24 待命快照：調色盤 768 bytes、20 個戰場單位、28 名隊員的 bytes 全部相同 | 修改 | 原文只說本體沒有分支，沒有解釋計入的函式為什麼不需要指紋；補上，包括存回名冊時看狀態旗標與裝備旗標的分支，這些旗標都在單位的 80 bytes 內 |

## L19-26 8:9501da227953

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH24 待命快照、一個無參數的呼叫、一個 `marker`、兩個 `stub`、沒有指紋項的 `track`，與正文相同 | repo tools/timing/spec.md；run 自寫 Unicorn 腳本依本規格的替身，對原版與重建版的 CH24 待命快照各執行一次 `fd2_chapter_24_end`：規格解析成功，本體執行到返回 | 保留 | 涵蓋區塊的每一行 |
