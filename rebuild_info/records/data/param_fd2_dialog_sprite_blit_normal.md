# param_fd2_dialog_sprite_blit_normal
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_dialog_sprite_blit_normal`（0x4E8AF）以第 1 個參數為目的位址（0x4E8B3 `MOV EDI,[EBP+0x8]`）、第 2 個參數為精靈資料（0x4E8B6 `MOV ESI,[EBP+0xC]`，開頭兩個 word 是寬與高，0x4E8BC-0x4E8C3）、第 3 個參數為目的列距（0x4E8B9 `MOV EBX,[EBP+0x10]`，每畫完一列 0x4E8D8 `ADD EDI,EBX`）。本單位的必要候選都是第 1 個參數的立即數，三個值都是 VGA 畫面（`SCREEN_BASE`）上的像素位址，列距參數都是 0x140（`SCREEN_PITCH`）。依 `src_conventions.md`「畫面位址」與 `base_screen_buffer` 的規則寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，x、y 用十進位，與 `object2_00053a81` 對同一個金錢面板位移的寫法（`PIXEL_ADDR(0, SCREEN_PITCH, 5, 95)`）一致。本單位不新增常數或型別。

1. **0xA972A（2 筆）**：`fd2_render_chapter_intro_dialog_panels` 模式 1／3（0x2DAE8）與模式 2（0x2DB7D）的上方捲動指示精靈。0xA972A − 0xA0000 = 0x972A = 120 × 0x140 + 298，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120)`。捲動位移 [0x5412F] 為 0 時畫圖集 +0x4A 那一格，否則畫隨畫格動的 (frame/2 + 0xB) 格（0x2DAAE-0x2DAE7、0x2DB51-0x2DB7C）。
2. **0xAE36A（2 筆）**：同一個函式的下方捲動指示精靈（0x2DB26，0x2DB46 的 JMP 也匯入這裡；0x2DBCB）。0xE36A = 181 × 0x140 + 298，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181)`。捲動位移加 6（模式 1／3，0x2DAFA）或加 3（模式 2，0x2DB8F）小於項目數 [0x5413F] 時畫 (frame/2 + 0xD) 格，否則畫 +0x4A 那一格。兩個位置在同一欄（298）、上下相差 61 列，所以是上方與下方的指示，不是 src/ 註解所寫的左右兩個面板（見「重大翻案」）。「+0x4A 那一格是沒有可捲動方向時的靜態圖」只是由分支條件得到的推論，程式碼看不出圖的內容。
3. **0xA76C5（2 筆）**：`fd2_run_chapter_intro_menu_main`（0x2E3F8）與 `fd2_run_chapter_intro_menu_typeC`（0x307B7）把圖集 +0xA 指向的金錢面板精靈（0x2E3E8-0x2E3F0、0x307A7-0x307AF）畫到畫面上。0x76C5 = 95 × 0x140 + 5，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95)`。緊接著同一個精靈以同一個位移 0x76C5 畫進背景快照緩衝區（0x2E427-0x2E432、0x307E6 起），金錢數字畫在 0xA7BD0／快照 +0x7BD0（0x2E414、0x2E44E），這幾筆由 `object2_00053a81` 與 `param_fd2_render_decimal_number_to_buffer` 持有。

## 型別、長度、邊界與依據

- `PIXEL_ADDR` 的引數全是常數：`SCREEN_BASE`（0xA0000）與 `SCREEN_PITCH`（0x140）是 enum 常數，運算式在編譯期摺成 0xA972A、0xAE36A、0xA76C5，`PUSH imm32`（0x2DAE8 等）不變。結果是 int 常數，傳給 `uint32 dst` 參數（`src/include/gfx.h` 第 325 行），與現在的字面值相同。
- 這三個位址加上精靈的寬高都在 320×200 畫面內的前提是推論：精靈的寬高存在資源檔的精靈資料裡，asm 不檢查邊界（0x4E8CB-0x4E8DC 只依寬高迴圈）。
- 本單位沒有全域、沒有 struct，所以沒有「全域型別」一節。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已 commit 的其他設計紀錄的「交出的事項」中沒有點名本單位、本單位的 key 或這三個位址的項目；`base_screen_buffer` 交給「持有合成畫面位址紀錄的單位」的通則（以 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)` 表示）適用於本單位，照做（設計第 1-3 項）。

## 重大翻案

- `src/gfx/rndmenu.c` 的 `fd2_render_chapter_intro_dialog_panels` 把畫在 0xA972A 與 0xAE36A 的兩個精靈稱為「左面板」與「右面板」，Ghidra 的 plate 也寫 Left panel／Right panel；兩個位址其實都在第 298 欄，分別在第 120 列與第 181 列，是上下兩個捲動指示（0x2DAE8、0x2DB26、0x2DB7D、0x2DBCB）。

## 交出的事項

- 給逐函式改寫（`fd2_render_chapter_intro_dialog_panels`，0x2D9FE）：Ghidra plate 中「Left panel @ y=0x972A」「Right panel @ y=0xAE36A」「Same left/right panels」「Scroll offset for left/right indicator sprites」等文字要改成上方／下方捲動指示（位置第 298 欄第 120、181 列）。這份 plate 本來就與 src/ 標頭不同文，由逐函式改寫在對齊 plate 時一併改正。依據：0002dae8, 0002db26, 0002db7d, 0002dbcb。

## 套用

src/ 修改（只換常數寫法與註解，FD2.EXE 應逐 byte 不變）：

1. `src/gfx/rndmenu.c` `fd2_render_chapter_intro_dialog_panels`：
   - 第 118、137 行 `fd2_dialog_sprite_blit_normal(0xA972A, atlas + sprite_off, SCREEN_PITCH);` 的 `0xA972A` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120)`。
   - 第 128、147 行 `fd2_dialog_sprite_blit_normal(0xAE36A, atlas + sprite_off, SCREEN_PITCH);` 的 `0xAE36A` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181)`。
   - 第 111、130 行 `/* left panel @ 0xA972A */` 改成 `/* upper scroll indicator */`；第 120 行 `/* right panel @ 0xAE36A */` 改成 `/* lower scroll indicator */`；第 139 行 `/* right panel @ 0xAE36A (cap uses scroll+3) */` 改成 `/* lower scroll indicator (cap uses scroll+3) */`。
   - 函式標頭第 57 行 ` * mode 1 / 3 -- two scroll panels (+ party roster overlay when mode 3):` 改成 ` * mode 1 / 3 -- two scroll indicators (+ party roster overlay when mode 3):`；第 59 行 ` *   left  @ 0xA972A : scroll==0 ? ...` 開頭的 `left  @ 0xA972A` 改成 `upper @ (298,120)`；第 60 行 ` *   right @ 0xAE36A : ...` 開頭的 `right @ 0xAE36A` 改成 `lower @ (298,181)`（兩行冒號之後的內容與第 61 行不動）；第 63 行 `same two panels` 改成 `same two indicators`，`right cap` 改成 `lower cap`。
2. `src/ui_menu/chintro.c`：第 147 行（`fd2_run_chapter_intro_menu_main`）與第 457 行（`fd2_run_chapter_intro_menu_typeC`）`fd2_dialog_sprite_blit_normal(0xa76c5, (uint32)money_panel_sprite, SCREEN_PITCH);` 的 `0xa76c5` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95)`。同檔第 148、458 行的 `0xa7bd0`、第 151、461 行的 `+ 0x76c5` 與函式標頭第 77、101、398、399 行不在本單位改。
3. header、原型、tests/ 不需修改（tests/ 沒有引用這三個字面值）。
4. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：本單位沒有型別、全域或標籤要改，`ghidra_apply.py` 應無事可做。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_dialog_sprite_blit_normal#0 | 0xa76c5 | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95) | 0002e3f8, 000307b7, 0004e8b3, 0002e3e8-0002e3f2, 000307a7-000307b1 | 金錢面板精靈在 VGA 畫面第 95 列第 5 欄：0x76C5 = 95 × 0x140 + 5，列距參數 0x140 |
| param:fd2_dialog_sprite_blit_normal#0 | 0xa972a | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120) | 0002dae8, 0002db7d, 0004e8b3, 0002daae-0002dae7, 0002db51-0002db7c | 上方捲動指示精靈在 VGA 畫面第 120 列第 298 欄：0x972A = 120 × 0x140 + 298 |
| param:fd2_dialog_sprite_blit_normal#0 | 0xae36a | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181) | 0002db26, 0002db46, 0002dbcb, 0004e8b3 | 下方捲動指示精靈在 VGA 畫面第 181 列第 298 欄：0xE36A = 181 × 0x140 + 298 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002dae8:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120) | 上方捲動指示精靈在 VGA 畫面第 120 列第 298 欄：0x972A = 120 × 0x140 + 298 |
| I:0002db26:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181) | 下方捲動指示精靈在 VGA 畫面第 181 列第 298 欄：0xE36A = 181 × 0x140 + 298 |
| I:0002db7d:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120) | 上方捲動指示精靈在 VGA 畫面第 120 列第 298 欄：0x972A = 120 × 0x140 + 298 |
| I:0002dbcb:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181) | 下方捲動指示精靈在 VGA 畫面第 181 列第 298 欄：0xE36A = 181 × 0x140 + 298 |
| I:0002e3f8:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95) | 金錢面板精靈在 VGA 畫面第 95 列第 5 欄：0x76C5 = 95 × 0x140 + 5，列距參數 0x140 |
| I:000307b7:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 5, 95) | 金錢面板精靈在 VGA 畫面第 95 列第 5 欄：0x76C5 = 95 × 0x140 + 5，列距參數 0x140 |
