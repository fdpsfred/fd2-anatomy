# param_fd2_display_dialog_scene_6
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `fd2_display_dialog_scene`（0x15F84）的第 7 個參數 `glyph_bg_color`（入口 +0x1C）。callee 不解讀它，只把它原樣推給 `fd2_blit_glyph_1bpp_with_outline`（0x4EA2A）的第 7 個參數：數字字形的路徑在 0x16119、一般字形的路徑在 0x1645F（`PUSH dword ptr [ESP+0x50]`，0x16477 CALL 0x4EA2A）。`fd2_blit_glyph_1bpp_with_outline` 在 0x4EA5F 取 `[EBP+0x20]` 的低 byte 存進 `glyph_blit_state.bg_color`（0x627A6），0x4EA70 `OR AL,AL` / 0x4EA72 `JZ`：0 時跳過背景填色；非 0 時把這個 byte 複製成 dword（0x4EA74-0x4EA7C），以 16 列 × `REP STOSD` 4 次（0x4EA85-0x4EA94）把字形底下 16×16 的方格填成這個色盤索引。所以這個參數的值集合是「0 = 不填背景」的哨兵加上一個色盤索引。

全部 322 筆必要候選只有兩個值：

- **0x4A（302 筆）**：對話與遊戲訊息文字每個字形底下的背景填色。第 1 階段說明的七種寫法（「對話文字的背景填色調色盤索引 0x4A」「遊戲文字的背景色盤索引 0x4A」「對話文字字形背景的調色盤索引 0x4A」等）意思相同，都指這個參數的背景色。`fd2_display_dialog_scene` 自己遞迴顯示子對話（opcode -4／-5）時也固定傳 0x4A（0x16059、0x1608F，0x16073 CALL 0x15F84，同時傳填色 0xCD、陰影色 0x4C、行高 0x13；src/ 以一個三元運算式把兩個分支寫成同一個呼叫）。
- **0（20 筆）**：不填背景的哨兵，用在把文字直接疊在既有底圖上的清單畫面（法術選單 0x1CF1C、隊伍清單 0x2EAEB／0x2ECE2、晉升畫面 0x30A8C-0x31113、存檔格 0x30461-0x3052D、商店 0x2DCEC、終章結尾 0x2C83B-0x2C8FD）。這 20 筆的呼叫都是 CALL 0x15F84（例如 0x1CF4A、0x2EB1C、0x31095），不是直接呼叫字形函式。

設計成 `src/include/dialog.h` 的一個列舉：

```c
/* Glyph background of fd2_display_dialog_scene (glyph_bg_color): passed
 * through to fd2_blit_glyph_1bpp_with_outline, which fills the 16x16 cell
 * under each glyph with this palette index, or fills nothing for 0. */
enum dialog_text_bg {
    DIALOG_TEXT_BG_NONE  = 0,    /* no fill: the glyphs are drawn over the existing picture */
    DIALOG_TEXT_BG_COLOR = 0x4A  /* palette index of the cell fill under dialog and message text */
};
```

名稱的寫法與同一函式第 6 個參數的例子 `DIALOG_TEXT_SHADOW_COLOR`（`records/_index.md`「## 決定」的範例）同一套。依編排者的定案，第 5、6 個參數共用 `param_fd2_display_dialog_scene_4`／`param_fd2_display_dialog_scene_5` 定義的 `enum dialog_text_color`（`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_SELECTED_FILL_COLOR`、`DIALOG_TEXT_FILL_COLOR`），本單位的 `enum dialog_text_bg` 不併入：只有第 7 個參數在 0x4EA70 `OR AL,AL`／0x4EA72 `JZ 0x4EA96` 被測 0，0 時整個填底迴圈（0x4EA74-0x4EA94）不執行；第 5、6 個參數（0x4EA4F-0x4EA52 存 0x627A5、0x4EA57-0x4EA5A 存 0x627A7）之後在 0x4EACE、0x4EAD0／0x4EAD3 無條件寫進像素，沒有哨兵。本單位不以其他單位為前置條件，`enum dialog_text_bg` 與 `enum dialog_text_color` 各自插在 `/* ---- globals ---- */` 之前，互不定位。0x4A 是哪一種顏色、是否和對話框內部的底色相同，asm 看不出來，註解只寫它的用途（是推論的部分不寫進註解）。

另外，classify 中有 7 筆類別是 `plain_value`、不是本單位候選的紀錄，它們同樣是 CALL 0x15F84 的第 7 個參數 0（0x181B9／0x181E6／0x18217 → `fd2_render_full_char_stat_panel` 的 0x181DA／0x1820B／0x1823C；0x18552 → 0x18587；0x18D5F → 0x18D7F；0x1B58A → 0x1B5A4；0x1B5CA → 0x1B5E5，逐筆讀過 asm），屬於本物件，寫在「## 個別決定」認領成 `DIALOG_TEXT_BG_NONE`。

src/ 程式碼（不計註解）中 `fd2_display_dialog_scene` 呼叫的第 7 個參數字面值共有 0x4A 314 處、0 27 處；0 的 27 處與原版的 27 個立即數（20 筆候選加 7 筆 plain_value）筆數相同，0x4A 則與 302 筆候選不一一對應：原版有些呼叫是多個分支各自 PUSH 再匯到同一個 CALL（例如 `fd2_handle_tile_event_interaction` 的 0x19440-0x194A4 四筆共用 0x194C2），src/ 的呼叫數與 PUSH 數不一一對應；有些 src/ 呼叫的值在原版不是立即數。無論哪一種，這個參數的意義只取決於值（callee 不分呼叫者，0x1645F／0x4EA70），所以 src/ 中第 7 個參數是字面值 0x4A／0x4a 的每一處都寫成 `DIALOG_TEXT_BG_COLOR`、是字面值 0 的每一處都寫成 `DIALOG_TEXT_BG_NONE`。

## 型別、長度、邊界與依據

- 參數 `glyph_bg_color` 在 `dialog.h` 與 `dialog.c` 維持 `uint32`（cdecl 一個 dword 堆疊槽，0x16073 後 `ADD ESP,0x24` 清 9 個 dword），加上 `/* enum dialog_text_bg */` 註明。callee 只用低 byte（0x4EA62 `MOV [0x627A6],AL`），號性無關（0x4EA70 只測是否為 0）。
- `fd2_blit_glyph_1bpp_with_outline` 的 `uint16 bg_color` 與 `glyph_blit_state.bg_color` 不加註：它們屬於 gfx 子系統，只是一般的色盤索引（0 為哨兵已寫在 gfx.h 的欄位註解），唯一的呼叫者 `fd2_display_dialog_scene` 傳的是變數。
- Ghidra：`ghidra_apply.py` 在 `/fd2/dialog` 建 `dialog_text_bg`（大小依註解的整數 = 4 byte），並把 `fd2_display_dialog_scene` 的第 7 個參數（Ghidra 目前是 `int glyph_bg_color`）改成這個 enum。

## 後續事項

followups.tsv 沒有分派給本單位的後續事項；已 commit 的設計紀錄的「## 交出的事項」中沒有提到本單位或本單位候選位址的項目。工作目錄中三份兄弟紀錄（同一函式第 5、6、8 個參數）交給本單位或與本單位相關的事項，逐則核對如下：

1. 來源 `param_fd2_display_dialog_scene_4.md`「## 交出的事項」第 2 項（位址 0001645f、0004ea62、0004ea70-0004ea94）：它說本單位套用第 5 項的 (a) 與它的原文改寫重疊，(b)、(c) 定位的 ` *   and 0x4A background, ...` 已沒有單位會產生，要本單位改成只換它改寫後的 ` *   0x4A glyph cell background,` 那一行；並說它撤回把 0 加進共用列舉的建議，本單位維持 `enum dialog_text_bg`。核對 asm：0x1645F `PUSH dword ptr [ESP+0x50]` 推第 7 個參數，0x16477 CALL 0x4EA2A 後成為 `[EBP+0x20]`，0x4EA5F-0x4EA62 存進 0x627A6，0x4EA70 `OR AL,AL`／0x4EA72 `JZ 0x4EA96` 測 0，非 0 時 0x4EA74-0x4EA94 填 16×16 方格，0x4A 是字形方格的底色、0 是不填底色的哨兵，與本單位的設計一致。結論：維持 `enum dialog_text_bg` 的部分同意；chevt1.c 的部分依編排者定案處理，不採用 scene_4 提議的「scene_4 整段改寫、本單位換它產生的那一行」：HEAD 的 8 段註解已是 scene_7 commit 後的兩行（`src/field/chevt1.c` 第 1059-1060、1466-1467、1536-1537、1689-1690、1835-1836、1881-1882、1950-1951、1996-1997 行），沒有單位整段改寫，本單位只在 HEAD 文字中把 `and 0x4A background` 換成 `and DIALOG_TEXT_BG_COLOR (0x4A) background`（「## 套用」第 5 項），不以 scene_4 的改寫定位。
2. 來源 `param_fd2_display_dialog_scene_5.md`「## 交出的事項」第 1、2 項（位址 0001645f、0004ea62、0004ea70、0001634a-00016357）：它說本單位 (b) 所列「scene_4 拆成兩行」的情況不存在，並說它的套用第 5 項 (b) 會把本單位 (a) 的結果改成另一種文字；第 1 項又說本單位 (c) 與 scene_7 第 5 項整行替換會互相找不到原文。核對 asm 同上（第 7 個參數 0x1645F → 0x4EA62 → 0x4EA70-0x4EA94；第 8 個參數 0x1634A-0x16357 用作行距，與本單位無關）。結論：這些都是以 chevt1.c 原文（含 `charset/style code` 的兩行）為前提的整段改寫路徑；HEAD 中已沒有這段原文（scene_7 已 commit，src/ 中沒有 `charset/style code` 字樣），依編排者定案三個單位都只換自己的值、以 HEAD 文字定位、互不重疊。本單位刪除原本的 (a)、(b)、(c) 三條路徑，只留一種行內替換；本單位的替換只碰 `and 0x4A background` 這一段，scene_4 換的 `0xCD fill` 與 scene_5 換的 `DIALOG_GLYPH_SHADOW_COLOR (0x4C)` 都在上一行，不重疊，順序無關。
3. 來源 `param_fd2_display_dialog_scene_7.md`（已審核通過，已 commit）：沒有交給本單位的事項。它的套用已把 8 段註解的第二行寫成 ` *   and 0x4A background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),`（HEAD 現況），本單位以這一行中的 `and 0x4A background` 定位，替換後這一行 97 字元，不超過 100。
4. 共用列舉的名稱與分工（scene_4／scene_5 的 `enum dialog_text_color` 與本單位的 `enum dialog_text_bg`）已由編排者定案：第 5、6 個參數共用 `enum dialog_text_color`（成員 `DIALOG_TEXT_SHADOW_COLOR = 0x4C`、`DIALOG_TEXT_SELECTED_FILL_COLOR = 0xC9`、`DIALOG_TEXT_FILL_COLOR = 0xCD`），不建 `enum dialog_glyph_color`；第 7 個參數保留本單位獨立的 `enum dialog_text_bg`，兩者都插在 `dialog.h` 的 `/* ---- globals ---- */` 之前，三份紀錄互不為前置條件。本單位依此改寫「## 套用」第 1、5 項，原本交給編排者的協調事項已解決，從「## 交出的事項」刪除。

## 重大翻案

無。`src/field/chevt1.c` 8 段註解原先把 0x4A 寫成字集／樣式碼的錯誤，在 HEAD 中已改成 `and 0x4A background`（0x1645F → 0x4EA62 → 0x4EA70-0x4EA94 填 16×16 字形方格的底色），本單位只把其中的數字換成常數名，不推翻現有說法。

## 交出的事項

1. → `param_memset`：`fd2_scroll_portrait_dialog_text_up_one_line` 的 I:00016ea0:0（0x16EA0 `PUSH 0x4a`，0x16EA9 CALL memset 的填入值）與 I:00016ef6:0（0x16EF6，0x16EFF CALL memset）把對話文字區捲動後露出的最下一列填成 0x4A，與本單位 `DIALOG_TEXT_BG_COLOR` 是同一個顏色、同一個用途（字形底下的背景）；建議該單位寫成 `DIALOG_TEXT_BG_COLOR`。這兩筆是 `param_memset` 的候選，本單位不認領。

## 套用

1. `src/include/dialog.h`：檔中還沒有 `enum dialog_text_bg` 就把「## 設計」所列的整段（含上方三行註解與列舉本體）插在 `/* ---- globals ---- */` 那一行之前（與上一個宣告之間、與該行之間各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。`enum dialog_text_color`（scene_4／scene_5）若已插在同一行之前，本段放在它之後、`/* ---- globals ---- */` 之前即可，兩段之間的先後不影響結果。
2. `src/include/dialog.h`：`fd2_display_dialog_scene` 原型的 `uint32 glyph_bg_color` 改成 `uint32 /* enum dialog_text_bg */ glyph_bg_color`。
3. `src/dialog/dialog.c`：`fd2_display_dialog_scene` 定義的參數 `uint32 glyph_bg_color` 同樣改成 `uint32 /* enum dialog_text_bg */ glyph_bg_color`。
4. 下列每個檔案中，所有 `fd2_display_dialog_scene(...)` 呼叫的第 7 個參數（從 1 起數；前面是 text_base、page_idx、render_pos、render_pitch、glyph_fill_color、glyph_outline_color）若是字面值 `0x4A` 或 `0x4a`，改成 `DIALOG_TEXT_BG_COLOR`；若是字面值 `0`，改成 `DIALOG_TEXT_BG_NONE`。第 7 個參數是變數的（`dialog.c` 的定義與內部轉傳）不改。各檔的處數（0x4A／0）：
   - `src/anim/aniend.c`：0／6
   - `src/battle/btl_turn.c`：11／0
   - `src/dialog/dialog.c`：2／0（`fd2_display_dialog_scene` 內 opcode -4／-5 的遞迴呼叫、`fd2_show_portrait_dialog_with_input` 的呼叫）
   - `src/field/chend1.c`：37／0
   - `src/field/chend2.c`：53／0
   - `src/field/chevt1.c`：44／0
   - `src/field/chevt2.c`：27／0
   - `src/field/chinit.c`：78／0
   - `src/field/chpost.c`：6／0
   - `src/field/chtrans.c`：2／0
   - `src/gfx/rndmenu.c`：1／13
   - `src/gfx/rndstat.c`：0／7
   - `src/life/main.c`：1／0
   - `src/save/save.c`：2／0
   - `src/spell/spellsel.c`：0／1
   - `src/ui_menu/chintro.c`：8／0
   - `src/ui_menu/menu.c`：5／0
   - `src/ui_menu/menufld.c`：15／0
   - `src/ui_menu/promote.c`：10／0
   - `src/ui_menu/shop.c`：11／0
   - `src/util/misc.c`：1／0
   合計 0x4A 314 處、0 27 處。只改程式碼；註解中照抄原版推入數字的虛擬碼與 asm 摘錄（例如 `dialog.c` 中 `fd2_show_portrait_dialog_with_input` 標頭的 `0xCD, 0x4C, 0x4A, 0x13, 1`、`field/chevt2.c` 第 135 行的 `PUSH 1/0x13/0x4A/...`）不改；chevt1.c 8 段函式標頭註解中的 0x4A 由第 5 項換成常數名。這些 .c 都只 include `fd2.h`，不需要加 include。`tests/` 沒有以字面值呼叫 `fd2_display_dialog_scene` 的地方，不改。
5. `src/field/chevt1.c`：8 段函式標頭註解（HEAD 第 1060、1467、1537、1690、1836、1882、1951、1997 行）的每一行
   ```
    *   and 0x4A background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
   ```
   中，只把 `and 0x4A background` 換成 `and DIALOG_TEXT_BG_COLOR (0x4A) background`，該行其餘文字（含 scene_7 的 `DIALOG_LINE_HEIGHT` 部分，或 scene_4／scene_5 已改過的上一行）不動。換完是
   ```
    *   and DIALOG_TEXT_BG_COLOR (0x4A) background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
   ```
   （97 字元）。以 `and 0x4A background` 搜尋 chevt1.c 應恰好 8 處；不是 8 處就停下回報 blocked。
6. 值不變（0x4A、0），FD2.EXE 應 identical。

### 手動

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#6 | 0x4a | 302 | DIALOG_TEXT_BG_COLOR | 0001645f, 0004ea70, 00016059, 0001608f | 字形底下 16×16 方格的背景填色 |
| param:fd2_display_dialog_scene#6 | 0x0 | 20 | DIALOG_TEXT_BG_NONE | 0001645f, 0004ea70, 0001cf4a, 0002eb1c, 00031095 | 不填背景的哨兵 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000181b9:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x181DA CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:000181e6:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1820B CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018217:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1823C CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018552:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x18587 CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018d5f:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x18D7F CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:0001b58a:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1B5A4 CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:0001b5ca:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1B5E5 CALL fd2_display_dialog_scene 的第 7 個參數 0 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100cb:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00016059:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001608f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00017017:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001706c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00017173:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000171de:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00017233:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000181b9:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x181DA CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:000181e6:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1820B CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018217:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1823C CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018552:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x18587 CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00018d5f:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x18D7F CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:00019130:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001914e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000191f3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019211:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000192a6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019384:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000193db:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019414:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019440:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001945d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019487:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000194a4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019531:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00019f28:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a13d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a15b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a1b8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a20d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a269:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a2be:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a902:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001a9d3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001aa8a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001ab3a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001ab7b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001abb9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001ac2f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001aca4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001b58a:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1B5A4 CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:0001b5ca:0 | DIALOG_TEXT_BG_NONE | plain_value，非候選；0x1B5E5 CALL fd2_display_dialog_scene 的第 7 個參數 0 |
| I:0001cf1c:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0001e339:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001e3a6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001e428:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0001e576:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000207b2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000207fa:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000208a1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000209a7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00020bc7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00020c41:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00022f04:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00022f77:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00022fad:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00022ffe:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023046:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000230b4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002313d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002318a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000231ca:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023258:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000232ce:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023364:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023397:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002350a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023545:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002370c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023747:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002379e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023837:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023868:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000238ad:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002394e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023989:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000239d9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023ac1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023afc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023b25:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023ba3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023c10:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023c6b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023c9c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023d45:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023d80:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023dbb:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023df6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023e4c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023f87:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00023fc2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024023:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002405e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024099:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000240ca:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024167:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024230:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002426b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000242a6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000242d2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000242ed:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002451e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002454f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002458c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000247cf:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000247ff:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024848:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002488d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000248c2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024906:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002493c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002498e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000249da:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024aea:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024c31:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024c92:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024e00:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024e47:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024f1d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024f63:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024f9e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00024fe4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002501f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002514d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002519b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000251d6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002521d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025250:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002534c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025387:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000253c2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002542b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025472:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002549b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000254e0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025541:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000255aa:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025613:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000256bc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000257c0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000257fb:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00025906:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002594d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002c3c0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002c83b:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002c864:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002c891:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002c8ba:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002c8fd:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002cc37:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002cfce:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002d0df:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002dcec:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002e475:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002e576:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002eaeb:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002ece2:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0002f16c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f26a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f2d7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f3a9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f429:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f6c6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f7f4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f956:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002f9ad:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fa95:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fb36:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fd01:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fdc7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fe15:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0002fe70:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003019e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000302dc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000303e2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00030461:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:000304a7:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:00030507:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0003052d:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:0003081f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000308e6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00030a8c:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:00030ac9:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:00030af6:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:00030df7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00030e4d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00030ef9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00030f4a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031060:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:000310a1:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:000310d1:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:00031113:0 | DIALOG_TEXT_BG_NONE | 不填背景的哨兵 |
| I:000313c0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031416:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000314bd:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031658:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031719:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031d4a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00031e24:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032367:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000323b0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032432:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003246d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000324a8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000324e3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003256b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000325a6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000325e1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032628:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032663:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000326a8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000326e3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003271e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032759:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032794:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032853:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000328d1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032937:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032d4b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032da0:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032e09:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032e72:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032eb8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032f20:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032f5b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032f98:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00032fdb:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003302f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003305c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000330d1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033118:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003317c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000331f1:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033242:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000332bc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000332f7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003337a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000333cb:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033451:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000334fd:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033532:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003356f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000335ed:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033634:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033746:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033783:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000337b4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000337e5:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033897:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000338d7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000339a9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033a7c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033ad7:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033b1a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033b50:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033b77:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033bd6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033c30:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033c83:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033d62:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033ded:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033e22:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033e65:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033eda:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00033f06:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003422d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003428b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000342f8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034360:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000343c8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000343fe:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034476:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003451a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003457d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000345bd:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034614:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000346ae:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000346e4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003473a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034789:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000347bf:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000347f5:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034860:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000348b4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003490a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003496e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034a4a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034af4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034b25:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034bfa:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034c2c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034cda:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034db3:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034e0e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034e63:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034e9f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034f10:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034f5a:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00034fa2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003500d:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035045:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035077:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000350e4:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000351a2:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035247:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000352c8:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003532f:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003540c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000354b5:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035554:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000355c9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003570e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:0003575e:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000357fc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035905:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035966:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:000359d6:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035a0b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035a56:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035a8b:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035b21:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035b84:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035ccc:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035d0c:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035da9:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035e27:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00035fac:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
| I:00036096:0 | DIALOG_TEXT_BG_COLOR | 字形底下 16×16 方格的背景填色 |
