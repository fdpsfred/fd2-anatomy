# param_memmove
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `memmove`（0x373C4，`dst, src, n`）的常數中尚未被其他單位認領的 29 筆，全部是第 3 個參數 n（複製的 byte 數）。逐筆讀過推入序列後分成兩類：一類是整塊資料的長度，沿用既有的型別與常數寫成 `sizeof` 或常數運算式；另一類是畫面區塊每列複製的 byte 數，也就是區塊的寬度，依區塊各自新增寬度常數。新增的 enum 一併放進同一個區塊已由 asm 確認的高度、邊界等成員，讓之後處理同一區塊其他常數的單位直接沿用（見「交出的事項」）。

**資料長度**

1. **0x8A3（2 筆，0x101C3、0x19FE9）：`sizeof(chapter_battle_setup)`。** 0x101C3-0x101CF 把存檔緩衝區（EBP）複製到 `[0x53A55]`（`data_fd2_chapter_battle_setup_ptr`，型別 `chapter_battle_setup *`），0x19FE9-0x19FF5 反向把 `[0x53A55]` 複製到存檔緩衝區（ESI）開頭。`chapter_battle_setup` 已有 `ASSERT_SIZE(chapter_battle_setup, 0x8A3)`（`src/include/field.h`），兩筆是整塊章節戰場設定的長度，依 src_conventions.md「緩衝區大小盡量寫成 sizeof」寫成 `sizeof`，不另設常數。
2. **0xA00（2 筆，0x32122、0x32226）：`ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`。** 0x32113／0x32215 先 `malloc(0xA00)`，0x32122-0x3212E、0x32226-0x32232 把 `[0x53BF7]` 所指的我方名冊整段複製進這塊暫存（第 1 個參數是 malloc 的回傳值 EAX）；名冊是 0x20 筆 0x50 byte 的 `runtime_char`。runtime_char 單位已把同一種用途（param:memmove#2、0xA00、0x1010F 等 5 筆）寫成 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`，本單位沿用。
3. **4（1 筆，0x10F7F）：`SPELLS_KNOWN_BITMAP_SIZE - 1`。** 0x10F7F-0x10F8D：來源是出場紀錄 +0x0D（0x10F81 `LEA EAX,[ESI+0xd]`），目的是角色紀錄 +0x1A（0x10F89 `ADD EAX,0x1a`，`runtime_char.spells_known_bitmap`）。出場紀錄的這個欄位在 `field.h` 宣告成 `uint8 spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1]`（`char_spawn_record` +0x0D），長度 4 就是這個欄位的大小，寫成與欄位宣告相同的運算式。第 5 個 byte 由 0x10F99 另外處理，不在這次複製內。不寫成 `CHARACTER_BASE_SPELL_BITMAP_SIZE`：那是 `character_base.initial_spell_bitmap` 的長度（table.h），兩個欄位屬於不同的表。
4. **0x20（2 筆，0x10319、0x1A03D）：退回 object2_00053a81。** 兩筆是格事件旗標緩衝區（`[0x53AD5]`）的長度，object2_00053a81 已在它的紀錄中認領為 `CHAPTER_EVENT_STATE_SIZE`（0x10328 與 0x1A04C 的 memmove，來源與目的一端是 `[0x53AD5]`，另一端是存檔 +0x30A3）。一筆紀錄只能被一個物件認領，本單位退回。

**畫面區塊的寬度**

5. **0x136（6 筆）：`WIDE_PANEL_WIDTH`，本單位在 gfx.h 新增 `enum wide_panel_geometry`（`WIDE_PANEL_MARGIN = 5`、`WIDE_PANEL_WIDTH = SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN`）。** 六筆都是「從第 5 欄起每列複製 0x136 byte」，也就是畫面第 5～314 欄、左右各留 5 欄的橫向範圍（5 + 0x136 = 0x13B，0x140 − 0x13B = 5；左右對稱是算術）：
   - **對話框列帶（5 筆）**：第 112 列第 5 欄起、0x136 × 0x56 的區塊。
     - fd2_animate_dialog_page_advance_collapse 0x1985D-0x19893：來源 `[0x53C63]` + 0x8C05 + 列 × 0x140（第 112 列第 5 欄），目的是工作區 +0x8089 + (列 + 0x6C) × 0x1C8，也就是工作區的畫面座標第 5 欄、第 112 列起（`WORK_AREA_SCREEN_OFFSET` 0x7964 + 0x70 × 0x1C8 + 5 = 0x8089 + 0x6C × 0x1C8）；收尾 0x19913-0x19940 目的是 0xA8C05 + 列 × 0x140（畫面第 112 列第 5 欄），來源 `[0x53C63]` + 5 + (列 + 0x70) × 0x140。
     - fd2_dialog_yes_no_prompt_loop 0x19A51-0x19A86、0x19C58-0x19C8C：與上同一種搬移（來源 +0x8C05，目的工作區 +0x8089 + (列 + 0x6C) × 0x1C8）。
     - fd2_slide_panel_down_step 0x1978E-0x197C0：來源 +0x8C05（0x197A2），目的 `dst_workspace + 5 + y × 0x140`（0x197B8），列數 0x56（0x1975D `MOV ESI,0x56`，超出畫面底時 0x19783-0x19788 改成 0xC8 − y）。
     - 這就是 fd2_play_dialog_open_animation 存起來的那一塊：0x166E9-0x16712 以 `fd2_save_screen_block_to_buffer(buf, 0x136, 0x56, 0xA0000, 列 × 0x140 + 5, 0x140)` 存第 5 欄、寬 0x136、高 0x56 的畫面區塊（0x166EE-0x166FC 的起點是 參數 × 0x140 + 5，0x16705 `PUSH 0x56`、0x16707 `PUSH 0x136`），參數為 0 時依 0x53C67 改成 2 或 0x70（0x166A1-0x166C3）。
   - **角色狀態畫面下方面板（1 筆）**：fd2_slide_panel_up_partial_step 0x183C6-0x183F8：來源 +0x7585（0x183DA，第 94 列第 5 欄），目的 `dst_workspace + 5 + y × 0x140`（0x183F0），列數 0x66（0x183AC `MOV ESI,0x66`，超出畫面底時 0x183BB-0x183C0 改成 0xC8 − y），也就是第 94～199 列；呼叫者是 fd2_open_char_status_screen（0x17B94、0x17CBF）與 fd2_render_status_screen_slide_frame（0x184A2）。
   - 兩塊區塊的起始列與列數不同（第 112 列 0x56 列對第 94 列 0x66 列），但橫向範圍完全相同：來源位移 0x8C05、0x7585 與目的的 `+ 5` 都落在第 5 欄，每列都複製 0x136 byte。`wide_panel_geometry` 描述的是這個橫向範圍（起始欄與寬度），不是某一塊區塊，所以六筆共用 `WIDE_PANEL_WIDTH`；各區塊自己的高度另外命名（對話框列帶的高度由 param_malloc 定義為 `DIALOG_BAND_HEIGHT`，下方面板的高度交給持有者，見「交出的事項」）。不用只描述對話框的名稱（例如 `DIALOG_FRAME_SAVE_WIDTH`）：0x183C6 的下方面板不是對話框，同一個寬度涵蓋不了它。`enum wide_panel_geometry` 是本單位與 param_malloc 共用的定義（編排者定案）：param_malloc 的 0x682C（0x166CF，= 8 + 0x136 × 0x56）寫成 `sizeof(saved_screen_block_header) + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT`，兩份紀錄寫出逐字相同的整段，套用時誰先到誰插入（見「套用」第 1 步）。
6. **0x11C（4 筆）：`MENU_LIST_SCROLL_WIDTH`，新增 `enum menu_list_scroll_geometry`（anim.h）。** fd2_animate_scroll_up_in_shop_dialog 0x2E1AB-0x2E1C7、0x2E216-0x2E232 與 fd2_animate_scroll_down_in_shop_dialog 0x2E27C-0x2E298、0x2E2EC-0x2E308 每列複製 0x11C byte，兩端都是 0xA8FCA（畫面第 115 列第 10 欄）起、列距 0x140 的畫面位址（另一端是 0xA974A 或 0xA99CA，同一欄、下方 6 或 8 列），同函式清除空出列的 memset 也是 0x11C（0x2E1D9、0x2E244、0x2E2A9、0x2E319）。所以 0x11C 是捲動區的寬度（第 10～293 欄）。兩個函式的呼叫者不只商店：fd2_shop_menu_input_loop、fd2_party_roster_single_select_loop、fd2_party_roster_class_select_loop、fd2_revive_member_select_loop、fd2_promote_member_select_loop（0x2DFCF、0x2E7E5、0x2EA08、0x30D94、0x31356 呼叫上捲；0x2E032、0x2E840、0x2EA61、0x30D4C、0x3130A 呼叫下捲），是城鎮各選單清單共用的捲動區，名稱不用 shop。
7. **0xAA、0x66、0x3F（3 + 1 + 1 筆）：隊伍狀態總覽的面板寬度，新增 `enum party_overview_panel_geometry`（anim.h）。** 四個步進函式都由 fd2_open_party_status_overview_screen 驅動，把來源緩衝區的面板逐列複製到 `[0x53A49]` 的工作畫面（列距 0x140）：
   - `PARTY_OVERVIEW_WIDE_PANEL_WIDTH` = 0xAA：fd2_slide_panel_step_left_main 0x1AF30（`MOV EBP,0xaa`，0x1AF70-0x1AF7A 當 memmove 的 n；超出左緣時 0x1AF59 `ADD EBP,ESI` 縮短）、fd2_slide_panel_step_right_main 0x1AFAB（同樣存進 EBP，0x1AFF0-0x1AFFA 當 n；超出右緣時 0x1AFD9-0x1AFDE 改成 0x140 − x）、fd2_slide_panel_step_bottom_main 0x1B11F-0x1B12D（`PUSH 0xaa`）。三者的目的欄都是 0x4B（0x1AF35、0x1AFB7、0x1B118），右緣 0x4B + 0xAA = 0xF5（0x1AFCD），所以是同一欄位範圍（第 75～244 欄）的寬度；主面板（117 列）與下方寬條（16 列）共用。
   - `PARTY_OVERVIEW_TOP_PANEL_WIDTH` = 0x66：fd2_slide_panel_step_top_small 0x1B084-0x1B08F，目的欄 0x6D（0x1B07D），第 109～210 欄。
   - `PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH` = 0x3F：fd2_slide_panel_step_bottom_small 0x1B1BE-0x1B1C9，目的欄 0x81（0x1B1B4），第 129～191 欄。
   三個寬度不同的面板都置中在第 160 欄附近，是三塊不同的面板，各自一個名稱。
8. **0x56、0xDF（各 1 筆）：角色狀態畫面上方兩塊面板的寬度，新增 `enum status_panel_geometry`（gfx.h）。**
   - `STATUS_PANEL_LEFT_WIDTH` = 0x56：fd2_paint_status_panel_layer_left 0x182BF `MOV EDI,0x56`，0x182D6 `PUSH EDI` 當 n；x 為負時 0x182CA `ADD EDI,EBP` 縮短成可見寬度（src/ 寫成 `row_bytes += x_offset`）。來源 +0x8C5（第 7 列第 5 欄），目的 +0x8C0 + x（第 7 列）。
   - `STATUS_PANEL_RIGHT_WIDTH` = 0xDF：fd2_paint_status_panel_layer_right 0x18347-0x18389，來源 +0x91C（第 7 列第 0x5C 欄），目的 +0x5C + y × 0x140，第 92～314 欄。
   - 兩塊面板的列數都是 0x56（0x18308 `CMP EBX,0x56`；0x18320 `MOV EBP,0x56`、0x18332 `ADD EBP,0x56`），在同一個 enum 訂 `STATUS_PANEL_HEIGHT` = 0x56。左面板的寬度與高度同值，但意義不同（一個是每列 byte 數，一個是列數），分成兩個名稱；第 1 階段紀錄把這個問題留給詞彙設計，結論就是分開。高度的三筆紀錄屬於 rest_gfx_rndstat、params_gfx_rndstat（交出的事項）。`STATUS_PANEL_HEIGHT` 也不與對話框列帶的 `DIALOG_BAND_HEIGHT`（param_malloc）共用：兩者同為 0x56，但一個是角色狀態畫面第 7 列起的上方面板，一個是第 112 列起的對話框列帶，asm 沒有指令把兩者連在一起。
9. **6（1 筆，0x2D64D）：`MONEY_DIGIT_WIDTH`，新增 `enum money_digit_geometry`（gfx.h）。** fd2_blit_money_digit_sprite 0x2D64D-0x2D651 每列複製 6 byte，來源每列加 6（0x2D65B `ADD EBX,0x6`），共 9 列（0x2D65F `CMP ESI,0x9`）；起點是數字圖條 + sprite_idx × 6（0x2D642 `IMUL ESI,[ESP+0x1c],0x6`）。所以數字圖是一條寬 6 的直條，列距等於寬度，sprite_idx 是起始列（digit × 9 + 捲動畫格），每次取 9 列。同一個 enum 訂 `MONEY_DIGIT_HEIGHT` = 9；6 的另外兩筆與 9 屬於 rest_gfx_blitspr（交出的事項）。
10. **0x48（2 筆，0x17616、0x17687）：`CROSS_MENU_AREA_BACKUP_WIDTH`，本單位在 dialog.h 新增 `enum cross_menu_area_backup_geometry`（`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`、`CROSS_MENU_AREA_BACKUP_SIZE`）。** fd2_backup_cross_menu_area_to_buffer 0x17616-0x1762C 與 fd2_restore_cross_menu_area_from_buffer 0x17687-0x1769D 在工作區（列距 0x1C8，0x17634／0x176A5 `ADD ESI,0x1c8`）與 `[0x53A71]` 備份緩衝區之間每列複製 0x48 byte，共 0x48 列（0x1763B、0x176AC `CMP EBX,0x48`），備份緩衝區的列距也是 0x48（0x17619-0x17620、0x17689-0x17691 的 列 × 9 × 8）。工作區起點是游標左一格、上一格（0x175DE-0x175E4 (x − 1) × 0x18，0x175F3-0x1760E (y − 1) × 0x2AC0 = (y − 1) × `TILE_SIZE` × `WORK_AREA_PITCH`），所以是以游標為中心 3 × 3 格（每格 `TILE_SIZE` 24 像素）的區塊，配置大小 0x1440（0x175CC）是寬 × 高。
    - **寬、高用兩個名稱，不用一個邊長**：asm 上寬與高是兩個各自獨立的量——寬是每列複製的 byte 數（0x17616 `PUSH 0x48`），也是備份緩衝區的列距（0x17619-0x17620 列 × 0x48）；高是迴圈的列數（0x1763B `CMP EBX,0x48`）。兩者都由 3 格 × `TILE_SIZE` 而來、恰好相等，但分屬橫向與縱向（起點的 x − 1 與 y − 1 分別乘欄距 0x18 與列距 0x2AC0），所以訂 `CROSS_MENU_AREA_BACKUP_WIDTH = 3 * TILE_SIZE`、`CROSS_MENU_AREA_BACKUP_HEIGHT = 3 * TILE_SIZE`、`CROSS_MENU_AREA_BACKUP_SIZE = CROSS_MENU_AREA_BACKUP_WIDTH * CROSS_MENU_AREA_BACKUP_HEIGHT`。兩筆 memmove 長度寫 `CROSS_MENU_AREA_BACKUP_WIDTH`。
    - 這個 enum 是本單位與 param_malloc 共用的定義（編排者定案）：param_malloc 的 `malloc(0x1440)`（I:000175cc:0）寫 `CROSS_MENU_AREA_BACKUP_SIZE`，兩份紀錄寫出逐字相同的整段；列數與列距交給 rest_dialog_dialog（交出的事項）。`TILE_SIZE` 在 gfx.h，所以 dialog.h 要 `#include "gfx.h"`，這一行同樣是兩個單位共用的定義（套用第 3、4 步）。
11. **0xD0（2 筆，0x16E69、0x16EBF）：`PORTRAIT_DIALOG_TEXT_WIDTH`，新增 `enum portrait_dialog_text_geometry`（dialog.h）。** fd2_scroll_portrait_dialog_text_up_one_line 0x16E69-0x16E8D、0x16EBF-0x16EE3 把肖像對話的文字區上移，每列複製 0xD0 byte（來源下 3 或 4 列，0x16E6E／0x16EC4），文字區起點是 0xA0B4F − 1（第 9 列第 14 欄，0x16E59、0x16E7D `DEC EAX`）或 0xA951F − 1（第 119 列第 94 欄，0x16E60），清除底列的 memset 長度也是 0xD0（0x16E9B、0x16EF1）。0xD0 是文字區的寬度（208 像素）。

## 型別、長度、邊界與依據

- 新增的常數都是 enum 常數（src_conventions.md「整數常數一律是 enum 常數」）。運算式成員的值：`WIDE_PANEL_WIDTH` = 0x140 − 2 × 5 = 0x136；`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT` = 3 × 0x18 = 0x48；`CROSS_MENU_AREA_BACKUP_SIZE` = 0x48 × 0x48 = 0x1440。其餘成員是直接的數值。沒有任何儲存宣告成這些 enum。
- 本單位的每一筆都是 memmove 的第 3 個參數（`size_t`），常數只當引數，換成名稱後仍摺成同一個立即數：`PUSH 0x136`、`PUSH 0x11c`、`PUSH 0xaa`、`PUSH 0x66`、`PUSH 0x3f`、`PUSH 0xdf`、`PUSH 0xd0`、`PUSH 0x48`、`PUSH 0x6`、`PUSH 0x8a3`、`PUSH 0xa00`、`PUSH 0x4` 都不變；`sizeof(chapter_battle_setup)` 是 0x8A3，`ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE` 是 0xA00，`SPELLS_KNOWN_BITMAP_SIZE - 1` 是 4。
- 存進暫存器的四筆（0x1AF30、0x1AFAB 的 `MOV EBP,0xaa`，0x182BF 的 `MOV EDI,0x56`）在 src/ 是區域變數 `row_bytes` 的初值；`rndstat.c` 的 `row_bytes += x_offset`（0x182CA）與 `aniwalk.c` 的 `row_bytes += dst_x` 都把負的位移加到 `int` 的 `row_bytes`，換成 enum 常數都不涉及比較或號性。本單位的常數都沒有用在比較裡，不需要 `(int)` 轉型。
- 名稱的分工（編排者定案，param_memmove 與 param_malloc 兩份紀錄都照這個寫）：gfx.h 的 `enum wide_panel_geometry`（`WIDE_PANEL_MARGIN`、`WIDE_PANEL_WIDTH`）、dialog.h 的 `#include "gfx.h"`、dialog.h 的 `enum cross_menu_area_backup_geometry`（`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`、`CROSS_MENU_AREA_BACKUP_SIZE`）這三段是兩個單位共用的定義，兩份紀錄寫出逐字相同的整段（以本紀錄的文字為準），套用寫成「還沒有就插入，已有就確認逐字相同後跳過，不同就停下回報 blocked」，兩邊都不以對方為前置條件。`DIALOG_BAND_HEIGHT` 與 0x682C 的寫法由 param_malloc 自己定義；本單位不定義、也不在套用中使用 param_malloc 的任何名稱（`DIALOG_BAND_HEIGHT` 只出現在本紀錄交給其他單位的事項中）。
- gfx.h 只 include common.h，不 include dialog.h，加 `#include "gfx.h"` 不會形成循環；兩個 header 都有 include guard。用到新名稱的 `src/anim/aniwalk.c`、`src/dialog/dialog.c` 都經由 `fd2.h` 帶入 gfx.h 與 dialog.h。
- 依據：各項設計所列的位址；29 筆每筆都讀過所在函式的完整反組譯（0x1AF1E、0x1AF99、0x1B019、0x1B0AD、0x1B14B、0x1839B、0x1974C、0x197E5、0x19953、0x2E19B、0x2E26C、0x175A9、0x17643、0x16E24、0x182AD、0x18312、0x2D620 各函式），以及 0x101C3、0x10319、0x19FE9、0x1A03D、0x10F7F、0x32122、0x32226 前後各 8 條指令。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/character_base.md`「交出的事項」（I:00010f7f:0，0x10F7F）：出場紀錄 +0x0D 法術位元圖的長度 4 不是 character_base 的，由本單位或出場紀錄的單位決定。結論：本單位認領，寫成 `SPELLS_KNOWN_BITMAP_SIZE - 1`，與 `char_spawn_record.spells_known_bitmap` 的宣告長度相同（設計第 3 項，依據 0x10F7F-0x10F8D）。
2. `rebuild_info/records/data/object2_00053a4d.md`「交出的事項」（0x10178-0x10193 一帶、0x10F7F）：讀檔路徑的長度 0x8A3 等於 `sizeof(chapter_battle_setup)`；0x10F7F 的 4 是出場紀錄 `spells_known_bitmap` 的大小。結論：成立。本單位的 I:000101c3:0、I:00019fe9:0 寫成 `sizeof(chapter_battle_setup)`（0x101C3-0x101CF、0x19FE9-0x19FF5）；I:00010f7f:0 見第 1 項。`malloc(0x8A3)` 與存檔內位移 `+ 0x8A3` 不是本單位的紀錄。
3. `rebuild_info/records/data/object2_00053a6d.md`「交出的事項」（0x175CC、0x17616-0x1762C、0x17689-0x1769D）：對話區備份是 0x48 × 0x48 的像素塊，適合訂成由寬、高組成的常數。結論：成立。本單位在 dialog.h 訂 `enum cross_menu_area_backup_geometry`（`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`、`CROSS_MENU_AREA_BACKUP_SIZE = WIDTH * HEIGHT`），兩筆 memmove 長度寫成 `CROSS_MENU_AREA_BACKUP_WIDTH`（0x17616、0x17687）；寬與高分開命名的依據是 0x17616 的每列長度與 0x1763B 的列數是兩個獨立的量（設計第 10 項）；列數與列距交給持有者。
4. `rebuild_info/records/data/param_malloc.md`「交出的事項」給 param_memmove 那一則（0x32122、0x32226）：名冊快照的 memmove 長度 0xA00 寫 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`。結論：成立，與本單位設計第 2 項相同（0x32113-0x3212E、0x32215-0x32232）。
5. `rebuild_info/records/data/param_malloc.md`（「設計」第 4、5 項、「後續事項」第 3、7 項、「交出的事項」給 rest_dialog_dialog、params_gfx_blitspr 那一則、「套用」前置條件與第 4、5 步）：現在的文字在 dialog.h 新增 `enum dialog_frame_layer_save`（`DIALOG_FRAME_SAVE_WIDTH = 0x136`、`DIALOG_FRAME_SAVE_HEIGHT = 0x56`、`DIALOG_FRAME_LAYER_SAVE_SIZE`）與 `enum dialog_area_backup_layout`（`DIALOG_AREA_BACKUP_SIDE = 3 * TILE_SIZE`、`CROSS_MENU_AREA_BACKUP_SIZE = SIDE * SIDE`），由它的套用第 4 步加 dialog.h 的 `#include "gfx.h"`；它寫的是「param_memmove 把 0x17616、0x17687 寫 `DIALOG_AREA_BACKUP_SIDE`、把對話框列帶寬度寫 `DIALOG_FRAME_SAVE_WIDTH`」，並說「本紀錄不依賴 param_memmove；反過來，param_memmove 的套用以本紀錄第 4、5 步已套用為前置條件」。這些都與本紀錄不符：本紀錄的 0x136 寫 `WIDE_PANEL_WIDTH`、0x48 寫 `CROSS_MENU_AREA_BACKUP_WIDTH`，兩份紀錄同時套用會在 dialog.h 重複宣告 `CROSS_MENU_AREA_BACKUP_SIZE`。結論：依編排者定案，採用本紀錄的名稱與切法。核對 asm：0x136 同時是對話框列帶（0x1985D、0x19913、0x19A51、0x19C58、0x1978E，來源 +0x8C05 = 第 112 列第 5 欄；0x166E9-0x16712 存的也是第 5 欄起寬 0x136、高 0x56 的區塊）與角色狀態畫面下方面板（0x183C6，來源 +0x7585 = 第 94 列第 5 欄）的每列長度，`DIALOG_FRAME_SAVE_WIDTH` 涵蓋不了 0x183C6，所以用不限於對話框的 `WIDE_PANEL_WIDTH`；0x48 的寬（0x17616 每列長度、0x17619-0x17620 列距）與高（0x1763B 列數）分屬兩個方向，所以分成 `CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`（設計第 10 項），0x175CC 的 0x1440 是兩者的乘積 `CROSS_MENU_AREA_BACKUP_SIZE`。gfx.h 的 `enum wide_panel_geometry`、dialog.h 的 `#include "gfx.h"`、dialog.h 的 `enum cross_menu_area_backup_geometry` 是兩個單位共用的定義，本紀錄寫出整段（套用第 1、3、4 步），以「還沒有就插入、已有就確認逐字相同後跳過、不同就回報 blocked」套用，不以 param_malloc 為前置條件；param_malloc 不再定義 `DIALOG_FRAME_SAVE_*`、`DIALOG_AREA_BACKUP_SIDE`、`enum dialog_area_backup_layout`，0x682C 寫成 `sizeof(saved_screen_block_header) + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT`，`DIALOG_BAND_HEIGHT` 由它自己定義。param_malloc.md 要依同一定案改寫（見「交出的事項」給 param_malloc 那一則）；本紀錄交給其他單位的列帶列數 0x56 寫 `DIALOG_BAND_HEIGHT`、起點的第 5 欄寫 `WIDE_PANEL_MARGIN`，與定案一致。
6. `rebuild_info/records/data/object2_00053a81.md`（「## 決定」param:memmove#2 0x20 一列，I:00010319:0、I:0001a03d:0）：已認領為 `CHAPTER_EVENT_STATE_SIZE`。結論：本單位退回這兩筆給 object2_00053a81（0x10319-0x10328、0x1A03D-0x1A04C）。
7. `rebuild_info/records/data/runtime_char.md`「後續事項」第 317 則與「交出的事項」（I:0001b69c:0、I:0001b707:0）：兩筆 `sizeof(drop_record)` 已由 runtime_char 認領，不在本單位現在的候選中，本單位不處理（0x1B69C、0x1B707）。

## 重大翻案

- fd2_animate_scroll_up_in_shop_dialog 與 fd2_animate_scroll_down_in_shop_dialog 的名稱與第 1 階段說明把捲動區稱為「商店對話框」，但這兩個函式也被隊伍名單、轉職、復活等城鎮選單的清單迴圈呼叫，是各選單共用的清單捲動區（呼叫者 0x2DFCF、0x2E7E5、0x2EA08、0x30D94、0x31356 等）。
- `src/gfx/rndstat.c` fd2_paint_status_panel_layer_left 的函式標頭說目的位移 0x8C0 是「row 8 * 0x140 + 0xC0」，這不對：0x8C0 = 7 × 0x140，是第 7 列第 0 欄，與來源 0x8C5（第 7 列第 5 欄）同一列（0x182F4、0x182DB）。

## 交出的事項

- 給 rest_dialog_dialog：（1）對話框列帶的列數 0x56（0x1989C、0x19949、0x19A8F、0x19C95）是 fd2_play_dialog_open_animation 存的同一塊區塊的高度，寫 param_malloc 訂的 `DIALOG_BAND_HEIGHT`（與 param_malloc 交給同一單位的寫法相同）；列帶起點 0x8C05（0x19872、0x19A67、0x19C6D）、0xA8C05（0x1993A）是第 112 列第 5 欄，其中的第 5 欄與 0x1992A 的 `+ 5` 是本單位的 `WIDE_PANEL_MARGIN`，整個位移的寫法由持有者決定。（2）對話區備份的列數 0x48（I:0001763b:1、I:000176ac:1）寫本單位的 `CROSS_MENU_AREA_BACKUP_HEIGHT`，備份緩衝區的列距（0x17619-0x17620、0x17689-0x17691 的 列 × 0x48，src/ 第 708、786 行 `row * 0x48`）是每列的 byte 數，寫 `CROSS_MENU_AREA_BACKUP_WIDTH`。
- 給 param_malloc：（1）fd2_reorder_party_by_selection、fd2_pin_required_char_to_party_slot1 的 `malloc(0xA00)`（I:00032113:0、I:00032215:0，0x32113、0x32215）寫 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`（param_malloc 已如此決定，兩邊一致）。（2）依編排者定案改寫它的紀錄：刪去 `enum dialog_frame_layer_save` 的 `DIALOG_FRAME_SAVE_WIDTH`／`DIALOG_FRAME_SAVE_HEIGHT` 與 `enum dialog_area_backup_layout`（`DIALOG_AREA_BACKUP_SIDE`）；0x166CF 的 0x682C 寫 `sizeof(saved_screen_block_header) + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT`、0x175CC 的 0x1440 寫 `CROSS_MENU_AREA_BACKUP_SIZE`；把本紀錄「套用」第 1 步的 `enum wide_panel_geometry`、第 3 步的 `#include "gfx.h"`、第 4 步的 `enum cross_menu_area_backup_geometry` 逐字照抄成共用定義（相同錨點、相同的插入或跳過規則）；刪去「param_memmove 的套用以本紀錄已套用為前置條件」與「本單位加入 include」的說法；交給 rest_dialog_dialog 的寬 0x136（0x16707 等）寫 `WIDE_PANEL_WIDTH`、高 0x56（0x16705 等）寫 `DIALOG_BAND_HEIGHT`。
- 給 param_memset：清單捲動區的清除長度 0x11C（I:0002e1d9:0、I:0002e244:0、I:0002e2a9:0、I:0002e319:0）寫 `MENU_LIST_SCROLL_WIDTH`；肖像對話文字區的清除長度 0xD0（I:00016e9b:0、I:00016ef1:0）寫 `PORTRAIT_DIALOG_TEXT_WIDTH`。
- 給 rest_gfx_rndstat、params_gfx_rndstat：狀態面板的列數 0x56（I:00018308:1、I:00018320:1、I:00018332:1）寫 `STATUS_PANEL_HEIGHT`；fd2_paint_status_panel_layer_left 函式標頭中「row 8 * 0x140 + 0xC0」的錯誤（0x182F4）改寫時更正為第 7 列。
- 給 rest_gfx_blitspr：fd2_blit_money_digit_sprite 的來源每列推進 6（I:0002d65b:1）寫 `MONEY_DIGIT_WIDTH`，列數 9（I:0002d65f:1）寫 `MONEY_DIGIT_HEIGHT`；0x2D642 `IMUL ...,0x6` 的 sprite_idx × 6 也是 `MONEY_DIGIT_WIDTH`（數字圖條的列距）。函式標頭「sprite stride within row」的說法不精確：sprite_idx 是寬 6 的直條中的起始列。
- 給 params_anim_aniwalk、rest_anim_aniwalk：fd2_slide_panel_step_right_main 的右緣 0xF5（I:0001afcd:1，0x1AFCD）＝ 0x4B + `PARTY_OVERVIEW_WIDE_PANEL_WIDTH`；fd2_slide_panel_down_step 的列數 0x56（0x1975D）是對話框列帶的高度，寫 param_malloc 訂的 `DIALOG_BAND_HEIGHT`；fd2_slide_panel_up_partial_step 的列數 0x66（0x183AC）是角色狀態畫面下方面板的高度，可在 `enum status_panel_geometry` 加 `STATUS_PANEL_LOWER_HEIGHT`；兩個函式的起始欄 5（0x197B8、0x183F0）是本單位的 `WIDE_PANEL_MARGIN`；來源位移 0x8C05、0x7585（0x197A2、0x183DA，第 112、94 列第 5 欄）由持有者決定寫法。
- 給 rest_battle_btl_init：fd2_init_runtime_char_for_battle 的出場紀錄位移 +0x0D（D:00010f81:1，0x10F81 `LEA EAX,[ESI+0xd]`）是 `offsetof(char_spawn_record, spells_known_bitmap)`。

## 套用

src/ 修改（只換常數名與加 enum，FD2.EXE 應逐 byte 不變）。行號是現在的行號；已移動時以引號中的原文定位。

**前置條件**：無。本紀錄不用到其他單位定義的名稱，也不以其他單位先套用為條件。第 1、3、4 步是與 param_malloc 共用的定義（編排者定案），兩份紀錄寫的是逐字相同的整段：檔中還沒有這一段就照步驟插入；已有（另一個單位先套用）就確認逐字相同後跳過該步；已有但文字不同就停下回報 blocked，不自行改寫。

1. （共用定義，與 param_malloc 相同）`src/include/gfx.h`：檔中還沒有 `enum wide_panel_geometry` 時，在 `/* palette_op of fd2_rle_blit_sprite` 那段註解（HEAD 第 87 行）之前插入下面這一段（後面空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Horizontal extent of the screen-wide panels: WIDE_PANEL_WIDTH bytes per
 * row from column WIDE_PANEL_MARGIN, leaving WIDE_PANEL_MARGIN columns on
 * each side (columns 5..314). Shared by the dialog band and the lower panel
 * of the character status screen. */
enum wide_panel_geometry {
    WIDE_PANEL_MARGIN = 5,                                   /* first column */
    WIDE_PANEL_WIDTH  = SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN /* 0x136 = 310 bytes per row */
};
```

2. （本單位）`src/include/gfx.h`：在 `/* palette_op of fd2_rle_blit_sprite` 那段註解之前（也就是第 1 步那一段之後；後面空一行）插入：

```c
/* Upper panels of the character status screen, STATUS_PANEL_HEIGHT rows high
 * from row 7: the left panel (fd2_paint_status_panel_layer_left) from column
 * 5, the right panel (fd2_paint_status_panel_layer_right) from column 0x5C. */
enum status_panel_geometry {
    STATUS_PANEL_HEIGHT      = 0x56,  /* 86 rows */
    STATUS_PANEL_LEFT_WIDTH  = 0x56,  /* 86 bytes per row */
    STATUS_PANEL_RIGHT_WIDTH = 0xDF   /* 223 bytes per row: columns 0x5C..0x13A */
};

/* Rolling money digits (fd2_blit_money_digit_sprite). The digit images form
 * one strip MONEY_DIGIT_WIDTH bytes wide whose rows are MONEY_DIGIT_WIDTH
 * bytes apart; a sprite index is the first strip row of a digit image, and
 * each blit copies MONEY_DIGIT_HEIGHT rows. */
enum money_digit_geometry {
    MONEY_DIGIT_WIDTH  = 6,  /* pixels, bytes per row and row stride of the strip */
    MONEY_DIGIT_HEIGHT = 9   /* rows */
};
```

3. （共用定義，與 param_malloc 相同）`src/include/dialog.h`：檔中還沒有 `#include "gfx.h"` 時，在 `#include "common.h"`（HEAD 第 4 行）的下一行插入這一行；已有就跳過：

```c
#include "gfx.h"
```

4. （共用定義，與 param_malloc 相同）`src/include/dialog.h`：檔中還沒有 `enum cross_menu_area_backup_geometry` 時，在 `/* ---- globals ---- */`（HEAD 第 112 行）之前插入下面這一段（後面空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Backup of the work area around the cursor (fd2_backup_cross_menu_area_to_buffer,
 * fd2_restore_cross_menu_area_from_buffer): the 3 x 3 battle tiles centred on the
 * cursor tile. The backup buffer is CROSS_MENU_AREA_BACKUP_SIZE bytes, rows
 * CROSS_MENU_AREA_BACKUP_WIDTH bytes apart. */
enum cross_menu_area_backup_geometry {
    CROSS_MENU_AREA_BACKUP_WIDTH  = 3 * TILE_SIZE,  /* 0x48 = 72 bytes per row */
    CROSS_MENU_AREA_BACKUP_HEIGHT = 3 * TILE_SIZE,  /* 0x48 = 72 rows */
    CROSS_MENU_AREA_BACKUP_SIZE   = CROSS_MENU_AREA_BACKUP_WIDTH * CROSS_MENU_AREA_BACKUP_HEIGHT  /* 0x1440 bytes */
};
```

5. （本單位）`src/include/dialog.h`：在 `/* ---- globals ---- */` 之前（也就是第 4 步那一段之後；後面空一行）插入：

```c
/* Text area of the portrait dialog (fd2_scroll_portrait_dialog_text_up_one_line). */
enum portrait_dialog_text_geometry {
    PORTRAIT_DIALOG_TEXT_WIDTH = 0xD0  /* 208 bytes per row */
};
```

6. （本單位）`src/include/anim.h`：在 `enum spell_cast_phase { ... };`（第 124～134 行）之後、`/* ---- globals ---- */` 之前加入：

```c
/* List scroll area of the town menus (fd2_animate_scroll_up_in_shop_dialog,
 * fd2_animate_scroll_down_in_shop_dialog): screen columns 10..293 from row 115. */
enum menu_list_scroll_geometry {
    MENU_LIST_SCROLL_WIDTH = 0x11C  /* 284 bytes per row */
};

/* Panels of the party status overview screen, slid in and out by the
 * fd2_slide_panel_step_* functions. The wide panel width is shared by the
 * main panel and the bottom wide strip, both at column 0x4B. */
enum party_overview_panel_geometry {
    PARTY_OVERVIEW_WIDE_PANEL_WIDTH   = 0xAA,  /* 170 bytes per row: columns 0x4B..0xF4 */
    PARTY_OVERVIEW_TOP_PANEL_WIDTH    = 0x66,  /* 102 bytes per row: columns 0x6D..0xD2 */
    PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH = 0x3F   /* 63 bytes per row: columns 0x81..0xBF */
};
```

7. memmove 長度的字面值改成常數（每處只改該 memmove 的第 3 個引數，同一行的其他數字不動）：
   - `src/dialog/dialog.c`：第 709 行 `(void *)src_row_ptr, 0x48);` → `(void *)src_row_ptr, CROSS_MENU_AREA_BACKUP_WIDTH);`；第 787 行 `0x48);` → `CROSS_MENU_AREA_BACKUP_WIDTH);`；第 746 行與第 752 行行尾的 `0xd0);` → `PORTRAIT_DIALOG_TEXT_WIDTH);`（第 748、754 行的 memset 不改）；第 856、877、977、1065 行的 `0x136);` → `WIDE_PANEL_WIDTH);`。第 701 行的 `malloc(0x1440)`、第 708、786 行的 `row * 0x48`、第 433～457 行 fd2_save_screen_block_to_buffer 引數中的 `0x136, 0x56` 不是本單位的紀錄，不改。
   - `src/anim/aniwalk.c`：第 395 行與第 448 行 `row_bytes = 0xAA;` → `row_bytes = PARTY_OVERVIEW_WIDE_PANEL_WIDTH;`；第 513 行 `(void *)src_ptr, 0x66);` → `(void *)src_ptr, PARTY_OVERVIEW_TOP_PANEL_WIDTH);`；第 561 行 `(void *)src_ptr, 0xAA);` → `(void *)src_ptr, PARTY_OVERVIEW_WIDE_PANEL_WIDTH);`；第 609 行 `(void *)src_ptr, 0x3F);` → `(void *)src_ptr, PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH);`；第 637 行（`fd2_slide_panel_up_partial_step` 內）`0x136);` → `WIDE_PANEL_WIDTH);`；第 678 行（`fd2_slide_panel_down_step` 內）`0x136);` → `WIDE_PANEL_WIDTH);`。
   - `src/anim/aniui.c`：第 420、430、477、487 行行尾的 `0x11C);` → `MENU_LIST_SCROLL_WIDTH);`（第 423、433、480、490 行的 memset 不改）。
   - `src/gfx/rndstat.c`：第 339 行 `row_bytes = 0x56;` → `row_bytes = STATUS_PANEL_LEFT_WIDTH;`；第 342 行 `row_bytes = x_offset + 0x56;` → `row_bytes = x_offset + STATUS_PANEL_LEFT_WIDTH;`；第 397 行 `0xdf);` → `STATUS_PANEL_RIGHT_WIDTH);`。第 346、387、390 行的 0x56 是列數，不在本單位改。
   - `src/gfx/blitspr.c`：第 341 行 `memmove((void *)dst_buf, (void *)src_row, 6);` → `memmove((void *)dst_buf, (void *)src_row, MONEY_DIGIT_WIDTH);`（第 339、343 行的 6 與第 340 行的 9 不在本單位改）。
   - `src/util/misc.c`：第 295 行與第 382 行 `(void *)data_fd2_shared_menu_party_roster_buffer_ptr, 0xA00);` → `(void *)data_fd2_shared_menu_party_roster_buffer_ptr, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);`（超過該檔行寬時在 `,` 後換行，續行對齊上一行的第一個引數）。第 293、380 行的 `malloc(0xA00)` 不改。
   - `src/life/main.c`：第 378 行 `memmove((void *)data_fd2_chapter_battle_setup_ptr, pBuf, 0x8A3);` → `memmove((void *)data_fd2_chapter_battle_setup_ptr, pBuf, sizeof(chapter_battle_setup));`。第 354、368 行不改。
   - `src/ui_menu/menufld.c`：第 319 行 `(void *)data_fd2_chapter_battle_setup_ptr, 0x8A3);` → `(void *)data_fd2_chapter_battle_setup_ptr, sizeof(chapter_battle_setup));`。第 320 行的 `save_buf + 0x8A3` 與第 326 行不改。
   - `src/battle/btl_init.c`：第 195 行 `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pRec + 0xd, 4);` → `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pRec + 0xd, SPELLS_KNOWN_BITMAP_SIZE - 1);`（`pRec + 0xd` 不改）。
8. tests/ 沒有用到上述字面值的名稱，不需要改名。套用前以 `grep -rn "status_panel_geometry\|STATUS_PANEL_\|money_digit_geometry\|MONEY_DIGIT_\|menu_list_scroll_geometry\|MENU_LIST_SCROLL_\|party_overview_panel_geometry\|PARTY_OVERVIEW_\|portrait_dialog_text_geometry\|PORTRAIT_DIALOG_TEXT_" src tests` 確認本單位自己的新名稱沒有撞名（應無結果）；共用定義的名稱（`wide_panel_geometry`、`WIDE_PANEL_`、`cross_menu_area_backup_geometry`、`DIALOG_AREA_BACKUP_`）只允許出現在 param_malloc 已插入的那兩段共用定義與它的使用處，第 1、4 步依逐字比對處理。
9. FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:memmove#2 | 0x136 | 6 | WIDE_PANEL_WIDTH | 0001985d-00019893, 00019913-00019940, 00019a51-00019a86, 00019c58-00019c8c, 0001978e-000197c0, 000183c6-000183f8, 000166e9-00016712 | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| param:memmove#2 | 0x11c | 4 | MENU_LIST_SCROLL_WIDTH | 0002e1ab-0002e1c7, 0002e216-0002e232, 0002e27c-0002e298, 0002e2ec-0002e308 | 城鎮選單清單捲動區（第 115 列第 10 欄起）的寬度 |
| param:memmove#2 | 0xaa | 3 | PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 0001af30, 0001af70-0001af7a, 0001afab, 0001aff0-0001affa, 0001b11f-0001b12d | 隊伍狀態總覽在第 0x4B 欄的主面板與下方寬條的寬度 |
| param:memmove#2 | 0x20 | 2 | - | 00010319-00010328, 0001a03d-0001a04c | → object2_00053a81：格事件旗標緩衝區的長度，該單位已認領為 CHAPTER_EVENT_STATE_SIZE |
| param:memmove#2 | 0x48 | 2 | CROSS_MENU_AREA_BACKUP_WIDTH | 00017616-0001762c, 00017619-00017620, 00017687-0001769d, 0001763b, 000176ac, 000175cc | 游標周圍 3 × 3 格備份區塊每列的 byte 數 |
| param:memmove#2 | 0xd0 | 2 | PORTRAIT_DIALOG_TEXT_WIDTH | 00016e69-00016e8d, 00016ebf-00016ee3 | 肖像對話文字區的寬度 |
| param:memmove#2 | 0x8a3 | 2 | sizeof(chapter_battle_setup) | 000101c3-000101cf, 00019fe9-00019ff5 | 整塊章節戰場設定在存檔與 [0x53A55] 之間的複製 |
| param:memmove#2 | 0xa00 | 2 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 00032122-0003212e, 00032226-00032232 | 整個我方名冊（0x20 筆 runtime_char）複製到暫存 |
| param:memmove#2 | 0x4 | 1 | SPELLS_KNOWN_BITMAP_SIZE - 1 | 00010f7f-00010f8d | 出場紀錄 +0x0D 法術位元圖（char_spawn_record.spells_known_bitmap）的長度 |
| param:memmove#2 | 0x6 | 1 | MONEY_DIGIT_WIDTH | 0002d642, 0002d64d-0002d651, 0002d65b | 金錢數字圖條的寬度 |
| param:memmove#2 | 0x3f | 1 | PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH | 0001b1b4, 0001b1be-0001b1c9 | 隊伍狀態總覽下方窄條的寬度 |
| param:memmove#2 | 0x56 | 1 | STATUS_PANEL_LEFT_WIDTH | 000182bf, 000182ca, 000182d6-000182ff | 角色狀態畫面左上面板的寬度 |
| param:memmove#2 | 0x66 | 1 | PARTY_OVERVIEW_TOP_PANEL_WIDTH | 0001b07d, 0001b084-0001b08f | 隊伍狀態總覽上方面板的寬度 |
| param:memmove#2 | 0xdf | 1 | STATUS_PANEL_RIGHT_WIDTH | 00018347-00018389 | 角色狀態畫面右上面板的寬度 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000101c3:0 | sizeof(chapter_battle_setup) | 整塊章節戰場設定在存檔與 [0x53A55] 之間的複製 |
| I:00010319:0 | - | → object2_00053a81：格事件旗標緩衝區的長度，該單位已認領為 CHAPTER_EVENT_STATE_SIZE |
| I:00010f7f:0 | SPELLS_KNOWN_BITMAP_SIZE - 1 | 出場紀錄 +0x0D 法術位元圖（char_spawn_record.spells_known_bitmap）的長度 |
| I:00016e69:0 | PORTRAIT_DIALOG_TEXT_WIDTH | 肖像對話文字區的寬度 |
| I:00016ebf:0 | PORTRAIT_DIALOG_TEXT_WIDTH | 肖像對話文字區的寬度 |
| I:00017616:0 | CROSS_MENU_AREA_BACKUP_WIDTH | 游標周圍 3 × 3 格備份區塊每列的 byte 數 |
| I:00017687:0 | CROSS_MENU_AREA_BACKUP_WIDTH | 游標周圍 3 × 3 格備份區塊每列的 byte 數 |
| I:000182bf:1 | STATUS_PANEL_LEFT_WIDTH | 角色狀態畫面左上面板的寬度 |
| I:00018347:0 | STATUS_PANEL_RIGHT_WIDTH | 角色狀態畫面右上面板的寬度 |
| I:000183c6:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:0001978e:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:0001985d:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:00019913:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:00019a51:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:00019c58:0 | WIDE_PANEL_WIDTH | 第 5～314 欄的橫向範圍每列的 byte 數：對話框列帶 5 筆與角色狀態畫面下方面板 1 筆 |
| I:00019fe9:0 | sizeof(chapter_battle_setup) | 整塊章節戰場設定在存檔與 [0x53A55] 之間的複製 |
| I:0001a03d:0 | - | → object2_00053a81：格事件旗標緩衝區的長度，該單位已認領為 CHAPTER_EVENT_STATE_SIZE |
| I:0001af30:1 | PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 隊伍狀態總覽在第 0x4B 欄的主面板與下方寬條的寬度 |
| I:0001afab:1 | PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 隊伍狀態總覽在第 0x4B 欄的主面板與下方寬條的寬度 |
| I:0001b084:0 | PARTY_OVERVIEW_TOP_PANEL_WIDTH | 隊伍狀態總覽上方面板的寬度 |
| I:0001b11f:0 | PARTY_OVERVIEW_WIDE_PANEL_WIDTH | 隊伍狀態總覽在第 0x4B 欄的主面板與下方寬條的寬度 |
| I:0001b1be:0 | PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH | 隊伍狀態總覽下方窄條的寬度 |
| I:0002d64d:0 | MONEY_DIGIT_WIDTH | 金錢數字圖條的寬度 |
| I:0002e1ab:0 | MENU_LIST_SCROLL_WIDTH | 城鎮選單清單捲動區（第 115 列第 10 欄起）的寬度 |
| I:0002e216:0 | MENU_LIST_SCROLL_WIDTH | 城鎮選單清單捲動區（第 115 列第 10 欄起）的寬度 |
| I:0002e27c:0 | MENU_LIST_SCROLL_WIDTH | 城鎮選單清單捲動區（第 115 列第 10 欄起）的寬度 |
| I:0002e2ec:0 | MENU_LIST_SCROLL_WIDTH | 城鎮選單清單捲動區（第 115 列第 10 欄起）的寬度 |
| I:00032122:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 整個我方名冊（0x20 筆 runtime_char）複製到暫存 |
| I:00032226:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 整個我方名冊（0x20 筆 runtime_char）複製到暫存 |
