# params_anim_aniwalk
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/anim/aniwalk.c 中八個面板滑動函式的參數常數：角色狀態畫面的整格合成 `fd2_render_status_screen_slide_frame`（0x18409）、它的下方面板步進 `fd2_slide_panel_up_partial_step`（0x1839B）、對話框列帶的整格步進 `fd2_slide_panel_down_step`（0x1974C），以及隊伍狀態總覽的四個面板步進 `fd2_slide_panel_step_left_main`（0x1AF1E）、`fd2_slide_panel_step_right_main`（0x1AF99）、`fd2_slide_panel_step_top_small`（0x1B019）、`fd2_slide_panel_step_bottom_main`（0x1B0AD）、`fd2_slide_panel_step_bottom_small`（0x1B14B）。必要候選 50 筆，八個函式的完整反組譯逐行讀過，與 src/ 現在的寫法逐一對上。讀完後這些值分成四類：

1. **畫面像素位移：寫成 `PIXEL_ADDR(0, SCREEN_PITCH, x, y)` 或「列 × `SCREEN_PITCH`」。** 依 src_conventions.md「畫面位址」，像素位址寫成 `PIXEL_ADDR`；這些位移都加在 320 寬緩衝區的基底上（來源參數或 `[0x53A49]` 的工作畫面），每列再加 0x140（列距已由 base_screen_dimensions 寫成 `SCREEN_PITCH`）。拆開後的座標全部由 asm 確認：
   - 0x8C05（0x197A2）= 第 0x70 列第 5 欄：`fd2_slide_panel_down_step` 的呼叫者以 `畫格 × 0xD + 0x70` 當目的列（src/ 的 dialog.c、rsrc.c、save.c、chintro.c、promote.c），列帶停在定位時目的列 0x70，與來源同一列。
   - 0x7585（0x183DA）= 第 0x5E 列第 5 欄：`fd2_render_status_screen_slide_frame` 在畫格 0 傳 0x5E（0x18499-0x184A2），下方面板停在定位時目的列正好是來源列。
   - 0x2E8B（0x1AFE2）= 第 0x25 列第 0x4B 欄，是主面板的左上角（不是 src/ 標頭所說的「0x4B + 0xAA，面板右半部」，見「重大翻案」）；右緣裁切只縮短每列長度（0x1AFD9-0x1AFDE），來源不前進。
   - 0xC20B（0x1B112）= 第 0x9B 列第 0x4B 欄；目的在畫格大於 9 時是第 0x9B 列（0x1B0D6）第 0x4B 欄（0x1B118）。
   - 0xD781（0x1B1AE）= 第 0xAC 列第 0x81 欄；目的在畫格大於 0xC 時是第 0xAC 列（0x1B174）第 0x81 欄（0x1B1B4）。
   - 0x2E40（0x1AF5F、0x1AF68、0x1AFE8）= 第 0x25 列第 0 欄，加上的是執行時算出的欄（0x1AF5F `ADD EAX,0x2e40` 之前 EAX 是來源欄，0x1AF68 與 0x1AFE8 之前 EBX 是目的欄），所以寫成 `0x25 * SCREEN_PITCH`，欄由變數提供。
   - 拆出的座標本身（第 0x70、0x5E、0x25、0x9B、0xAC 列，第 0x4B、0x81 欄）保留字面：它們是畫面座標（records/_index.md 把畫面座標列為不需要名稱的單純數值），各自只出現在一個函式中。唯一的例外是第 5 欄，見第 2 項。
2. **起始欄 5：`WIDE_PANEL_MARGIN`（param_memmove 在 gfx.h 新增的 `enum wide_panel_geometry`）。** `fd2_slide_panel_down_step` 0x197B8 與 `fd2_slide_panel_up_partial_step` 0x183F0 的 `ADD ECX,0x5` 是目的位址的欄，來源 0x8C05、0x7585 也在第 5 欄，每列複製 0x136 byte（0x1978E、0x183C6 `PUSH 0x136`），也就是 param_memmove 定義的「第 5 欄起寬 `WIDE_PANEL_WIDTH`」的橫向範圍，所以起始欄寫 `WIDE_PANEL_MARGIN`，兩個 `PIXEL_ADDR` 的 x 也寫它。
3. **由編譯器合併的面板右緣與底緣：寫成「停住的位置 + 面板大小」。**
   - 0xF5（0x1AFCD）：`fd2_slide_panel_step_right_main` 以 `右移量 + 0xF5` 與 0x140 比（0x1AFCD-0x1AFD7），0xF5 = 停住的左緣欄 0x4B + 面板寬 0xAA；0xAA 是同函式 0x1AFAB 存進 EBP 的每列長度，param_memmove 已寫成 `PARTY_OVERVIEW_WIDE_PANEL_WIDTH`。src/ 寫成 `0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH`。
   - 0xAB（0x1B0F4）與 0xBB（0x1B190）：src/ 本來就分開寫成 `dst_y = y_shift + 0x9B` 與 `dst_y + 0x10 > (int)SCREEN_HEIGHT`（0xAC 與 0xF 同理），編譯器把兩個常數併成一個 `ADD`（0x1B0EE `LEA EAX,[EBX+0x9b]` 與 0x1B0F4 `ADD EBX,0xab` 對同一個 EBX）。這兩筆沒有自己的 src/ token，紀錄對應寫成 `0x9B + 0x10`、`0xAC + 0xF`，src/ 不改；其中的高度 0x10、0xF 是 rest_anim_aniwalk 的候選（I:0001b0c3:1、I:0001b161:1）。
4. **畫格時序、每格位移量與停住的位置：保留字面。**
   - 畫格門檻：主面板 0～4 滑動（0x1AF3C、0x1AF43、0x1AFB0、0x1AFBE），上方面板 3～7（0x1B039、0x1B03E、0x1B047、0x1B04A），下方寬條 5～9（0x1B0C8、0x1B0D1、0x1B0DD、0x1B0E0），下方窄條 8～0xC（0x1B166、0x1B16F、0x1B17B、0x1B17E）；角色狀態畫面左面板畫格 6 起滑出（0x1842F）、右面板 3～8 滑出、9 起不畫（0x1845A、0x1845F、0x1847B）、下方面板 6 起不畫（0x1848F）。每個函式的門檻只在該函式內出現，彼此以加減組成（例如 9 = 5 + 4、0xC = 8 + 4、`4 - (frame - 5)`），src/ 的字面寫法 `(4 - ((int)frame_idx - 5)) * 9` 已直接表達這個結構。這些是演出各自的時間表，與已審核的紀錄對精靈畫格索引的處理相同（object2_00053f42 保留字面），不另訂名稱；換成 enum 常數還會讓有號比較（0x1B0CB `JL`、0x1B0D4 `JLE` 等）需要逐一轉型，沒有好處。
   - 每格位移量：×0x10（0x1843B、0x1846B、0x1849B 的 `SHL 4`）、×4（0x1B187 `SHL 2`）、×0x32（0x1AFC7 `IMUL`），以及 0x30 = 3 × 0x10、0x60 = 6 × 0x10（0x1846E、0x1843E，滑出起始畫格乘每格位移）。這些是公式中的比例，保留字面；0x30、0x60 照 src/ 現在的寫法保留，不改寫成乘式。
   - 停住的位置：角色狀態畫面左面板的欄 5（0x18441）、右面板的列 7（0x18471）、下方面板的列 0x5E（0x1849E），隊伍狀態總覽的欄 0x4B（0x1AF35、0x1AFB7）、列 0x13（0x1B034）、列 0x9B（0x1B0D6）、列 0xAC（0x1B174）、欄 0x6D（0x1B06E）。這些是畫面座標，保留字面（同第 1 項的理由）。左面板的欄 5（0x18441）不寫 `WIDE_PANEL_MARGIN`：它是 `fd2_paint_status_panel_layer_left` 的位移參數（目的是 +0x8C0 + x，0x182F4），描述的是寬 0x56 的左上面板的位置，與第 5～314 欄的寬面板橫向範圍是不同的東西。

本單位不新增 struct、陣列、全域、enum 或常數，只沿用 base_screen_dimensions 的 `SCREEN_PITCH`、gfx.h 的 `PIXEL_ADDR`，與 param_memmove 新增的 `WIDE_PANEL_MARGIN`、`PARTY_OVERVIEW_WIDE_PANEL_WIDTH`。

## 型別、長度、邊界與依據

- 不新增型別。所有常數都是運算式中的立即數，沒有儲存。
- 摺疊：`PIXEL_ADDR(0, SCREEN_PITCH, x, y)` 展開成 `((0) + (y) * (SCREEN_PITCH) + (x))`，全是常數，摺成單一立即數：(5, 0x70) = 0x8C05、(5, 0x5E) = 0x7585、(0x4B, 0x25) = 0x2E8B、(0x4B, 0x9B) = 0xC20B、(0x81, 0xAC) = 0xD781；`0x25 * SCREEN_PITCH` = 0x2E40；`0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH` = 0xF5。巨集整個加了括號，所以 `src_buffer + PIXEL_ADDR(...) + row_stride` 的加法順序與原本的 `src_buffer + 0x8C05 + row_stride` 相同。
- 號性：被換掉的常數只出現在位址加法中（`ADD EAX,0x8c05`、`ADD EDI,0xc20b`、`ADD EBX,0x2e40` 等），結果存進 `uint32` 的 `src_ptr`、`dst_off` 或當 memmove 的指標引數，換成無號的 enum 常數不改變運算。唯一用在比較裡的是 0xF5：0x1AFD7 是有號的 `JLE`，src/ 寫成 `x_shift + (int)(0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH) > (int)SCREEN_WIDTH`，保持 int 的比較（src_conventions.md「enum 常數用在有號比較時要轉型」）。
- 依據：八個函式的完整反組譯（0x18409-0x184BF、0x1839B-0x18408、0x1974C-0x197E0、0x1AF1E-0x1AF98、0x1AF99-0x1B018、0x1B019-0x1B0AC、0x1B0AD-0x1B14A、0x1B14B-0x1B1E6）。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/param_memmove.md`「交出的事項」給 params_anim_aniwalk、rest_anim_aniwalk 那一則：
   - 右緣 0xF5（I:0001afcd:1，0x1AFCD）＝ 0x4B + `PARTY_OVERVIEW_WIDE_PANEL_WIDTH`：成立，採用（設計第 3 項，0x1AFAB、0x1AFCA-0x1AFD7）。
   - 兩個函式的起始欄 5（0x197B8、0x183F0）是 `WIDE_PANEL_MARGIN`：成立，採用（設計第 2 項，0x1978E、0x183C6 的 0x136 與來源第 5 欄）。
   - 來源位移 0x8C05、0x7585（0x197A2、0x183DA）由持有者決定寫法：寫成 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`、`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)`（設計第 1、2 項）。
   - 列數 0x56（0x1975D）與 0x66（0x183AC）：這兩筆（I:0001975d:1、I:000183ac:1）是 rest_anim_aniwalk 的候選，不在本單位，本單位不處理；該單位核對時以這一則為線索。
2. `rebuild_info/records/data/base_screen_dimensions.md`「交出的事項」中「其他含列距的合成值由持有該紀錄的單位以 SCREEN_PITCH… 表示」一則（0x1AF5F／0x1AF68／0x1AFE8 的 0x2E40、0x1AFE2 的 0x2E8B、0x1B112 的 0xC20B、0x1B1AE 的 0xD781、0x183DA 的 0x7585、0x197A2 的 0x8C05）：成立，本單位六個位移都以 `SCREEN_PITCH` 寫成 `PIXEL_ADDR` 或列 × `SCREEN_PITCH`（設計第 1 項）。

## 重大翻案

- `src/anim/aniwalk.c` `fd2_slide_panel_step_right_main` 的函式標頭說來源起點 0x2E8B 是「src x 0x4B + 0xAA，面板的右半部」，這不對：0x2E8B = 第 0x25 列 × 0x140 + 0x4B，是主面板的左上角，與目的停住的位置相同（0x1AFE2、0x1AFB7、0x1AFE8）。同一段又說目的欄「從 0xF5 往 0x4B 遞減」，實際上畫格 0 的目的欄是 0x4B + 4 × 0x32 = 0x113，0xF5 是面板停住時的右緣（0x1AFBE-0x1AFCD）。

## 交出的事項

- 給第 36 張（逐函式改寫），`src/anim/aniwalk.c` `fd2_slide_panel_step_right_main` 的函式標頭（第 431-434 行）：「row-0 offset 0x2E8B (= src x 0x4B + 0xAA, i.e. the panel's right portion)」改成第 0x25 列第 0x4B 欄、面板左緣的說法；「descends from 0xF5 toward 0x4B」改成從 0x113（畫格 0）往 0x4B 遞減（依據 0x1AFBE-0x1AFCD、0x1AFE2）。本單位不動函式標頭，因為標頭要與 Ghidra plate 一起改。
- 給 rest_anim_aniwalk：同一批函式中屬於該單位的位置常數（D:0001afca:1、D:0001b118:1、D:0001b0ee:1、D:0001b18a:1、D:0001b1b4:1、D:0001b07d:1，`LEA` 位移 0x4B、0x9B、0xAC、0x81、0x6D）是面板停住的畫面座標，本單位對同值的立即數（0x1AFB7、0x1AF35、0x1B0D6、0x1B174、0x1B06E）保留字面，建議該單位一致處理；每格位移 0x32（I:0001af4c:2，0x1AF4C）與本單位 0x1AFC7 的 0x32 同義，本單位保留字面。面板高度 0x10、0xF（I:0001b0c3:1、I:0001b161:1）也是本單位合併常數 0xAB、0xBB（0x1B0F4、0x1B190）中的加數。
- 給 rest_dialog_dialog（或持有 `fd2_text_dialog_typewriter_loop`、`fd2_animate_dialog_page_advance_collapse` 紀錄的單位）：已審核通過的 object2_00053a49「交出的事項」給 rest_dialog_dialog 那一則，把 0x19872、0x19A67、0x19C6D 的 0x8C05 寫成 `PIXEL_ADDR(0, SCREEN_PITCH, 5, 112)`。建議 rest_dialog_dialog 處理這幾處時比照 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`：第 5 欄是 param_memmove 定義的寬面板橫向範圍起點（`fd2_slide_panel_down_step` 0x1978E 的寬度 0x136 與 0x197B8 的起始欄 5，0x197A2 把同一個 0x8C05 當來源起點），值相同、FD2.EXE 不變。已 commit 的 object2_00053a81 對同一組位移的寫法（決定表 0x8C05、0x7585 兩列與套用第 7 項的合併行）已與本單位在 0x197A2、0x183DA 的寫法逐字相同，兩份之間沒有待定事項。

## 套用

**前置單位**：param_memmove。本紀錄用到它在 gfx.h 新增的 `WIDE_PANEL_MARGIN`（`enum wide_panel_geometry`，與 param_malloc 共用的定義）與在 anim.h 新增的 `PARTY_OVERVIEW_WIDE_PANEL_WIDTH`（`enum party_overview_panel_geometry`）；param_memmove 還沒 commit 時回報 blocked。

src/ 修改只換常數寫法，不新增定義，FD2.EXE 應逐 byte 不變。行號是 HEAD 的行號，以引號中的原文定位（param_memmove 會改同一檔的其他 token，行號不變）。

1. `src/anim/aniwalk.c` `fd2_slide_panel_step_left_main`：
   - 第 409 行 `src_ptr = src_buffer + src_x + 0x2E40;` → `src_ptr = src_buffer + src_x + 0x25 * SCREEN_PITCH;`
   - 第 410 行 `dst_off = dst_x + 0x2E40;` → `dst_off = dst_x + 0x25 * SCREEN_PITCH;`
2. `src/anim/aniwalk.c` `fd2_slide_panel_step_right_main`：
   - 第 454 行 `if (x_shift + 0xF5 > (int)SCREEN_WIDTH) {` → `if (x_shift + (int)(0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH) > (int)SCREEN_WIDTH) {`
   - 第 459 行 `src_ptr = src_buffer + 0x2E8B;` → `src_ptr = src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x25);`
   - 第 460 行 `dst_off = dst_x + 0x2E40;` → `dst_off = dst_x + 0x25 * SCREEN_PITCH;`
3. `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_main`：第 556 行 `src_ptr = src_buffer + 0xC20B;` → `src_ptr = src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x9B);`
4. `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_small`：第 604 行 `src_ptr = src_buffer + 0xD781;` → `src_ptr = src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x81, 0xAC);`
5. `src/anim/aniwalk.c` `fd2_slide_panel_up_partial_step`：
   - 第 635 行 `memmove((void *)(dst_workspace + 5 + y_offset * 0x140 + row_stride),` → `memmove((void *)(dst_workspace + WIDE_PANEL_MARGIN + y_offset * 0x140 + row_stride),`
   - 第 636 行 `(void *)(src_buffer + 0x7585 + row_stride),` → `(void *)(src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E) + row_stride),`
6. `src/anim/aniwalk.c` `fd2_slide_panel_down_step`：
   - 第 676 行 `memmove((void *)(dst_workspace + 5 + y_offset * 0x140 + row_stride),` → `memmove((void *)(dst_workspace + WIDE_PANEL_MARGIN + y_offset * 0x140 + row_stride),`
   - 第 677 行 `(void *)(src_buffer + 0x8C05 + row_stride),` → `(void *)(src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) + row_stride),`
7. 不改的地方：函式標頭與註解中的 0x2E40、0x2E8B、0xF5、0xC20B、0xD781、0x8C05（見「交出的事項」給第 36 張）；`fd2_render_status_screen_slide_frame` 的全部字面值；第 635、676 行的 `y_offset * 0x140`（stride_part，不是本單位的紀錄）；其餘保留字面的常數（「## 決定」中寫字面值的各組）。
8. tests/ 沒有用到這些字面值，不需要改。FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_render_status_screen_slide_frame#0 | 0x4 | 3 | 0x10 | 0001843b, 0001846b, 0001849b | 每畫格位移 0x10 的 SHL 4，公式中的比例，保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x2 | 2 | 2 | 0001845f, 0001847b | 右面板停在定位的最後畫格，演出時間表，保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x6 | 2 | 6 | 0001842f, 0001848f | 左面板開始滑出、下方面板不再繪製的畫格（兩個獨立比較），演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_main#1 | 0x5 | 2 | 5 | 0001b0c8, 0001b0dd | 下方寬條開始出現的畫格，演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_small#1 | 0x8 | 2 | 8 | 0001b166, 0001b17b | 下方窄條開始出現的畫格，演出時間表，保留字面 |
| param:fd2_slide_panel_step_left_main#1 | 0x2e40 | 2 | 0x25 * SCREEN_PITCH | 0001af5f, 0001af68 | 第 0x25 列的列基底，欄由變數提供 |
| param:fd2_slide_panel_step_right_main#1 | 0x4 | 2 | 4 | 0001afb0, 0001afbe | 主面板抵達定位的畫格，演出時間表，保留字面 |
| param:fd2_slide_panel_step_top_small#1 | 0x3 | 2 | 3 | 0001b039, 0001b047 | 上方面板開始出現的畫格，演出時間表，保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x5 | 1 | 5 | 00018441-00018448, 000182f4 | 左上面板停住的欄（畫面座標），保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x7 | 1 | 7 | 00018471-00018478 | 右上面板停住的列（畫面座標），保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x9 | 1 | 9 | 0001845a, 0001845d | 右面板不再繪製的第一個畫格，演出時間表，保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x30 | 1 | 0x30 | 0001846e | 3 × 每畫格位移，公式中的係數，保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x5e | 1 | 0x5E | 0001849e, 000183da | 下方面板停住的列（畫面座標），保留字面 |
| param:fd2_render_status_screen_slide_frame#0 | 0x60 | 1 | 0x60 | 0001843e | 6 × 每畫格位移，公式中的係數，保留字面 |
| param:fd2_slide_panel_down_step#1 | 0x5 | 1 | WIDE_PANEL_MARGIN | 000197b8, 0001978e | 寬面板橫向範圍的起始欄 |
| param:fd2_slide_panel_down_step#2 | 0x8c05 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 000197a2, 0001978e | 對話框列帶在來源中的左上角：第 0x70 列第 5 欄 |
| param:fd2_slide_panel_step_bottom_main#0 | 0xc20b | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x9B) | 0001b112, 0001b0d6, 0001b118 | 下方寬條在來源中的左上角：第 0x9B 列第 0x4B 欄 |
| param:fd2_slide_panel_step_bottom_main#1 | 0x4 | 1 | 4 | 0001b0e0-0001b0e7 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_main#1 | 0x9 | 1 | 9 | 0001b0d1, 0001b0d4 | 下方寬條抵達定位的畫格，演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_main#1 | 0x9b | 1 | 0x9B | 0001b0d6, 0001b108-0001b118 | 下方寬條停住的列（畫面座標），保留字面 |
| param:fd2_slide_panel_step_bottom_main#1 | 0xab | 1 | 0x9B + 0x10 | 0001b0ee, 0001b0f4, 0001b0fa | 編譯器合併 src/ 的 y_shift + 0x9B 與 dst_y + 0x10，沒有自己的 src/ token |
| param:fd2_slide_panel_step_bottom_small#0 | 0xd781 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x81, 0xAC) | 0001b1ae, 0001b174, 0001b1b4 | 下方窄條在來源中的左上角：第 0xAC 列第 0x81 欄 |
| param:fd2_slide_panel_step_bottom_small#1 | 0x2 | 1 | 4 | 0001b187, 0001b18a | 每畫格位移 4 列的 SHL 2，公式中的比例，保留字面 |
| param:fd2_slide_panel_step_bottom_small#1 | 0x4 | 1 | 4 | 0001b17e-0001b185 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_small#1 | 0xc | 1 | 0xC | 0001b16f, 0001b172, 0001b17b-0001b187 | 下方窄條抵達定位的畫格（位移 = (4 - (畫格 - 8)) × 4，畫格 0xC 為 0），演出時間表，保留字面 |
| param:fd2_slide_panel_step_bottom_small#1 | 0xac | 1 | 0xAC | 0001b174, 0001b1a4-0001b1b4 | 下方窄條停住的列（畫面座標），保留字面 |
| param:fd2_slide_panel_step_bottom_small#1 | 0xbb | 1 | 0xAC + 0xF | 0001b18a, 0001b190, 0001b196 | 編譯器合併 src/ 的 y_shift + 0xAC 與 dst_y + 0xF，沒有自己的 src/ token |
| param:fd2_slide_panel_step_left_main#1 | 0x4 | 1 | 4 | 0001af43-0001af4c | 主面板抵達定位的畫格（位移 = (4 - 畫格) × 0x32），演出時間表，保留字面 |
| param:fd2_slide_panel_step_left_main#1 | 0x5 | 1 | 5 | 0001af3c, 0001af41 | 開始停在定位的第一個畫格（畫格小於 5 時走滑動公式），演出時間表，保留字面 |
| param:fd2_slide_panel_step_left_main#1 | 0x4b | 1 | 0x4B | 0001af35, 0001af3a, 0001af4f-0001af51 | 主面板停住的欄（畫面座標），保留字面 |
| param:fd2_slide_panel_step_right_main#0 | 0x2e8b | 1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x25) | 0001afe2, 0001afb7, 0001afe8 | 主面板在來源中的左上角：第 0x25 列第 0x4B 欄 |
| param:fd2_slide_panel_step_right_main#1 | 0x32 | 1 | 0x32 | 0001afc7, 0001afca | 每畫格位移 0x32 欄，公式中的比例，保留字面 |
| param:fd2_slide_panel_step_right_main#1 | 0x4b | 1 | 0x4B | 0001afb7, 0001afe8 | 主面板停住的欄（畫面座標），保留字面 |
| param:fd2_slide_panel_step_right_main#1 | 0xf5 | 1 | 0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 0001afab, 0001afcd, 0001afd2, 0001afd7 | 主面板停住時的右緣：左緣欄加面板寬；用在有號比較，src/ 加 (int) 轉型 |
| param:fd2_slide_panel_step_right_main#1 | 0x2e40 | 1 | 0x25 * SCREEN_PITCH | 0001afe8, 0001aff2-0001aff9 | 第 0x25 列的列基底，欄由變數提供 |
| param:fd2_slide_panel_step_top_small#1 | 0x4 | 1 | 4 | 0001b04a-0001b051 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| param:fd2_slide_panel_step_top_small#1 | 0x7 | 1 | 7 | 0001b03e, 0001b041, 0001b047-0001b051 | 上方面板抵達定位的畫格（位移 = (4 - (畫格 - 3)) × 6，畫格 7 為 0），演出時間表，保留字面 |
| param:fd2_slide_panel_step_top_small#1 | 0x13 | 1 | 0x13 | 0001b034, 0001b043, 0001b054-0001b056 | 上方面板停住的列（畫面座標），保留字面 |
| param:fd2_slide_panel_step_top_small#1 | 0x6d | 1 | 0x6D | 0001b06e, 0001b071 | 上方面板的左緣欄（畫面座標），保留字面 |
| param:fd2_slide_panel_up_partial_step#1 | 0x5 | 1 | WIDE_PANEL_MARGIN | 000183f0, 000183c6 | 寬面板橫向範圍的起始欄 |
| param:fd2_slide_panel_up_partial_step#2 | 0x7585 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E) | 000183da, 000183c6, 0001849e | 角色狀態畫面下方面板在來源中的左上角：第 0x5E 列第 5 欄 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000183da:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E) | 角色狀態畫面下方面板在來源中的左上角：第 0x5E 列第 5 欄 |
| I:000183f0:1 | WIDE_PANEL_MARGIN | 寬面板橫向範圍的起始欄 |
| I:0001842f:1 | 6 | 左面板開始滑出、下方面板不再繪製的畫格（兩個獨立比較），演出時間表，保留字面 |
| I:0001843b:1 | 0x10 | 每畫格位移 0x10 的 SHL 4，公式中的比例，保留字面 |
| I:0001843e:1 | 0x60 | 6 × 每畫格位移，公式中的係數，保留字面 |
| I:00018441:1 | 5 | 左上面板停住的欄（畫面座標），保留字面 |
| I:0001845a:1 | 9 | 右面板不再繪製的第一個畫格，演出時間表，保留字面 |
| I:0001845f:1 | 2 | 右面板停在定位的最後畫格，演出時間表，保留字面 |
| I:0001846b:1 | 0x10 | 每畫格位移 0x10 的 SHL 4，公式中的比例，保留字面 |
| I:0001846e:1 | 0x30 | 3 × 每畫格位移，公式中的係數，保留字面 |
| I:00018471:1 | 7 | 右上面板停住的列（畫面座標），保留字面 |
| I:0001847b:1 | 2 | 右面板停在定位的最後畫格，演出時間表，保留字面 |
| I:0001848f:1 | 6 | 左面板開始滑出、下方面板不再繪製的畫格（兩個獨立比較），演出時間表，保留字面 |
| I:0001849b:1 | 0x10 | 每畫格位移 0x10 的 SHL 4，公式中的比例，保留字面 |
| I:0001849e:1 | 0x5E | 下方面板停住的列（畫面座標），保留字面 |
| I:000197a2:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 對話框列帶在來源中的左上角：第 0x70 列第 5 欄 |
| I:000197b8:1 | WIDE_PANEL_MARGIN | 寬面板橫向範圍的起始欄 |
| I:0001af35:1 | 0x4B | 主面板停住的欄（畫面座標），保留字面 |
| I:0001af3c:1 | 5 | 開始停在定位的第一個畫格（畫格小於 5 時走滑動公式），演出時間表，保留字面 |
| I:0001af43:1 | 4 | 主面板抵達定位的畫格（位移 = (4 - 畫格) × 0x32），演出時間表，保留字面 |
| I:0001af5f:1 | 0x25 * SCREEN_PITCH | 第 0x25 列的列基底，欄由變數提供 |
| I:0001af68:1 | 0x25 * SCREEN_PITCH | 第 0x25 列的列基底，欄由變數提供 |
| I:0001afb0:1 | 4 | 主面板抵達定位的畫格，演出時間表，保留字面 |
| I:0001afb7:1 | 0x4B | 主面板停住的欄（畫面座標），保留字面 |
| I:0001afbe:1 | 4 | 主面板抵達定位的畫格，演出時間表，保留字面 |
| I:0001afc7:2 | 0x32 | 每畫格位移 0x32 欄，公式中的比例，保留字面 |
| I:0001afcd:1 | 0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 主面板停住時的右緣：左緣欄加面板寬；用在有號比較，src/ 加 (int) 轉型 |
| I:0001afe2:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x25) | 主面板在來源中的左上角：第 0x25 列第 0x4B 欄 |
| I:0001afe8:1 | 0x25 * SCREEN_PITCH | 第 0x25 列的列基底，欄由變數提供 |
| I:0001b034:1 | 0x13 | 上方面板停住的列（畫面座標），保留字面 |
| I:0001b039:1 | 3 | 上方面板開始出現的畫格，演出時間表，保留字面 |
| I:0001b03e:1 | 7 | 上方面板抵達定位的畫格（位移 = (4 - (畫格 - 3)) × 6，畫格 7 為 0），演出時間表，保留字面 |
| I:0001b047:1 | 3 | 上方面板開始出現的畫格，演出時間表，保留字面 |
| I:0001b04a:1 | 4 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| I:0001b06e:1 | 0x6D | 上方面板的左緣欄（畫面座標），保留字面 |
| I:0001b0c8:1 | 5 | 下方寬條開始出現的畫格，演出時間表，保留字面 |
| I:0001b0d1:1 | 9 | 下方寬條抵達定位的畫格，演出時間表，保留字面 |
| I:0001b0d6:1 | 0x9B | 下方寬條停住的列（畫面座標），保留字面 |
| I:0001b0dd:1 | 5 | 下方寬條開始出現的畫格，演出時間表，保留字面 |
| I:0001b0e0:1 | 4 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| I:0001b0f4:1 | 0x9B + 0x10 | 編譯器合併 src/ 的 y_shift + 0x9B 與 dst_y + 0x10，沒有自己的 src/ token |
| I:0001b112:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x9B) | 下方寬條在來源中的左上角：第 0x9B 列第 0x4B 欄 |
| I:0001b166:1 | 8 | 下方窄條開始出現的畫格，演出時間表，保留字面 |
| I:0001b16f:1 | 0xC | 下方窄條抵達定位的畫格（位移 = (4 - (畫格 - 8)) × 4，畫格 0xC 為 0），演出時間表，保留字面 |
| I:0001b174:1 | 0xAC | 下方窄條停住的列（畫面座標），保留字面 |
| I:0001b17b:1 | 8 | 下方窄條開始出現的畫格，演出時間表，保留字面 |
| I:0001b17e:1 | 4 | 距離定位的剩餘畫格起點，演出時間表，保留字面 |
| I:0001b187:1 | 4 | 每畫格位移 4 列的 SHL 2，公式中的比例，保留字面 |
| I:0001b190:1 | 0xAC + 0xF | 編譯器合併 src/ 的 y_shift + 0xAC 與 dst_y + 0xF，沒有自己的 src/ token |
| I:0001b1ae:1 | PIXEL_ADDR(0, SCREEN_PITCH, 0x81, 0xAC) | 下方窄條在來源中的左上角：第 0xAC 列第 0x81 欄 |
