# param_fd2_blit_sheet_sprite_at_offset
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_blit_sheet_sprite_at_offset`（0x1685C）的四個參數依序是目的位址、目的列距、精靈表、精靈表中的精靈索引。本單位的 44 筆必要候選全部是第 4 個參數（精靈索引）的立即數；第 2 個參數的 `PUSH 0x140` 是畫面列距，不在候選中。本設計不新增任何型別或常數。

逐筆讀 asm 確認每筆索引所用的精靈表（第 3 個參數是緊接在索引之後推入的 `PUSH dword ptr [...]`）：

| 精靈表 | 筆數 | 函式與索引（位址） |
| --- | --- | --- |
| UI 精靈表 `data_fd2_ui_anim_sprite_sheet_ptr`（[0x53A81]） | 42 | `fd2_assemble_dialog_frame_layered` 對話框外框 1～0x11（0x16906-0x16B25，每筆緊接 `PUSH [0x53A81]`）；`fd2_wait_for_input_dialog_with_blink` 游標動畫 0x12（0x16CD0、0x16D2F，ESI 在 0x12～0x13 循環，0x16D2A `CMP ESI,0x14` 回到 0x12）與按鍵後用 0xD 蓋回游標區（0x16DB2，與外框內部底色同一張精靈）；`fd2_render_horizontal_bar_segments` 空條 0x1D、右端蓋 0x1E（0x17DE0、0x17DF4）；`fd2_render_full_char_stat_panel` 隊伍圖示 0x35／0x36（0x18244、0x18251，0x1824D `TEST` runtime_char +0x6，為 0 即 `TEAM_ENEMY` 用 0x36）；`fd2_render_inventory_item_grid` 與 `fd2_render_shop_item_grid` 的類別圖示 0x3B～0x3D（0x2DF59、0x2DC9D、0x2DCA4）與數值圖示 0x40～0x43（0x185C8-0x1865E、0x2DD6A-0x2DE00：道具類型 < 0x15 攻擊力、< 0x20 防禦力、= 0x20 且使用效果 5 是 HP、使用效果 0xB 是 MP）；`fd2_draw_spell_selection_list` 法術 MP 消耗前的圖示 0x5C（0x1CF52）；`fd2_render_combat_hp_bar_segments` HP 條 0x17／0x18／0x19／0x1D／0x1E（0x1E759-0x1E7DF） |
| 選單畫面圖集 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（[0x54147]） | 2 | 金幣圖示 0xF：`fd2_render_shop_item_grid` 0x2DE89（0x2DE8B 推入 [0x54147]）、`fd2_render_promote_members_grid` 0x30B1F（0x30B21） |

**UI 精靈表的 42 筆退回 `consts_ui_sprite_index`。** 同一張 UI 精靈表的索引經 `fd2_blit_sheet_sprite_at_offset`、`fd2_blit_indexed_sprite_rle`、`fd2_alloc_and_blit_indexed_sprite_chunk` 等多個繪製函式，以及非參數路徑（例如 0x18288 `LEA EAX,[ESI+0x37]` 的狀態圖示、0x1850C `ADD EAX,0x3` 的類別圖示變體、`fd2_render_horizontal_bar_segments` 由呼叫者傳入的基底 +1／+2）傳入；以單一繪製函式的參數為單位命名，會把一張表的索引拆在好幾個單位各取一套名稱。object2_00053a81 與 param_fd2_blit_indexed_sprite_rle 已以同樣理由把這張表的索引退到同一個去處（當時寫成 `new:`，編排者已建立 `consts_ui_sprite_index` 單位），本單位沿用。

**選單畫面圖集的金幣圖示 0xF 的 2 筆也退回 `consts_ui_sprite_index`。** [0x54147] 是各城鎮畫面依設施載入的 FDOTHER.DAT 精靈集（object2_00053f42 的全域型別依據 0x2E393-0x2E3A7）。讀 asm 確認兩筆都是 `fd2_blit_sheet_sprite_at_offset` 的第 4 個引數、第 3 個引數都是 `PUSH dword ptr [0x54147]`：0x2DE89 `PUSH 0xf`、0x2DE8B `PUSH [0x54147]`、0x2DEAF `CALL 0x1685C`（`fd2_render_shop_item_grid`）；0x30B1F `PUSH 0xf`、0x30B21 `PUSH [0x54147]`、0x30B4A `CALL 0x1685C`（`fd2_render_promote_members_grid`）。兩處是同一張圖集的同一張精靈。這張圖集的其他索引（捲動箭頭 0xB／0xD、不能捲動的箭頭 0x11、交易回饋動畫 0x17）也經非本函式的路徑使用，object2_00053f42 已把它們連同 0x30B1F 交給 `consts_ui_sprite_index` 為整張圖集統一命名；以本函式的參數為單位另取名稱或保留字面會把同一張圖集的索引拆開，所以本單位兩筆都交給該單位。

**同組中意義不同的成員。** 值 0xF 這一組有三筆：0x2DE89、0x30B1F 是選單畫面圖集的金幣圖示，0x16A07 則是 UI 精靈表的對話框外框精靈（中段右邊，0x16A09 推入 [0x53A81]），表不同、意義不同，0x16A07 另寫在「## 個別決定」。其餘各組讀過全部成員的第 1 階段說明：0xD 組（0x16B02 外框內部底色、0x16DB2 蓋回游標區）是同一張表的同一張精靈，0x16DB2 以它把游標區塗回對話框底色；0x12、0x1D、0x1E、0x40～0x43 各組的兩三筆說法措辭不同（例如 0x42「使用效果 5 的數值圖示」與「HP 圖示」），讀 asm 確認條件分支相同（0x18622-0x1862D 與 0x2DDC4-0x2DDCF 都是道具類型 = 0x20 且 +0xD 等於 5，數值取 +0xE），同義。

## 型別、長度、邊界與依據

- `fd2_blit_sheet_sprite_at_offset` 的原型（`src/include/gfx.h`：`uint32 dst, uint32 dst_pitch, uint32 sheet, uint32 sprite_idx`）不改。每筆索引都以 `PUSH imm8`（例如 0x16906 `6A 01`）或 `MOV ESI／EAX,imm32` 後 `PUSH` 傳入，傳給 `uint32` 參數，沒有比較，不涉及號性。
- 本單位沒有全域、struct 或新的 enum，所以省略「全域型別」一節；範圍內沒有 Ghidra 標籤、沒有名稱的位址或沒有 fixup 支持的引用（ghidra.tsv 為空，「## Ghidra 標籤」表因此是空的）。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 為空）。已 commit 或已寫好的設計紀錄中指名本單位的項目：

1. base_work_area_geometry「## 決定」與「## 紀錄對應」：I:0001e772:0 的 0x18 退回本單位（「UI 精靈表的精靈索引 0x18（HP 條填滿部分的中段）」）。結論：讀 0x1E772-0x1E77C 確認 0x18 是 0x1E77C `CALL fd2_blit_sheet_sprite_at_offset` 的第 4 個引數，第 3 個引數是 0x1E774 `PUSH [0x53A81]`，是 UI 精靈表的精靈索引，不是幾何；與同表其他索引一起退到 `consts_ui_sprite_index`。
2. object2_00053a81「交出的事項」給 `new:consts_ui_sprite_index` 的一項：該單位把本單位 42 筆 UI 精靈表索引退到該去處，並說明這些 key 同時是本單位的候選、由編排者決定誰統一。結論：逐筆讀 asm 確認 42 筆的第 3 個引數都是 `PUSH [0x53A81]`（見「## 設計」的表），同意由 `consts_ui_sprite_index` 統一，本單位退到該單位。
3. object2_00053f42「## 決定」與「## 交出的事項」：I:00030b1f:0 的 0xF 交給 `consts_ui_sprite_index`（選單畫面圖集 [0x54147] 中的金幣圖示），並請本單位把依它原本保留字面而寫的 I:0002de89:0、I:00030b1f:0 改交該單位。結論：讀 0x2DE89-0x2DEAF 與 0x30B1F-0x30B4A，第 3 個引數分別是 0x2DE8B、0x30B21 的 `PUSH [0x54147]`，同一張圖集的同一張精靈；同意，兩筆都改為 `→ consts_ui_sprite_index`。

## 重大翻案

無

## 交出的事項

- 給 `consts_ui_sprite_index`：本單位退回的 42 筆 UI 精靈表 [0x53A81] 索引：對話框外框 1～0x11（0x16906-0x16B02，四角 1～4、內側角 5～8、四邊中段 9／0xA／0xB／0xC、內部底色 0xD、中段左右 0xE／0xF、底列次要角 0x10／0x11）；游標動畫 0x12～0x13（0x16CD0、0x16D2F；同函式 0x16C6D `MOV ESI,0x12` 的初值與 0x16D2A `CMP ESI,0x14` 的結束值是同一組畫格，不在本單位候選中，命名時一併處理）；0x16DB2 的 0xD 與外框內部底色是同一張精靈；HP 條 0x17～0x19 與空段 0x1D、右端蓋 0x1E（0x1E759-0x1E7DF、0x17DE0、0x17DF4；`fd2_render_horizontal_bar_segments` 的填滿段是呼叫者傳入的基底與基底 +1、+2，0x17D8F、0x17DAE、0x17DCC）；隊伍圖示 0x35 非敵方、0x36 敵方（0x18244、0x18251；同函式 0x18288 `LEA EAX,[ESI+0x37]` 的狀態圖示從 0x37 起）；類別圖示 0x3B～0x3D（0x2DF59、0x2DC9D、0x2DCA4，以及 `fd2_render_inventory_item_grid` 0x18753、0x184F9、0x18500 的同值；0x1850C 在旗標 0x40 時加 3）；數值圖示 0x40 攻擊力、0x41 防禦力、0x42 HP、0x43 MP（0x185C8-0x1865E、0x2DD6A-0x2DE00）；法術清單 MP 消耗圖示 0x5C（0x1CF52）。注意 0x3D + 3 = 0x40 與攻擊力圖示同值：0x1850C 的加 3 是否會作用在類型 ≥ 0x20 的道具，命名前要讀 asm 確認（推論：類型 ≥ 0x20 是消耗品，旗標 0x40 不會成立，未驗證）。數字精靈的基底 0x2A 與 0x77（0x185E0、0x180FD、0x18101、0x2DEDA、0x30B54）傳給 `fd2_render_decimal_number_to_buffer`，也是這張表的索引。
- 給 `consts_ui_sprite_index`：選單畫面圖集 [0x54147] 的金幣圖示 0xF 兩筆（I:0002de89:0，`fd2_render_shop_item_grid` 0x2DE89，0x2DE8B 推入圖集；I:00030b1f:0，`fd2_render_promote_members_grid` 0x30B1F，0x30B21 推入圖集），src/ 現在都是字面值 `0xf`（`src/gfx/rndmenu.c` 的 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0xf);`）。這張圖集與 UI 精靈表 [0x53A81] 是不同的表，同值的 0x16A07（UI 精靈表的對話框外框中段右邊）不是同一張精靈，命名時要分開。

## 套用

1. src/ 不改：本單位 44 筆全部交給 `consts_ui_sprite_index`，相對於已套用的狀態沒有要改的地方（0x2DE89 的 `0xf` 原本就是字面值，改寫由該單位決定）。
2. header 與 tests/ 不改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xf | 3 | - | 0002de89, 0002de8b, 0002deaf, 00030b1f, 00030b21, 00030b4a | → consts_ui_sprite_index：選單畫面圖集 [0x54147] 的金幣圖示；同一張圖集的索引由該單位統一命名（同 object2_00053f42）；0x16A07 是 UI 精靈表的另一張精靈，見個別決定 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1d | 3 | - | 00017de0, 00017de2, 0001e7ae, 0001e7b0, 0001e7ca, 0001e7cc | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的空條空段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xd | 2 | - | 00016b02, 00016b04, 00016db2, 00016db4 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框內部底色（0x16DB2 用它蓋回游標區）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x12 | 2 | - | 00016cd0, 00016cd2, 00016d2a, 00016d2f, 00016d34 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的游標動畫第一格；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1e | 2 | - | 00017df4, 00017df6, 0001e7df, 0001e7e1 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的條狀圖右端蓋；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x40 | 2 | - | 000185c3, 000185c8, 000185ca, 0002dd65, 0002dd6a, 0002dd6c | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的攻擊力圖示；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x41 | 2 | - | 000185fd, 00018602, 00018604, 0002dd9f, 0002dda4, 0002dda6 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的防禦力圖示；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x42 | 2 | - | 00018624-0001862f, 0002ddc6-0002ddd1 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 圖示（使用效果 5）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x43 | 2 | - | 00018655-00018660, 0002ddf7-0002de02 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 MP 圖示（使用效果 0xB）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x1 | 1 | - | 00016906, 00016908 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上方左角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x2 | 1 | - | 00016918, 0001691a | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上方右角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3 | 1 | - | 0001693e, 00016940 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下方左角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x4 | 1 | - | 00016962, 00016964 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下方右角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x5 | 1 | - | 0001697e, 00016980 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側左上角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x6 | 1 | - | 00016993, 00016995 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側右上角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x7 | 1 | - | 000169bd, 000169bf | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側左下角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x8 | 1 | - | 000169d9, 000169db | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側右下角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x9 | 1 | - | 00016a65, 00016a67 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上邊中段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xa | 1 | - | 00016ab4, 00016ab6 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框左邊中段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xb | 1 | - | 00016ad8, 00016ada | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框右邊中段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xc | 1 | - | 00016a81, 00016a83 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下邊中段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0xe | 1 | - | 000169f5, 000169f7 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框中段左邊；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x10 | 1 | - | 00016a20, 00016a22 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框底列左側次要角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x11 | 1 | - | 00016a44, 00016a46 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框底列右側次要角；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x17 | 1 | - | 0001e755, 0001e759, 0001e75b | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿左端段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x18 | 1 | - | 0001e772, 0001e774 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿中段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x19 | 1 | - | 0001e78c, 0001e78e | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿右端段；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x35 | 1 | - | 00018244, 0001824d, 00018257 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的非敵方隊伍圖示；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x36 | 1 | - | 0001824d, 00018251, 00018257 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的敵方（`TEAM_ENEMY`）隊伍圖示；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3b | 1 | - | 0002df50, 0002df59, 0002dcaa | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 < 0x15）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3c | 1 | - | 0002dc98, 0002dc9d, 0002dcaa | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 0x15～0x1F）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x3d | 1 | - | 0002dc98, 0002dca4, 0002dcaa | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 ≥ 0x20）；同一張表的索引由該單位統一命名 |
| param:fd2_blit_sheet_sprite_at_offset#3 | 0x5c | 1 | - | 0001cf52, 0001cf54 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的法術 MP 消耗圖示；同一張表的索引由該單位統一命名 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016a07:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81]（0x16A09 推入）的對話框外框中段右邊，與同值 0xF 的金幣圖示（選單畫面圖集）不同表；同一張表的索引由該單位統一命名 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016906:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上方左角；同一張表的索引由該單位統一命名 |
| I:00016918:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上方右角；同一張表的索引由該單位統一命名 |
| I:0001693e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下方左角；同一張表的索引由該單位統一命名 |
| I:00016962:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下方右角；同一張表的索引由該單位統一命名 |
| I:0001697e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側左上角；同一張表的索引由該單位統一命名 |
| I:00016993:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側右上角；同一張表的索引由該單位統一命名 |
| I:000169bd:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側左下角；同一張表的索引由該單位統一命名 |
| I:000169d9:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框內側右下角；同一張表的索引由該單位統一命名 |
| I:000169f5:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框中段左邊；同一張表的索引由該單位統一命名 |
| I:00016a07:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81]（0x16A09 推入）的對話框外框中段右邊，與同值 0xF 的金幣圖示（選單畫面圖集）不同表；同一張表的索引由該單位統一命名 |
| I:00016a20:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框底列左側次要角；同一張表的索引由該單位統一命名 |
| I:00016a44:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框底列右側次要角；同一張表的索引由該單位統一命名 |
| I:00016a65:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框上邊中段；同一張表的索引由該單位統一命名 |
| I:00016a81:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框下邊中段；同一張表的索引由該單位統一命名 |
| I:00016ab4:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框左邊中段；同一張表的索引由該單位統一命名 |
| I:00016ad8:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框外框右邊中段；同一張表的索引由該單位統一命名 |
| I:00016b02:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框內部底色（0x16DB2 用它蓋回游標區）；同一張表的索引由該單位統一命名 |
| I:00016cd0:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的游標動畫第一格；同一張表的索引由該單位統一命名 |
| I:00016d2f:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的游標動畫第一格；同一張表的索引由該單位統一命名 |
| I:00016db2:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的對話框內部底色（0x16DB2 用它蓋回游標區）；同一張表的索引由該單位統一命名 |
| I:00017de0:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的空條空段；同一張表的索引由該單位統一命名 |
| I:00017df4:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的條狀圖右端蓋；同一張表的索引由該單位統一命名 |
| I:00018244:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的非敵方隊伍圖示；同一張表的索引由該單位統一命名 |
| I:00018251:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的敵方（`TEAM_ENEMY`）隊伍圖示；同一張表的索引由該單位統一命名 |
| I:000185c8:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的攻擊力圖示；同一張表的索引由該單位統一命名 |
| I:00018602:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的防禦力圖示；同一張表的索引由該單位統一命名 |
| I:0001862d:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 圖示（使用效果 5）；同一張表的索引由該單位統一命名 |
| I:0001865e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 MP 圖示（使用效果 0xB）；同一張表的索引由該單位統一命名 |
| I:0001cf52:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的法術 MP 消耗圖示；同一張表的索引由該單位統一命名 |
| I:0001e759:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿左端段；同一張表的索引由該單位統一命名 |
| I:0001e772:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿中段；同一張表的索引由該單位統一命名 |
| I:0001e78c:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 條填滿右端段；同一張表的索引由該單位統一命名 |
| I:0001e7ae:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的空條空段；同一張表的索引由該單位統一命名 |
| I:0001e7ca:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的空條空段；同一張表的索引由該單位統一命名 |
| I:0001e7df:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的條狀圖右端蓋；同一張表的索引由該單位統一命名 |
| I:0002dc9d:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 0x15～0x1F）；同一張表的索引由該單位統一命名 |
| I:0002dca4:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 ≥ 0x20）；同一張表的索引由該單位統一命名 |
| I:0002dd6a:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的攻擊力圖示；同一張表的索引由該單位統一命名 |
| I:0002dda4:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的防禦力圖示；同一張表的索引由該單位統一命名 |
| I:0002ddcf:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 HP 圖示（使用效果 5）；同一張表的索引由該單位統一命名 |
| I:0002de00:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的 MP 圖示（使用效果 0xB）；同一張表的索引由該單位統一命名 |
| I:0002de89:0 | - | → consts_ui_sprite_index：選單畫面圖集 [0x54147] 的金幣圖示；同一張圖集的索引由該單位統一命名（同 object2_00053f42）；0x16A07 是 UI 精靈表的另一張精靈，見個別決定 |
| I:0002df59:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的道具類別圖示（類型 < 0x15）；同一張表的索引由該單位統一命名 |
| I:00030b1f:0 | - | → consts_ui_sprite_index：選單畫面圖集 [0x54147] 的金幣圖示；同一張圖集的索引由該單位統一命名（同 object2_00053f42）；0x16A07 是 UI 精靈表的另一張精靈，見個別決定 |
