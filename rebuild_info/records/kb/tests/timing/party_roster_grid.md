# tests/timing/party_roster_grid.md

判斷者：agent
commit：3793f758c

## L3-3 1:7f062429f0e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個參數、所在的檔案與原版位址；一般 C 函式 | src src/gfx/rndmenu.c:405 fd2_render_party_roster_grid；ghidra 0x2EA90-0x2EA95 fd2_render_party_roster_grid | 保留 | 有堆疊探測開頭 |
| 每格是角色圖示與名字，最多 6 格 | ghidra 0x2EAC3, 0x2EB1C, 0x2EBAF fd2_render_party_roster_grid；ghidra 0x11019 fd2_load_map_sprites_to_cache；src src/field/chtrans.c:357-368 fd2_chapter_transition_menu | 修改 | 原寫「頭像」；畫的是 24 × 24 的角色圖示（快取由 FDICON.B24 載入），不是頭像 |
| 名單函式自己呼叫兩處：打開時畫進緩衝區，游標每移動一次重畫螢幕 | ghidra 0x2E75A-0x2E766, 0x2E7EA-0x2E7F5 fd2_party_roster_single_select_loop | 修改 | 新增；原來只寫等鍵時的呼叫，漏了這兩處。交叉參照共三處 |
| 等鍵時由模式 3 呼叫：開始時一次，之後面板畫格每推進一格一次 | ghidra 0x2E795-0x2E797 fd2_party_roster_single_select_loop；ghidra 0x2D8BB, 0x2D920-0x2D942 fd2_wait_input_with_town_menu_blink；ghidra 0x2DA96-0x2DAA6 fd2_render_town_menu_panels | 修改 | 原寫「每個動畫畫格呼叫它一次」，漏了開始等鍵時的那一次（0x2D8BB） |

## L5-5 1:abb73c56737a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是 CH10 武器店選單，隊員 11 人，角色圖示都在快取中 | repo tests/timing/snap/town_shop_menu_ch10.md；run 解開 `tests/saves/town/ch10-13.sav` 第 0 格：第 10 章、隊員 11 人；src src/field/chtrans.c:357-368 fd2_chapter_transition_menu | 修改 | 只改用詞：「頭像」改成「角色圖示」 |
| 動畫計數由計時推進，兩邊不一定相同；另外兩個全域換成走得到各條路徑的值 | ghidra 0x2D901-0x2D92F fd2_wait_input_with_town_menu_blink；ghidra 0x2DA10-0x2DA28 fd2_render_town_menu_panels | 修改 | 原寫「不會相同」；檢查點不穩定，只能說不一定相同。補上為什麼也寫入捲動位移與隊員數 |
| 捲動位移都是偶數，所以最後一頁不滿時恰好少一格 | ghidra 0x2E72D, 0x2E7DE, 0x2E839 fd2_party_roster_single_select_loop；ghidra 0x2EACB-0x2EADB fd2_render_party_roster_grid | 修改 | 補上起始值 0（0x2E72D）與它的作用；範圍改成「這份名單」，別的選單也用同一個全域 |
| 隊員數不大於 11，讀到的都是真實的隊員 | run 自寫腳本讀規格：7 次呼叫的隊員數最大 11，畫到的最大隊員編號是 10 | 保留 | |

## L7-7 1:b30415a059bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 5 個條件跳躍兩個方向都走到 | ghidra 0x2EAAC, 0x2EAC1, 0x2EAD9, 0x2EB29, 0x2EBC8 fd2_render_party_roster_grid | 修改 | 新增；逐一對照表中的案例 |
| 隊員數 3 與 0 是遊戲中不會出現的邊界值 | ghidra 0x327F7, 0x32801, 0x3280B, 0x32815 fd2_chapter_01_init；ghidra 0x1144C fd2_init_runtime_char_from_base_growth；ghidra 0x25EFA, 0x26070 fd2_main_menu_dispatcher；ghidra 0x1041E fd2_load_save_and_init_engine；ghidra 0x3031F fd2_load_state_from_selected_slot | 修改 | 新增；規格的寫作要求是刻意取的邊界值要寫明。隊員數的寫入處只有新遊戲歸 0、讀檔與加 1，沒有減少的地方 |

## L9-17 9:661a13a4945b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 11 人的三列：6、6、5 格與選取的格子 | ghidra 0x2EAB5-0x2EADB, 0x2EBBC-0x2EBCE fd2_render_party_roster_grid | 修改 | 只在第 2 列補上 0x2EAD9 跳走；其餘相符 |
| 10 人：位移 + 6 等於人數仍畫 6 格；計數 3 改用編號 1 的圖像 | ghidra 0x2EAA9-0x2EAAE, 0x2EAD9 fd2_render_party_roster_grid | 修改 | 只改用詞：「畫格 1」改成「編號 1 的圖像」，避免與面板畫格混淆 |
| 6 人不截斷，3 人最後一列只有一格 | ghidra 0x2EABE-0x2EAC1, 0x2EB49-0x2EB72 fd2_render_party_roster_grid | 保留 | 每列兩格 |
| 0 人時迴圈一次都不執行 | ghidra 0x2EB25-0x2EB29 fd2_render_party_roster_grid | 修改 | 只補上「跳走」 |

## L19-23 4:916d9e68e880

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 所有分支只看游標、動畫計數、隊員數與捲動位移 | ghidra 0x2EAA9, 0x2EABE, 0x2EAD3, 0x2EB25, 0x2EBC4 fd2_render_party_roster_grid | 保留 | |
| 畫哪些圖示與名字由捲動位移、動畫計數與快照的內容決定 | ghidra 0x2EB2F-0x2EB47, 0x2EB76-0x2EB8F, 0x2EB10-0x2EB16 fd2_render_party_roster_grid；ghidra 0x4DF64-0x4DFB3 fd2_tile_blit_24x24_with_dialog_bg_fill；ghidra 0x15FB5-0x15FBD, 0x1645F-0x1649C fd2_display_dialog_scene | 修改 | 補上動畫計數：它決定畫哪一張圖像（0x2EB8C），畫圖示的指令數隨圖像內容而變；「頭像」改成「角色圖示」。畫名字時等待參數是 0，讀鍵盤的結果不改變路徑 |
| `surface_offset` 只加進目的位址 | ghidra 0x2EB06, 0x2EBA4 fd2_render_party_roster_grid | 保留 | |

## L25-25 1:3fc166b3d356

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫角色圖示與名字的函式照常執行並計入 | ghidra 0x2EB1C, 0x2EBAF fd2_render_party_roster_grid；repo tools/timing/spec.md | 修改 | 只改用詞：「頭像」改成「角色圖示」。規格沒有 `marker` 或 `stub` |
| 畫名字的函式在原版以 0x164E3 的 JMP 進入別的函式的結尾，以 `epilogue` 排除 | ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x15309 fd2_execute_ai_item_use；repo tests/timing/shared_epilogue.tsv | 保留 | 0x164E3 的 bytes 是 E9 21 EE FF FF，目標是 0x15309 |

## L27-59 33:8007401f79c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L28-57：快照、7 次驅動呼叫與每次寫入的三個值 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格，再逐次與正文的表比對：7 次呼叫的游標與三個值都與表相同 | 保留 | |
| L58：指紋是游標與三個全域 | ghidra 0x54153, 0x53BFB, 0x5412F | 保留 | |

## L61-61 1:9c3f36d23d53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 7 次呼叫的指紋各不相同 | run 自寫腳本讀規格：7 組游標與三個全域的值沒有重複 | 保留 | |
| 依序畫 6、6、5、6、6、3、0 格，排除的 JMP 共 32 次 | ghidra 0x2EAB5-0x2EB29, 0x2EB1C fd2_render_party_roster_grid | 修改 | 只補上各次的格數；每格呼叫一次畫名字的函式 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊計數全部相等，合計 179442 條指令、字串重複 18420 次 | repo tests/timing/_index.md | 刪除 | 某次執行的流水數字；相等是規格每次執行時由工具檢查的條件，合計不影響使用 |
