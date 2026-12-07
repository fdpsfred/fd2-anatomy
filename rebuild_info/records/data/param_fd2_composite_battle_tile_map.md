# param_fd2_composite_battle_tile_map
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_composite_battle_tile_map`（0x11EEE）的六個參數依序是目的位址、目的列距、每列要畫的圖塊欄數、要畫的圖塊列數、視窗原點 X、視窗原點 Y（序言 4 個 PUSH 加 `SUB ESP,0x8` 之後，參數在 [ESP+0x1C]～[ESP+0x30]；0x1222F `CMP EBP,[ESP+0x24]` 是欄迴圈的上限、0x1218F `CMP EAX,[ESP+0x28]` 是列迴圈的上限、0x12199 與 0x121A4 把列加上 [ESP+0x30]、欄加上 [ESP+0x2C] 去查 tile map）。本單位的候選有兩類：呼叫端推入的欄數與列數（57 筆，27 個呼叫點），以及函式內部背景矩形路徑的兩個列距立即數（2 筆）。

**1. 戰場視窗的格數：沿用 object2_00053a81 的 `enum battle_view_tiles`（`src/include/gfx.h`，Ghidra `/fd2/gfx`），本單位不另外宣告。** object2_00053a81 在 `gfx.h` 的 `enum work_area_anchor` 之後新增 `enum battle_view_tiles`，其中 `BATTLE_VIEW_COLS = BATTLE_VIEW_WIDTH / TILE_SIZE`（13）、`BATTLE_VIEW_ROWS = BATTLE_VIEW_HEIGHT / TILE_SIZE`（8），依據是 0x11C20 `SUB EAX,0xd`（地圖寬減 13，0x11C23 與視窗原點 X [0x53AA9] 比較）與 0x11BC1 `SUB EAX,0x8`（地圖高減 8，0x11BC4 與視窗原點 Y [0x53AAD] 比較）。這兩個值與本單位呼叫端推入的欄數、列數是同一個量（視窗的格數），名稱與值都相同，所以本單位只改寫呼叫端，沿用該宣告；`BATTLE_VIEW_WIDTH`、`BATTLE_VIEW_HEIGHT` 維持 `13 * TILE_SIZE`、`8 * TILE_SIZE`，不改寫成以格數相乘（否則與 battle_view_tiles 的除法定義互相引用，無法編譯）。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| BATTLE_VIEW_COLS | 0xD | 戰場視窗的寬（圖塊欄數），宣告在 object2_00053a81 的 enum battle_view_tiles |
| BATTLE_VIEW_ROWS | 8 | 戰場視窗的高（圖塊列數），宣告在 object2_00053a81 的 enum battle_view_tiles |

格數與像素尺寸的關係由同一個畫格中的指令確認：0x11CD4／0x11CD6 推入 8 與 0xD 合成視窗之後，0x11D12 起以 `fd2_blit_rectangle` 複製 0xC0 列、每列 0x138 byte（8 × 0x18、13 × 0x18）；0x1790E／0x17910 之後的 0x17951、0x17956 同樣如此。所以 `BATTLE_VIEW_WIDTH / TILE_SIZE` 等於呼叫端推入的 0xD、`BATTLE_VIEW_HEIGHT / TILE_SIZE` 等於推入的 8。

呼叫端的寫法：

- 0xD（26 筆）與 8（25 筆）：一般的整個視窗重畫，寫 BATTLE_VIEW_COLS、BATTLE_VIEW_ROWS。
- 9（4 筆）：多畫一列，寫 `BATTLE_VIEW_ROWS + 1`。逐筆讀過 asm：
  - 0x12FD1（fd2_walk_step_down）：0x12F94 `TEST EDI,EDI` 不為 0 時（垂直捲動，EDI = 0x720 = 4 × 0x1C8，0x12F2F 把視窗來源往下移）推入 9，原點 Y 不變，多畫的是視窗下方一列。
  - 0x13220（fd2_walk_step_up）：0x132A6 `CMP [0x53AAD],0` 成立（原點 Y 為 0）時推入 9，原點 Y 為 0，多畫的是下方一列。
  - 0x132CA（fd2_walk_step_up）：原點 Y 不為 0 時推入 9，0x132BD-0x132C3 推入原點 Y − 1、0x132D8 合成起點是視窗上方一個圖塊（0x55C8），多畫的是上方一列。
  - 0x24B69（fd2_animate_screen_shake）：推入 9 之後，0x24BA2-0x24BB7 在奇數畫格把複製來源往下 1 條像素列（`(EBX & 1) * 0x1C8`），複製 0xC0 列時最下面一條像素列落在第 9 列圖塊內。
- 0xE（2 筆）：多畫一欄，寫 `BATTLE_VIEW_COLS + 1`。0x130CF（fd2_walk_step_left）：0x130C6-0x130CC 推入原點 X − 1、0x130DB 合成起點是視窗左邊一個圖塊（0x8070），多畫的是左方一欄；0x1343D（fd2_walk_step_right）：0x133FE `TEST EDI,EDI` 不為 0 時（水平捲動，EDI = 4）推入 0xE，原點 X 不變，多畫的是右方一欄。

src/ 在 fd2_walk_step_down 與 fd2_walk_step_right 用區域變數 `composite_height`、`composite_width` 承接兩種值（`src/anim/aniwalk.c` 第 95、316 行），換成常數的位置是這兩個指定式。

**2. 視差背景的寬：新增 `enum parallax_bg_width`（`src/include/gfx.h`，Ghidra `/fd2/gfx`）。**

| 常數 | 值 | 意義 |
| --- | --- | --- |
| PARALLAX_BG_WIDTH_CH18_CH28 | 0x1CE | 第 18、28 章（章節索引 0x11、0x1B）背景圖的寬（462 像素），也是它的列距 |
| PARALLAX_BG_WIDTH_CH22_CH23 | 0x198 | 第 22、23 章（章節索引 0x15、0x16）背景圖的寬（408 像素），也是它的列距 |

這兩章組的背景圖載入在 `data_fd2_graphics_static_bg_buffer_ptr`（0x53AFF）指向的緩衝區：`fd2_load_chapter_background_layers` 以 EDI 為寬（0x10660 `MOV EDI,0x1ce` 是預設、0x10701／0x10718 `MOV EDI,0x198` 是索引 0x15、0x16，0x11、0x1B 沿用預設），0x10736-0x10744 配置寬 × 高 byte，再以 EDI 當 `fd2_rle_blit_sprite` 的目的列距解出上下兩半（0x10767、0x10799 `PUSH EDI`）。合成時 `fd2_composite_battle_tile_map` 依同一組章節選 EBX（0x12018 `MOV EBX,0x1ce` 是 0x11、0x1B，0x1201F `MOV EBX,0x198` 是 0x15、0x16），0x1202E `PUSH EBX` 成為 `fd2_blit_rectangle` 的來源列距，0x12046、0x12070 以 EBX 把原點 Y 與縱向捲動量換成 byte 位移。值既是寬也是列距，名稱用 WIDTH（同一個值在載入端是 malloc 大小的寬因數）。兩章組的高不同（0xE2、0xF4 與 0x114、0x100，0x10665、0x1072F、0x10706、0x1071D），所以只依寬分組命名，章號依 GLOSSARY.md 的 CH 寫法。

0x10660、0x10701、0x10718 屬於 rest_rsrc_rsrc 的候選（`src/rsrc/rsrc.c` 第 99、123、127 行），本單位不認領，在「交出的事項」請該單位沿用這兩個名稱。

## 型別、長度、邊界與依據

- 兩組常數都是正值，所屬 enum 沒有負值成員。呼叫端只把它們當 `PUSH imm8` 推入（例如 0x11CD4 `PUSH 0x8`、0x11CD6 `PUSH 0xd`），沒有拿來比較；`composite_height`、`composite_width` 是 `uint32`，三元運算式的兩個分支都是同一個 enum 的常數。`fd2_composite_battle_tile_map` 內部以 `JGE`（0x12193、0x12233）比較的是 `uint32` 參數，不是這些常數。換成常數後推入的仍是同一個立即數。
- `src_stride = PARALLAX_BG_WIDTH_...` 是 `MOV EBX,imm32` 的來源（0x12018、0x1201F），之後只做乘法與推入，沒有比較，號性無關。
- `BATTLE_VIEW_COLS`、`BATTLE_VIEW_ROWS` 是 `BATTLE_VIEW_WIDTH / TILE_SIZE`（0x138 / 0x18 = 0xD）與 `BATTLE_VIEW_HEIGHT / TILE_SIZE`（0xC0 / 0x18 = 8）的整除，沒有餘數，值與原本的字面值相同。
- `BATTLE_VIEW_COLS + 1`、`BATTLE_VIEW_ROWS + 1` 是常數運算式，編譯成同一個立即數（0xE、9）。
- 參數 `n_cols`、`n_rows` 是計數，不是列舉值，參數不加 `/* enum */` 註解。
- 0x51A87、0x51A8B 的 const 全域（`data_fd2_battle_view_window_width_tiles` = 13、`..._height_tiles` = 8）是記憶體中的另一份同值資料，讀它們的指令是記憶體存取，不是本單位的立即數；不能把立即數改寫成讀這兩個全域（會改變程式碼）。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（gate 應為 identical）。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他紀錄「交出的事項」中交給本單位的：

1. base_work_area_geometry「交出的事項」param_fd2_composite_battle_tile_map 一項（0x11CD8 的呼叫）：請本單位為格數 0xD 與 8 取名、BATTLE_VIEW_WIDTH／HEIGHT 改用該名稱。核對 0x11CD4 `PUSH 0x8`、0x11CD6 `PUSH 0xd` 是 0x11CE8 呼叫的第 4、3 個參數，0x11D12 起複製 0xC0 列、每列 0x138 byte，成立；格數的名稱 BATTLE_VIEW_COLS／BATTLE_VIEW_ROWS 由 object2_00053a81 的 enum battle_view_tiles 以 `BATTLE_VIEW_WIDTH / TILE_SIZE`、`BATTLE_VIEW_HEIGHT / TILE_SIZE` 宣告（見第 3 項），本單位沿用並改寫 27 個呼叫點。該項請求的「BATTLE_VIEW_WIDTH／HEIGHT 改用格數名稱」不做：兩個量的關係已由 battle_view_tiles 的除法定義表達，反過來再以格數定義像素尺寸會互相引用而無法編譯。同一項提到的 0x8070、0x55C8（0x130DB、0x132D8）已由 object2_00053a49 認領（該紀錄的「後續事項」3），本單位不處理。
2. base_work_area_geometry「交出的事項」持有 `fd2_composite_battle_tile_map` 與 `fd2_load_chapter_background_layers` 紀錄的單位一項（0x12018、0x1201F、0x10701、0x10718）：核對 0x12018／0x1201F 選的 EBX 經 0x1202E 成為 `fd2_blit_rectangle` 的來源列距、來源是 0x1203A 的 [0x53AFF]，載入端 0x10767、0x10799 以同一個寬當目的列距，成立；設計第 2 部分以 `enum parallax_bg_width` 取名，0x12018、0x1201F 由本單位認領，載入端的三個立即數交給 rest_rsrc_rsrc。
3. object2_00053a81 的設計（gfx.h 新增 `enum battle_view_tiles`，含 BATTLE_VIEW_COLS、BATTLE_VIEW_ROWS，依據 0x11C20、0x11BC1）：核對 0x11C1B 讀地圖寬 [0x53AC1]、0x11C20 `SUB EAX,0xd`、0x11C23 與視窗原點 X [0x53AA9] 比較；0x11BBC 讀地圖高 [0x53AC5]、0x11BC1 `SUB EAX,0x8`、0x11BC4 與視窗原點 Y [0x53AAD] 比較，兩者都是視窗的格數，與本單位推入 `fd2_composite_battle_tile_map` 的欄數、列數同義、同值。結論：常數只宣告一次，本單位沿用 object2_00053a81 的 enum battle_view_tiles，不在 battle_view_geometry 另加成員、也不改寫 BATTLE_VIEW_WIDTH／HEIGHT；本單位的套用以該宣告已套用為前提。依據：00011c20, 00011bc1

## 重大翻案

- `fd2_composite_battle_tile_map` 的函式標頭說「22 個呼叫者全部傳入 (ws, 456, 13, 8, ...)」，不對：走路動畫與震動畫面會多畫一列或一欄，傳入 9 列（0x12FD1、0x13220、0x132CA、0x24B69）或 14 欄（0x130CF、0x1343D）。依據：00012fd1, 00013220, 000132ca, 00024b69, 000130cf, 0001343d

## 交出的事項

- 給 rest_rsrc_rsrc：`fd2_load_chapter_background_layers` 的背景寬 0x10660 `MOV EDI,0x1ce`（`src/rsrc/rsrc.c` 第 99 行）寫 PARALLAX_BG_WIDTH_CH18_CH28，0x10701、0x10718 `MOV EDI,0x198`（第 123、127 行）寫 PARALLAX_BG_WIDTH_CH22_CH23；EDI 在 0x10738 乘高配置緩衝區、在 0x10767、0x10799 當解壓的目的列距，與 0x12018／0x1201F 合成時的來源列距是同一個量。依據：00010660, 00010701, 00010718, 00010738, 00010767, 00010799
- 給逐函式改寫：`src/gfx/rndscene.c` fd2_composite_battle_tile_map 的函式標頭（plate 由它產生）「confirmed by all 22 callers which pass (ws, 456, 13, 8, origin_x, origin_y)」要改成 22 個呼叫函式中多數傳入 BATTLE_VIEW_COLS × BATTLE_VIEW_ROWS，走路與震動畫面傳入多一列或多一欄；「src_stride = 0x1CE (0x11/0x1B) or 0x198 (others)」可改為引用 `enum parallax_bg_width`。本單位不動函式標頭。依據：00012fd1, 000130cf, 0001343d, 00024b69, 00012018, 0001201f
- 給 object2_00053a81：本單位的 27 個 `fd2_composite_battle_tile_map` 呼叫點改寫成該單位 `enum battle_view_tiles` 的 BATTLE_VIEW_COLS、BATTLE_VIEW_ROWS（含 `+ 1` 的形式），本單位不另外宣告；該單位若改名、改值或改宣告位置，本單位的套用要跟著重看。依據：00011c20, 00011bc1, 00011cd4, 00011cd6
- 給 object2_000514ca（或之後整理 `src/table/btltab.c` 的票）：`data_fd2_battle_view_window_width_tiles`（13）與 `data_fd2_battle_view_window_height_tiles`（8）的初值可以寫成 BATTLE_VIEW_COLS、BATTLE_VIEW_ROWS（資料 byte 不變），表明它們與呼叫端推入的格數是同一個量。依據：00012715-00012724, 00013363-00013374

## 套用

src/ 修改（只換常數名與加宣告，FD2.EXE 應逐 byte 不變）：

1. 前置條件：`src/include/gfx.h` 已有 object2_00053a81 套用的 `enum battle_view_tiles`（含 `BATTLE_VIEW_COLS = BATTLE_VIEW_WIDTH / TILE_SIZE`、`BATTLE_VIEW_ROWS = BATTLE_VIEW_HEIGHT / TILE_SIZE`）。本單位不宣告這兩個常數，也不改 `enum battle_view_geometry`（`BATTLE_VIEW_WIDTH`、`BATTLE_VIEW_HEIGHT` 與其上方註解都不動）。若套用時 gfx.h 中找不到 `enum battle_view_tiles`，停止套用本單位並回報編排者，等 object2_00053a81 套用後再做。
2. `src/include/gfx.h`：在 `enum work_area_anchor { ... };` 的結尾 `};` 與 object2_00053a81 加入的 `enum battle_view_tiles` 區塊（含其上方註解）之後、下一個宣告之前加入：
   ```c
   /* Width in pixels, which is also the row stride, of the two-part parallax
    * background that fd2_load_chapter_background_layers builds in
    * data_fd2_graphics_static_bg_buffer_ptr for chapter indices 0x11, 0x15,
    * 0x16 and 0x1B, and that fd2_composite_battle_tile_map copies the battle
    * view out of. The two chapter pairs differ in height as well; only the
    * width is shared within a pair. */
   enum parallax_bg_width {
       PARALLAX_BG_WIDTH_CH18_CH28 = 0x1CE, /* 462: chapter indices 0x11 and 0x1B */
       PARALLAX_BG_WIDTH_CH22_CH23 = 0x198  /* 408: chapter indices 0x15 and 0x16 */
   };
   ```
3. `src/gfx/rndscene.c` fd2_composite_battle_tile_map 內文：`            src_stride = 0x1ce;` 改成 `            src_stride = PARALLAX_BG_WIDTH_CH18_CH28;`；`            src_stride = 0x198;` 改成 `            src_stride = PARALLAX_BG_WIDTH_CH22_CH23;`。函式標頭不動。
4. 呼叫端：下列每個 `fd2_composite_battle_tile_map(` 呼叫的第 3 個引數（欄數）與第 4 個引數（列數），字面值 `0xd`／`0xD` 改成 `BATTLE_VIEW_COLS`、`8` 改成 `BATTLE_VIEW_ROWS`、`9` 改成 `BATTLE_VIEW_ROWS + 1`、`0xE` 改成 `BATTLE_VIEW_COLS + 1`（其他引數、換行與縮排不動；行號是呼叫所在行，引數可能在下一兩行）：
   - `src/anim/anicombt.c` 第 485、520、1244 行：`0xd, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/anim/aniui.c` 第 106 行（fd2_animate_screen_shake）：`0xD, 9` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1`。
   - `src/anim/aniui.c` 第 741、765 行：`0xD, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/anim/aniwalk.c` 第 95 行：`composite_height = (scroll_delta_y == 0) ? 8 : 9;` → `composite_height = (scroll_delta_y == 0) ? BATTLE_VIEW_ROWS : BATTLE_VIEW_ROWS + 1;`；第 96 行呼叫：`0xD, composite_height` → `BATTLE_VIEW_COLS, composite_height`。
   - `src/anim/aniwalk.c` 第 164 行（fd2_walk_step_left）：`0xE, 8` → `BATTLE_VIEW_COLS + 1, BATTLE_VIEW_ROWS`。
   - `src/anim/aniwalk.c` 第 238、244 行（fd2_walk_step_up）：`0xD, 9` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1`（兩處）。
   - `src/anim/aniwalk.c` 第 316 行：`composite_width = (scroll_delta_x == 0) ? 0xD : 0xE;` → `composite_width = (scroll_delta_x == 0) ? BATTLE_VIEW_COLS : BATTLE_VIEW_COLS + 1;`；第 317 行呼叫：`composite_width, 8` → `composite_width, BATTLE_VIEW_ROWS`。
   - `src/dialog/dialog.c` 第 839、961、1013 行：`0xD, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/field/chtrans.c` 第 104 行：`0xD, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/gfx/rndscene.c` 第 104、500、737 行：`0xd, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`（函式標頭中的 `13, 8` 範例不動）。
   - `src/input/input.c` 第 244、297 行：`0xD, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/spell/spellcin.c` 第 205、531、660、977 行：`0xd, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/ui_menu/menucfg.c` 第 139 行：`0xD, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - `src/ui_menu/status.c` 第 456、481 行：`0xd, 8` → `BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS`。
   - 合計 27 個呼叫點；套用後 `grep -n -A3 "fd2_composite_battle_tile_map(" src/*/*.c` 中，除了函式定義與註解，不應再有字面值的欄數或列數。
5. tests/ 沒有這些字面值的寫法，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/gfx` 建立 `parallax_bg_width` enum；BATTLE_VIEW_COLS、BATTLE_VIEW_ROWS 只存在於 object2_00053a81 的 `battle_view_tiles` enum（由該單位的套用建立），本單位不在 `battle_view_geometry` 或其他 enum 加這兩個成員。沒有全域、標籤或參數型別要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_composite_battle_tile_map#2 | 0xd | 26 | BATTLE_VIEW_COLS | 00011cd6, 00011d17, 0001222f, 00012fa6, 00013410 | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| param:fd2_composite_battle_tile_map#3 | 0x8 | 25 | BATTLE_VIEW_ROWS | 00011cd4, 00011d12, 0001218f, 00012fa4, 0001343b | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| param:fd2_composite_battle_tile_map#3 | 0x9 | 4 | BATTLE_VIEW_ROWS + 1 | 00012fd1, 00013220, 000132ca, 00024b69, 00024ba7 | 多畫視窗上方或下方一列：走路捲動與震動畫面 |
| param:fd2_composite_battle_tile_map#2 | 0xe | 2 | BATTLE_VIEW_COLS + 1 | 000130c6-000130cf, 000133fe, 0001343d | 多畫視窗左方或右方一欄：走路往左與往右捲動 |
| param:fd2_composite_battle_tile_map#5 | 0x198 | 1 | PARALLAX_BG_WIDTH_CH22_CH23 | 0001201f, 0001202e, 00012046, 00010718, 00010767 | 第 22、23 章視差背景圖的寬與列距 |
| param:fd2_composite_battle_tile_map#5 | 0x1ce | 1 | PARALLAX_BG_WIDTH_CH18_CH28 | 00012018, 0001202e, 00012046, 00010660, 00010767 | 第 18、28 章視差背景圖的寬與列距 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011cd4:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00011cd6:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00012018:1 | PARALLAX_BG_WIDTH_CH18_CH28 | 第 18、28 章視差背景圖的寬與列距 |
| I:0001201f:1 | PARALLAX_BG_WIDTH_CH22_CH23 | 第 22、23 章視差背景圖的寬與列距 |
| I:00012fa4:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00012fa6:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00012fd1:0 | BATTLE_VIEW_ROWS + 1 | 多畫視窗上方或下方一列：走路捲動與震動畫面 |
| I:000130cd:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:000130cf:0 | BATTLE_VIEW_COLS + 1 | 多畫視窗左方或右方一欄：走路往左與往右捲動 |
| I:00013220:0 | BATTLE_VIEW_ROWS + 1 | 多畫視窗上方或下方一列：走路捲動與震動畫面 |
| I:00013222:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:000132ca:0 | BATTLE_VIEW_ROWS + 1 | 多畫視窗上方或下方一列：走路捲動與震動畫面 |
| I:000132cc:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001340e:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00013410:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001343b:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001343d:0 | BATTLE_VIEW_COLS + 1 | 多畫視窗左方或右方一欄：走路往左與往右捲動 |
| I:000136ef:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:000136f1:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:000174ae:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:000174b0:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001790e:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00017910:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00018bdb:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00018bdd:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00019835:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00019837:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00019a23:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00019a25:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00019b70:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00019b72:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001b233:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001b235:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001b318:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001b31a:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001cbb9:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001cbbb:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001dcbe:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001dcc0:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001dd71:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001dd73:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001e62c:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001e62e:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0001f3ed:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0001f3ef:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00021905:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00021907:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00021ef9:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00021efb:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:0002229b:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:0002229d:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00024664:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00024666:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00024b69:0 | BATTLE_VIEW_ROWS + 1 | 多畫視窗上方或下方一列：走路捲動與震動畫面 |
| I:00024b6b:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00032c1e:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00032c20:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
| I:00032cc7:0 | BATTLE_VIEW_ROWS | 要畫的圖塊列數：整個戰場視窗高 8 格 |
| I:00032cc9:0 | BATTLE_VIEW_COLS | 每列要畫的圖塊欄數：整個戰場視窗寬 13 格 |
