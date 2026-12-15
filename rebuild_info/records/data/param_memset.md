# param_memset
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `memset`（0x375C0，`dst, c, n`，cdecl 三個 dword）的常數中尚未被其他單位認領的 23 筆：第 2 個參數（填入值）11 筆、第 3 個參數（長度）12 筆。逐筆讀過每個呼叫所在函式的反組譯後，分成「填入值是色盤索引」「填入值是存檔空 slot 標記」「長度是畫面區塊的寬度」「長度是整塊緩衝區的大小」四類，另有一筆長度保留字面、一筆退回。

**填入值**

1. **0xFF，存檔緩衝區（3 筆，0x25FFE、0x30078、0x30259）：`SAVE_SLOT_EMPTY`，新增 `enum save_slot_state`（save.h）。** 三個函式（fd2_main_menu_dispatcher、fd2_save_current_state_to_slot、fd2_load_state_from_selected_slot）都先 `malloc(0x59CB)`，fopen FD2.SAV 失敗時（0x25FCD、0x30047、0x30228 `JZ`）以 `memset(buf, 0xFF, 0x59CB)` 把整個存檔緩衝區填成 0xFF（0x25FF9-0x26004、0x30073-0x3007E、0x30254-0x3025F）。之後讀 slot 時，slot 紀錄的位址是 緩衝區 + 0x312B + 游標 × 0xA28（0x2602C-0x26048、0x3028E-0x302AB），它的 +0xA00 是章節 byte：fd2_main_menu_dispatcher 0x26064-0x26067 讀進 `[0x53C03]`，0x2609D `CMP dword ptr [0x53C03],0xff`／0x260A7 `JNZ` 等於 0xFF 時把結果改成 0（0x260A9，不載入）；fd2_load_state_from_selected_slot 0x302AD-0x302B9 `CMP EAX,0xff`／`JZ` 跳過載入。所以填入 0xFF 的目的就是讓每個 slot 的章節 byte 都是「空 slot」的標記，填入值與比較值是同一個量，訂成一個名稱。存檔時 0x300DC-0x300E7 把目前章節寫進同一個 byte，章節編號（CH01 = 0 起）不會是 0xFF。
2. **0xFF，畫面（2 筆，0x245E8、0x25308）：`CHAPTER_END_FLASH_COLOR`，新增 `enum chapter_end_flash`（field.h）。** fd2_chapter_22_end 0x245E3-0x245F2 與 fd2_chapter_27_end 0x25303-0x25312 以 `memset(0xA0000, 0xFF, 0xFA00)` 把整個畫面填成色盤索引 0xFF，接著 0x245FA／0x2531A CALL 0x1F882（fd2_play_palette_fade_to_black）淡出色盤，再以 0 清畫面（0x245FF-0x2460B、0x2531F-0x2532B）。兩處是同一段演出（施放全畫面法術 0x245CE／0x252EE、等 500ms 0x245D6／0x252F6、閃屏、淡出、清屏），共用一個名稱。這個值與存檔的 0xFF 無關（一個是色盤索引、一個是章節 byte 的標記），分成兩個名稱。src/ 註解稱這段為白色閃屏；色盤第 0xFF 格在當時是什麼顏色，本設計沒有以 asm 或資料檔證實，所以 header 註解只寫用途，不寫「white」。
3. **0x4A，肖像對話文字區（2 筆，0x16EA0、0x16EF6）：`DIALOG_TEXT_BG_COLOR`（param_fd2_display_dialog_scene_6 定義於 dialog.h 的 `enum dialog_text_bg`）。** fd2_scroll_portrait_dialog_text_up_one_line 把文字區上移後（0x16E69-0x16E8D、0x16EBF-0x16EE3），以 `memset(ESI + 0x5A00, 0x4A, 0xD0)` 把露出的第 0x48 列（0x5A00 = 0x48 × 0x140）清成 0x4A（0x16E9B-0x16EA9、0x16EF1-0x16EFF）。文字區內的字形都以 `fd2_display_dialog_scene` 的第 7 個參數 0x4A 當方格底色畫出（param_fd2_display_dialog_scene_6 的設計，0x1645F → 0x4EA70-0x4EA94），清掉的一列就是沒有字的文字格底色，與該單位的 `DIALOG_TEXT_BG_COLOR`（字形底下的背景）同義，沿用。
4. **0x49（4 筆）：`MENU_LIST_SCROLL_BG_COLOR`，新增 `enum menu_list_scroll_color`（anim.h）。** fd2_animate_scroll_up_in_shop_dialog 0x2E1D9-0x2E1F0、0x2E244-0x2E25B 與 fd2_animate_scroll_down_in_shop_dialog 0x2E2A9-0x2E2C0、0x2E319-0x2E330 在清單捲動區每次搬移後，把空出的 6 或 8 列（0x2E1F9、0x2E264、0x2E2C9、0x2E339 的 `CMP EBX,6／8`）每列 0x11C byte 填成 0x49：上捲填在下方（0xAEC4A、0xAE9CA），下捲填在上方（0xA8FCA）。所以 0x49 是捲動區的底色。兩個函式由城鎮各選單的清單迴圈共用（param_memmove 已確認呼叫者，見其「重大翻案」），名稱沿用 param_memmove 的 `menu_list_scroll` 前綴，不用 shop。src/gfx/blittile.c 的 RLE 解碼有一個「填 0x49」的命令（第 917 行附近），它是否就是畫清單面板底色的同一個顏色，本設計沒有讀到連結兩者的 asm，屬推論，不併入（交出的事項）。
5. **0x4A，章節開場選單的色帶（1 筆，0x2D6B2）：`CHAPTER_INTRO_WING_BAND_COLOR`，新增 `enum chapter_intro_wing_band`（anim.h）。** fd2_animate_chapter_intro_dialog_wings 先把畫面備份到 malloc 的暫存（0x2D688-0x2D6A4），再在備份上把第 0xA9 列起 0x14 列（0x2D6B4 `LEA EDX,[ESI+0xa9]`、0x2D6D7 `CMP ESI,0x14`）、第 0xC9 欄起（0x2D6C8 `ADD EAX,0xc9`）每列 0x68 byte 填成 0x4A（0x2D6B0-0x2D6CE），之後四個翅膀 sprite 畫在這張備份上（0x2D746-0x2D77A）。這塊色帶與對話文字區（`DIALOG_TEXT_BG_COLOR`）的值相同，但它是在畫面備份上另外畫的一塊矩形，本函式中沒有指令把它和字形底色連在一起（呼叫者 fd2_run_chapter_intro_menu_main 的對話文字從第 119 列畫起，src/ui_menu/chintro.c 第 162-163 行；之後的輸入迴圈 fd2_wait_input_with_chapter_dialog_blink 是否在色帶上畫字，本設計沒有讀），所以不沿用 `DIALOG_TEXT_BG_COLOR`，在色帶自己的 enum 訂一個顏色成員。「色帶其實是對話框底色的一部分」只是推論。同一個 enum 一併訂出 asm 已確認的位置與大小（`LEFT` = 0xC9、`TOP` = 0xA9、`WIDTH` = 0x68、`HEIGHT` = 0x14），其中只有寬度是本單位的紀錄，其餘三筆交給 rest_anim_aniui（交出的事項）。

**長度**

6. **0x11C（4 筆）：`MENU_LIST_SCROLL_WIDTH`（param_memmove 定義於 anim.h 的 `enum menu_list_scroll_geometry`）。** 第 4 項的四個 memset 每列清 0x11C byte，與同函式 memmove 每列複製的 0x11C（0x2E1AB、0x2E216、0x2E27C、0x2E2EC）是同一個捲動區寬度；param_memmove 在「交出的事項」交給本單位的寫法相同。
7. **0xD0（2 筆）：`PORTRAIT_DIALOG_TEXT_WIDTH`（param_memmove 定義於 dialog.h 的 `enum portrait_dialog_text_geometry`）。** 第 3 項的兩個 memset 長度 0xD0（0x16E9B、0x16EF1），與同函式 memmove 的 0xD0（0x16E69、0x16EBF）同為文字區寬度；param_memmove 交給本單位的寫法相同。memset 的起點是 ESI + 0x5A00（0x16EA2、0x16EF8），memmove 的起點是 ESI − 1（0x16E7D、0x16ED3 `DEC EAX`），清除的一列比搬移的區塊右移一欄；這是原版的行為，寬度相同，不影響本設計。
8. **0x68（1 筆，0x2D6B0）：`CHAPTER_INTRO_WING_BAND_WIDTH`**，見第 5 項。
9. **0x36B00（1 筆，0x2C45A）：`SCREEN_PITCH * 700`。** fd2_play_final_chapter_30_ending 0x2C449-0x2C458 `malloc(0x36B00)`，回傳值 EAX 直接當 0x2C460 `PUSH EAX` 的目的，0x2C45F `PUSH EBP`（EBP 在 0x2C42E 清成 0）把整塊清零。與同一個 malloc 的長度是同一塊緩衝區，寫成 param_malloc 為 0x2C449 定的同一個運算式（該單位的依據：列距 0x140，0x2C4A6 的 500 次捲動 + 0x2C4C7 的 200 列）。
10. **0x396C0（1 筆，0x1FA0B）：`ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH`。** fd2_title_attract_and_main_menu 0x1F9FC-0x1FA09 `malloc(0x396C0)` 存進 EDI，0x1FA0B-0x1FA12 以 EBP（0x1F8B5 清成 0）把整塊清零；之後 5 段（0x1FA52 `CMP ESI,0x5`）各畫在第 i × 0x93 列（0x1FA3F）、列距 0x140（0x1FA39）。與同函式 0x1F9FC 的 malloc 長度寫成同一個運算式（src/anim/aniend.c；`ATTRACT_SCROLL_SEGMENT_COUNT` = 5、`ATTRACT_SCROLL_SEGMENT_ROWS` = 0x93，anim.h）。
11. **0x1E（1 筆，0x318C7）：保留字面 0x1e。** fd2_run_recruitment_or_branch_screen 0x318C7-0x318CF `memset(ESP, 0, 0x1E)` 清堆疊上的選取狀態陣列。這個陣列的使用範圍由隊伍人數決定，不是 0x1E：Enter 以 0x31A54 `XOR byte ptr [ESP+ESI],1` 切換游標所在的格，游標範圍是 0～`[0x53BFB]` − 2（0x31A93-0x31A9F、0x31AB9-0x31AC4）；fd2_count_selected_chars 0x320E4-0x320F7 與 fd2_reorder_party_by_selection 0x3213B-0x32149、0x32180-0x3218E 都掃到 `[0x53BFB]` − 1 為止，第 i 格對應名冊第 i + 1 人（0x3214D-0x32170 複製 (i + 1) × 0x50）。名冊最多 0x20 人（`ROSTER_CHAR_CAPACITY`），所以最多會用到 31 格，比清掉的 30 格多一格；src/ 的陣列宣告是 32 byte（框架 0x318BB `SUB ESP,0x2c` 中保留 0x20）。0x1E 不等於陣列大小，也不等於任何已知的格數上限（格線每列 10 格，0x31F30、0x31F8C `MOV ...,0xa` 的 IDIV；列數沒有上限檢查；同函式的 0x31F40、0x31F9A `IMUL ...,0x1e` 是每列 30 像素的列高，是另一個量），asm 中沒有可以連結的名稱，保留字面。
12. **0x20（1 筆，0x20607）：退回 object2_00053a81。** fd2_init_battle_state_for_chapter 以 `memset([0x53AD5], 0, 0x20)` 清格事件旗標緩衝區；object2_00053a81 已在它的「## 決定」把 param:memset#2 0x20 這一筆認領成 `TILE_EVENT_FLAGS_SIZE`。一筆紀錄只能被一個物件認領，本單位退回。

新增的四個 enum 只有本單位使用，不與其他未 commit 的單位共用；沿用的三個名稱（`DIALOG_TEXT_BG_COLOR`、`MENU_LIST_SCROLL_WIDTH`、`PORTRAIT_DIALOG_TEXT_WIDTH`）由前置單位新增（見「## 套用」）。

## 型別、長度、邊界與依據

- 新增的常數都是 enum 常數，值都是直接的數值：`SAVE_SLOT_EMPTY` = 0xFF、`CHAPTER_END_FLASH_COLOR` = 0xFF、`MENU_LIST_SCROLL_BG_COLOR` = 0x49、`CHAPTER_INTRO_WING_BAND_LEFT` = 0xC9、`CHAPTER_INTRO_WING_BAND_TOP` = 0xA9、`CHAPTER_INTRO_WING_BAND_WIDTH` = 0x68、`CHAPTER_INTRO_WING_BAND_HEIGHT` = 0x14、`CHAPTER_INTRO_WING_BAND_COLOR` = 0x4A。沒有任何儲存宣告成這些 enum。
- 本單位的每一筆都是 memset 的引數：第 2 個參數 `int`（memset 只取低 byte），第 3 個參數 `size_t`。常數換成名稱後仍摺成同一個立即數：`PUSH 0xff`、`PUSH 0x4a`、`PUSH 0x49`、`PUSH 0x11c`、`PUSH 0xd0`、`PUSH 0x68` 不變；`SCREEN_PITCH * 700` = 0x140 × 700 = 0x36B00，`ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH` = 5 × 0x93 × 0x140 = 0x396C0，都是 int 常數運算，結果不超出 int 範圍。都沒有用在比較裡，不涉及號性。
- 位置：`enum save_slot_state` 放 save.h（存檔子系統，三個使用處在 src/save/save.c 與 src/life/main.c，都 include `fd2.h`）；`enum chapter_end_flash` 放 field.h（fd2_chapter_22_end、fd2_chapter_27_end 在 src/field/chend2.c，原型在 field.h）；`enum menu_list_scroll_color` 與 `enum chapter_intro_wing_band` 放 anim.h（兩組函式在 src/anim/aniui.c，原型在 anim.h 第 366-372 行）。
- 依據：各項設計所列的位址；23 筆每筆都讀過所在函式的完整反組譯（0x16E24、0x2E19B、0x2E26C、0x2D669、0x244B6、0x250CC、0x25EBB、0x30012、0x301F4、0x2C405、0x1F894、0x318AD 各函式），以及 fd2_count_selected_chars（0x320CE）、fd2_reorder_party_by_selection（0x320FC）與選取格的繪製函式 0x31E80。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/param_memmove.md`「交出的事項」給 param_memset 那一則（I:0002e1d9:0、I:0002e244:0、I:0002e2a9:0、I:0002e319:0；I:00016e9b:0、I:00016ef1:0）：清單捲動區的清除長度寫 `MENU_LIST_SCROLL_WIDTH`，肖像對話文字區的清除長度寫 `PORTRAIT_DIALOG_TEXT_WIDTH`。結論：成立，本單位照做（設計第 6、7 項；0x2E1D9-0x2E1F0、0x2E244-0x2E25B、0x2E2A9-0x2E2C0、0x2E319-0x2E330 與 0x2E1AB、0x2E216、0x2E27C、0x2E2EC 的 memmove 同寬；0x16E9B-0x16EA9、0x16EF1-0x16EFF 與 0x16E69、0x16EBF 同寬），以 param_memmove 為前置單位。
2. `rebuild_info/records/data/param_fd2_display_dialog_scene_6.md`「交出的事項」第 1 項（I:00016ea0:0、I:00016ef6:0，0x16EA0、0x16EF6）：清除露出的一列的 0x4A 建議寫 `DIALOG_TEXT_BG_COLOR`。結論：成立（設計第 3 項，0x16E9B-0x16EA9、0x16EF1-0x16EFF；字形底色 0x1645F → 0x4EA70-0x4EA94），以該單位為前置單位。
3. `rebuild_info/records/data/param_malloc.md`「交出的事項」給 param_memset 那一則（0x2C45A、0x1FA0B）：兩個 memset 長度與同函式的 malloc 是同一塊緩衝區，寫 `SCREEN_PITCH * 700`、`5 * 0x93 * SCREEN_PITCH`。結論：成立（設計第 9、10 項；0x2C449-0x2C461 malloc 的回傳值直接當 memset 的目的，0x1F9FC-0x1FA12 同），本單位寫成逐字相同的運算式。這兩個運算式只用 HEAD 已有的 `SCREEN_PITCH`，不依賴 param_malloc 先套用。
4. `rebuild_info/records/data/object2_00053a81.md`（「## 決定」param:memset#2 0x20 一列，I:00020607:0）：已認領為 `TILE_EVENT_FLAGS_SIZE`。結論：本單位退回這一筆給 object2_00053a81（0x20607-0x20611）。

## 重大翻案

- 第 1 階段說 fd2_run_recruitment_or_branch_screen 的選取狀態陣列實際長度是 0x1E、多出的 2 byte 只是對齊補白，這不對：陣列每一格對應名冊的一人（第 0 人除外），使用範圍隨隊伍人數變化，最多用到 31 格，而原版只清掉前 30 格（0x318C7、0x31A54、0x320E4-0x320F7、0x3213B-0x32149）。src/ui_menu/promote.c 函式標頭「only the first 30 entries are cleared/used」中的「used」也因此不對。

## 交出的事項

- 給 rest_anim_aniui：fd2_animate_chapter_intro_dialog_wings 色帶的頂列 0xA9（D:0002d6b4:1，0x2D6B4）、左欄 0xC9（I:0002d6c8:1，0x2D6C8）與列數 0x14（I:0002d6d7:1，0x2D6D7）分別寫本單位 `enum chapter_intro_wing_band` 的 `CHAPTER_INTRO_WING_BAND_TOP`、`CHAPTER_INTRO_WING_BAND_LEFT`、`CHAPTER_INTRO_WING_BAND_HEIGHT`（src/anim/aniui.c 同一個 memset 那一行的 `row + 0xA9`、`+ 0xC9` 與上一行的 `row < 0x14`）；函式標頭「paints a 20-row dark band (palette 0x4A, 104 px wide at x=0xC9, rows y=0xA9..0xBC)」中「dark」是顏色的推論，asm 只確認色盤索引 0x4A。
- 給 rest_save_save、rest_life_main：空 slot 的比較值 0xFF（fd2_load_state_from_selected_slot 0x302B4 `CMP EAX,0xff`、src/save/save.c `slot_base[0xa00] != 0xff`；fd2_main_menu_dispatcher 0x2609D `CMP dword ptr [0x53C03],0xff`、src/life/main.c `data_fd2_chapter_current_chapter_id == 0xFF`）與填入值是同一個量，寫本單位的 `SAVE_SLOT_EMPTY`。fd2_title_attract_and_main_menu 0x1FDFC-0x1FE00 讀存檔 +0x30C5 與 0xFF 比較，它是否也是同一個標記（0x30C5 不在 0x312B 起的 slot 紀錄內），本單位沒有核對，交給持有者讀 asm 決定。
- 給 rest_ui_menu_promote：設計第 11 項的結論（0x1E 保留字面；陣列使用範圍是隊伍人數 − 1，最多 31 格，原版只清 30 格）與「## 重大翻案」所述 promote.c 函式標頭的更正，改寫該函式時處理。
- 給 rest_gfx_blittile（或持有 src/gfx/blittile.c 第 917 行附近 RLE「填 0x49」命令的單位）：該命令的填入值與本單位 `MENU_LIST_SCROLL_BG_COLOR` 同值，是否同一個面板底色要讀 asm 與呼叫者決定；同義才沿用本單位的名稱。
- 給 rest_field_chend2：fd2_chapter_22_end、fd2_chapter_27_end 函式標頭稱 0xFF 閃屏為 white-screen flash（src/field/chend2.c 第 287、704 行附近），色盤第 0xFF 格的顏色沒有證據（0x245E8、0x25308），改寫時可改成只寫用途或以資料證實。

## 套用

src/ 修改（只換常數名與加 enum，FD2.EXE 應逐 byte 不變）。行號是現在的行號；已移動時以引號中的原文定位。

**前置單位**：param_memmove（提供 anim.h 的 `MENU_LIST_SCROLL_WIDTH` 與 dialog.h 的 `PORTRAIT_DIALOG_TEXT_WIDTH`）、param_fd2_display_dialog_scene_6（提供 dialog.h 的 `DIALOG_TEXT_BG_COLOR`）。兩個單位 commit 前，套用者回報 blocked。第 1～3 步與第 4 步中不用到這三個名稱的項目不依賴前置單位，但整份紀錄一起套用。

1. `src/include/save.h`：在 `/* ---- src/save/save.c ---- */` 那一行之前（與上一個宣告之間、與該行之間各留一個空行）加入：

```c
/* Chapter byte (slot record +0xA00) of an empty save slot. Without FD2.SAV
 * the save and load paths fill the whole save buffer with it, so every slot
 * reads as empty. */
enum save_slot_state {
    SAVE_SLOT_EMPTY = 0xFF
};
```

2. `src/include/field.h`：在 `/* ---- globals ---- */` 那一行之前（與上一個宣告之間、與該行之間各留一個空行）加入：

```c
/* Palette index fd2_chapter_22_end and fd2_chapter_27_end fill the whole
 * screen with just before fading the palette to black. */
enum chapter_end_flash {
    CHAPTER_END_FLASH_COLOR = 0xFF
};
```

3. `src/include/anim.h`：在 `/* ---- globals ---- */` 那一行之前（與上一個宣告之間、與該行之間各留一個空行；param_memmove 若已在同一行之前插入它的 enum，本段放在它們之後、`/* ---- globals ---- */` 之前）加入：

```c
/* Background of the town menu list scroll area: fd2_animate_scroll_up_in_shop_dialog
 * and fd2_animate_scroll_down_in_shop_dialog clear the rows they uncover to it. */
enum menu_list_scroll_color {
    MENU_LIST_SCROLL_BG_COLOR = 0x49  /* palette index */
};

/* Band fd2_animate_chapter_intro_dialog_wings paints into its backup of the
 * screen before drawing the wings over it: rows 0xA9..0xBC, columns 0xC9..0x130. */
enum chapter_intro_wing_band {
    CHAPTER_INTRO_WING_BAND_LEFT   = 0xC9,  /* first column */
    CHAPTER_INTRO_WING_BAND_TOP    = 0xA9,  /* first row */
    CHAPTER_INTRO_WING_BAND_WIDTH  = 0x68,  /* 104 bytes per row */
    CHAPTER_INTRO_WING_BAND_HEIGHT = 0x14,  /* 20 rows */
    CHAPTER_INTRO_WING_BAND_COLOR  = 0x4A   /* palette index */
};
```

4. memset 引數的字面值改成常數（每處只改所列的引數，同一行的其他數字不動）：
   - `src/save/save.c`：第 303 行與第 400 行 `memset(pBuf, 0xff, SAVE_FILE_SIZE);` → `memset(pBuf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);`（應恰好 2 處）。第 413 行的 `!= 0xff` 不改。
   - `src/life/main.c`：第 240 行 `memset(pBuf, 0xFF, SAVE_FILE_SIZE);` → `memset(pBuf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);`。第 269 行的 `== 0xFF` 不改。
   - `src/field/chend2.c`：第 326 行與第 775 行 `memset((void *)SCREEN_BASE, 0xFF, SCREEN_SIZE);` → `memset((void *)SCREEN_BASE, CHAPTER_END_FLASH_COLOR, SCREEN_SIZE);`（應恰好 2 處，縮排照原行）。第 287、704 行註解中的 `0xFF` 不改。
   - `src/anim/aniui.c`：
     - 第 357 行 `        memset((void *)((int32)dst + (row + 0xA9) * 0x140 + 0xC9), 0x4A, 0x68);` 改成兩行：
       ```
               memset((void *)((int32)dst + (row + 0xA9) * 0x140 + 0xC9),
                      CHAPTER_INTRO_WING_BAND_COLOR, CHAPTER_INTRO_WING_BAND_WIDTH);
       ```
       （第一行縮排 8 格，續行縮排 15 格，對齊 `memset(` 的第一個引數；`0xA9`、`0xC9` 不改。）
     - 第 423 行 `            memset((void *)(row * 0x140 + 0xAEC4A), 0x49, 0x11C);` → `            memset((void *)(row * 0x140 + 0xAEC4A),` 加續行 `                   MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);`（續行縮排 19 格）。
     - 第 433 行 `        memset((void *)(row * 0x140 + 0xAE9CA), 0x49, 0x11C);` → `        memset((void *)(row * 0x140 + 0xAE9CA),` 加續行 `               MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);`（續行縮排 15 格）。
     - 第 480 行 `            memset((void *)(row * 0x140 + 0xA8FCA), 0x49, 0x11C);` → `            memset((void *)(row * 0x140 + 0xA8FCA),` 加續行 `                   MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);`（續行縮排 19 格）。
     - 第 490 行 `        memset((void *)(row * 0x140 + 0xA8FCA), 0x49, 0x11C);` → `        memset((void *)(row * 0x140 + 0xA8FCA),` 加續行 `               MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);`（續行縮排 15 格）。
     - 同檔的 memmove（第 420、430、477、487 行的 `0x11C);`）由 param_memmove 改，本單位不動；函式標頭註解不改。
   - `src/dialog/dialog.c`：第 748 行 `            memset((void *)(fb_offset + 0x5a00), 0x4a, 0xd0);` → `            memset((void *)(fb_offset + 0x5a00),` 加續行 `                   DIALOG_TEXT_BG_COLOR, PORTRAIT_DIALOG_TEXT_WIDTH);`（續行縮排 19 格）；第 754 行 `        memset((void *)(fb_offset + 0x5a00), 0x4a, 0xd0);` → `        memset((void *)(fb_offset + 0x5a00),` 加續行 `               DIALOG_TEXT_BG_COLOR, PORTRAIT_DIALOG_TEXT_WIDTH);`（續行縮排 15 格）。第 746、752 行 memmove 的 `0xd0);` 由 param_memmove 改，本單位不動。
   - `src/anim/aniend.c`：第 120 行 `memset(panel_buf, 0, 0x396C0);` → `memset(panel_buf, 0, 5 * 0x93 * SCREEN_PITCH);`；第 786 行 `memset(workspace, 0, 0x36B00);` → `memset(workspace, 0, SCREEN_PITCH * 700);`。第 119、785 行的 `malloc(...)` 由 param_malloc 改，本單位不動。
   - `src/ui_menu/promote.c` 第 759 行 `memset(selection_state, 0, 0x1e);`、`src/battle/btl_init.c` 第 21-22 行的 `0x20` 不改（前者保留字面，後者屬 object2_00053a81）。
5. tests/ 沒有用到上述字面值的名稱，不需要改名。套用前以 `grep -rn "save_slot_state\|SAVE_SLOT_EMPTY\|chapter_end_flash\|CHAPTER_END_FLASH_\|menu_list_scroll_color\|MENU_LIST_SCROLL_BG_\|chapter_intro_wing_band\|CHAPTER_INTRO_WING_BAND_" src tests` 確認新名稱沒有撞名（應無結果）。
6. FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:memset#1 | 0xff | 5 | SAVE_SLOT_EMPTY | 00025ff9-00026004, 0002602c-00026048, 00026064, 0002609d, 00030073-0003007e, 00030254-0003025f, 000302ad-000302b9 | 沒有 FD2.SAV 時把存檔緩衝區填滿，使每個 slot 的章節 byte 都是空 slot 標記；0x245E8、0x25308 兩筆另見個別決定 |
| param:memset#1 | 0x49 | 4 | MENU_LIST_SCROLL_BG_COLOR | 0002e1d9-0002e1f0, 0002e244-0002e25b, 0002e2a9-0002e2c0, 0002e319-0002e330 | 清單捲動區搬移後空出的列清成的底色 |
| param:memset#2 | 0x11c | 4 | MENU_LIST_SCROLL_WIDTH | 0002e1d9-0002e1f0, 0002e244-0002e25b, 0002e2a9-0002e2c0, 0002e319-0002e330, 0002e1ab, 0002e216, 0002e27c, 0002e2ec | 清單捲動區的寬度（與同函式 memmove 同寬） |
| param:memset#1 | 0x4a | 3 | DIALOG_TEXT_BG_COLOR | 00016e9b-00016ea9, 00016ef1-00016eff, 0001645f, 0004ea70 | 肖像對話文字區露出的一列清成字形底色；0x2D6B2 另見個別決定 |
| param:memset#2 | 0xd0 | 2 | PORTRAIT_DIALOG_TEXT_WIDTH | 00016e9b-00016ea9, 00016ef1-00016eff, 00016e69, 00016ebf | 肖像對話文字區的寬度（與同函式 memmove 同寬） |
| param:memset#2 | 0x1e | 1 | 0x1e | 000318c7-000318cf, 00031a54, 00031a93-00031ac4, 000320e4-000320f7, 0003213b-00032149 | 選取狀態陣列的清除長度，不等於陣列大小或使用範圍，保留字面 |
| param:memset#2 | 0x20 | 1 | - | 00020607-00020611 | → object2_00053a81：格事件旗標緩衝區的長度，該單位已認領為 TILE_EVENT_FLAGS_SIZE |
| param:memset#2 | 0x68 | 1 | CHAPTER_INTRO_WING_BAND_WIDTH | 0002d6b0-0002d6ce, 0002d6d7 | 章節開場選單翅膀底下色帶的寬度 |
| param:memset#2 | 0x36b00 | 1 | SCREEN_PITCH * 700 | 0002c449-0002c461, 0002c4a6, 0002c4c7 | 結局捲動文字工作區的大小，與同函式 malloc 同一塊 |
| param:memset#2 | 0x396c0 | 1 | ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH | 0001f9fc-0001fa12, 0001fa39, 0001fa3f, 0001fa52 | 標題捲動面板的大小，與同函式 malloc 同一塊 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000245e8:0 | CHAPTER_END_FLASH_COLOR | 第 22 章結尾把整個畫面填成的色盤索引，之後淡出色盤（0x245E3-0x245FA） |
| I:00025308:0 | CHAPTER_END_FLASH_COLOR | 第 27 章結尾把整個畫面填成的色盤索引，之後淡出色盤（0x25303-0x2531A） |
| I:0002d6b2:0 | CHAPTER_INTRO_WING_BAND_COLOR | 章節開場選單翅膀底下色帶的色盤索引（0x2D6B0-0x2D6CE），不是字形底色 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00016e9b:0 | PORTRAIT_DIALOG_TEXT_WIDTH | 肖像對話文字區的寬度（與同函式 memmove 同寬） |
| I:00016ea0:0 | DIALOG_TEXT_BG_COLOR | 肖像對話文字區露出的一列清成字形底色；0x2D6B2 另見個別決定 |
| I:00016ef1:0 | PORTRAIT_DIALOG_TEXT_WIDTH | 肖像對話文字區的寬度（與同函式 memmove 同寬） |
| I:00016ef6:0 | DIALOG_TEXT_BG_COLOR | 肖像對話文字區露出的一列清成字形底色；0x2D6B2 另見個別決定 |
| I:0001fa0b:0 | ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH | 標題捲動面板的大小，與同函式 malloc 同一塊 |
| I:000245e8:0 | CHAPTER_END_FLASH_COLOR | 第 22 章結尾把整個畫面填成的色盤索引，之後淡出色盤（0x245E3-0x245FA） |
| I:00025308:0 | CHAPTER_END_FLASH_COLOR | 第 27 章結尾把整個畫面填成的色盤索引，之後淡出色盤（0x25303-0x2531A） |
| I:00025ffe:0 | SAVE_SLOT_EMPTY | 沒有 FD2.SAV 時把存檔緩衝區填滿，使每個 slot 的章節 byte 都是空 slot 標記；0x245E8、0x25308 兩筆另見個別決定 |
| I:0002c45a:0 | SCREEN_PITCH * 700 | 結局捲動文字工作區的大小，與同函式 malloc 同一塊 |
| I:0002d6b0:0 | CHAPTER_INTRO_WING_BAND_WIDTH | 章節開場選單翅膀底下色帶的寬度 |
| I:0002d6b2:0 | CHAPTER_INTRO_WING_BAND_COLOR | 章節開場選單翅膀底下色帶的色盤索引（0x2D6B0-0x2D6CE），不是字形底色 |
| I:0002e1d9:0 | MENU_LIST_SCROLL_WIDTH | 清單捲動區的寬度（與同函式 memmove 同寬） |
| I:0002e1de:0 | MENU_LIST_SCROLL_BG_COLOR | 清單捲動區搬移後空出的列清成的底色 |
| I:0002e244:0 | MENU_LIST_SCROLL_WIDTH | 清單捲動區的寬度（與同函式 memmove 同寬） |
| I:0002e249:0 | MENU_LIST_SCROLL_BG_COLOR | 清單捲動區搬移後空出的列清成的底色 |
| I:0002e2a9:0 | MENU_LIST_SCROLL_WIDTH | 清單捲動區的寬度（與同函式 memmove 同寬） |
| I:0002e2ae:0 | MENU_LIST_SCROLL_BG_COLOR | 清單捲動區搬移後空出的列清成的底色 |
| I:0002e319:0 | MENU_LIST_SCROLL_WIDTH | 清單捲動區的寬度（與同函式 memmove 同寬） |
| I:0002e31e:0 | MENU_LIST_SCROLL_BG_COLOR | 清單捲動區搬移後空出的列清成的底色 |
| I:00030078:0 | SAVE_SLOT_EMPTY | 沒有 FD2.SAV 時把存檔緩衝區填滿，使每個 slot 的章節 byte 都是空 slot 標記；0x245E8、0x25308 兩筆另見個別決定 |
| I:00030259:0 | SAVE_SLOT_EMPTY | 沒有 FD2.SAV 時把存檔緩衝區填滿，使每個 slot 的章節 byte 都是空 slot 標記；0x245E8、0x25308 兩筆另見個別決定 |
| I:000318c7:0 | 0x1e | 選取狀態陣列的清除長度，不等於陣列大小或使用範圍，保留字面 |
