# rest_anim_aniui
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/anim/aniui.c 中沒有被其他單位列為候選的 52 筆必要紀錄，全部是 `named_const`，分散在九個函式。逐函式讀過 asm 後的決定如下；能沿用已 commit 的名稱就沿用，只新增兩處定義（`enum menu_list_scroll_geometry` 加五個成員、新增 `enum footstep_cadence_class`），都在 `src/include/anim.h`。

1. **城鎮選單清單捲動區（`fd2_animate_scroll_up_in_shop_dialog` 0x2E19B、`fd2_animate_scroll_down_in_shop_dialog` 0x2E26C，20 筆）：在已有的 `enum menu_list_scroll_geometry` 加 `MENU_LIST_SCROLL_LEFT` = 0x0A、`MENU_LIST_SCROLL_TOP` = 0x73、`MENU_LIST_SCROLL_HEIGHT` = 0x50、`MENU_LIST_SCROLL_STEP_ROWS` = 6、`MENU_LIST_SCROLL_LAST_STEP_ROWS` = 8，畫面位址寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, <列>)`，列數寫成這些成員的運算式。**
   - 依據：上捲的第 1 段（0x2E1AB-0x2E1D3）把第 0～0x49 列（`CMP EBX,0x4a`）每列從 `列 × 0x140 + 0xA974A` 搬到 `列 × 0x140 + 0xA8FCA`（0x2E1BA、0x2E1C1），再把 `0xAEC4A` 起 6 列（0x2E1EA、0x2E1F9 `CMP EBX,0x6`）填底色；三趟（0x2E209 `CMP ESI,0x3`）後第 2 段（0x2E216-0x2E267）搬第 0～0x47 列（0x2E23B `CMP EBX,0x48`）從 `0xA99CA` 到 `0xA8FCA`（0x2E225、0x2E22C），再把 `0xAE9CA` 起 8 列（0x2E255、0x2E264）填底色。下捲（0x2E27C-0x2E33C）是同一塊區域反方向：第 1 段列索引從 0x49 遞減到 0（0x2E2DE `MOV EBX,0x49`、0x2E2A0-0x2E2A3 `DEC`／`TEST`／`JGE`），從 `0xA8FCA` 搬到 `0xA974A`（0x2E28B、0x2E292），再清 `0xA8FCA` 起 6 列（0x2E2BA、0x2E2C9）；第 2 段從 0x47 遞減（0x2E2E5），從 `0xA8FCA` 搬到 `0xA99CA`（0x2E2FB、0x2E302），再清 `0xA8FCA` 起 8 列（0x2E32A、0x2E339）。
   - 換算：0xA8FCA − 0xA0000 = 0x8FCA = 115 × 0x140 + 10，所以區域從第 115 列（0x73）第 10 欄起；0xA974A、0xA99CA、0xAEC4A、0xAE9CA 分別是同一欄的第 121、123、189、187 列，也就是區域頂端下方 6、8、0x4A、0x48 列。兩個函式碰到的列都正好是區域頂端起的第 0～0x4F 列：上捲第 1 段寫第 0～0x49 列、清第 0x4A～0x4F 列，第 2 段寫第 0～0x47 列、清第 0x48～0x4F 列；下捲第 1 段寫第 6～0x4F 列、清第 0～5 列，第 2 段寫第 8～0x4F 列、清第 0～7 列。所以區域高 0x50 列，與已有的寬度 `MENU_LIST_SCROLL_WIDTH` = 0x11C 合起來是第 10～293 欄、第 115～194 列的矩形。
   - 每趟捲動 6 列（清除的列數與搬移的來源、目的相差 0x780 = 6 × 0x140 一致），最後一趟 8 列（清除列數與相差的 0xA00 = 8 × 0x140 一致），所以 6、8 是捲動的列數，不是另外的大小；搬移列數 0x4A、0x48 等於區域高度減去這一趟捲動的列數，起始索引 0x49、0x47 再減 1。
   - 名稱沿用 param_memmove 定的 `menu_list_scroll` 前綴（兩個函式由城鎮各選單的清單共用，見 param_memmove 設計第 6 項），不用 shop。三趟的次數 3（0x2E209、0x2E2D9）不是本單位的候選，保留字面。

2. **金錢滾動數字（`fd2_animate_money_increment` 0x2D3FF、`fd2_animate_money_decrement` 0x2D516，18 筆）：位數 8 寫 `GOLD_DISPLAY_DIGITS`，畫格數 9 寫 `MONEY_DIGIT_HEIGHT`，捲動完成值 10 寫 `MONEY_DIGIT_HEIGHT + 1`，'0' 寫字元字面 `'0'`，畫面位址 0xA7A90 寫 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98)`。**
   - 位數 8：兩個函式的四個迴圈（increment 0x2D431、0x2D461、0x2D475、0x2D4B1；decrement 0x2D548、0x2D578、0x2D58C、0x2D5D9）都以 `CMP reg,0x8` 加有號 `JL`／`JGE` 走訪 `"%0.8d"` 轉出的 8 位數字（0x2D415、0x2D446、0x2D52C、0x2D55D 推入格式字串）。這是已 commit 的 param_fd2_render_decimal_number_to_buffer 定的 `GOLD_DISPLAY_DIGITS`（`src/include/ui_menu.h`，註解已寫明「the digit count of the rolling gold counter animation」），沿用它；src/ 的迴圈變數有號，跳躍是有號的；increment 寫 `GOLD_DISPLAY_DIGITS`，不加轉型（與有號數比較，加不加 `(int)` 指令相同），decrement 寫成 `(int)GOLD_DISPLAY_DIGITS`。
   - 9：increment 的畫格迴圈 0x2D4A7 `CMP ESI,0x9`／`JGE` 跑 9 格；每格對每個變動中的位數畫精靈索引 `數字 × 9 + 畫格`（0x2D4BF-0x2D4CB，`SHL 3` 加自身就是 × 9），畫格從 1 起每格加 1（0x2D4E4）。decrement 的位數變動時把剩餘畫格設成 9（0x2D59E），畫格迴圈同樣 9 次（0x2D5CF），精靈索引 `剩餘畫格 + 數字 × 9 − 1`（0x2D5E7-0x2D5F5），每格減 1（0x2D60D）。`fd2_blit_money_digit_sprite` 的精靈索引是寬 6 的數字圖條中的起始列、每次取 `MONEY_DIGIT_HEIGHT` = 9 列（param_memmove 設計第 9 項，0x2D642-0x2D65F），每個數字圖高 9 列，所以「× 9」是數字圖高度，9 個畫格是每格往下捲一列、捲過一整個數字圖。畫格數因此寫 `MONEY_DIGIT_HEIGHT`（有號比較處 increment 不加轉型，decrement 寫 `(int)MONEY_DIGIT_HEIGHT`），不另取名稱；increment 的「× 9」（0x2D4C6-0x2D4C9）同樣寫 `MONEY_DIGIT_HEIGHT`。
   - 10（0x2D4ED `CMP EAX,0xa`）：increment 的畫格值在畫完第 9 格後加到 10，等於 10 時這一位的數字加 1（0x2D4F2）。它是「畫過 `MONEY_DIGIT_HEIGHT` 格之後的下一個值」，寫 `MONEY_DIGIT_HEIGHT + 1`。同函式 0x2D4FB 的 `CMP EAX,0xa` 是十進位進位（數字 10 繞回 0），不是本單位的候選，保留字面。
   - 0x30（0x2D42B、0x2D45C、0x2D542、0x2D573 `SUB byte ptr [...],0x30`）：把 sprintf 產生的 ASCII 數字換成數值，寫字元字面 `'0'`，與已 commit 的 param_fd2_render_decimal_number_to_buffer 對字元 '0' 的寫法相同。
   - 0xA7A90（0x2D4D6、0x2D5FF `ADD EAX,0xa7a90`，前面 `IMUL EAX,EBX,0x6`）：加上位數 × 6 後成為 `fd2_blit_money_digit_sprite` 的第 1 個參數（0x2D4DC、0x2D605；相鄰兩位相隔一個數字圖的寬度，increment 的 0x2D4D3 寫 `MONEY_DIGIT_WIDTH`），列距是 0x140（0x2D4CE、0x2D5F7 推入）。0xA7A90 − 0xA0000 = 0x7A90 = 98 × 320 + 16，是畫面第 98 列第 16 欄，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98)`。不另訂金錢顯示位置的常數：本函式以外沒有讀到使用同一位置的指令。

3. **腳步聲（`fd2_tick_walk_step_footstep_sfx` 0x2C9EC，3 筆）：週期沿用 object2_00053f42 的 `FOOTSTEP_SFX_PERIOD_FLYING`、`FOOTSTEP_SFX_PERIOD_OTHER`；節奏類別值 1 新增 `enum footstep_cadence_class` 的 `FOOTSTEP_CADENCE_CLASS_1`（同時訂 `FOOTSTEP_CADENCE_CLASS_0`）。**
   - 0x2CA21 `MOV dword ptr [ESP+0x20],0x6`：`fd2_check_char_is_flying` 回傳非 0（0x2CA16-0x2CA18）時的除數，0x2CA2E `IDIV` 取計數器 0x540FE 的餘數，0 才播 0xA 號音效（0x2CA3A-0x2CA3C）。0x2CAA4 的 9：類別不是 0 也不是 1 時的除數，餘數 0 才播 0xB 號（0x2CAB9-0x2CABB）。兩者正是 object2_00053f42 定的兩個週期（其「交出的事項」指定本單位沿用）。
   - 0x2CA87 `CMP EAX,0x1`：EAX 是 0x2CA5C 從節奏類別表副本（0x52618 的 29 byte，`job_id − 1` 為索引）讀出的類別；0 在 0x2CA61 以 `TEST` 判斷，1 走週期 4，其他值走週期 9。讀表的內容（`read_memory` 0x52618）：值有 0、1、2、3 四種，2 與 3 在本函式中走同一條路徑。類別是一組值，依 `src_conventions.md` 寫成 enum 常數；名稱與已有的 `FOOTSTEP_SFX_PERIOD_CLASS_0`／`_CLASS_1` 對應。只為 0 與 1 訂成員：2、3 在全部程式中只有這個函式讀，沒有指令區分它們，enum 註解寫明「其他值走 `FOOTSTEP_SFX_PERIOD_OTHER`」。節奏類別表（區域陣列 `cadence_class_by_job`，`uint8[29]`，初值在 0x52618，請求第 13 則）不加 `/* enum footstep_cadence_class */` 註明（表中有 enum 沒有列出的值 2、3）。0 的比較（0x2CA61，不是候選）一併改成 `FOOTSTEP_CADENCE_CLASS_0`，讓兩個分支用同一組名稱；比較 0 仍編成 `TEST`，程式碼不變。

4. **章節開場選單的翅膀（`fd2_animate_chapter_intro_dialog_wings` 0x2D669，6 筆）：色帶的頂列、左欄、列數沿用 param_memset 定的 `CHAPTER_INTRO_WING_BAND_TOP`、`_LEFT`、`_HEIGHT`；翅膀基準位移 0xD430 寫 `PIXEL_ADDR(0, SCREEN_PITCH, 240, 169)`；翅膀數 4 保留字面；翅膀精靈的起始索引 3 退回 consts_ui_sprite_index。**
   - 色帶：0x2D6B4 `LEA EDX,[ESI+0xa9]` 後乘 320（0x2D6BA-0x2D6C1）是列起點，0x2D6C8 `ADD EAX,0xc9` 是起始欄，0x2D6D7 `CMP ESI,0x14`／`JL` 跑 20 列，每列 memset 0x68 byte 的 0x4A（0x2D6B0-0x2D6CE）。param_memset 已在 `enum chapter_intro_wing_band` 訂出這三個值並交給本單位。
   - 0xD430：0x2D6F3-0x2D6F9 把工作區指標 [0x53A49] 加 0xD430 存進 EBP，每個翅膀以 `位移表元素 ÷ 除數 + EBP`（0x2D76C-0x2D777）當 `fd2_blit_sprite_with_stride_setup` 的第 1 個參數、列距 0x140（0x2D75F、0x2D784）。這塊工作區此時存的是整個畫面的複本（0x2D6DC-0x2D6EB、0x2D722-0x2D731 memmove 0xFA00 byte），之後整塊搬回 0xA0000（0x2D703-0x2D713），所以 0xD430 是 320 寬畫面中的位移：169 × 320 + 240，第 169 列第 240 欄，與已 commit 紀錄對同類工作區位移的寫法相同（`PIXEL_ADDR(0, SCREEN_PITCH, x, y)`）。第 169 列與色帶頂列同值，但沒有指令把兩者連在一起，「翅膀基準列就是色帶頂列」只是推論，不寫成 `CHAPTER_INTRO_WING_BAND_TOP`。
   - 翅膀數 4（0x2D741 `CMP ESI,0x4`／`JGE`）：等於位移表 `data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[4]` 與區域副本 `corner_offs[4]` 的長度。已 commit 的 object2_00052539 對同一張表的項數 4（I:0002d67a:1）決定保留字面，本單位沿用，保留 `corner_iter < 4`。
   - 3（0x2D746 `LEA EDX,[ESI+ESI*1+0x3]`，0x2D74F 以它 × 4 + 6 讀選單畫面圖集 [0x54147] 的位移表）：翅膀 i 的精靈是圖集第 i × 2 + 3 個。這是選單畫面圖集的精靈索引，屬於單位清單中的 consts_ui_sprite_index（「UI 精靈表、選單畫面圖集……的精靈索引」），退回該單位。

5. **色盤閃光（`fd2_animate_palette_flash_pulse_white` 0x35E5A、`fd2_animate_shop_transaction_feedback` 0x2F4C6，4 筆）：加亮迴圈的上界 0x40 寫 `VGA_DAC_LEVEL_COUNT`；減亮迴圈的起點 0x3E 在 pulse_white 寫 `VGA_DAC_COMPONENT_MAX - 1`、在 shop_transaction_feedback 寫 `VGA_DAC_LEVEL_COUNT - 2`。**
   - 0x35E84 `CMP EBX,0x40`／`JL`：EBX 從 0（0x35E65）每次加 1（0x35E83），以第 3 個參數推給 `fd2_set_vga_palette_range_with_add`（0x35E69-0x35E71），走過亮度增量 0～0x3F。0x2F5C4 `CMP EBX,0x40`／`JL`：EBX 從 0（0x2F5A3）每次加 2（0x2F5C1），同樣推給該函式（0x2F5A7-0x2F5AF）。兩者都是分量級數 0x40 當上界，依 rest_gfx_palette「交出的事項」寫 `VGA_DAC_LEVEL_COUNT`；src/ 的 `brightness` 是 int，寫成 `brightness < VGA_DAC_LEVEL_COUNT`，兩邊都是有號型別，比較是有號（與 `JL` 相同），不必轉型。
   - 0x35E96 `MOV EBX,0x3E`：減亮迴圈從 0x3E 遞減到 0（0x35EB7-0x35EBA）。加亮迴圈最後一步已用 0x3F（`VGA_DAC_COMPONENT_MAX`）寫過一次，減亮從下一階開始，所以是 `VGA_DAC_COMPONENT_MAX - 1`。
   - 0x2F5D3 `MOV EBX,0x3E`：減亮迴圈每次減 2（0x2F5F4）到 0（0x2F5F7-0x2F5F9）。加亮迴圈步長 2、上界 0x40，最後一步是 0x3E，減亮從同一階倒著走回，所以是 `VGA_DAC_LEVEL_COUNT - 2`（2 是步長，與 src/ 的 `brightness += 2`／`-= 2` 同一個數）。值與 pulse_white 的 0x3E 相同，但來由不同（一個是「上限的前一階」，一個是「步長 2 的最後一步」），分開寫。

6. **畫面震動（`fd2_animate_screen_shake` 0x24B4D，1 筆）：0x24BA4 的 `AND EDX,0x1` 保留字面 `(i & 1)`。** EDX 是畫格計數 EBX 的最低位，0x24BA7 乘列距 0x1C8 後加到來源位址，奇數畫格從下一列取。這是取奇偶的慣用寫法，名稱不會比 `i & 1` 多說什麼，保留字面。

## 型別、長度、邊界與依據

- 新增的 enum 成員都是整數常數，不涉及儲存寬度；本單位不改任何 struct、全域、參數或回傳的型別。
- `enum menu_list_scroll_geometry` 加的成員：`MENU_LIST_SCROLL_LEFT` = 0x0A、`MENU_LIST_SCROLL_TOP` = 0x73（0x2E1C1、0x2E22C、0x2E28B、0x2E2BA、0x2E2FB、0x2E32A 的 0xA8FCA = 0xA0000 + 0x73 × 0x140 + 0x0A），`MENU_LIST_SCROLL_HEIGHT` = 0x50（兩個函式碰到的列是區域頂端起的第 0～0x4F 列：0x2E1D0、0x2E1EA、0x2E23B、0x2E255、0x2E2DE、0x2E2E5），`MENU_LIST_SCROLL_STEP_ROWS` = 6（0x2E1F9、0x2E2C9 與 0x2E1BA、0x2E292 相差 0x780），`MENU_LIST_SCROLL_LAST_STEP_ROWS` = 8（0x2E264、0x2E339 與 0x2E225、0x2E302 相差 0xA00）。
- 有號的比較：本單位換掉的比較中，原版跳躍是有號的（`JL`／`JGE`）有：0x2D431、0x2D461、0x2D475、0x2D4A7、0x2D4B1、0x2D548、0x2D578、0x2D58C、0x2D5CF、0x2D5D9、0x2D6D7、0x2E1D0、0x2E1F9、0x2E23B、0x2E264、0x2E2C9、0x2E339、0x35E84、0x2F5C4。src/ 的比較另一邊都是 `int`／`int32`；0x35E84、0x2F5C4 的 enum 常數不轉型（設計第 5 項），0x2D431、0x2D461、0x2D475、0x2D4A7、0x2D4B1 也不轉型，其餘寫成 `(int)` 轉型（運算式整個轉型），這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。等號比較（0x2CA87、0x2D4ED）與指定不轉型。
- 位址運算式：`PIXEL_ADDR(...)` 展開後是 enum 常數的運算式，加到 `int` 或 `uint32` 的運算式上再轉成指標或 `uint32`，數值與原本的字面值相同，編出的仍是同一個立即數。

## 後續事項

followups.tsv 沒有任何一則。已 commit 紀錄的「## 交出的事項」中給本單位的項目逐一核對如下：

1. param_memset「交出的事項」（0x2D6B4、0x2D6C8、0x2D6D7）：色帶的頂列 0xA9、左欄 0xC9、列數 0x14 寫 `CHAPTER_INTRO_WING_BAND_TOP`、`_LEFT`、`_HEIGHT`。結論：照辦。0x2D6B4 `LEA EDX,[ESI+0xa9]` 是列號、0x2D6C8 `ADD EAX,0xc9` 是欄號、0x2D6D7 `CMP ESI,0x14` 是列數，與 memset 的寬 0x68（0x2D6B0）、色 0x4A（0x2D6B2）是同一塊矩形（設計第 4 項）。同則提到函式標頭的「dark」是推論：本單位不改函式標頭，交給逐函式改寫時處理（param_memset 已寫明交給誰，本單位不重複交出）。
2. object2_00053f42「交出的事項」（0x2CA21、0x2CAA4）：沿用 `FOOTSTEP_SFX_PERIOD_FLYING`、`FOOTSTEP_SFX_PERIOD_OTHER`。結論：照辦，兩者分別是飛行單位與其他類別的 IDIV 除數（0x2CA21-0x2CA2E、0x2CAA4-0x2CAB1）。
3. param_fd2_render_decimal_number_to_buffer「交出的事項」（0x2D548、0x2D578、0x2D58C、0x2D5D9 與 increment 對應位置）：位數 8 寫 `GOLD_DISPLAY_DIGITS`，有號跳躍處寫 `(int)GOLD_DISPLAY_DIGITS`。結論：照辦，八處都是 `CMP reg,0x8` 加 `JL`／`JGE`（0x2D431、0x2D461、0x2D475、0x2D4B1、0x2D548、0x2D578、0x2D58C、0x2D5D9）。
4. rest_gfx_palette「交出的事項」（0x35E84、0x2F5C4）：亮度的上限 0x40 寫 `VGA_DAC_LEVEL_COUNT`。結論：照辦（0x35E84、0x2F5C4 的 `CMP EBX,0x40`／`JL`，設計第 5 項）。
5. object2_00050004 的設計說明提到 0x2D42B、0x2D542 的迴圈把 8 個字元減 `'0'`（不在它的「交出的事項」，只是說明）：與本單位的讀法一致，0x30 寫 `'0'`（0x2D42B、0x2D45C、0x2D542、0x2D573）。

## 重大翻案

無

## 交出的事項

無

## 套用

本單位不依賴其他未 commit 單位。下列錨點都取自 HEAD 中已有、同一批其他單位不會改動的行；`src/anim/aniui.c` 的每一項都以函式內的整行文字定位。

1. `src/include/anim.h`，`enum menu_list_scroll_geometry`：把

   ```c
   /* List scroll area of the town menus (fd2_animate_scroll_up_in_shop_dialog,
    * fd2_animate_scroll_down_in_shop_dialog): screen columns 10..293 from row 115. */
   enum menu_list_scroll_geometry {
       MENU_LIST_SCROLL_WIDTH = 0x11C  /* 284 bytes per row */
   };
   ```

   換成

   ```c
   /* List scroll area of the town menus (fd2_animate_scroll_up_in_shop_dialog,
    * fd2_animate_scroll_down_in_shop_dialog): screen columns 10..293, rows
    * 115..194. A scroll moves the area's contents by MENU_LIST_SCROLL_STEP_ROWS
    * rows three times, then by MENU_LIST_SCROLL_LAST_STEP_ROWS rows, and fills
    * the uncovered rows with MENU_LIST_SCROLL_BG_COLOR. */
   enum menu_list_scroll_geometry {
       MENU_LIST_SCROLL_WIDTH          = 0x11C, /* 284 bytes per row */
       MENU_LIST_SCROLL_LEFT           = 0x0A,  /* first column */
       MENU_LIST_SCROLL_TOP            = 0x73,  /* first row (115) */
       MENU_LIST_SCROLL_HEIGHT         = 0x50,  /* 80 rows */
       MENU_LIST_SCROLL_STEP_ROWS      = 6,     /* rows moved by each of the three staged shifts */
       MENU_LIST_SCROLL_LAST_STEP_ROWS = 8      /* rows moved by the final shift */
   };
   ```

   換前的文字與 HEAD 不同（其他單位改過）就停下回報 blocked。

2. `src/include/anim.h`：在 `/* Footstep sound of fd2_tick_walk_step_footstep_sfx: played once every` 這一行之前插入下面一段，段落結尾接一個空行（與下面的註解隔開）：

   ```c
   /* Cadence class of a job, the values of fd2_tick_walk_step_footstep_sfx's
    * local array cadence_class_by_job (indexed by job id - 1). Classes 0 and 1
    * have their own footstep period; every other value (the array also holds 2
    * and 3) uses FOOTSTEP_SFX_PERIOD_OTHER. */
   enum footstep_cadence_class {
       FOOTSTEP_CADENCE_CLASS_0 = 0,
       FOOTSTEP_CADENCE_CLASS_1 = 1
   };
   ```

   檔中已有 `enum footstep_cadence_class` 就停下回報 blocked。

3. `src/anim/aniui.c` `fd2_tick_walk_step_footstep_sfx`（函式內各一處）：
   - `        divisor = 6;` → `        divisor = FOOTSTEP_SFX_PERIOD_FLYING;`
   - `        if (job_mod == 0) {` → `        if (job_mod == FOOTSTEP_CADENCE_CLASS_0) {`
   - `        } else if (job_mod == 1) {` → `        } else if (job_mod == FOOTSTEP_CADENCE_CLASS_1) {`
   - `            divisor = 9;` → `            divisor = FOOTSTEP_SFX_PERIOD_OTHER;`

4. `src/anim/aniui.c` `fd2_animate_money_increment`（函式內，每一行的全部出現處）：
   - `    for (iter = 0; iter < 8; iter++) {` → `    for (iter = 0; iter < (int)GOLD_DISPLAY_DIGITS; iter++) {`（1 處）
   - `        cur_digits[iter] = cur_digits[iter] - 0x30;` → `        cur_digits[iter] = cur_digits[iter] - '0';`（1 處）
   - `    for (i = 0; i < 8; i++) {` → `    for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {`（2 處：new_digits 的轉換迴圈與比對迴圈）
   - `        new_digits[i] = new_digits[i] - 0x30;` → `        new_digits[i] = new_digits[i] - '0';`（1 處）
   - `            for (i = 0; i < 9; i++) {` → `            for (i = 0; i < (int)MONEY_DIGIT_HEIGHT; i++) {`（1 處）
   - `                for (digit_iter = 0; (int32)digit_iter < 8; digit_iter++) {` → `                for (digit_iter = 0; (int32)digit_iter < (int)GOLD_DISPLAY_DIGITS; digit_iter++) {`（1 處）
   - `                        screen_pos = digit_iter * 6 + 0xA7A90;` → `                        screen_pos = digit_iter * 6 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98);`（1 處）
   - `                        if (anim_state[digit_iter] == 10) {` → `                        if (anim_state[digit_iter] == MONEY_DIGIT_HEIGHT + 1) {`（1 處；下兩行的 `if (cur_digits[digit_iter] == 10) {` 不動）

5. `src/anim/aniui.c` `fd2_animate_money_decrement`（函式內，每一行的全部出現處）：
   - `    for (iter = 0; iter < 8; iter++) {` → `    for (iter = 0; iter < (int)GOLD_DISPLAY_DIGITS; iter++) {`（1 處）
   - `        cur_digits[iter] = cur_digits[iter] - 0x30;` → `        cur_digits[iter] = cur_digits[iter] - '0';`（1 處）
   - `    for (i = 0; i < 8; i++) {` → `    for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {`（2 處）
   - `        new_digits[i] = new_digits[i] - 0x30;` → `        new_digits[i] = new_digits[i] - '0';`（1 處）
   - `                anim_state[i] = 9;` → `                anim_state[i] = MONEY_DIGIT_HEIGHT;`（1 處；下面的 `cur_digits[i] = 9;` 不動，它是借位後的數字 9）
   - `            for (i = 0; i < 9; i++) {` → `            for (i = 0; i < (int)MONEY_DIGIT_HEIGHT; i++) {`（1 處）
   - `                for (digit_iter = 0; (int32)digit_iter < 8; digit_iter++) {` → `                for (digit_iter = 0; (int32)digit_iter < (int)GOLD_DISPLAY_DIGITS; digit_iter++) {`（1 處）
   - `                        screen_pos = digit_iter * 6 + 0xA7A90;` → `                        screen_pos = digit_iter * 6 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98);`（1 處）

6. `src/anim/aniui.c` `fd2_animate_chapter_intro_dialog_wings`：
   - `    for (row = 0; row < 0x14; row++) {` → `    for (row = 0; row < (int)CHAPTER_INTRO_WING_BAND_HEIGHT; row++) {`
   - `        memset((void *)((int32)dst + (row + 0xA9) * 0x140 + 0xC9),` → `        memset((void *)((int32)dst + (row + CHAPTER_INTRO_WING_BAND_TOP) * 0x140 + CHAPTER_INTRO_WING_BAND_LEFT),`
   - `                    + corner_offs[corner_iter] / divisor + 0xD430,` → `                    + corner_offs[corner_iter] / divisor + PIXEL_ADDR(0, SCREEN_PITCH, 240, 169),`
   - `corner_iter < 4`、圖集索引的 `+ 3` 與函式標頭不動。

7. `src/anim/aniui.c` `fd2_animate_scroll_up_in_shop_dialog`：函式本體中從 `    for (step = 0; step < 3; step++) {` 到最後一個 memset 迴圈的 `    }`（即 `int row;`／`int step;` 宣告與空行之後、函式結尾 `}` 之前的全部內容）換成：

   ```c
       for (step = 0; step < 3; step++) {
           for (row = 0; row < (int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS); row++) {
               memmove((void *)(row * 0x140 +
                           PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                      MENU_LIST_SCROLL_TOP)),
                       (void *)(row * 0x140 +
                           PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                      MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS)),
                       MENU_LIST_SCROLL_WIDTH);
           }
           for (row = 0; row < (int)MENU_LIST_SCROLL_STEP_ROWS; row++) {
               memset((void *)(row * 0x140 +
                          PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                     MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT
                                         - MENU_LIST_SCROLL_STEP_ROWS)),
                      MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
           }
           delay(10);
       }

       for (row = 0; row < (int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS); row++) {
           memmove((void *)(row * 0x140 +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP)),
                   (void *)(row * 0x140 +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS)),
                   MENU_LIST_SCROLL_WIDTH);
       }
       for (row = 0; row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS; row++) {
           memset((void *)(row * 0x140 +
                      PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                 MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT
                                     - MENU_LIST_SCROLL_LAST_STEP_ROWS)),
                  MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
       }
   ```

   換前的內容必須正是 HEAD 的 `for (step = 0; ...` 起 20 行（第一個 memmove 為 `memmove((void *)(row * 0x140 + 0xA8FCA),`／`(void *)(row * 0x140 + 0xA974A), MENU_LIST_SCROLL_WIDTH);`，memset 為 `0xAEC4A`、`0xAE9CA`）；不同就停下回報 blocked。函式標頭不動。

8. `src/anim/aniui.c` `fd2_animate_scroll_down_in_shop_dialog`：同樣把函式本體中從 `    for (step = 0; step < 3; step++) {` 到最後一個 memset 迴圈的 `    }` 換成：

   ```c
       for (step = 0; step < 3; step++) {
           for (row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS - 1; row >= 0; row--) {
               memmove((void *)(row * 0x140 +
                           PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                      MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS)),
                       (void *)(row * 0x140 +
                           PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                      MENU_LIST_SCROLL_TOP)),
                       MENU_LIST_SCROLL_WIDTH);
           }
           for (row = 0; row < (int)MENU_LIST_SCROLL_STEP_ROWS; row++) {
               memset((void *)(row * 0x140 +
                          PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                     MENU_LIST_SCROLL_TOP)),
                      MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
           }
           delay(10);
       }

       for (row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS - 1; row >= 0; row--) {
           memmove((void *)(row * 0x140 +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS)),
                   (void *)(row * 0x140 +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP)),
                   MENU_LIST_SCROLL_WIDTH);
       }
       for (row = 0; row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS; row++) {
           memset((void *)(row * 0x140 +
                      PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                 MENU_LIST_SCROLL_TOP)),
                  MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
       }
   ```

   換前的內容必須正是 HEAD 的 20 行（`row = 0x49`、`0xA974A`／`0xA8FCA`、`row = 0x47`、`0xA99CA`／`0xA8FCA`）；不同就停下回報 blocked。函式標頭不動。

9. `src/anim/aniui.c` `fd2_animate_shop_transaction_feedback`：
   - `        for (brightness = 0; (int32)brightness < 0x40; brightness += 2) {` → `        for (brightness = 0; (int32)brightness < (int)VGA_DAC_LEVEL_COUNT; brightness += 2) {`
   - `        for (brightness = 0x3E; -1 < (int32)brightness; brightness -= 2) {` → `        for (brightness = VGA_DAC_LEVEL_COUNT - 2; -1 < (int32)brightness; brightness -= 2) {`

10. `src/anim/aniui.c` `fd2_animate_palette_flash_pulse_white`：
    - `    for (brightness = 0; (int32)brightness < 0x40; brightness++) {` → `    for (brightness = 0; (int32)brightness < (int)VGA_DAC_LEVEL_COUNT; brightness++) {`
    - `    for (brightness = 0x3E; -1 < (int32)brightness; brightness--) {` → `    for (brightness = VGA_DAC_COMPONENT_MAX - 1; -1 < (int32)brightness; brightness--) {`

11. `fd2_animate_screen_shake` 的 `(i & 1)` 不動。tests/ 沒有用到本單位改動的字面值或名稱，不需要改名；套用前以 `grep -rn "footstep_cadence_class\|FOOTSTEP_CADENCE_CLASS_\|MENU_LIST_SCROLL_LEFT\|MENU_LIST_SCROLL_TOP\|MENU_LIST_SCROLL_HEIGHT\|MENU_LIST_SCROLL_STEP_ROWS\|MENU_LIST_SCROLL_LAST_STEP_ROWS" src tests` 確認新名稱沒有撞名（應無結果）。

12. 改動只把字面值換成值相同的常數運算式，FD2.EXE 應不變；套用者以關卡確認（特別是加了 `(int)` 轉型的有號比較，跳躍號性不能變）。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:stack[] | 0x30 | 4 | '0' | 0002d42b, 0002d45c, 0002d542, 0002d573 | 字元 '0'：把 sprintf 轉出的 ASCII 數字換成數值 |
| local:fd2_animate_money_decrement:iVar1 | 0x8 | 2 | GOLD_DISPLAY_DIGITS | 0002d578, 0002d57b, 0002d58c, 0002d58f | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| local:fd2_animate_money_increment:iVar1 | 0x8 | 2 | GOLD_DISPLAY_DIGITS | 0002d461, 0002d464, 0002d475, 0002d478 | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| local:fd2_animate_scroll_down_in_shop_dialog:iVar1 | 0xa8fca | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 0002e2ba, 0002e2c0, 0002e32a, 0002e330 | 清單捲動區左上角（第 115 列第 10 欄），下捲時清除區的起點 |
| local:fd2_animate_chapter_intro_dialog_wings:corner_iter | 0x4 | 1 | 4 | 0002d741, 0002d744, 0002d67a-0002d686 | 翅膀數，等於位移表的項數；沿用 object2_00052539 對同一張表項數的決定，保留字面 |
| local:fd2_animate_chapter_intro_dialog_wings:iVar2 | 0x14 | 1 | CHAPTER_INTRO_WING_BAND_HEIGHT | 0002d6d7, 0002d6da | 色帶的列數；有號比較，src/ 寫 (int)CHAPTER_INTRO_WING_BAND_HEIGHT |
| local:fd2_animate_chapter_intro_dialog_wings:iVar2 | 0xc9 | 1 | CHAPTER_INTRO_WING_BAND_LEFT | 0002d6c8, 0002d6cd | 色帶的起始欄 |
| local:fd2_animate_money_decrement:digit_iter | 0x8 | 1 | GOLD_DISPLAY_DIGITS | 0002d5d9, 0002d5dc | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| local:fd2_animate_money_decrement:digit_iter | 0xa7a90 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98) | 0002d5fc-0002d605 | 金錢第 0 位數字在畫面上的左上角（第 98 列第 16 欄） |
| local:fd2_animate_money_decrement:iVar1 | 0x9 | 1 | MONEY_DIGIT_HEIGHT | 0002d5cf, 0002d5d2, 0002d5e7-0002d5f5 | 畫格數：每格捲一列，捲過一個數字圖的高度；有號比較，src/ 寫 (int)MONEY_DIGIT_HEIGHT |
| local:fd2_animate_money_decrement:iter | 0x8 | 1 | GOLD_DISPLAY_DIGITS | 0002d548, 0002d54b | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| local:fd2_animate_money_increment:digit_iter | 0x8 | 1 | GOLD_DISPLAY_DIGITS | 0002d4b1, 0002d4b4 | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| local:fd2_animate_money_increment:digit_iter | 0xa7a90 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98) | 0002d4d3-0002d4dc | 金錢第 0 位數字在畫面上的左上角（第 98 列第 16 欄） |
| local:fd2_animate_money_increment:iVar1 | 0x9 | 1 | MONEY_DIGIT_HEIGHT | 0002d4a7, 0002d4aa, 0002d4bf-0002d4cb | 畫格數：每格捲一列，捲過一個數字圖的高度；有號比較，與有號數比較不加轉型 |
| local:fd2_animate_money_increment:iter | 0x8 | 1 | GOLD_DISPLAY_DIGITS | 0002d431, 0002d434 | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| local:fd2_animate_palette_flash_pulse_white:brightness_add | 0x3e | 1 | VGA_DAC_COMPONENT_MAX - 1 | 00035e96, 00035e83-00035e87, 00035eb7-00035eba | 減亮起點：加亮最後一步已寫過分量上限，從前一階開始 |
| local:fd2_animate_palette_flash_pulse_white:brightness_iter | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 00035e84, 00035e87, 00035e69-00035e71 | 加亮的上界：分量級數；有號比較，src/ 的亮度變數是 int，常數不必轉型 |
| local:fd2_animate_screen_shake:uVar1 | 0x1 | 1 | 1 | 00024ba2, 00024ba4, 00024ba7 | 取畫格計數的奇偶，保留字面 i & 1 |
| local:fd2_animate_scroll_down_in_shop_dialog:iVar1 | 0x6 | 1 | MENU_LIST_SCROLL_STEP_ROWS | 0002e2c9, 0002e2cc, 0002e292 | 每趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_STEP_ROWS |
| local:fd2_animate_scroll_down_in_shop_dialog:iVar1 | 0x8 | 1 | MENU_LIST_SCROLL_LAST_STEP_ROWS | 0002e339, 0002e33c, 0002e302 | 最後一趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_LAST_STEP_ROWS |
| local:fd2_animate_scroll_down_in_shop_dialog:iVar1 | 0x47 | 1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS - 1 | 0002e2e5, 0002e310-0002e313 | 最後一趟搬移的起始列索引（由下往上搬） |
| local:fd2_animate_scroll_down_in_shop_dialog:iVar1 | 0xa99ca | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS) | 0002e302, 0002e308 | 最後一趟下捲的目的：捲動區頂端下方 8 列 |
| local:fd2_animate_scroll_down_in_shop_dialog:row | 0x49 | 1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS - 1 | 0002e2de, 0002e2a0-0002e2a3 | 每趟搬移的起始列索引（由下往上搬） |
| local:fd2_animate_scroll_down_in_shop_dialog:row | 0xa974a | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS) | 0002e292, 0002e298 | 每趟下捲的目的：捲動區頂端下方 6 列 |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0x6 | 1 | MENU_LIST_SCROLL_STEP_ROWS | 0002e1f9, 0002e1fc, 0002e1ba | 每趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_STEP_ROWS |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0x8 | 1 | MENU_LIST_SCROLL_LAST_STEP_ROWS | 0002e264, 0002e267, 0002e225 | 最後一趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_LAST_STEP_ROWS |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0x48 | 1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS | 0002e23b, 0002e23e | 最後一趟搬移的列數；有號比較，src/ 寫成整個運算式的 (int) 轉型 |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0xa8fca | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 0002e22c, 0002e232 | 清單捲動區左上角，最後一趟上捲的目的 |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0xae9ca | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS) | 0002e255, 0002e25b | 最後一趟上捲後清除區的起點：捲動區最後 8 列 |
| local:fd2_animate_scroll_up_in_shop_dialog:iVar1 | 0xaec4a | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS) | 0002e1ea, 0002e1f0 | 每趟上捲後清除區的起點：捲動區最後 6 列 |
| local:fd2_animate_scroll_up_in_shop_dialog:row | 0x4a | 1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS | 0002e1d0, 0002e1d3 | 每趟搬移的列數；有號比較，src/ 寫成整個運算式的 (int) 轉型 |
| local:fd2_animate_scroll_up_in_shop_dialog:row | 0xa8fca | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 0002e1c1, 0002e1c7 | 清單捲動區左上角，每趟上捲的目的 |
| local:fd2_animate_shop_transaction_feedback:uVar2 | 0x3e | 1 | VGA_DAC_LEVEL_COUNT - 2 | 0002f5d3, 0002f5c1-0002f5c7, 0002f5f4-0002f5f9 | 減亮起點：步長 2 的加亮迴圈的最後一步 |
| local:fd2_animate_shop_transaction_feedback:uVar2 | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 0002f5c4, 0002f5c7, 0002f5a7-0002f5af | 加亮的上界：分量級數；有號比較，src/ 的亮度變數是 int，常數不必轉型 |
| m:stack[] | 0x1 | 1 | FOOTSTEP_CADENCE_CLASS_1 | 0002ca5c, 0002ca87, 0002ca8a, 0002ca93 | 節奏類別 1（週期 FOOTSTEP_SFX_PERIOD_CLASS_1） |
| m:stack[] | 0x9 | 1 | MONEY_DIGIT_HEIGHT | 0002d59e, 0002d5cf, 0002d5e7-0002d5f5 | 位數變動時的剩餘畫格數：捲過一個數字圖的高度 |
| m:stack[] | 0xa | 1 | MONEY_DIGIT_HEIGHT + 1 | 0002d4e4-0002d4f2 | 捲動完成值：畫過 MONEY_DIGIT_HEIGHT 格之後的下一個值 |
| stack:fd2_tick_walk_step_footstep_sfx | 0x6 | 1 | FOOTSTEP_SFX_PERIOD_FLYING | 0002ca16-0002ca2e | 飛行單位的腳步聲週期 |
| stack:fd2_tick_walk_step_footstep_sfx | 0x9 | 1 | FOOTSTEP_SFX_PERIOD_OTHER | 0002ca9d-0002cab1 | 其他節奏類別的腳步聲週期 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0002d6b4:1 | CHAPTER_INTRO_WING_BAND_TOP | 色帶的頂列 0xA9（LEA 列號 + 0xA9） |
| D:0002d746:1 | - | → consts_ui_sprite_index：翅膀 i 的精靈是選單畫面圖集第 i × 2 + 3 個，3 是圖集的精靈索引（0x2D746-0x2D74F） |
| I:0002d6f9:1 | PIXEL_ADDR(0, SCREEN_PITCH, 240, 169) | 翅膀繪製的基準：畫面複本中第 169 列第 240 欄 |
| D:0002e1ba:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS) | 每趟上捲的來源：捲動區頂端下方 6 列 |
| D:0002e225:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS) | 最後一趟上捲的來源：捲動區頂端下方 8 列 |
| D:0002e28b:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，每趟下捲的來源 |
| D:0002e2fb:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，最後一趟下捲的來源 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00024ba4:1 | 1 | 取畫格計數的奇偶，保留字面 i & 1 |
| I:0002ca21:1 | FOOTSTEP_SFX_PERIOD_FLYING | 飛行單位的腳步聲週期 |
| I:0002ca87:1 | FOOTSTEP_CADENCE_CLASS_1 | 節奏類別 1（週期 FOOTSTEP_SFX_PERIOD_CLASS_1） |
| I:0002caa4:1 | FOOTSTEP_SFX_PERIOD_OTHER | 其他節奏類別的腳步聲週期 |
| I:0002d42b:1 | '0' | 字元 '0'：把 sprintf 轉出的 ASCII 數字換成數值 |
| I:0002d431:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| I:0002d45c:1 | '0' | 字元 '0'：把 sprintf 轉出的 ASCII 數字換成數值 |
| I:0002d461:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| I:0002d475:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| I:0002d4a7:1 | MONEY_DIGIT_HEIGHT | 畫格數：每格捲一列，捲過一個數字圖的高度；有號比較，與有號數比較不加轉型 |
| I:0002d4b1:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，與有號數比較不加轉型 |
| I:0002d4d3:2 | MONEY_DIGIT_WIDTH | 不在候選中（stride_part）：相鄰兩位數字的間距，等於數字圖的寬度 |
| I:0002d4d6:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98) | 金錢第 0 位數字在畫面上的左上角（第 98 列第 16 欄） |
| I:0002d4ed:1 | MONEY_DIGIT_HEIGHT + 1 | 捲動完成值：畫過 MONEY_DIGIT_HEIGHT 格之後的下一個值 |
| I:0002d542:1 | '0' | 字元 '0'：把 sprintf 轉出的 ASCII 數字換成數值 |
| I:0002d548:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| I:0002d573:1 | '0' | 字元 '0'：把 sprintf 轉出的 ASCII 數字換成數值 |
| I:0002d578:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| I:0002d58c:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| I:0002d59e:1 | MONEY_DIGIT_HEIGHT | 位數變動時的剩餘畫格數：捲過一個數字圖的高度 |
| I:0002d5cf:1 | MONEY_DIGIT_HEIGHT | 畫格數：每格捲一列，捲過一個數字圖的高度；有號比較，src/ 寫 (int)MONEY_DIGIT_HEIGHT |
| I:0002d5d9:1 | GOLD_DISPLAY_DIGITS | 金錢顯示的位數；有號比較，src/ 寫 (int)GOLD_DISPLAY_DIGITS |
| I:0002d5ff:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98) | 金錢第 0 位數字在畫面上的左上角（第 98 列第 16 欄） |
| D:0002d6b4:1 | CHAPTER_INTRO_WING_BAND_TOP | 色帶的頂列 0xA9（LEA 列號 + 0xA9） |
| I:0002d6c8:1 | CHAPTER_INTRO_WING_BAND_LEFT | 色帶的起始欄 |
| I:0002d6d7:1 | CHAPTER_INTRO_WING_BAND_HEIGHT | 色帶的列數；有號比較，src/ 寫 (int)CHAPTER_INTRO_WING_BAND_HEIGHT |
| I:0002d6f9:1 | PIXEL_ADDR(0, SCREEN_PITCH, 240, 169) | 翅膀繪製的基準：畫面複本中第 169 列第 240 欄 |
| I:0002d741:1 | 4 | 翅膀數，等於位移表的項數；沿用 object2_00052539 對同一張表項數的決定，保留字面 |
| D:0002d746:1 | - | → consts_ui_sprite_index：翅膀 i 的精靈是選單畫面圖集第 i × 2 + 3 個，3 是圖集的精靈索引（0x2D746-0x2D74F） |
| D:0002e1ba:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS) | 每趟上捲的來源：捲動區頂端下方 6 列 |
| I:0002e1c1:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，每趟上捲的目的 |
| I:0002e1d0:1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS | 每趟搬移的列數；有號比較，src/ 寫成整個運算式的 (int) 轉型 |
| I:0002e1ea:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS) | 每趟上捲後清除區的起點：捲動區最後 6 列 |
| I:0002e1f9:1 | MENU_LIST_SCROLL_STEP_ROWS | 每趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_STEP_ROWS |
| D:0002e225:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS) | 最後一趟上捲的來源：捲動區頂端下方 8 列 |
| I:0002e22c:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，最後一趟上捲的目的 |
| I:0002e23b:1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS | 最後一趟搬移的列數；有號比較，src/ 寫成整個運算式的 (int) 轉型 |
| I:0002e255:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS) | 最後一趟上捲後清除區的起點：捲動區最後 8 列 |
| I:0002e264:1 | MENU_LIST_SCROLL_LAST_STEP_ROWS | 最後一趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_LAST_STEP_ROWS |
| D:0002e28b:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，每趟下捲的來源 |
| I:0002e292:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS) | 每趟下捲的目的：捲動區頂端下方 6 列 |
| I:0002e2ba:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角（第 115 列第 10 欄），下捲時清除區的起點 |
| I:0002e2c9:1 | MENU_LIST_SCROLL_STEP_ROWS | 每趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_STEP_ROWS |
| I:0002e2de:1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS - 1 | 每趟搬移的起始列索引（由下往上搬） |
| I:0002e2e5:1 | MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS - 1 | 最後一趟搬移的起始列索引（由下往上搬） |
| D:0002e2fb:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角，最後一趟下捲的來源 |
| I:0002e302:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS) | 最後一趟下捲的目的：捲動區頂端下方 8 列 |
| I:0002e32a:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP) | 清單捲動區左上角（第 115 列第 10 欄），下捲時清除區的起點 |
| I:0002e339:1 | MENU_LIST_SCROLL_LAST_STEP_ROWS | 最後一趟捲動的列數（清除列數）；有號比較，src/ 寫 (int)MENU_LIST_SCROLL_LAST_STEP_ROWS |
| I:0002f5c4:1 | VGA_DAC_LEVEL_COUNT | 加亮的上界：分量級數；有號比較，src/ 的亮度變數是 int，常數不必轉型 |
| I:0002f5d3:1 | VGA_DAC_LEVEL_COUNT - 2 | 減亮起點：步長 2 的加亮迴圈的最後一步 |
| I:00035e84:1 | VGA_DAC_LEVEL_COUNT | 加亮的上界：分量級數；有號比較，src/ 的亮度變數是 int，常數不必轉型 |
| I:00035e96:1 | VGA_DAC_COMPONENT_MAX - 1 | 減亮起點：加亮最後一步已寫過分量上限，從前一階開始 |
