# param_fd2_display_dialog_scene_5
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的種子是 `fd2_display_dialog_scene`（0x15F84）的第 6 個參數 `glyph_outline_color`（入口 ESP +0x18）。330 筆必要候選全部是呼叫前的 `PUSH 0x4c`，值只有 0x4C 一種；第 1 階段說明的寫法有八種，意思都是「字形陰影的色盤索引 0x4C」，差別只在用語與呼叫處的情境（經 JMP 進入共用尾段、遞迴呼叫、商店道具名稱等）。

**參數的意義（asm 確定）。** 函式入口推 4 個暫存器、`SUB ESP,0x24`，入口第 1 個參數在 `[ESP+0x38]`（0x15F95），第 6 個參數在 `[ESP+0x4C]`。一般文字的路徑在 0x1645F-0x1646B 連續四個 `PUSH dword ptr [ESP+0x50]`（每推一次 ESP 少 4，依序取到第 7、6、5、4 個參數），0x16463 推的就是第 6 個參數；之後 0x1646F `PUSH EBP`、0x16470 `PUSH EAX`、0x16471 `PUSH [0x53A75]`，0x16477 `CALL 0x4EA2A`（fd2_blit_glyph_1bpp_with_outline）時它成為第 6 個引數 `[EBP+0x1C]`。數字路徑 0x160F5-0x16101 同樣推給 0x16119 的同一個呼叫。fd2_blit_glyph_1bpp_with_outline 在 0x4EA57-0x4EA5A 把第 6 個參數的低 byte 存進 0x627A7（`glyph_blit_state.outline_color`），0x4EABA 讀到 DH；字形位元為 1 時（0x4EAC9 `SHL AX,1`、0x4EACC `JNC`），0x4EACE 把 DL（本體色）寫在像素本身，0x4EAD0 `MOV [EBX+EDI],DH`、0x4EAD3 `MOV [EBP+EDI],DH` 把 DH 寫在「像素位址 + 列距 − 1」與「像素位址 + 列距」，也就是左下方與正下方：這是字形的落影顏色。0x4EA2A 只有 0x16119、0x16477 兩個呼叫者，都在 fd2_display_dialog_scene 內，所以全遊戲的字形陰影色都來自這個參數，而每個呼叫者都傳 0x4C（`get_xrefs_to` 0x15F84 列出的全部呼叫，加上共用尾段與遞迴呼叫 0x16055-0x1605B、0x1608B-0x16091）。

**設計。** 第 5、6 個參數共用一個 `enum dialog_text_color`（`src/include/dialog.h`），成員 `DIALOG_TEXT_SHADOW_COLOR = 0x4C`、`DIALOG_TEXT_SELECTED_FILL_COLOR = 0xC9`、`DIALOG_TEXT_FILL_COLOR = 0xCD`。這個名稱與分工是編排者對 `param_fd2_display_dialog_scene_4`、本單位、`param_fd2_display_dialog_scene_6` 三份紀錄的定案：enum 由 scene_4 與本單位各自在紀錄中寫出逐字相同的整段，套用時誰先到誰插入，後到的確認逐字相同後跳過；兩個單位都不以對方為前置條件，各自只在原型與定義中為自己的參數加 `/* enum dialog_text_color */`。不建 `enum dialog_glyph_color`，`DIALOG_GLYPH_*` 都不用。

第 5、6 個參數共用一個 enum 的 asm 理由：兩者都是 `uint32`，callee 都不解讀而原樣推給 0x4EA2A（0x16467、0x16463）；0x4EA2A 都只取低 byte 當色盤索引（0x4EA52 `MOV [0x627A5],AL`、0x4EA5A `MOV [0x627A7],AL`），並在字形位元為 1 時無條件寫入像素（本體色 0x4EACE，陰影色 0x4EAD0／0x4EAD3），兩者都沒有比較、沒有哨兵值。

整段原文（與 scene_4 紀錄「## 設計」的整段逐字相同）：

```c
/* Palette indices of the glyph colours that fd2_display_dialog_scene passes
 * unchanged to fd2_blit_glyph_1bpp_with_outline: the fill of every lit glyph
 * pixel and the drop shadow drawn below and below-left of it. */
enum dialog_text_color {
    DIALOG_TEXT_SHADOW_COLOR        = 0x4C,  /* drop shadow of all game text */
    DIALOG_TEXT_SELECTED_FILL_COLOR = 0xC9,  /* fill of the selected row or cell of a menu list */
    DIALOG_TEXT_FILL_COLOR          = 0xCD   /* fill of all other game text */
};
```

各成員的依據：0x4C 是本單位的陰影色（上段）；0xC9、0xCD 是第 5 個參數的兩個值，意義由 scene_4 以 asm 判定（例如 `fd2_render_inventory_item_grid` 0x1853E 先載入 0xCD、0x18543 比較槽索引與 `highlight_slot`、相等時 0x18549 改成 0xC9，0x18556 推成第 5 個參數），本單位讀過 0x18543-0x18556 確認選取列才用 0xC9。成員依值由小到大排列。

330 筆全部寫成 `DIALOG_TEXT_SHADOW_COLOR`；參數 `glyph_outline_color` 在宣告與定義加 `/* enum dialog_text_color */`。取成具名常數的理由：同一個值在 21 個 .c 檔、341 處呼叫中重複出現，它是一個固定的「文字陰影色」而不是逐處不同的數量，具名後呼叫處一眼看得出這個引數是什麼。

第 7 個參數（底色）由 `param_fd2_display_dialog_scene_6` 另定 `enum dialog_text_bg`（`DIALOG_TEXT_BG_NONE = 0`、`DIALOG_TEXT_BG_COLOR = 0x4A`），因為它有「0 = 不填背景」的哨兵（0x4EA70 `OR AL,AL`／0x4EA72 `JZ`），只有它被測 0，值集合與意義不同於本體色與陰影色；不併入 `dialog_text_color`。

`fd2_blit_glyph_1bpp_with_outline` 的 `outline_color` 參數與 `glyph_blit_state.outline_color` 欄位（`src/include/gfx.h`）取的也是這個值，但不加 `/* enum dialog_text_color */`：enum 定義在 dialog.h，gfx.h 要註明就得 include dialog.h（`src_conventions.md`「header 組織」），而且 ghidra_apply 會以註明處的寬度定 enum 大小，`glyph_blit_state.outline_color` 是 1 byte（0x4EA5A `MOV [0x627A7],AL`）、參數是 4 byte，同一個 enum 不能有兩種寬度。這兩處維持現狀（scene_4 對 0x627A5 的處理相同）。

**chevt1.c 的 8 段註解。** HEAD 的 `src/field/chevt1.c` 8 段函式標頭註解（「Magic numbers」段）每段是這兩行：

```
 *   glyph colours 0xCD fill, DIALOG_GLYPH_SHADOW_COLOR (0x4C) drop shadow
 *   and 0x4A background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
```

其中 `DIALOG_GLYPH_SHADOW_COLOR` 在 src/ 沒有定義（是 `param_fd2_display_dialog_scene_7` 套用時照本單位當時的草稿換上的）。依編排者定案，沒有單位整段改寫，各單位只換自己的值：本單位把 8 處的 `DIALOG_GLYPH_SHADOW_COLOR (0x4C)` 換成 `DIALOG_TEXT_SHADOW_COLOR (0x4C)`；scene_4 換 `0xCD fill`，scene_6 換 `and 0x4A background`，三種替換互不重疊、順序無關。

## 型別、長度、邊界與依據

- 新增 `enum dialog_text_color`（`src/include/dialog.h`，Ghidra `/fd2/dialog`），三個成員都是 VGA 256 色色盤的索引（0～0xFF 之內）。
- 儲存型別不變：`fd2_display_dialog_scene` 的第 6 個參數維持 `uint32`，加 `/* enum dialog_text_color */`；Ghidra 的 enum 大小因此是 4 byte，與 scene_4 為第 5 個參數加的同一個註記寬度相同，不衝突。callee 只取低 byte（0x4EA5A `MOV [0x627A7],AL`），沒有比較，號性不影響任何指令。
- 呼叫端是 `PUSH 0x4c`（imm8 符號擴展成 dword，值 0x4C），換成 enum 常數後產生的立即數相同；這個常數沒有出現在任何比較中，不需要 `(int)` 轉型。FD2.EXE 應逐 byte 不變。
- 本單位沒有全域，省略「全域型別」一節。

## 後續事項

followups.tsv 沒有分派給本單位的後續事項。以本單位名稱、候選 key 與 0x4C／陰影搜尋其他設計紀錄的「## 交出的事項」與相關段落，逐則結論如下：

1. 來源 `param_fd2_display_dialog_scene_6.md`「## 交出的事項」第 3 項（位址 0001645f-0001646b、00015f95）：本單位舊版把第 7 個參數的推入位址寫成 0x1646B。核對 asm：入口第 1 個參數在 `[ESP+0x38]`（0x15F95），0x1645F／0x16463／0x16467／0x1646B 依序推第 7／6／5／4 個參數，0x1646B 推的是 `render_pitch`。結論同意；本紀錄「## 設計」已寫成 0x16463 推第 6 個參數。
2. 來源 `param_fd2_display_dialog_scene_6.md`「## 交出的事項」第 2 項（位址 0004ea70、0004ea72、0004eace、0004ead0、0004ead3）：第 5、6 個參數應合併成一個列舉，第 7 個參數另立。核對 asm：第 5、6 個參數在 0x4EACE、0x4EAD0／0x4EAD3 無條件寫入像素，沒有比較；只有第 7 個參數在 0x4EA70 測 0。結論同意：第 5、6 個參數共用 `enum dialog_text_color`，第 7 個參數維持 scene_6 的 `enum dialog_text_bg`。同一項提到的 chevt1.c 註解改寫衝突，依編排者定案改為各單位只換自己的值（「## 設計」最後一段），本單位不再整段改寫。
3. 來源 `param_fd2_display_dialog_scene_4.md`「## 交出的事項」第 1 項（位址 00016463、0004ea5a、0004ead0、0004ead3）：要求本單位在 enum 加 `DIALOG_TEXT_SHADOW_COLOR`，並把 scene_4 改寫後的 ` *   0x4C glyph shadow colour,` 換成帶常數名的一行。核對 asm：0x16463 推第 6 個參數，0x4EA5A 存入 0x627A7，0x4EAD0、0x4EAD3 寫在像素左下與正下方，0x4C 是陰影色。結論：常數名 `DIALOG_TEXT_SHADOW_COLOR` 同意並採用；但依編排者定案，enum 改由兩份紀錄寫出逐字相同的整段（本單位不是在 scene_4 的 enum 中加一個成員），chevt1.c 不由 scene_4 整段改寫，本單位改以 HEAD 文字中的 `DIALOG_GLYPH_SHADOW_COLOR (0x4C)` 為換前文字（「## 套用」第 5 項），不定位 scene_4 改寫後的那一行。
4. 來源 `param_fd2_display_dialog_scene_4.md`「## 後續事項」與「## 套用」第 1、5 項（位址 00016467、0004ea4f、0004eace）：scene_4 原本要定義只含本體色的 enum，並整段改寫 chevt1.c。核對 asm：0x4EA4F `MOV EAX,[EBP+0x18]`、0x4EA52 `MOV [0x627A5],AL`、0x4EAB4 `MOV DL,[0x627A5]`、0x4EACE `MOV [EDI],DL`，第 5 個參數是字形本體色，與第 6 個參數同類。結論：依編排者定案，enum 含三個成員、兩份紀錄逐字相同，本單位的整段見「## 設計」；chevt1.c 各換各的值。
5. 來源 `param_fd2_display_dialog_scene_7.md`「## 後續事項」與「## 套用」第 1、5 項（位址 0001634a-00016357）：scene_7 已 commit，把 `enum dialog_line_height` 放在 dialog.h，並在 chevt1.c 第二行換入 `DIALOG_LINE_HEIGHT`。核對 asm：0x1634A-0x16357 以 `render_pitch × [ESP+0x54] × 行數` 算下一行位址，0x13 是行距。結論：無須處理；本單位的 enum 插在 `/* ---- globals ---- */` 之前，也就是 `enum dialog_line_height` 之後，chevt1.c 第二行本單位不碰。

## 重大翻案

- src/field/chevt1.c 原本有 8 段函式標頭註解把 0x4C 寫成「對話框位置的 Y」（與 0xCD 合成 (X, Y)）。asm 的事實是 0x4C 是字形陰影色：0x16463 推給 0x4EA2A 的第 6 個參數，0x4EA5A 存入 0x627A7，0x4EAD0、0x4EAD3 寫在每個點亮像素的左下與正下方。HEAD 的註解已改寫成陰影色，但用了 src/ 沒有定義的 `DIALOG_GLYPH_SHADOW_COLOR`，本單位「## 套用」第 5 項把它換成實際定義的 `DIALOG_TEXT_SHADOW_COLOR`。

## 交出的事項

1. → 編排者與 `param_fd2_display_dialog_scene_4` 的審核：依定案，`enum dialog_text_color` 整段要在 scene_4 與本單位兩份紀錄中逐字相同。本單位的整段照抄 scene_4 現在紀錄「## 設計」的原文（上方註解三行、三行成員依值排序）；scene_4 若再改這段文字，本單位要同步照抄，否則後套用的單位會依規則停下回報 blocked。依據：00016463、00016467、0004ea52、0004ea5a、0004eace、0004ead0、0004ead3。

## 套用

src/ 的修改是在 `src/include/dialog.h` 確保有 `enum dialog_text_color`、在一個參數的宣告與定義加 enum 註解、把 341 處呼叫的第 6 個引數字面值換成常數，並在 `src/field/chevt1.c` 8 段註解換一個名稱。本單位不依賴其他單位先套用；FD2.EXE 應與套用前逐 byte 相同（立即數不變），以 `apply.py gate` 確認 `identical`。

1. `src/include/dialog.h`：檔中還沒有 `enum dialog_text_color` 就在 `/* ---- globals ---- */` 那一行之前插入下面整段（含上方註解），整段前後各空一行；已有就確認它與下面逐字相同後跳過，不同就停下回報 blocked：

```c
/* Palette indices of the glyph colours that fd2_display_dialog_scene passes
 * unchanged to fd2_blit_glyph_1bpp_with_outline: the fill of every lit glyph
 * pixel and the drop shadow drawn below and below-left of it. */
enum dialog_text_color {
    DIALOG_TEXT_SHADOW_COLOR        = 0x4C,  /* drop shadow of all game text */
    DIALOG_TEXT_SELECTED_FILL_COLOR = 0xC9,  /* fill of the selected row or cell of a menu list */
    DIALOG_TEXT_FILL_COLOR          = 0xCD   /* fill of all other game text */
};
```

2. `src/include/dialog.h` 的 `fd2_display_dialog_scene` 原型：`uint32 glyph_outline_color` 改成 `uint32 /* enum dialog_text_color */ glyph_outline_color`，其餘參數不動（第 5、7 個參數的註記由各自的單位加）。
3. `src/dialog/dialog.c` 的 `fd2_display_dialog_scene` 定義：參數 `uint32 glyph_outline_color` 同樣改成 `uint32 /* enum dialog_text_color */ glyph_outline_color`。
4. 呼叫端：src/ 中每一個 `fd2_display_dialog_scene(...)` 呼叫（程式碼，不含註解中的虛擬碼）的第 6 個引數都是字面值 `0x4C` 或 `0x4c`，一律換成 `DIALOG_TEXT_SHADOW_COLOR`；引數的換行與縮排照原樣，只換這個字面值。共 341 處，各檔處數如下（換完後各檔中不應再有第 6 個引數是字面值的呼叫）：
   - src/anim/aniend.c 6
   - src/battle/btl_turn.c 11
   - src/dialog/dialog.c 2（`fd2_display_dialog_scene` 內 opcode -4／-5 的遞迴呼叫（原版 0x1605B／0x16091 兩條 PUSH 合為一個呼叫）、`fd2_show_portrait_dialog_with_input` 的呼叫）
   - src/field/chend1.c 37
   - src/field/chend2.c 53
   - src/field/chevt1.c 44
   - src/field/chevt2.c 27
   - src/field/chinit.c 78
   - src/field/chpost.c 6
   - src/field/chtrans.c 2
   - src/gfx/rndmenu.c 14
   - src/gfx/rndstat.c 7
   - src/life/main.c 1
   - src/save/save.c 2
   - src/spell/spellsel.c 1
   - src/ui_menu/chintro.c 8
   - src/ui_menu/menu.c 5
   - src/ui_menu/menufld.c 15
   - src/ui_menu/promote.c 10
   - src/ui_menu/shop.c 11
   - src/util/misc.c 1

   這些 .c 都經 `fd2.h` 取得 dialog.h，不需要加 include。tests/ 中沒有 `fd2_display_dialog_scene` 的呼叫。註解中照抄原版推入數字的虛擬碼與 asm 摘錄（例如 src/gfx/rndmenu.c 函式標頭與行內註解中的 `0x4C`、src/dialog/dialog.c 中 `fd2_show_portrait_dialog_with_input` 標頭的 `0xCD, 0x4C, 0x4A, 0x13, 1`、src/field/chevt2.c 的 `PUSH 1/0x13/0x4A/...`、src/field/chpost.c 的 `0xCD/0x4C/0x4A`、src/gfx/rndstat.c 的 `glyph params (0x4C,0,0,0)` 與 `glyph_p5 0xCD` 一行）數字不改。
5. `src/field/chevt1.c`：8 段函式標頭註解的「Magic numbers」段中，把行內片段 `DIALOG_GLYPH_SHADOW_COLOR (0x4C)` 換成 `DIALOG_TEXT_SHADOW_COLOR (0x4C)`，8 處都換（HEAD 中這個片段剛好出現 8 次，都在 ` *   glyph colours 0xCD fill, DIALOG_GLYPH_SHADOW_COLOR (0x4C) drop shadow` 一行；scene_4 先套用時這一行的 `0xCD fill` 會變成 `DIALOG_TEXT_FILL_COLOR (0xCD) fill`，不影響本項的片段）。只換這個片段，同一行與下一行的其他文字不動。換完後 src/ 中不應再有 `DIALOG_GLYPH_` 字樣；若找到的片段不是 8 處，停下回報 blocked。

### 手動

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#5 | 0x4c | 330 | DIALOG_TEXT_SHADOW_COLOR | 00016463, 000160f9, 0004ea57-0004ea5a, 0004eaba, 0004ead0, 0004ead3 | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100cd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001605b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00016091:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00017019:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001706e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00017175:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000171e0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00017235:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000181bb:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000181e8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00018219:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00018554:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00018d61:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019132:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019150:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000191f5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019213:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000192a8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019386:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000193dd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019416:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019442:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001945f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019489:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000194a6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019533:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00019f2a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a13f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a15d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a1ba:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a20f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a26b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a2c0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a904:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001a9d5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001aa8c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001ab3c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001ab7d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001abbb:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001ac31:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001aca6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001b58c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001b5cc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001cf1e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001e33b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001e3a8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001e42a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0001e578:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000207b4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000207fc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000208a3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000209a9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00020bc9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00020c43:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00022f06:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00022f79:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00022faf:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023000:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023048:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000230b6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002313f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002318c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000231cc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002325a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000232d0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023366:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023399:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002350c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023547:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002370e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023749:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000237a0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023839:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002386a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000238af:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023950:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002398b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000239db:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023ac3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023afe:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023b27:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023ba5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023c12:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023c6d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023c9e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023d47:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023d82:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023dbd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023df8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023e4e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023f89:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00023fc4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024025:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024060:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002409b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000240cc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024169:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024232:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002426d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000242a8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000242d4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000242ef:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024520:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024551:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002458e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000247d1:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024801:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002484a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002488f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000248c4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024908:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002493e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024990:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000249dc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024aec:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024c33:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024c94:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024e02:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024e49:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024f1f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024f65:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024fa0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00024fe6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025021:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002514f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002519d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000251d8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002521f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025252:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002534e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025389:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000253c4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002542d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025474:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002549d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000254e2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025543:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000255ac:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025615:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000256be:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000257c2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000257fd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00025908:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002594f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c3c2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c46d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c83d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c866:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c893:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c8bc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002c8ff:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002cc39:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002cfd0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002d0e1:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002dcee:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002e477:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002e578:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002eaed:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002ece4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f16e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f26c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f2d9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f3ab:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f42b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f6c8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f7f6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f958:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002f9af:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fa97:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fb38:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fd03:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fdc9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fe17:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0002fe72:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000301a0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000302de:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000303e4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030463:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000304a9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030509:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003052f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030821:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000308e8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030a8e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030acb:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030af8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030df9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030e4f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030efb:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00030f4c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00031062:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000310a3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000310d3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00031115:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000313c2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00031418:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000314bf:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003165a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003171b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00031d4c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00031e26:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032369:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000323b2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032434:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003246f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000324aa:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000324e5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003256d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000325a8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000325e3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003262a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032665:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000326aa:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000326e5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032720:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003275b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032796:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032855:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000328d3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032939:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032d4d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032da2:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032e0b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032e74:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032eba:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032f22:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032f5d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032f9a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00032fdd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033031:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003305e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000330d3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003311a:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003317e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000331f3:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033244:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000332be:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000332f9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003337c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000333cd:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033453:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000334ff:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033534:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033571:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000335ef:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033636:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033748:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033785:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000337b6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000337e7:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033899:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000338d9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000339ab:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033a7e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033ad9:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033b1c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033b52:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033b79:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033bd8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033c32:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033c85:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033d64:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033def:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033e24:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033e67:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033edc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00033f08:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003422f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003428d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000342fa:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034362:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000343ca:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034400:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034478:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003451c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003457f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000345bf:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034616:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000346b0:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000346e6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003473c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003478b:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000347c1:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000347f7:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034862:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000348b6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003490c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034970:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034a4c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034af6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034b27:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034bfc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034c2e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034cdc:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034db5:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034e10:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034e65:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034ea1:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034f12:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034f5c:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00034fa4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003500f:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035047:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035079:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000350e6:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000351a4:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035249:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000352ca:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035331:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:0003540e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000354b7:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035556:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000355cb:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035710:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035760:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000357fe:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035907:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035968:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:000359d8:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035a0d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035a58:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035a8d:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035b23:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035b86:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035cce:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035d0e:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035dab:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035e29:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00035fae:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
| I:00036098:0 | DIALOG_TEXT_SHADOW_COLOR | 字形陰影的色盤索引；330 筆成員的八種第 1 階段寫法都讀過，意思相同（共用尾段、遞迴呼叫、商店道具名稱只是情境不同）；全部成員都推給 CALL 0x15F84 的第 6 個參數，callee 不分呼叫者原樣轉給 0x4EA2A |
