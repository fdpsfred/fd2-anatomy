# param_fd2_blit_24x24_at_window_relative_pos
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_blit_24x24_at_window_relative_pos`（0x126F7）的第 3 個參數是游標 sprite 表的 sprite 索引：0x12779-0x12783 以 `[0x53A4D] + [[0x53A4D] + 索引 × 4 + 6]` 取得 24×24 RLE 串流，交給 fd2_tile_blit_24x24_passthrough（0x1279C）。0x53A4D（`data_fd2_cursor_highlight_sprite_sheet_ptr`）由 `main` 一次載入 FDOTHER.DAT 第 1 項（0x25C7D 推入 1、0x25C85 推入檔名、0x25C8A 呼叫 fd2_load_dat_resource、0x25C92 寫回），整個執行期間不換，所以這個索引空間是固定的一份資源，與 `common_sfx` 一樣適合具名。唯一的呼叫者 fd2_paint_cursor_overlay_pattern（0x122DC）推入的 0x00～0x12 共 41 處全部是本單位的候選。

**sprite 的內容取自資料檔本身。** 依 fd2_load_dat_resource 的讀法（0x11213-0x1121F 跳到 索引 × 4 + 6 讀 8 byte 的起訖位移），fd2_game_files/FDOTHER.DAT 第 1 項是 2235 byte；以 fd2_tile_blit_24x24_passthrough 的 RLE 規則（src/gfx/blittile.c）逐一解出全部 20 個 sprite，每個都恰好解成 24 列，最後一個在項目結尾結束。每個 sprite 是 3 像素寬的線條，畫在格子的邊上或角上：

| 值 | 畫出的內容（逐像素核對） | fd2_paint_cursor_overlay_pattern 用在哪裡 |
| --- | --- | --- |
| 0x00 | 四個角的 L 形括號（每段 10 像素，中間留空） | 模式 1 的游標格（0x122EF） |
| 0x01 | 完整的方框（四邊） | 模式 2 的游標格（0x12305）；模式 4、5 的中心格（0x12392、0x124C5） |
| 0x02 | 上、左、右三邊，下方開口 | 菱形的上端頂點（0x12328、0x123A8、0x124DB） |
| 0x03 | 上、左、下三邊，右方開口 | 左端頂點（0x1233F、0x123C1、0x124F4） |
| 0x04 | 上、右、下三邊，左方開口 | 右端頂點（0x12356、0x123DA、0x1250D） |
| 0x05 | 左、右、下三邊，上方開口 | 下端頂點（0x1236D、0x123F3、0x12526） |
| 0x06 | 上邊與左邊 | 左上斜邊（0x1240C、0x1253F、0x12559） |
| 0x07 | 上邊與右邊 | 右上斜邊（0x12424、0x12573、0x1258D） |
| 0x08 | 左邊與下邊 | 左下斜邊（0x1243C、0x125A7、0x125C1） |
| 0x09 | 右邊與下邊 | 右下斜邊（0x12454、0x125DB、0x125F5） |
| 0x0A | 左上角與右上角各一個 3×3 點 | 中心正上方的內部格（0x1246C、0x1260F） |
| 0x0B | 左上角與左下角的點 | 中心正左方的內部格（0x12483、0x12628） |
| 0x0C | 右上角與右下角的點 | 中心正右方的內部格（0x1249A、0x12641） |
| 0x0D | 左下角與右下角的點 | 中心正下方的內部格（0x124B1、0x1265A） |
| 0x0E | 四個角的點 | 模式 3 的中心格（0x12312） |
| 0x0F | 只有左上角的點 | 模式 5 中心左上的內部格（0x12673） |
| 0x10 | 只有右上角的點 | 模式 5 中心右上的內部格（0x1268B） |
| 0x11 | 只有左下角的點 | 模式 5 中心左下的內部格（0x126A3） |
| 0x12 | 只有右下角的點 | 模式 5 中心右下的內部格（0x126BB） |
| 0x13 | 全透明 | 程式碼沒有使用 |

這些 sprite 拼起來就是效果範圍的外框：位在範圍邊上的格畫朝外那幾邊，內部格只在外框轉折的內角畫點。例如模式 4（半徑 2）中心正上方的格 (x, y−1)，左右與上方鄰格都在範圍內，只有左上與右上的對角格在範圍外，所以畫 0x0A；模式 5 的 (x−1, y−1) 只有左上對角格 (x−2, y−2) 在範圍外，所以畫 0x0F。唯一的例外是模式 4、5 的中心格畫完整方框 0x01（八個鄰格都在範圍內，依外框規則應不畫），模式 3 的中心格則照規則畫 0x0E；推論：方框是刻意標出範圍中心，原作者的意圖無從由 asm 得知。

**新增 `enum cursor_sprite`（`src/include/gfx.h`，Ghidra `/fd2/gfx`）**。名稱描述 sprite 畫出的形狀，而不是它在某個模式中的位置：0x01 在模式 2 是單格範圍、在模式 4、5 是中心格，同一個 sprite 有多種用途，形狀名稱才對每一處都成立。

| 常數 | 值 |
| --- | --- |
| CURSOR_SPRITE_BRACKETS | 0x00 |
| CURSOR_SPRITE_BOX | 0x01 |
| CURSOR_SPRITE_OPEN_BOTTOM | 0x02 |
| CURSOR_SPRITE_OPEN_RIGHT | 0x03 |
| CURSOR_SPRITE_OPEN_LEFT | 0x04 |
| CURSOR_SPRITE_OPEN_TOP | 0x05 |
| CURSOR_SPRITE_EDGES_TOP_LEFT | 0x06 |
| CURSOR_SPRITE_EDGES_TOP_RIGHT | 0x07 |
| CURSOR_SPRITE_EDGES_BOTTOM_LEFT | 0x08 |
| CURSOR_SPRITE_EDGES_BOTTOM_RIGHT | 0x09 |
| CURSOR_SPRITE_CORNERS_TOP | 0x0A |
| CURSOR_SPRITE_CORNERS_LEFT | 0x0B |
| CURSOR_SPRITE_CORNERS_RIGHT | 0x0C |
| CURSOR_SPRITE_CORNERS_BOTTOM | 0x0D |
| CURSOR_SPRITE_CORNERS_ALL | 0x0E |
| CURSOR_SPRITE_CORNER_TOP_LEFT | 0x0F |
| CURSOR_SPRITE_CORNER_TOP_RIGHT | 0x10 |
| CURSOR_SPRITE_CORNER_BOTTOM_LEFT | 0x11 |
| CURSOR_SPRITE_CORNER_BOTTOM_RIGHT | 0x12 |

0x13 是全透明、程式碼沒有用到，不取名（enum 註解說明）。模式值（1～6）沿用 object2_000514ca 的 `enum cursor_overlay_mode`，本單位只在 enum 註解引用它的常數名。

`fd2_blit_24x24_at_window_relative_pos` 的第 3 個參數改成 `uint32 /* enum cursor_sprite */ sprite_idx`。同一份 sprite 表的另外兩個讀者（fd2_render_recruitment_select_screen 0x31F27-0x31F2D 直接讀位移表第 0 項、fd2_render_battle_scene_with_portrait_grid_layout 0x3412A 推入索引 0）都只用 0x00，不在本單位的候選中，交給別處（見「交出的事項」）。

## 型別、長度、邊界與依據

- 參數寬度與號性：0x1277F 以 dword 讀出、0x12783 當 SIB 索引（`EAX*0x4`）使用，沒有比較，號性無從由 asm 區分，維持 src/ 現有的 `uint32`。呼叫端全部以 `PUSH imm8` 推入（例如 0x122EF、0x126BB）。
- enum 沒有負值成員，常數只當引數傳給 `uint32` 參數，沒有比較，不涉及有號比較的轉型規則。換成常數後推入的仍是同一個 imm8，FD2.EXE 應逐 byte 不變。
- 邊界：函式不檢查索引（0x12783 直接查表）；資源的 6 byte 開頭是三個 uint16：寬 24、高 24、sprite 數 0x14（FDOTHER.DAT 第 1 項 +0～+5 的值 18 00 18 00 14 00；+6 起的第一個位移 0x56 = 6 + 0x14 × 4，恰好是位移表的結尾），程式不讀這 6 byte。enum 只列程式碼用到的 0x00～0x12。
- enum 註明在 `uint32` 參數上，Ghidra 端由腳本以 4 byte 建立在 `/fd2/gfx`，並套用到函式簽章的第 3 個參數。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 是空的）。已 commit 與工作目錄中的其他設計紀錄的「交出的事項」中，指名本單位的只有 object2_00053a4d「設計」第 5 部分：0x122EF 的 sprite 索引 0 歸本單位。核對 0x122EF `PUSH 0x0` 經 0x122F7 JMP 到 0x12376、0x1237C 呼叫 0x126F7，是第 3 個參數，成立，由「決定」表以 CURSOR_SPRITE_BRACKETS 認領。

## 重大翻案

- 游標 sprite 表（FDOTHER.DAT 第 1 項）開頭的 6 byte 不是「LLLLLL」簽名，而是寬 24、高 24、sprite 數 20 三個 16 位元值；object2_00053a4d 的設計與它要寫進 src/ 的註解（「6-byte signature」）說錯了。程式不讀這 6 byte（0x12783 只從 +6 起查表），所以不影響行為。依據：00025c7d-00025c92, 00011213-0001121f, 00012779-00012783
- 第 1 階段紀錄（classify/fd2_paint_cursor_overlay_pattern.tsv）把 sprite 0x0A～0x0D 說成「菱形內部的軸線格」、0x0F～0x12 說成「內部斜角格」，只描述了位置；實際內容是外框在內角轉折處的 3×3 點，0x01 是完整方框、0x00 是四角括號。依據：00012779-00012783, 0001246c, 00012673

## 交出的事項

- 給 object2_00053a4d：`data_fd2_cursor_highlight_sprite_sheet_ptr` 所指的資源開頭 6 byte 是 uint16 寬（24）、高（24）、sprite 數（0x14），不是簽名；它的套用清單中 `src/include/gfx.h` 與 `src/life/main.c` 的註解「6-byte signature」要改成這個說法。這份紀錄「設計」第 1 部分說其他同型資源也是「6 byte 簽名 + 位移表」，本單位只核對了 FDOTHER.DAT 第 1 項，其他資源的開頭是什麼要在整批訂型別時逐一核對。依據：00025c7d-00025c92, 00012779-00012783
- 給 rest_gfx_rndmenu（或逐函式改寫）：fd2_render_battle_scene_with_portrait_grid_layout 在 0x3412A 推入的 0（I:0003412a:0，第 1 階段歸為 `plain_value`「tile 索引 0」）是同一份 sprite 表（0x3412C 推入 [0x53A4D]）的索引，畫的是四角括號，應寫成 CURSOR_SPRITE_BRACKETS，類別應改為 `named_const`；fd2_render_recruitment_select_screen 0x31F27-0x31F2D 讀位移表第 0 項（M:00031f2d:R），src/gfx/rndmenu.c 寫成 `+ 6` 的位址運算，逐函式改寫時可改寫成以 CURSOR_SPRITE_BRACKETS 索引位移表。依據：0003412a, 0003412c, 00031f27-00031f2d
- 給逐函式改寫：src/gfx/rndscene.c fd2_paint_cursor_overlay_pattern 的函式標頭「Sprite indices map to fdother's cursor sprite atlas」可改為引用 `enum cursor_sprite`，並說明模式 4、5 的中心格畫方框；本單位不動函式標頭（plate 由標頭產生）。依據：00012392, 000124c5

## 套用

src/ 修改（只換常數名、加宣告與參數註解，FD2.EXE 應逐 byte 不變）：

1. `src/include/gfx.h`：在 `enum palette_cycle { ... };` 之後、`#pragma pack(1)` 之前加入：

```c
/* Sprite indices of the cursor sprite sheet, FDOTHER.DAT[1]
 * (data_fd2_cursor_highlight_sprite_sheet_ptr), which main loads once: 24x24
 * RLE sprites, each a 3-pixel line drawn on the sides or in the corners of
 * one tile. fd2_paint_cursor_overlay_pattern outlines an effect area with
 * them: a tile on the rim of the area gets the sides that face outside
 * (OPEN_*, EDGES_*), an inner tile gets a 3x3 mark in each corner where the
 * outline turns (CORNERS_*, CORNER_*). Exception: the centre tile of
 * CURSOR_OVERLAY_AREA_2 and CURSOR_OVERLAY_AREA_3 gets CURSOR_SPRITE_BOX.
 * Index 0x13 is blank and unused. */
enum cursor_sprite {
    CURSOR_SPRITE_BRACKETS          = 0x00, /* four corner brackets: the plain cursor (CURSOR_OVERLAY_CURSOR_ONLY) */
    CURSOR_SPRITE_BOX               = 0x01, /* all four sides: CURSOR_OVERLAY_AREA_0, and the centre of areas 2 and 3 */
    CURSOR_SPRITE_OPEN_BOTTOM       = 0x02, /* top, left and right sides: top tip of a diamond */
    CURSOR_SPRITE_OPEN_RIGHT        = 0x03, /* top, left and bottom sides: left tip */
    CURSOR_SPRITE_OPEN_LEFT         = 0x04, /* top, right and bottom sides: right tip */
    CURSOR_SPRITE_OPEN_TOP          = 0x05, /* left, right and bottom sides: bottom tip */
    CURSOR_SPRITE_EDGES_TOP_LEFT    = 0x06, /* top and left sides: upper-left rim */
    CURSOR_SPRITE_EDGES_TOP_RIGHT   = 0x07, /* top and right sides: upper-right rim */
    CURSOR_SPRITE_EDGES_BOTTOM_LEFT = 0x08, /* left and bottom sides: lower-left rim */
    CURSOR_SPRITE_EDGES_BOTTOM_RIGHT = 0x09, /* right and bottom sides: lower-right rim */
    CURSOR_SPRITE_CORNERS_TOP       = 0x0A, /* marks in the top-left and top-right corners */
    CURSOR_SPRITE_CORNERS_LEFT      = 0x0B, /* marks in the top-left and bottom-left corners */
    CURSOR_SPRITE_CORNERS_RIGHT     = 0x0C, /* marks in the top-right and bottom-right corners */
    CURSOR_SPRITE_CORNERS_BOTTOM    = 0x0D, /* marks in the bottom-left and bottom-right corners */
    CURSOR_SPRITE_CORNERS_ALL       = 0x0E, /* marks in all four corners: centre of CURSOR_OVERLAY_AREA_1 */
    CURSOR_SPRITE_CORNER_TOP_LEFT   = 0x0F, /* mark in the top-left corner only */
    CURSOR_SPRITE_CORNER_TOP_RIGHT  = 0x10, /* mark in the top-right corner only */
    CURSOR_SPRITE_CORNER_BOTTOM_LEFT = 0x11, /* mark in the bottom-left corner only */
    CURSOR_SPRITE_CORNER_BOTTOM_RIGHT = 0x12 /* mark in the bottom-right corner only */
};
```

   註解中的 `CURSOR_OVERLAY_CURSOR_ONLY`、`CURSOR_OVERLAY_AREA_0`～`_3` 是 object2_000514ca 新增的常數；若套用時它們還不在 header，註解照寫（只是註解，不影響編譯）。

2. `src/include/gfx.h` 的原型：`void fd2_blit_24x24_at_window_relative_pos(uint32 world_x, uint32 world_y, uint32 sprite_idx);` 改成 `void fd2_blit_24x24_at_window_relative_pos(uint32 world_x, uint32 world_y, uint32 /* enum cursor_sprite */ sprite_idx);`。
3. `src/gfx/blittile.c` 的定義（第 32～33 行）：`uint32 sprite_idx)` 改成 `uint32 /* enum cursor_sprite */ sprite_idx)`。函式標頭與內文不動。
4. `src/gfx/rndscene.c` fd2_paint_cursor_overlay_pattern：每個 `fd2_blit_24x24_at_window_relative_pos` 呼叫的第 3 個引數，依下表把字面值換成常數（前兩個引數與對齊空白不動；函式標頭不動）：

| 行 | case | 原引數 | 改成 |
| --- | --- | --- | --- |
| 143 | 1 | 0 | CURSOR_SPRITE_BRACKETS |
| 146 | 2 | 1 | CURSOR_SPRITE_BOX |
| 149 | 3 | 0xe | CURSOR_SPRITE_CORNERS_ALL |
| 150 | 3 | 2 | CURSOR_SPRITE_OPEN_BOTTOM |
| 151 | 3 | 3 | CURSOR_SPRITE_OPEN_RIGHT |
| 152 | 3 | 4 | CURSOR_SPRITE_OPEN_LEFT |
| 153 | 3 | 5 | CURSOR_SPRITE_OPEN_TOP |
| 156 | 4 | 1 | CURSOR_SPRITE_BOX |
| 157 | 4 | 2 | CURSOR_SPRITE_OPEN_BOTTOM |
| 158 | 4 | 3 | CURSOR_SPRITE_OPEN_RIGHT |
| 159 | 4 | 4 | CURSOR_SPRITE_OPEN_LEFT |
| 160 | 4 | 5 | CURSOR_SPRITE_OPEN_TOP |
| 161 | 4 | 6 | CURSOR_SPRITE_EDGES_TOP_LEFT |
| 162 | 4 | 7 | CURSOR_SPRITE_EDGES_TOP_RIGHT |
| 163 | 4 | 8 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT |
| 164 | 4 | 9 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT |
| 165 | 4 | 0xa | CURSOR_SPRITE_CORNERS_TOP |
| 166 | 4 | 0xb | CURSOR_SPRITE_CORNERS_LEFT |
| 167 | 4 | 0xc | CURSOR_SPRITE_CORNERS_RIGHT |
| 168 | 4 | 0xd | CURSOR_SPRITE_CORNERS_BOTTOM |
| 171 | 5 | 1 | CURSOR_SPRITE_BOX |
| 172 | 5 | 2 | CURSOR_SPRITE_OPEN_BOTTOM |
| 173 | 5 | 3 | CURSOR_SPRITE_OPEN_RIGHT |
| 174 | 5 | 4 | CURSOR_SPRITE_OPEN_LEFT |
| 175 | 5 | 5 | CURSOR_SPRITE_OPEN_TOP |
| 176 | 5 | 6 | CURSOR_SPRITE_EDGES_TOP_LEFT |
| 177 | 5 | 6 | CURSOR_SPRITE_EDGES_TOP_LEFT |
| 178 | 5 | 7 | CURSOR_SPRITE_EDGES_TOP_RIGHT |
| 179 | 5 | 7 | CURSOR_SPRITE_EDGES_TOP_RIGHT |
| 180 | 5 | 8 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT |
| 181 | 5 | 8 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT |
| 182 | 5 | 9 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT |
| 183 | 5 | 9 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT |
| 184 | 5 | 0xa | CURSOR_SPRITE_CORNERS_TOP |
| 185 | 5 | 0xb | CURSOR_SPRITE_CORNERS_LEFT |
| 186 | 5 | 0xc | CURSOR_SPRITE_CORNERS_RIGHT |
| 187 | 5 | 0xd | CURSOR_SPRITE_CORNERS_BOTTOM |
| 188 | 5 | 0xf | CURSOR_SPRITE_CORNER_TOP_LEFT |
| 189 | 5 | 0x10 | CURSOR_SPRITE_CORNER_TOP_RIGHT |
| 190 | 5 | 0x11 | CURSOR_SPRITE_CORNER_BOTTOM_LEFT |
| 191 | 5 | 0x12 | CURSOR_SPRITE_CORNER_BOTTOM_RIGHT |

   行號以本紀錄寫成時的 src/ 為準；若已移動（例如 object2_000514ca 先把 `case` 的數字改成 `CURSOR_OVERLAY_*`），以「switch 的第幾個 case、該 case 內第幾個呼叫」定位：case 1、2 各 1 個，case 3 有 5 個，case 4 有 13 個，case 5 有 21 個，順序同上表。
5. tests/ 沒有這些字面值或這個參數的寫法，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/gfx` 建立 4 byte 的 `cursor_sprite` enum，並把 fd2_blit_24x24_at_window_relative_pos 第 3 個參數的型別改成它；沒有標籤或全域要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x1 | 3 | CURSOR_SPRITE_BOX | 00012305, 00012392, 000124c5, 00012779-00012783 | 完整方框：模式 2 的單格範圍與模式 4、5 的中心格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x2 | 3 | CURSOR_SPRITE_OPEN_BOTTOM | 00012328, 000123a8, 000124db | 上、左、右三邊：模式 3、4、5 的菱形上端頂點（y−1、y−2、y−3） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x3 | 3 | CURSOR_SPRITE_OPEN_RIGHT | 0001233f, 000123c1, 000124f4 | 上、左、下三邊：菱形左端頂點（x−1、x−2、x−3） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x4 | 3 | CURSOR_SPRITE_OPEN_LEFT | 00012356, 000123da, 0001250d | 上、右、下三邊：菱形右端頂點（x+1、x+2、x+3） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x5 | 3 | CURSOR_SPRITE_OPEN_TOP | 0001236d, 000123f3, 00012526 | 左、右、下三邊：菱形下端頂點（y+1、y+2、y+3） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x6 | 3 | CURSOR_SPRITE_EDGES_TOP_LEFT | 0001240c, 0001253f, 00012559 | 上邊與左邊：菱形左上斜邊的格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x7 | 3 | CURSOR_SPRITE_EDGES_TOP_RIGHT | 00012424, 00012573, 0001258d | 上邊與右邊：菱形右上斜邊的格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x8 | 3 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT | 0001243c, 000125a7, 000125c1 | 左邊與下邊：菱形左下斜邊的格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x9 | 3 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT | 00012454, 000125db, 000125f5 | 右邊與下邊：菱形右下斜邊的格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xa | 2 | CURSOR_SPRITE_CORNERS_TOP | 0001246c, 0001260f | 左上、右上兩角的點：中心正上方的內部格（模式 4 的 y−1、模式 5 的 y−2） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xb | 2 | CURSOR_SPRITE_CORNERS_LEFT | 00012483, 00012628 | 左上、左下兩角的點：中心正左方的內部格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xc | 2 | CURSOR_SPRITE_CORNERS_RIGHT | 0001249a, 00012641 | 右上、右下兩角的點：中心正右方的內部格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xd | 2 | CURSOR_SPRITE_CORNERS_BOTTOM | 000124b1, 0001265a | 左下、右下兩角的點：中心正下方的內部格（0x124B1 推入後跳到 0x1236F 共用尾段） |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x0 | 1 | CURSOR_SPRITE_BRACKETS | 000122ef, 000122f7, 0001237c | 四角括號：模式 1 的平常游標 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xe | 1 | CURSOR_SPRITE_CORNERS_ALL | 00012312 | 四角的點：模式 3 的中心格 |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0xf | 1 | CURSOR_SPRITE_CORNER_TOP_LEFT | 00012673 | 只有左上角的點：模式 5 的 (x−1, y−1) |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x10 | 1 | CURSOR_SPRITE_CORNER_TOP_RIGHT | 0001268b | 只有右上角的點：模式 5 的 (x+1, y−1) |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x11 | 1 | CURSOR_SPRITE_CORNER_BOTTOM_LEFT | 000126a3 | 只有左下角的點：模式 5 的 (x−1, y+1) |
| param:fd2_blit_24x24_at_window_relative_pos#2 | 0x12 | 1 | CURSOR_SPRITE_CORNER_BOTTOM_RIGHT | 000126bb, 0001237c | 只有右下角的點：模式 5 的 (x+1, y+1)，0x126CB 跳到 0x1237C 呼叫 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000122ef:0 | CURSOR_SPRITE_BRACKETS | 四角括號：模式 1 的平常游標 |
| I:00012305:0 | CURSOR_SPRITE_BOX | 完整方框：模式 2 的單格範圍與模式 4、5 的中心格 |
| I:00012312:0 | CURSOR_SPRITE_CORNERS_ALL | 四角的點：模式 3 的中心格 |
| I:00012328:0 | CURSOR_SPRITE_OPEN_BOTTOM | 上、左、右三邊：模式 3、4、5 的菱形上端頂點（y−1、y−2、y−3） |
| I:0001233f:0 | CURSOR_SPRITE_OPEN_RIGHT | 上、左、下三邊：菱形左端頂點（x−1、x−2、x−3） |
| I:00012356:0 | CURSOR_SPRITE_OPEN_LEFT | 上、右、下三邊：菱形右端頂點（x+1、x+2、x+3） |
| I:0001236d:0 | CURSOR_SPRITE_OPEN_TOP | 左、右、下三邊：菱形下端頂點（y+1、y+2、y+3） |
| I:00012392:0 | CURSOR_SPRITE_BOX | 完整方框：模式 2 的單格範圍與模式 4、5 的中心格 |
| I:000123a8:0 | CURSOR_SPRITE_OPEN_BOTTOM | 上、左、右三邊：模式 3、4、5 的菱形上端頂點（y−1、y−2、y−3） |
| I:000123c1:0 | CURSOR_SPRITE_OPEN_RIGHT | 上、左、下三邊：菱形左端頂點（x−1、x−2、x−3） |
| I:000123da:0 | CURSOR_SPRITE_OPEN_LEFT | 上、右、下三邊：菱形右端頂點（x+1、x+2、x+3） |
| I:000123f3:0 | CURSOR_SPRITE_OPEN_TOP | 左、右、下三邊：菱形下端頂點（y+1、y+2、y+3） |
| I:0001240c:0 | CURSOR_SPRITE_EDGES_TOP_LEFT | 上邊與左邊：菱形左上斜邊的格 |
| I:00012424:0 | CURSOR_SPRITE_EDGES_TOP_RIGHT | 上邊與右邊：菱形右上斜邊的格 |
| I:0001243c:0 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT | 左邊與下邊：菱形左下斜邊的格 |
| I:00012454:0 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT | 右邊與下邊：菱形右下斜邊的格 |
| I:0001246c:0 | CURSOR_SPRITE_CORNERS_TOP | 左上、右上兩角的點：中心正上方的內部格（模式 4 的 y−1、模式 5 的 y−2） |
| I:00012483:0 | CURSOR_SPRITE_CORNERS_LEFT | 左上、左下兩角的點：中心正左方的內部格 |
| I:0001249a:0 | CURSOR_SPRITE_CORNERS_RIGHT | 右上、右下兩角的點：中心正右方的內部格 |
| I:000124b1:0 | CURSOR_SPRITE_CORNERS_BOTTOM | 左下、右下兩角的點：中心正下方的內部格（0x124B1 推入後跳到 0x1236F 共用尾段） |
| I:000124c5:0 | CURSOR_SPRITE_BOX | 完整方框：模式 2 的單格範圍與模式 4、5 的中心格 |
| I:000124db:0 | CURSOR_SPRITE_OPEN_BOTTOM | 上、左、右三邊：模式 3、4、5 的菱形上端頂點（y−1、y−2、y−3） |
| I:000124f4:0 | CURSOR_SPRITE_OPEN_RIGHT | 上、左、下三邊：菱形左端頂點（x−1、x−2、x−3） |
| I:0001250d:0 | CURSOR_SPRITE_OPEN_LEFT | 上、右、下三邊：菱形右端頂點（x+1、x+2、x+3） |
| I:00012526:0 | CURSOR_SPRITE_OPEN_TOP | 左、右、下三邊：菱形下端頂點（y+1、y+2、y+3） |
| I:0001253f:0 | CURSOR_SPRITE_EDGES_TOP_LEFT | 上邊與左邊：菱形左上斜邊的格 |
| I:00012559:0 | CURSOR_SPRITE_EDGES_TOP_LEFT | 上邊與左邊：菱形左上斜邊的格 |
| I:00012573:0 | CURSOR_SPRITE_EDGES_TOP_RIGHT | 上邊與右邊：菱形右上斜邊的格 |
| I:0001258d:0 | CURSOR_SPRITE_EDGES_TOP_RIGHT | 上邊與右邊：菱形右上斜邊的格 |
| I:000125a7:0 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT | 左邊與下邊：菱形左下斜邊的格 |
| I:000125c1:0 | CURSOR_SPRITE_EDGES_BOTTOM_LEFT | 左邊與下邊：菱形左下斜邊的格 |
| I:000125db:0 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT | 右邊與下邊：菱形右下斜邊的格 |
| I:000125f5:0 | CURSOR_SPRITE_EDGES_BOTTOM_RIGHT | 右邊與下邊：菱形右下斜邊的格 |
| I:0001260f:0 | CURSOR_SPRITE_CORNERS_TOP | 左上、右上兩角的點：中心正上方的內部格（模式 4 的 y−1、模式 5 的 y−2） |
| I:00012628:0 | CURSOR_SPRITE_CORNERS_LEFT | 左上、左下兩角的點：中心正左方的內部格 |
| I:00012641:0 | CURSOR_SPRITE_CORNERS_RIGHT | 右上、右下兩角的點：中心正右方的內部格 |
| I:0001265a:0 | CURSOR_SPRITE_CORNERS_BOTTOM | 左下、右下兩角的點：中心正下方的內部格（0x124B1 推入後跳到 0x1236F 共用尾段） |
| I:00012673:0 | CURSOR_SPRITE_CORNER_TOP_LEFT | 只有左上角的點：模式 5 的 (x−1, y−1) |
| I:0001268b:0 | CURSOR_SPRITE_CORNER_TOP_RIGHT | 只有右上角的點：模式 5 的 (x+1, y−1) |
| I:000126a3:0 | CURSOR_SPRITE_CORNER_BOTTOM_LEFT | 只有左下角的點：模式 5 的 (x−1, y+1) |
| I:000126bb:0 | CURSOR_SPRITE_CORNER_BOTTOM_RIGHT | 只有右下角的點：模式 5 的 (x+1, y+1)，0x126CB 跳到 0x1237C 呼叫 |
