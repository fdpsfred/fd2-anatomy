# param_fd2_blit_indexed_sprite_rle
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_blit_indexed_sprite_rle`（0x16886）的四個參數依序是目的緩衝區基底、目的列距、精靈表、精靈表中的精靈索引。本單位的 25 筆必要候選分成兩類，處理方式不同；本設計不新增任何型別或常數。

**第 1 個參數：VGA 畫面上的固定像素位址（7 筆）。** 每一筆都是呼叫前最後推入的 `PUSH imm32`，值是 0xA0000 加上 y × 0x140 + x，直接畫在畫面上。依 `src_conventions.md`「畫面位址」與 base_screen_buffer 交來的事項，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`（三個名稱都已在 `src/include/gfx.h`）。四個引數都是常數，編譯器摺成同一個立即數。x、y 用十進位，與 src/ 中既有的 `PIXEL_ADDR` 用法一致。

| 位址 | 值 | x | y | 用途（asm） |
| --- | --- | --- | --- | --- |
| 0x2F4ED | 0xA38E9 | 169 | 45 | `fd2_animate_shop_transaction_feedback` 狀態 1 的 5 格動畫（0x2F4DE-0x2F508，精靈索引 EBX+0x17） |
| 0x2F52C | 0xA3154 | 148 | 39 | 同函式狀態 3 的單格圖（0x2F51F 推入索引 0x17） |
| 0x2F586 | 0xA2893 | 147 | 32 | 同函式狀態 4 的 9 格動畫（0x2F577-0x2F5A1） |
| 0x2F61E | 0xA2383 | 131 | 28 | 同函式狀態 5 的 7 格動畫（0x2F60F 起） |
| 0x1FF9E | 0xACD81 | 129 | 164 | `fd2_render_chapter_status_panel_segments` 第 0 段 |
| 0x1FFCD | 0xAD8C1 | 129 | 173 | 同函式第 1 段（0x1FFAB 段數 > 1 才畫） |
| 0x1FFFC | 0xAE401 | 129 | 182 | 同函式第 2 段（0x1FFDA 段數 > 2 才畫） |

拆法核對：0x38E9 = 45 × 320 + 169、0x3154 = 39 × 320 + 148、0x2893 = 32 × 320 + 147、0x2383 = 28 × 320 + 131、0xCD81 = 164 × 320 + 129、0xD8C1 = 173 × 320 + 129、0xE401 = 182 × 320 + 129。各呼叫的第 2 個引數都是 `PUSH 0x140`（列距是畫面的 SCREEN_PITCH），所以位址以畫面為基底、以畫面列距拆成 x、y 是對的。三段面板的 y 每段差 9 列；本設計不另立「段高」常數：三個位址在原版是三個各自寫死的立即數，沒有以段號計算。

**第 4 個參數：精靈表中的精靈索引（18 筆）。** 這些值是某張精靈表裡的第幾張圖，意義完全取決於第 3 個參數是哪一張表。逐筆讀 asm 確認的表：

- UI 精靈表 `data_fd2_ui_anim_sprite_sheet_ptr`（[0x53A81]）：0x186AF 的 0x29（推入後 0x186B1 推入 [0x53A81]）、0x2DE5B 的 0x29（0x2DE5D）、0x18838 的 0x5D（`fd2_render_decimal_number_to_buffer` 在位數為 2（0x1882C）且值大於 99（0x18833）時推入 0x5D，跳到 0x18817 推入 [0x53A81]，是 2 位數溢位時固定使用的精靈；數字圖的基底索引則是呼叫者傳入的第 4 個參數 [ESP+0x3C]，`fd2_render_inventory_item_grid` 傳 `PUSH 0x2a`（0x185E0、0x1861A、0x18645、0x18694），3 位數溢位用基底 +0xA（0x1880F～0x18813））、0x1B432／0x1B44F／0x1B46C／0x1B491 的 0x85～0x88（各自緊接 `PUSH [0x53A81]`）、0x3199F 的 0x89（0x319A4）。
- 選單畫面圖集 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（[0x54147]）：0x2F51F 的 0x17（0x2F521；同一函式 0x2F4DE、0x2F577、0x2F60F 以 `LEA EAX,[EBX+0x17]` 從同一個 0x17 起算畫格）、0x2E3AC 的 0（0x2E3A7 剛把載入結果存進 [0x54147]，0x2E3AE 推入同一個 EAX）、0x2E5B0 的 0（0x2E5B2）。
- 標題／結局選單的區域精靈表：0x1FD3D 的 0（0x1FD3F 推入 EBX）；同一張表傳給 `fd2_render_chapter_status_panel_segments`，該函式以第 1 個參數 `[ESP+0x8]` 為表（0x1FF95、0x1FFC4、0x1FFF3），索引 1～6（0x1FF83、0x1FF8F、0x1FFB2、0x1FFBE、0x1FFE1、0x1FFED）是第 i 段未選取 2i+1、選取 2i+2。

這 18 筆全部退回 `new:consts_ui_sprite_index`。理由：同一張精靈表的索引經 `fd2_blit_indexed_sprite_rle`、`fd2_blit_indexed_sprite`、`fd2_blit_sheet_sprite_at_offset`、`fd2_alloc_and_blit_indexed_sprite_chunk` 等多個繪製函式，以及非參數的路徑（例如 0x2F4DE 的 `LEA [EBX+0x17]`）傳入；以單一繪製函式的參數為單位命名，會把一張表的索引拆在好幾個單位各取一套名稱。object2_00053a81 已把 UI 精靈表的同類索引（包括本單位的 0x29、0x85～0x89）以同樣理由退到 `new:consts_ui_sprite_index`，本單位沿用同一個去處，讓那個單位逐張精靈表決定要命名還是保留字面（例如只在一段演出載入的表，可比照 param_fd2_play_sfx_with_handle 對專用音效庫的做法保留數字）。

## 型別、長度、邊界與依據

- `fd2_blit_indexed_sprite_rle` 的原型（`src/include/gfx.h`：`uint32 dst, uint32 dst_pitch, uint32 sheet, uint32 sprite_idx`）不改。第 1 個參數全部以 `PUSH imm32`（`68 xx xx 0a 00`）傳入，例如 0x2F4ED、0x1FF9E；`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)` 是無號 enum 常數的整數常數運算式，摺成相同的 32 位元立即數，傳給 `uint32` 參數，沒有比較，不涉及號性。
- 本單位沒有全域、沒有 struct、沒有新的 enum，所以省略「全域型別」一節；範圍內也沒有 Ghidra 標籤、沒有名稱的位址或沒有 fixup 支持的引用（「## Ghidra 標籤」表因此是空的）。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 為空）。已 commit 的設計紀錄中指名本單位的項目：

1. base_screen_buffer「交出的事項」：0x2F4ED `PUSH 0xA38E9` 這類合成畫面位址寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`。結論：讀 0x2F4ED-0x2F4F2 確認它是 0x2F4F2 `CALL fd2_blit_indexed_sprite_rle` 的第 1 個引數，第 2 個引數是 0x2F4E8 `PUSH 0x140`；已依此寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45)`，本單位其餘 6 個畫面位址（0x2F52C、0x2F586、0x2F61E、0x1FF9E、0x1FFCD、0x1FFFC）同樣處理。
2. object2_00053a81「## 決定」中本單位的候選（0x186AF、0x1B432、0x1B44F、0x1B46C、0x1B491、0x3199F）：該單位退到 `new:consts_ui_sprite_index`；讀 asm 確認第 3 個參數都是 `PUSH [0x53A81]`（0x186B1、0x1B437、0x1B454、0x1B471、0x1B496、0x319A4），本單位同樣退到該去處，見「## 設計」。

## 重大翻案

無

## 交出的事項

- 給 `new:consts_ui_sprite_index`：本單位退回的 18 筆精靈索引，依精靈表分成三張：UI 精靈表 [0x53A81]（0x186AF、0x2DE5B 的 0x29；0x18838 的 0x5D；0x1B432～0x1B491 的 0x85～0x88；0x3199F 的 0x89）、選單畫面圖集 [0x54147]（0x2F51F 的 0x17，與同一函式 0x2F4DE、0x2F577、0x2F60F 的 `LEA [EBX+0x17]` 是同一個畫格起點；0x2E3AC、0x2E5B0 的 0）、標題／結局選單的區域精靈表（0x1FD3D 的 0；`fd2_render_chapter_status_panel_segments` 0x1FF83～0x1FFED 的 1～6，第 i 段 2i+1／2i+2）。命名或保留字面時，同一張表的非參數用法（0x2F4DE 等的 `LEA` 位移）要一併處理。注意 `fd2_render_inventory_item_grid` 0x186A4 的 `ADD EAX,0x5d` 與 0x18598 的 `ADD EDX,0x5d` 是數字的目的 x 位移（與 src/gfx/rndstat.c 的 `col_x + 0x5d` 相同），不是精靈索引，不要與 0x18838 的 0x5D 一起命名；數字圖的基底索引是 0x185E0 等推入的 0x2a（3 位數溢位用 0x2a+0xA，見 0x18813）。

## 套用

src/ 修改（只把字面值換成常數運算式，FD2.EXE 應逐 byte 不變）：

1. `src/anim/aniui.c` `fd2_animate_shop_transaction_feedback` 的四個呼叫，第 1 個引數換掉（其餘引數、函式標頭註解不動）：
   - `fd2_blit_indexed_sprite_rle(0xA38E9, SCREEN_PITCH,` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45), SCREEN_PITCH,`
   - `fd2_blit_indexed_sprite_rle(0xA3154, SCREEN_PITCH,` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 148, 39), SCREEN_PITCH,`
   - `fd2_blit_indexed_sprite_rle(0xA2893, SCREEN_PITCH,` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 147, 32), SCREEN_PITCH,`
   - `fd2_blit_indexed_sprite_rle(0xA2383, SCREEN_PITCH,` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 131, 28), SCREEN_PITCH,`
2. `src/gfx/rndstat.c` `fd2_render_chapter_status_panel_segments` 的三個呼叫，第 1 個引數換掉（其餘引數、函式標頭註解不動）：
   - `fd2_blit_indexed_sprite_rle(0xacd81, SCREEN_PITCH, sheet, sprite_idx);` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164), SCREEN_PITCH, sheet, sprite_idx);`
   - `fd2_blit_indexed_sprite_rle(0xad8c1, SCREEN_PITCH, sheet, sprite_idx);` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173), SCREEN_PITCH, sheet, sprite_idx);`
   - `fd2_blit_indexed_sprite_rle(0xae401, SCREEN_PITCH, sheet, sprite_idx);` → `fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182), SCREEN_PITCH, sheet, sprite_idx);`
3. 精靈索引（第 4 個引數）的字面值都不動，由 `new:consts_ui_sprite_index` 決定。
4. header 不改；tests/ 沒有引用這些字面值，不改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_indexed_sprite_rle#0 | 0xa2383 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 131, 28) | 0002f61e, 0002f619 | 0x2383 = 28 × 320 + 131 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xa2893 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 147, 32) | 0002f586, 0002f581 | 0x2893 = 32 × 320 + 147 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xa3154 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 148, 39) | 0002f52c, 0002f527 | 0x3154 = 39 × 320 + 148 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xa38e9 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45) | 0002f4ed, 0002f4e8 | 0x38E9 = 45 × 320 + 169 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xacd81 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164) | 0001ff9e, 0001ff99 | 第 0 段；0xCD81 = 164 × 320 + 129 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xad8c1 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173) | 0001ffcd, 0001ffc8 | 第 1 段；0xD8C1 = 173 × 320 + 129 |
| param:fd2_blit_indexed_sprite_rle#0 | 0xae401 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182) | 0001fffc, 0001fff7 | 第 2 段；0xE401 = 182 × 320 + 129 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x0 | 3 | - | 0001fd3d, 0001fd3f, 0002e3ac, 0002e3ae, 0002e5b0, 0002e5b2 | → new:consts_ui_sprite_index：精靈表中的精靈索引（0x1FD3D 是標題選單的區域精靈表、另兩筆是選單畫面圖集 [0x54147]）；同一張精靈表的索引經多個繪製函式與非參數的路徑傳入，應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x1 | 1 | - | 0001ff83, 0001ff95 | → new:consts_ui_sprite_index：呼叫者傳入的面板精靈表中第 0 段未選取的圖（2i+1）；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x2 | 1 | - | 0001ff8f, 0001ff95 | → new:consts_ui_sprite_index：面板精靈表中第 0 段選取的圖（2i+2）；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x3 | 1 | - | 0001ffb2, 0001ffc4 | → new:consts_ui_sprite_index：面板精靈表中第 1 段未選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x4 | 1 | - | 0001ffbe, 0001ffc4 | → new:consts_ui_sprite_index：面板精靈表中第 1 段選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x5 | 1 | - | 0001ffe1, 0001fff3 | → new:consts_ui_sprite_index：面板精靈表中第 2 段未選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x6 | 1 | - | 0001ffed, 0001fff3 | → new:consts_ui_sprite_index：面板精靈表中第 2 段選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x17 | 1 | - | 0002f51f, 0002f521, 0002f4de | → new:consts_ui_sprite_index：選單畫面圖集 [0x54147] 中交易動畫的第一格，與 0x2F4DE 等的 LEA [EBX+0x17] 是同一個起點；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x29 | 2 | - | 000186af, 000186b1, 0002de5b, 0002de5d | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的佔位圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x5d | 1 | - | 00018838, 00018817 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 中 2 位數溢位時固定使用的精靈；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x85 | 1 | - | 0001b432, 0001b437 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x86 | 1 | - | 0001b44f, 0001b454 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x87 | 1 | - | 0001b46c, 0001b471 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x88 | 1 | - | 0001b491, 0001b496 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| param:fd2_blit_indexed_sprite_rle#3 | 0x89 | 1 | - | 0003199f, 000319a4 | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的招募畫面精靈；精靈表索引應由一個單位為每張精靈表統一命名 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000186af:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的佔位圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:00018838:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 中 2 位數溢位時固定使用的精靈；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001b432:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001b44f:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001b46c:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001b491:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的總覽畫面標籤圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001fd3d:0 | - | → new:consts_ui_sprite_index：精靈表中的精靈索引（0x1FD3D 是標題選單的區域精靈表、另兩筆是選單畫面圖集 [0x54147]）；同一張精靈表的索引經多個繪製函式與非參數的路徑傳入，應由一個單位為每張精靈表統一命名 |
| I:0001ff83:1 | - | → new:consts_ui_sprite_index：呼叫者傳入的面板精靈表中第 0 段未選取的圖（2i+1）；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001ff8f:1 | - | → new:consts_ui_sprite_index：面板精靈表中第 0 段選取的圖（2i+2）；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001ff9e:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164) | 第 0 段；0xCD81 = 164 × 320 + 129 |
| I:0001ffb2:1 | - | → new:consts_ui_sprite_index：面板精靈表中第 1 段未選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001ffbe:1 | - | → new:consts_ui_sprite_index：面板精靈表中第 1 段選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001ffcd:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173) | 第 1 段；0xD8C1 = 173 × 320 + 129 |
| I:0001ffe1:1 | - | → new:consts_ui_sprite_index：面板精靈表中第 2 段未選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001ffed:1 | - | → new:consts_ui_sprite_index：面板精靈表中第 2 段選取的圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0001fffc:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182) | 第 2 段；0xE401 = 182 × 320 + 129 |
| I:0002de5b:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的佔位圖；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0002e3ac:0 | - | → new:consts_ui_sprite_index：精靈表中的精靈索引（0x1FD3D 是標題選單的區域精靈表、另兩筆是選單畫面圖集 [0x54147]）；同一張精靈表的索引經多個繪製函式與非參數的路徑傳入，應由一個單位為每張精靈表統一命名 |
| I:0002e5b0:0 | - | → new:consts_ui_sprite_index：精靈表中的精靈索引（0x1FD3D 是標題選單的區域精靈表、另兩筆是選單畫面圖集 [0x54147]）；同一張精靈表的索引經多個繪製函式與非參數的路徑傳入，應由一個單位為每張精靈表統一命名 |
| I:0002f4ed:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45) | 0x38E9 = 45 × 320 + 169 |
| I:0002f51f:0 | - | → new:consts_ui_sprite_index：選單畫面圖集 [0x54147] 中交易動畫的第一格，與 0x2F4DE 等的 LEA [EBX+0x17] 是同一個起點；精靈表索引應由一個單位為每張精靈表統一命名 |
| I:0002f52c:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 148, 39) | 0x3154 = 39 × 320 + 148 |
| I:0002f586:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 147, 32) | 0x2893 = 32 × 320 + 147 |
| I:0002f61e:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 131, 28) | 0x2383 = 28 × 320 + 131 |
| I:0003199f:0 | - | → new:consts_ui_sprite_index：UI 精靈表 [0x53A81] 的招募畫面精靈；精靈表索引應由一個單位為每張精靈表統一命名 |
