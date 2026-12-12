# 15：fd2_render_chapter_status_panel_segments 改名 fd2_render_title_menu_options

## 提議寫法

- 函式 `fd2_render_chapter_status_panel_segments`（0x1FF79）改成 `fd2_render_title_menu_options`，原型不變：`void fd2_render_title_menu_options(uint32 sheet, uint32 active_idx, uint32 segment_count);`。備選名稱：`fd2_render_title_main_menu_options`。
- 參數名稱屬於改寫範圍，`segment_count` 會在改寫時一起改成 `option_count`，不需要審核。
- src/include/gfx.h 的 `enum title_menu_highlight` 區塊註解中的函式名稱，隨改名一起轉錄。

## 理由與 asm 位址（提出者）

- 0x1FF83-0x1FFED：依第 2 個參數（與 0、1、2 做相等比較，JNZ）為第 i 段選出精靈 2i+1（未選取）或 2i+2（選取），再以 `fd2_blit_indexed_sprite_rle`（0x1FFA3、0x1FFD2、0x20001）畫到 VGA 畫面上第 164、173、182 列、第 129 欄（0xACD81、0xAD8C1、0xAE401）。第 3 個參數用有號比較 JLE（0x1FFB0、0x1FFDF），大於 1 才畫第 1 段，大於 2 才畫第 2 段。
- 唯一呼叫者 `fd2_title_attract_and_main_menu` 在 0x1FE24、0x1FE40、0x1FEFE、0x1FF19 呼叫它。精靈表是呼叫者在 0x1FCB6-0x1FCCB 載入的 FDOTHER.DAT 第 7 項（`FDOTHER_TITLE_MENU_SPRITES`）。段數是選單選項數：初值 1，0x1FDF4 的存檔核對成功時改成 2，0x1FE07 確認存檔章號不是 `SAVE_SLOT_EMPTY` 時改成 3。選取序號就是呼叫者回傳的 `enum title_menu_choice`（`TITLE_MENU_NEW_GAME`、`TITLE_MENU_LOAD_SLOT`、`TITLE_MENU_LOAD_BATTLE_SAVE`）。精靈索引已經命名為 `enum title_menu_sprite`，選取的哨兵值也已命名為 `TITLE_MENU_NO_HIGHLIGHT`。
- 現在的名稱 chapter status panel 與函式內容無關：函式沒有讀取任何章節狀態，畫的是標題主選單的選項。`consts_ui_sprite_index.md` 與 `params_gfx_rndstat.md` 的「## 交出的事項」都已指出名稱不符。
- 新名稱 `title_menu` 與現有的 `enum title_menu_sprite`、`enum title_menu_highlight`、`enum title_menu_choice`、`FDOTHER_TITLE_MENU_SPRITES` 用詞一致；`options` 與呼叫者的 `menu_options` 一致。src/、tests/、rebuild_info/ 沒有名稱以 `render_title_menu` 開頭的識別字，不會撞名。

## 相關的 key

- 函式 fd2_render_chapter_status_panel_segments @ 0x1FF79；classify/fd2_render_chapter_status_panel_segments.tsv、functions/fd2_render_chapter_status_panel_segments.md。
- 提到這個名稱的紀錄：classify/fd2_title_attract_and_main_menu.tsv、data/consts_ui_sprite_index.md、data/params_gfx_rndstat.md、data/param_fd2_blit_indexed_sprite_rle.md。
- src：src/gfx/rndstat.c（定義）、src/include/gfx.h（宣告與 `enum title_menu_highlight` 註解）、src/anim/aniend.c 的 4 個呼叫點。
- tests：tests/testglob.c、tests/play/functions/*.txt、tests/wgd/blocks/*.txt。

## 提出者

單位 fd2_render_chapter_status_panel_segments 的改寫者（第 36 張）。

## 狀態

通過（採用 `fd2_render_title_menu_options`）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x1FF79-0x20009 的全部指令、呼叫者 `fd2_title_attract_and_main_menu`（0x1F894-0x1FF74）的全部指令，以及 Ghidra 對 0x1FF79 的全部引用（4 處）。

本函式：

| 位址 | 內容 |
| --- | --- |
| 0x1FF79-0x1FF7E | 堆疊探測 `PUSH 0x14`／`CALL 0x36CD7`；沒有區域變數，入口時 [ESP+4]、[ESP+8]、[ESP+0xC] 是三個參數 |
| 0x1FF83-0x1FF8F | EAX 預設 1；`CMP [ESP+8],0`／`JNZ`，第 2 個參數等於 0 時改成 2 |
| 0x1FF94-0x1FFA3 | 推入精靈索引、第 1 個參數（推入一個值後的 [ESP+8]）、`0x140`、`0xACD81`，呼叫 0x16886（`fd2_blit_indexed_sprite_rle`）；0xACD81 = 0xA0000 + 164×320 + 129 |
| 0x1FFAB-0x1FFB0 | `CMP [ESP+0xC],1`／`JLE`：第 3 個參數 ≤ 1（有號）就不畫第 1 段 |
| 0x1FFB2-0x1FFD2 | 第 1 段：預設 3，第 2 個參數等於 1 時 4；畫到 0xAD8C1（第 173 列、第 129 欄） |
| 0x1FFDA-0x1FFDF | `CMP [ESP+0xC],2`／`JLE`：第 3 個參數 ≤ 2 就不畫第 2 段 |
| 0x1FFE1-0x20001 | 第 2 段：預設 5，第 2 個參數等於 2 時 6；畫到 0xAE401（第 182 列、第 129 欄） |
| 0x20009 | `RET`，沒有回傳值，也沒有讀寫任何全域 |

呼叫者：

- 0x1FCB6-0x1FCCB 載入 FDOTHER.DAT 第 7 項，存進 [ESP+0x48]；0x1FD3D-0x1FD4A 以索引 0 把它畫成全畫面背景。四個呼叫點都以 [ESP+0x48] 為第 1 個參數（推入兩個值後的 [ESP+0x50]）。
- [ESP+0x50] 在 0x1F8A5 設 1；0x1FDEC 的核對值等於存檔 +0x59C7 時，0x1FDF4 設 2；存檔 +0x30C5 的 byte 不是 0xFF 時，0x1FE07 設 3。它是第 3 個參數，也就是選單的選項數。
- 第 2 個參數是 EBP（0x1FE1F、0x1FE3B、0x1FF14）：上鍵 0x48 減 1、到 0 時繞到選項數 − 1（0x1FE6A-0x1FE8D），下鍵 0x50 加 1、到最後一項時歸 0（0x1FE8F-0x1FEAD），Enter、空白鍵等確定（0x1FEB2-0x1FEE3）；0x1FF72 以 EBP 回傳。確定後 0x1FEF0-0x1FF2F 交替以 −1（0x1FEF8）與 EBP 呼叫 4 次，是選項的閃爍。

結論：

- 提出者的說法全部與 asm 相符。函式畫的是標題主選單的 1～3 個選項，第 2 個參數是醒目顯示的選項，第 3 個參數是選項數；沒有任何章節狀態或面板的成分，現名沒有 asm 依據。
- 採用 `fd2_render_title_menu_options`：`title_menu` 與 `enum title_menu_sprite`、`enum title_menu_highlight`、`enum title_menu_choice`、`FDOTHER_TITLE_MENU_SPRITES` 一致，比備選名稱短而不失意義。新名稱在 src/、tests/、rebuild_info/、tools/ 都沒有被使用。
- 參數改名 `option_count`、rndstat.c 的函式標頭與 Ghidra plate 由本函式的單位在改寫與 Ghidra 對齊時處理。

套用：名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄、名單、改名紀錄與 Ghidra。`params_gfx_rndstat.md`、`consts_ui_sprite_index.md` 中指出「名稱不符」的句子隨改名改寫，只留下仍待處理的標頭改寫。

## 意義被推翻而受影響的函式

無。精靈索引、哨兵與選項序號的意義維持原樣，只是函式名稱跟上 asm；其他已改寫單位的程式碼與歸類不受影響。
