# tests/timing/render_town_menu_panels.md

判斷者：agent
commit：a5515c60d

## L3-3 1:54ce7d50bc0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個參數、所在的檔案與原版位址；一般 C 函式 | src src/gfx/rndmenu.c:52 fd2_render_town_menu_panels；ghidra 0x2D9FE-0x2DA03 fd2_render_town_menu_panels | 保留 | 有堆疊探測開頭 |
| 等鍵的函式開始時先呼叫一次，之後面板畫格每推進一格再呼叫一次 | ghidra 0x2D8A8-0x2D8BB, 0x2D920-0x2D942 fd2_wait_input_with_town_menu_blink | 修改 | 原來只寫每個動畫畫格一次（0x2D942），漏了 0x2D8BB；交叉參照只有這兩處 |
| 四種模式各畫什麼 | ghidra 0x2DA49-0x2DA7E, 0x2DA88-0x2DAA6, 0x2DAAE-0x2DB2B, 0x2DB48-0x2DC4E fd2_render_town_menu_panels；ghidra 0x11019 fd2_load_map_sprites_to_cache | 修改 | 原寫「選項的亮框」「肖像列」；模式 0 畫的是整張選項精靈（亮的或一般的），模式 2 畫的是 24 × 24 的角色圖示（快取由 FDICON.B24 載入），不是肖像 |

## L5-5 1:abe836aa844c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是 CH10 武器店選單、隊員 11 人，圖集與角色圖示已載入 | repo tests/timing/snap/town_shop_menu_ch10.md:17-32 | 修改 | 只改用詞：「頭像」改成「角色圖示」 |
| 面板畫格與動畫計數由計時推進，兩邊不一定相同 | ghidra 0x2D901-0x2D92F fd2_wait_input_with_town_menu_blink；ghidra 0x2DA10-0x2DA28 fd2_render_town_menu_panels；repo tools/state_snap/spec.md | 修改 | 原寫「不會相同」；檢查點不穩定，只能說不一定相同 |
| 游標、捲動位移與項目數隨選單而變；快照停在買、賣、裝備、贈送的選單，還沒有清單的值 | ghidra 0x2E4B5-0x2E4F4 fd2_run_town_shop_menu；ghidra 0x2F1B5-0x2F1BF fd2_run_buy_item_menu；ghidra 0x30CA1, 0x30CB3 fd2_revive_member_select_loop | 修改 | 原寫「四向選單」；四個選項排成一列，只用左右鍵選。項目數在離開這個選單之後才寫入（0x2E4F4） |
| 第 1 個參數用位移表本身，遊戲中傳堆疊上的一份，內容相同 | ghidra 0x2D875-0x2D881, 0x2D8B6 fd2_wait_input_with_town_menu_blink；ghidra 0x526EA data_fd2_ui_town_menu_option_x_offset_table_b | 修改 | 原句讀起來像傳的就是呼叫者的那一份，改清楚並補上位址 |

## L7-7 1:b14874ef2168

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 在 0x01000000、內容全為 0，所以都是第 0 槽 | repo tools/timing/spec.md | 修改 | 只改用詞：「頭像快取」改成「角色圖示快取」 |
| 分支不看槽編號，0x2DC09 只用來算位址 | ghidra 0x2DC09-0x2DC25 fd2_render_town_menu_panels | 保留 | |

## L9-9 1:2ef53cd3eafd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表中的畫格與計數是呼叫之前寫入的值 | repo tests/timing/render_town_menu_panels.md | 修改 | 新增，原來沒有說明欄名 |
| 每個條件跳躍兩個方向都走到，只有 0x2DB4B 例外 | ghidra 0x2DA17, 0x2DA26, 0x2DA4B, 0x2DA8B, 0x2DA90, 0x2DA99, 0x2DAB5, 0x2DB03, 0x2DB4B, 0x2DB58, 0x2DB98, 0x2DBE1, 0x2DBF1, 0x2DC4E fd2_render_town_menu_panels | 修改 | 新增；14 個條件跳躍逐一對照表中的案例 |
| 遊戲的 6 個選單只傳 0～3 | ghidra 0x2D7CA, 0x2DF82, 0x2E795, 0x2E9BC, 0x30D17, 0x312D5 | 修改 | 新增；依序推入 0、1、3、2、2、2 |
| 模式 2 項目數 0 是遊戲中不會出現的邊界值 | ghidra 0x2F13F-0x2F14D fd2_run_buy_item_menu；ghidra 0x30DDF-0x30DE1 fd2_run_revive_menu_main；ghidra 0x313A8-0x313AA fd2_run_class_promotion_menu_main | 修改 | 新增；規格的寫作要求是刻意取的邊界值要寫明 |

## L11-27 17:771b009cce56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模式 0 的四列：計數的推進與歸 0、一般與亮的精靈 | ghidra 0x2DA10-0x2DA60 fd2_render_town_menu_panels；src src/include/ui_menu.h:208 | 修改 | 只改語句：「未亮」改成「一般」，第 4 列補上畫的也是亮的精靈 |
| 模式 1 的四列：兩個箭頭各用固定或動畫精靈 | ghidra 0x2DAAE-0x2DB46 fd2_render_town_menu_panels | 修改 | 只在第 2 列補上計數變成 3；其餘四列的條件與位址都相符 |
| 模式 3 的三列：畫 6、6、5 格與可以捲動的方向 | ghidra 0x2DA96-0x2DB03 fd2_render_town_menu_panels；ghidra 0x2EAB5-0x2EADB fd2_render_party_roster_grid | 保留 | 隊員 11 人，位移 0、4、6 |
| 模式 2 的四列：截斷、計數 3 改用編號 1 的圖像、箭頭 | ghidra 0x2DB51-0x2DC4E fd2_render_town_menu_panels | 修改 | 只改用詞：「肖像」改成「角色圖示」；「畫格 1」改成「編號 1 的圖像」，避免與面板畫格混淆 |

## L29-33 4:3d23ef6f0165

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分支看模式、畫格的奇偶、計數、捲動位移與項目數 | ghidra 0x2DA10, 0x2DA1F, 0x2DA49, 0x2DA88, 0x2DA8D, 0x2DA96, 0x2DAAE, 0x2DAFD, 0x2DB48, 0x2DB51, 0x2DB92, 0x2DBDE, 0x2DBEE fd2_render_town_menu_panels | 保留 | |
| 畫格與游標決定畫哪張精靈 | ghidra 0x2DA4D-0x2DA60, 0x2DAC5, 0x2DB13, 0x2DB5A, 0x2DBA8 fd2_render_town_menu_panels | 修改 | 原來只列上方箭頭的 0x2DAC5，補上下方箭頭與模式 2 的位址 |
| 名單格子也看計數，格數由隊員數與捲動位移決定，游標決定哪一格的名字換顏色 | ghidra 0x2EAA1-0x2EAAE, 0x2EAB5-0x2EADB, 0x2EBB7-0x2EBCE fd2_render_party_roster_grid | 修改 | 原寫只由隊員數決定格數；0x2EACB-0x2EAD9 也看捲動位移，並補上計數與游標的分支 |
| 位移表只加進目的位址 | ghidra 0x2DA72-0x2DA7B fd2_render_town_menu_panels；ghidra 0x4E9E4 fd2_blit_sprite_with_stride_setup | 修改 | 新增；原來指紋列了位移表卻沒有寫理由 |

## L35-35 1:6913491d678e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 繪圖函式與名單格子照常執行並計入 | repo tests/timing/render_town_menu_panels.md；repo tools/timing/spec.md | 保留 | 規格沒有 `marker` 或 `stub` |
| 畫名字的函式在原版以 0x164E3 的 JMP 進入別的函式的結尾，以 `epilogue` 排除 | ghidra 0x164E3 fd2_display_dialog_scene；ghidra 0x15309 fd2_execute_ai_item_use；repo tests/timing/shared_epilogue.tsv | 保留 | 0x164E3 的 bytes 是 E9 21 EE FF FF，目標是 0x15309 |

## L37-132 96:5611ac5d1c9e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L38-131：快照、15 次驅動呼叫與每次寫入的五個值 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格，再逐次與正文的表比對：15 次呼叫的模式與五個值都與表相同 | 保留 | |
| L40：候選陣列指標寫成 0x01000000 | run 同一支腳本讀出的值是 0x1000000 | 保留 | |
| L131：指紋是位移表 16 bytes、模式與六個全域 | ghidra 0x54133, 0x54153, 0x53C57, 0x5412F, 0x5413F, 0x53BFB | 保留 | |

## L134-134 1:0ba6335e2d90

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 15 次呼叫的指紋各不相同 | run 自寫腳本讀規格：15 組模式與五個全域的值沒有重複 | 保留 | |
| 模式 3 的三次呼叫畫 6、6、5 格，排除的 JMP 共 17 次 | ghidra 0x2EAB5-0x2EB29, 0x2EB1C fd2_render_party_roster_grid；commit 77b8ff995 | 保留 | 每格呼叫一次畫名字的函式 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊計數全部相等，合計 133195 條指令、字串重複 14394 次 | repo tests/timing/_index.md | 刪除 | 某次執行的流水數字；相等是規格每次執行時由工具檢查的條件，合計不影響使用 |
