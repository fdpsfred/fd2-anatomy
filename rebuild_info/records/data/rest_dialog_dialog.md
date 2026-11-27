# rest_dialog_dialog
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/dialog/dialog.c` 各函式中沒有其他單位列為候選的 54 筆必要紀錄（49 筆立即數、5 筆 `LEA` 位移），分屬八個函式：對話 VM `fd2_display_dialog_scene` 的控制碼、行數與文字起點，肖像對話框文字上捲，游標周圍備份區的列數，對話框列帶的動畫，是非提示框的眨眼與回傳值，以及章節對話框的滑出動畫。本單位沒有全域、沒有 Ghidra 項目。另外依其他單位交來的事項，在同檔 `fd2_play_dialog_open_animation` 與 `fd2_animate_dialog_page_advance_collapse` 中認領 9 筆第 1 階段歸為 plain_value 的同義數值（見第 1、5、6 項），並認領 rest_battle_btl_turn 退回的 I:0001aac7:1（`src/battle/btl_turn.c` 中對本單位函式回傳值的比較，見第 10 項）。

**1. 對話 VM 的控制碼（新增 `enum dialog_opcode`，`src/include/dialog.h`）。** `fd2_display_dialog_scene`（0x15F84）每次以 0x1630D `MOVSX EAX,word ptr [ESI]` 讀一個 int16，依序比較：0x16310 `CMP EAX,-0x1` 跳到 0x164AC 收框（有說話者框時 0x164B3-0x164D7）並回傳；0x16319 `-0x2` 推進一行不等鍵（0x1634A-0x16360）；0x15FC4 `-0x3` 推進一行後重畫肖像、0x16034 呼叫 fd2_wait_for_input_dialog_with_blink(1) 等鍵；0x16050 `-0x4` 以 0x53AD9 的頁號、0x16086 `-0x5` 以 0x53ADD 的頁號在 `data_fd2_all_game_text_ptr`（0x1606D）中遞迴輸出一頁（0x16073）；0x160A5 `-0x6` 以 sprintf `"%d"`（0x160B4、0x160BE）輸出 0x53AE1 的數值；0x16140 `-0x11` 與 0x1622A `-0x12` 讀 int16 運算元（0x1617E、0x16268 `MOVZX EBP,word ptr [ESI+0x2]`）交給 fd2_find_char_by_id_or_template（0x16183、0x1626D），以找到的單位紀錄 +0x07（`form_id`，0x161AD、0x16292）當 DATO.DAT 肖像，分別開上方框（0x16174 `MOV [0x53C67],0x728`，0x16200 正向貼圖）與下方框（0x1625E `0x9017`，0x162E5 鏡射貼圖 0x4E8E1）；0x16367 `-0x13` 與 0x163E3 `-0x14` 的運算元是戰場角色陣列的索引（0x163A1-0x163B5 索引 × 0x50 加 [0x53A45]），同樣分上方框（0x16397）與下方框（0x16413）。其餘值都當字形編號（0x1645F-0x16477）。KB `resource_info/fdtxt.md` 已有這十個碼的名稱（END、LINE_ADVANCE、PAGE_BREAK、SUB_DIALOG_A／B、NUMBER、PORTRAIT_*），本設計依實際語意命名：

```c
enum dialog_opcode {
    DIALOG_OP_END                        = -1,
    DIALOG_OP_LINE_ADVANCE               = -2,
    DIALOG_OP_PAGE_BREAK                 = -3,
    DIALOG_OP_EMBED_LAST_ACTION_TEXT     = -4,
    DIALOG_OP_EMBED_DROP_SWAP_TEXT       = -5,
    DIALOG_OP_EMBED_NUMBER               = -6,
    DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID     = -0x11,
    DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID  = -0x12,
    DIALOG_OP_SPEAKER_TOP_BY_SLOT        = -0x13,
    DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT     = -0x14
};
```

   - 「TOP／BOTTOM」沿用 dialog.h 既有的 `DIALOG_PORTRAIT_POS_TOP`／`DIALOG_PORTRAIT_POS_BOTTOM` 與 `DIALOG_FRAME_TOP_ROW`／`DIALOG_FRAME_BOTTOM_ROW`（上方框與下方框），不用 KB 的 LEFT／RIGHT。
   - 「BY_CHAR_ID」：運算元是 fd2_find_char_by_id_or_template 比對的 `char_id`（0x12C91 `MOVZX EAX,byte ptr [EBX+0x8]`、0x12C95 `CMP EAX,EDI`），不是肖像編號；肖像是找到的單位的 `form_id`。唯一的例外見第 8 項的 0x27。
   - opcode 流的元素是 int16：游標前進一個碼寫 `sizeof(int16)`（0x1600D、0x16362 `ADD ESI,0x2`，0x16049 `LEA EDX,[ESI+0x2]`），四個說話者碼加一個運算元前進 `2 * sizeof(int16)`（0x1630A `ADD ESI,0x4`，第 1 階段歸 plain_value，本單位一併認領，讓同一個函式的游標前進寫法一致）。

**2. 「沒有角色」哨兵（沿用 `enum char_idx_sentinel` 的 `CHAR_IDX_NONE`，`src/include/battle.h`）。** 0x1618B 與 0x16275 `CMP EAX,-0x1`／JZ 比較的是 fd2_find_char_by_id_or_template 的回傳值，該函式找不到時 0x12CE1 `MOV EAX,0xffffffff`、找到時 0x12CAC 回傳槽索引。rest_battle_btl_ai（未 commit、未審核）把這個值定為 `CHAR_IDX_NONE`，並交給本單位沿用；本紀錄寫出逐字相同的整段與相同的錨點（套用第 1 步），兩邊都不以對方為前置條件。

**3. 肖像對話框的文字區（沿用與擴充 `enum portrait_dialog_text_geometry`）。**
   - 行數 3（0x15FE5、0x1633A `CMP dword ptr [ESP+0x1c],0x3`）：行數到 3 時先上捲一行（0x15FEC、0x16341 CALL 0x16E24）再減 1。dialog.h 已有 `PORTRAIT_DIALOG_TEXT_LAST_LINE = 3`（四行中最下面一行的索引），意義相同，沿用。
   - 文字起點：上方框 0xA0B4F（0x16218、0x16220、0x16E59）是畫面第 9 列第 15 欄，下方框 0xA951F（0x162FD、0x16305、0x16E60）是第 119 列第 95 欄。依已審核通過的 param_fd2_display_dialog_scene_2 的寫法寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9)` 與 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`（9 × 0x140 + 15 = 0xB4F，119 × 0x140 + 95 = 0x951F）。
   - 上捲的列數 0x48：fd2_scroll_portrait_dialog_text_up_one_line 的兩個列迴圈（0x16E96、0x16EEC `CMP EBX,0x48`／JL）各搬 0x48 列（每列 0xD0 byte，0x16E69、0x16EBF），之後以 `DIALOG_TEXT_BG_COLOR` 填緊接其下的那一列（0x16EA2 `LEA EAX,[ESI+0x5A00]`、0x16EF8 `ADD ESI,0x5A00`，0x5A00 = 0x48 × 0x140，0x16EA9、0x16EFF CALL memset）。新增成員 `PORTRAIT_DIALOG_TEXT_SCROLL_ROWS = 0x48`，0x5A00 寫成 `PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH`（base_screen_dimensions 交給持有者以 `SCREEN_PITCH` 表示的同一個值）。它與 `DIALOG_AREA_BACKUP_HEIGHT`（游標周圍 3 × 3 格）同值不同義，分開。

**4. 數字字形（字面 `'0'`）。** 0x1610F `SUB EAX,0x30` 把 sprintf 輸出的數字字元換成字模表的字形編號，結果 0x16112 推成 fd2_blit_glyph_1bpp_with_outline 的第 2 個參數。KB（`resource_info/fdtxt.md`）記載數字字形是圖集索引 0～9；0x30 就是字元 '0'，寫成 C 的字元常數 `'0'`，不另取名。

**5. 對話框列帶（沿用 `DIALOG_BAND_HEIGHT`、`WIDE_PANEL_MARGIN`）。** fd2_animate_dialog_page_advance_collapse 與 fd2_text_dialog_typewriter_loop 每個畫格把合成緩衝區（[0x53C63]）的列帶搬回工作區：來源 [0x53C63] + 0x8C05（0x19872、0x19A67、0x19C6D），每列 0x136 byte（0x1985D、0x19A51、0x19C58），0x56 列（0x1989C、0x19A8F、0x19C95 `CMP ESI,0x56`／JL）；收尾迴圈（0x19913-0x1994C）從合成緩衝區 +5 +（列 + 0x70）× 0x140（0x19918-0x1992D）直接寫到畫面 0xA8C05 + 列 × 0x140（0x1993A），同樣 0x56 列（0x19949）。這塊就是 param_malloc 定義的對話框列帶：
   - 列數寫 `DIALOG_BAND_HEIGHT`（四筆）。
   - 0x8C05 寫 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`，與已審核通過的 object2_00053a81、params_anim_aniwalk 對 0x197A2、0x2E142 等處的寫法逐字相同（HEAD 的 0x19872 已是這個寫法）。0xA8C05 是同一點在畫面上，寫 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`。0x70 保留字面，與上述已審核的寫法一致。
   - 收尾迴圈來源的 +5（I:0001992a:1，0x1992A `ADD EAX,0x5`，第 1 階段 plain_value）是同一個起始欄，param_memmove 交給本單位，寫 `WIDE_PANEL_MARGIN`。列號 +0x70（D:00019918:1）是 plain_value，保留字面。

**6. 對話框面板的起始欄（`WIDE_PANEL_MARGIN`）。** 開框時 fd2_play_dialog_open_animation 讓游標處的精靈線性移到 x = 5（0x1661E `SUB EDX,0x5`、0x16629 IDIV），外框存檔的起點是 列 × 0x140 + 5（0x166FC `LEA ESI,[EAX+0x5]`，0x166FF、0x16745、0x1678B、0x167D1、0x16817 推成 fd2_save_screen_block_to_buffer 的位移；寬 0x136 = `WIDE_PANEL_WIDTH`），五個階段的外框都畫在第 5 欄（0x16722、0x16768、0x167AE、0x167F4、0x1683A `PUSH 0x5`，fd2_assemble_dialog_frame_layered 的 `col_offset`；最後一階段寬 0x13 格 × 16 + 6 = 0x136）。關框時 fd2_close_dialog_panels_then_slide_out_to_cursor 反過來從 x = 5 移回游標（0x16BD9 `MOV EDX,0x5`、0x16BDE SUB、0x16BEA IDIV；0x16BEC `MOV ECX,0x5`、0x16BF1 SUB，0x16C19 推成精靈的 x）。這些 5 都是寬面板（對話框列帶）的起始欄，寫 `WIDE_PANEL_MARGIN`。本單位的必要候選只有關框的兩筆（0x16BD9、0x16BEC）；開框的七筆（I:0001661e:1、D:000166fc:1、I:00016722:0、I:00016768:0、I:000167ae:0、I:000167f4:0、I:0001683a:0）第 1 階段歸為 plain_value、不是任何單位的候選，其中 0x166FC 由 param_malloc 與 params_gfx_blitspr 交給本單位，本單位在「個別決定」全部認領，讓開框與關框一致。

**7. 是非提示框的框數（擴充 `enum dialog_choice`，`src/include/ui_menu.h`）。** 兩個函式都以 MOVSD 從 0x51EE5／0x51EED 複製兩個框的精靈組號（0x197F8-0x197FE、0x19966-0x1996C），再對兩個框各畫一次（0x198CA、0x19ABD、0x19D05 `CMP ESI,0x2`／JL 或 JGE）；0x19D16 `CMP ESI,[0x53C57]` 把框索引與 `data_fd2_ui_menu_cursor_idx` 比較，選中的框加上閃爍相位。框索引就是 `enum dialog_choice` 的值（`DIALOG_CHOICE_YES` = 0 左框、`DIALOG_CHOICE_NO` = 1 右框），所以在該 enum 加 `DIALOG_CHOICE_COUNT = 2`。

**8. 說話者編號 0x27（保留字面）。** 0x161A2 `CMP EBP,0x27`／JZ：opcode −0x11 的運算元等於 0x27 時跳過 0x161A7-0x161AD（不讀說話者紀錄的 `form_id`），直接以 0x27 當 DATO.DAT 的肖像編號（0x161B1 PUSH EBP）。fd2_find_char_by_id_or_template 比對的是 +0x08 的 `char_id`（0x12C91、0x12CD1）；asm 只證明比較的對象是 `char_id`，至於有沒有單位的 `char_id` 會是 0x27，要看資料而不是 asm。推論（依據是 KB 的角色與敵人編號表：我方角色編號 0～0x1F，敵人單位的編號在另一段範圍，本單位沒有逐筆核對戰場資料）：沒有單位的 `char_id` 是 0x27，這個運算元找不到說話者（找不到時外框列號設 0，0x1619A），0x27 只當肖像編號使用。保留字面 0x27 的決定不依賴這個推論：不論找不找得到，0x161A2 的分支都讓 0x27 直接當肖像編號。0x27 在 `enum char_id` 的空間是蘭斯洛特（7）的轉職形態，但 KB（`assets/tables/class_promotion.md`）記載轉職資格排除蘭斯洛特，這個形態不會出現在任何單位上；DATO.DAT 第 0x27 張肖像畫的是誰，asm 沒有證據（推論：是不屬於任何單位、只在劇情對白出現的說話者）。說不出名字，保留字面 0x27，辨認工作交出（見「交出的事項」）。opcode −0x12 的路徑沒有這個例外（0x1628C 直接讀說話者紀錄）。

**9. 眨眼的倒數（新增 `enum portrait_eye_blink_timing`）。** fd2_text_dialog_typewriter_loop 名稱與函式標頭說的「打字機」並不存在：它在等鍵期間讓說話者肖像眨眼。進入時倒數 = fd2_advance_rng_state() % 0x1E + 2（0x1997C-0x1998D）；每一步（0x19BFB-0x19C00）先取舊值再遞減，舊值是 0 時畫肖像的第 3 幀（0x19C02-0x19C07 `ADD EAX,[EAX+0xc]`，偏移表第 3 項，即閉眼幀）並設閉眼旗標（0x19C46）；下一步看到旗標就畫第 0 幀（0x19B9A-0x19BA2 `MOVZX EDX,byte ptr [EAX]`），倒數重抽成 亂數 % 0x1E + 10（0x19BE0-0x19BF1）並清旗標。fd2_wait_for_input_dialog_with_blink（`src/input/input.c`）用同一個機制：0x16C99-0x16CAA 與 0x16D69-0x16D7A 都是 亂數 % 0x1E + 2，0x16D8B 畫第 3 幀、0x16D61 畫第 0 幀。fd2_wait_input_with_chapter_dialog_blink（`src/input/input.c`，0x2D85F）也是同一個機制：0x2D978-0x2D97D 取舊值遞減，舊值是 0 時 0x2D97F-0x2D981 `PUSH 0x3`／`CALL 0x16559` 畫閉眼幀並設旗標（0x2D989）；下一步看到旗標（0x2D94A-0x2D951）就 0x2D953-0x2D955 `PUSH 0x0`／`CALL 0x16559` 畫睜眼幀，0x2D95D-0x2D96E `CALL 0x4e893`／`MOV ESI,0x1e`／`IDIV`／`LEA EDI,[EDX+0x2]` 以 亂數 % 0x1E + 2 重抽並清旗標（0x2D971）。只有它的第一次倒數不同：進入時 0x2D88F `CALL 0x4e893`、0x2D896 `MOV ESI,0x32`、0x2D89E `IDIV ESI`、0x2D8A0 `LEA EDI,[EDX+0x8]`，倒數 = 亂數 % 0x32 + 8，存進的就是 0x2D978 遞減的同一個 EDI。這兩個值是同一個眨眼倒數的範圍與基數，只是章節對話第一次的那一個；本 enum 已為只用一次的 10（提示框睜眼後的基數）具名，為了一致也為它們加成員，不保留字面：

```c
enum portrait_eye_blink_timing {
    PORTRAIT_EYE_OPEN_RANDOM_STEPS      = 0x1E,
    PORTRAIT_EYE_OPEN_BASE_STEPS        = 2,
    PROMPT_EYE_REOPEN_BASE_STEPS        = 10,
    CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS = 0x32,
    CHAPTER_EYE_FIRST_OPEN_BASE_STEPS   = 8
};
```

   本單位的候選中沒有 0x2D896、0x2D8A0（那兩筆是 rest_input_input 的候選 I:0002d896:1、D:0002d8a0:1），本單位只定義成員，`src/input/input.c` 的改寫交給 rest_input_input（「## 交出的事項」）。

   dialog.h 既有的 `enum portrait_blink_timing`（`PORTRAIT_BLINK_*`）是說話時的嘴形動畫（fd2_portrait_blink_animation_step），與眨眼無關，新 enum 以 `EYE` 區分。

**10. 是非提示框的結果（新增 `enum dialog_prompt_result`）。** 按鍵比較後 0x19DA3 `MOV EAX,0x1`、0x19DC1 `MOV EAX,0xffffffff` 經 0x13FCC 的共用尾段回傳；確認鍵（0x19D83-0x19D97 的四個掃描碼）回傳 1，取消鍵（0x19DAD-0x19DB5）回傳 −1，左右鍵只改游標、不返回（0x19DD0、0x19DE8）。呼叫者 0x17053 `CMP EBX,0x1`、0x1AAC7 `CMP dword ptr [ESP],0x1`（fd2_process_battle_drop_entries，rest_battle_btl_turn 退回，本單位認領）、0x2F2AE `CMP dword ptr [ESP+0x50],-0x1` 以這兩個值分支，選中哪個框另看 `data_fd2_ui_menu_cursor_idx`（0x1705C、0x2F2B9）。命名 `DIALOG_PROMPT_CONFIRMED = 1`、`DIALOG_PROMPT_CANCELLED = -1`，原型的回傳值以 `/* enum dialog_prompt_result */` 註明。object2_00053a81 建議 chintro、promote、save 的選單結果碼與這兩個值用同一組 enum：那些函式另有 0（繼續）且回傳路徑不同（它寫 0x2D3F8；本函式的尾段是 0x13FCC），本單位只定義本函式的兩個值，那些單位要不要沿用由它們讀 asm 決定（見「交出的事項」）。

**11. 章節對話框的滑出（新增 `enum dialog_slide_out`；沿用 `DIALOG_FRAME_BOTTOM_ROW`）。** fd2_close_intro_dialog_with_slide_out 的畫格 EBX 從 1 起（0x2D326），0x2D339 `IMUL EAX,EBX,0xd`、0x2D33C `ADD EAX,0x70` 得面板頂列，0x2D33F 推成 fd2_slide_panel_down_step 的第 1 個參數（列號），0x2D349 `CMP EBX,0x6`／JL 共畫畫格 1～5（頂列 0x7D～0xB1）。0x70 是下方對話框的頂列，依已審核通過的 params_dialog_dialog 交來的事項寫 `DIALOG_FRAME_BOTTOM_ROW`。0xD 是每格下移的列數、6 是畫格的上界（不含）；fd2_close_status_screen_with_slide_out 與 fd2_dialog_open_speaker_portrait 的滑入（第 1 階段說明與 params_dialog_dialog 都指出 0x196E9、0x196F9、0x196B5 是同值）用同一套數字，所以具名：

```c
enum dialog_slide_out {
    DIALOG_SLIDE_ROWS_PER_FRAME = 0xD,
    DIALOG_SLIDE_OUT_FRAME_END  = 6
};
```

**12. 游標周圍備份區的列數（沿用 `DIALOG_AREA_BACKUP_HEIGHT`）。** fd2_backup_dialog_area_to_buffer 與 fd2_restore_dialog_area_from_buffer 的列迴圈（0x1763B、0x176AC `CMP EBX,0x48`／JL）各搬 0x48 列；每列 0x48 byte（0x17616、0x17687 `PUSH 0x48`），備份緩衝區的列距也是 0x48（0x17619-0x17620、0x17689-0x17691 列 × 9 × 8）。param_memmove 交來：列數寫 `DIALOG_AREA_BACKUP_HEIGHT`，列距寫 `DIALOG_AREA_BACKUP_WIDTH`（列距是由 `SHL`／`ADD` 組成、沒有立即數的 stride_part，只改 src/ 文字，不寫紀錄）。

**13. 保留字面的一筆。** fd2_text_dialog_typewriter_loop 的步進門檻 2（0x19B21 `SUB EAX,[0x53C17]`、0x19B27 `CMP EAX,0x2`／JGE、0x19B2C `TEST EAX,EAX`／JGE）：BIOS tick 差值在 0～1 時繼續輪詢。與 rest_gfx_palette 對色盤動畫 tick 門檻的處理相同，只出現在這一個比較、運算式本身已說明意義，保留字面。

## 型別、長度、邊界與依據

- `enum dialog_opcode`、`enum dialog_prompt_result`、`enum char_idx_sentinel` 有負值成員，9.5a 把它們的常數當有號 `int`。用法都是與 `int opcode`、`int found` 的相等比較（0x15FC4 等 `CMP EAX,imm`／JZ 或 JNZ）與 `return`（`int` 回傳），沒有號性問題，不轉型。
- 其餘常數所屬的 enum 沒有負值成員，用在有號運算的地方加 `(int)`／`(int32)` 轉型（`src_conventions.md`「enum 常數用在有號比較時要轉型」）：
  - 有號 JL 的列迴圈：0x1763B、0x176AC（`(int32)row < (int32)DIALOG_AREA_BACKUP_HEIGHT`），0x16E96（`(int32)row_iter < (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS`），0x16EEC（`iVar1 < (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS`），0x1989C、0x19949（`(int32)row < (int32)DIALOG_BAND_HEIGHT`），0x19A8F、0x19C95（`i < (int)DIALOG_BAND_HEIGHT`），0x198CA、0x19ABD、0x19D05（`i < (int)DIALOG_CHOICE_COUNT`），0x2D349（`(int)frame_iter < (int)DIALOG_SLIDE_OUT_FRAME_END`）。
  - 有號 IDIV：0x19988-0x1998B、0x19BEC-0x19BEF（`% (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS`），0x16BD9-0x16BEA 與 0x16BEC（`(int)WIDE_PANEL_MARGIN - (((int)WIDE_PANEL_MARGIN - (...)) * frame) / total_frames`）。0x1661E 的 `(int)(cursor_x_pixel - WIDE_PANEL_MARGIN)` 原本就先以 uint32 相減再轉型，不變。
- 不需要轉型的：加法與指定（`+ PORTRAIT_EYE_OPEN_BASE_STEPS`、`frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`、位址運算中的 `PIXEL_ADDR`、`WIDE_PANEL_MARGIN`、`PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH`）與 uint32 的相等比較（`line_count == PORTRAIT_DIALOG_TEXT_LAST_LINE`）。`sizeof(int16)` 是無號的 2，加到 uint32 的 `cur_op` 上與原本的 `+ 2` 相同。`'0'` 是 int 0x30。
- 儲存註明：只有 fd2_text_dialog_typewriter_loop 的回傳值註明 `/* enum dialog_prompt_result */`（`int`，4 byte，EAX）。新 enum 在 Ghidra 由腳本建立：`dialog_prompt_result` 取註明的 4 byte，其餘新 enum 取放得下的最小大小；擴充的 `portrait_dialog_text_geometry`（Ghidra 現為 1 byte）放得下 0x48，`dialog_choice`（1 byte）放得下 2，都不改大小。opcode、倒數、列數沒有儲存位置以這些 enum 取值（opcode 是 VM 的區域變數），不加註明。
- 邊界：控制碼只有上列十個，其餘負值不會出現（KB 統計 1016 頁）；函式不檢查。眨眼倒數 2～31 步（fd2_text_dialog_typewriter_loop 的第一次、fd2_wait_for_input_dialog_with_blink 的每一次、fd2_wait_input_with_chapter_dialog_blink 睜眼後的每一次）、10～39 步（提示框睜眼後）或 8～57 步（章節對話的第一次）。新成員 0x32 與 8 仍放得下 1 byte，Ghidra 由腳本建立的 enum 大小不受影響。滑出畫格 1～5，頂列 0x7D～0xB1，fd2_slide_panel_down_step 依 200 列裁切。
- 本單位沒有 src/ 全域、沒有 Ghidra 資料項目，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中指名本單位的事項逐項核對如下（rest_battle_btl_ai 未 commit，一併列出）：

1. object2_00053a49（0x19872、0x19A67、0x19C6D，0x8C05 寫 `PIXEL_ADDR(0, SCREEN_PITCH, 5, 112)`）：成立，值相同；依 params_anim_aniwalk 的建議與 object2_00053a81 已審核的寫法，第 5 欄寫 `WIDE_PANEL_MARGIN`、列寫 0x70（設計第 5 項）。依據：00019872, 00019a67, 00019c6d, 0001985d, 0001989c
2. params_anim_aniwalk（同上三處，寫 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`）：成立，照寫（設計第 5 項）。依據：00019872, 00019a67, 00019c6d
3. param_memmove（1）對話框列帶列數 0x56 寫 `DIALOG_BAND_HEIGHT`、0x8C05／0xA8C05 與 0x1992A 的 +5 用 `WIDE_PANEL_MARGIN`：成立（設計第 5 項，I:0001992a:1 在個別決定認領）。（2）備份區列數 0x48 寫 `DIALOG_AREA_BACKUP_HEIGHT`、列距 `row * 0x48` 寫 `DIALOG_AREA_BACKUP_WIDTH`：成立（設計第 12 項）。另發現該單位已審核的 I:00017687:0（fd2_restore_dialog_area_from_buffer 的 memmove 長度 0x48，寫法 `DIALOG_AREA_BACKUP_WIDTH`）在 HEAD 的 `src/dialog/dialog.c` 第 790 行仍是字面 `0x48`，本單位套用時一併改（套用第 6 步）。依據：0001989c, 00019949, 00019a8f, 00019c95, 0001992a, 0001993a, 0001763b, 000176ac, 00017619-00017620, 00017687, 00017689-00017691
4. param_malloc（0x166FC 的 `+ 5` 寫 `WIDE_PANEL_MARGIN`；寬、高由 params_gfx_blitspr 認領）：成立，D:000166fc:1 在個別決定認領；同函式的 x 終點 0x1661E 與外框起始欄 0x16722 等五筆一併認領（設計第 6 項）。依據：000166fc, 000166ff, 0001661e, 00016722, 0001683a
5. params_gfx_blitspr（0x166FC 的 `+ 5` 留給本單位）：同第 4 則。依據：000166fc
6. object2_00053a6d（0x1440 與 0x48，建議以寬高組成常數）：0x1440 已由 param_malloc 寫成 `DIALOG_AREA_BACKUP_SIZE`；本單位的兩筆列數寫 `DIALOG_AREA_BACKUP_HEIGHT`（設計第 12 項）。依據：000175cc, 0001763b, 000176ac
7. param_fd2_display_dialog_scene_2（0xA0B4F、0xA951F 寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`）：成立，六筆照寫（設計第 3 項）。依據：00016218, 00016220, 000162fd, 00016305, 00016e59, 00016e60
8. params_dialog_dialog（0x2D33C 的 0x70 寫 `DIALOG_FRAME_BOTTOM_ROW`）：成立（設計第 11 項）。依據：0002d339-0002d340
9. object2_00053a81（0x19DA3 的結果碼 1 與 −1、0 用同一組 enum）：部分成立。本函式只回傳 1 與 −1，定義成 `enum dialog_prompt_result`（設計第 10 項）；本函式的回傳經 0x13FCC 的共用尾段，不是該則說的 0x2D3F8，chintro、promote、save 的結果碼（含 0）由各單位讀 asm 決定是否沿用（交出的事項）。依據：00019da3, 00019dc1, 00017053, 0002f2ae
10. rest_battle_btl_ai（未 commit；opcode −0x11／−0x12 的兩個 −1 沿用 `CHAR_IDX_NONE`）：核對 0x16183-0x1618E、0x1626D-0x16278，比較的是 fd2_find_char_by_id_or_template 的回傳值，成立（設計第 2 項）。依據：0001618b, 00016275, 00012ce1
11. rest_battle_btl_turn（已審核通過；「交出的事項」與決定表把 I:0001aac7:1 退回本單位）：核對 0x1AABA `CALL 0x19953`（fd2_text_dialog_typewriter_loop）、0x1AABF `MOV dword ptr [ESP],EAX` 存回傳值、0x1AAC2 `CALL 0x197E5` 不動 [ESP]、0x1AAC7 `CMP dword ptr [ESP],0x1`／0x1AACB JNZ，比較的是本函式的確認結果，成立。本單位在「個別決定」認領，寫 `DIALOG_PROMPT_CONFIRMED`，套用第 10 步改 `src/battle/btl_turn.c` fd2_process_battle_drop_entries 的 `typewriter_result == 1`（設計第 10 項）。依據：0001aaba, 0001aabf, 0001aac7, 0001aacb, 00019da3
12. base_screen_dimensions（0x16EA2、0x16EF8 的 0x5A00 與 0x19A67、0x19872 的 0x8C05 由持有者以 `SCREEN_PITCH` 等表示）：成立，0x5A00 寫 `PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH`、0x8C05 寫 `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`。依據：00016ea2, 00016ef8, 00019a67
13. rest_input_input（未 commit；「## 交出的事項」第 3 項之（1），fd2_wait_input_with_chapter_dialog_blink 睜眼後的重抽沿用 `PORTRAIT_EYE_OPEN_RANDOM_STEPS`、`PORTRAIT_EYE_OPEN_BASE_STEPS`，請本單位把這個函式補進 enum 註解）：成立。本單位讀了 asm：0x2D953-0x2D955 `CALL 0x16559` 畫第 0 幀（睜眼），0x2D95D-0x2D96E `CALL 0x4e893`、`MOV ESI,0x1e`、`IDIV ESI`、`LEA EDI,[EDX+0x2]` 重抽倒數，0x2D978-0x2D97D 遞減，0x2D97F-0x2D981 `CALL 0x16559` 畫第 3 幀（閉眼），與 fd2_wait_for_input_dialog_with_blink 是同一個機制、同樣的值。「## 套用」第 3 步的 enum 註解與 `PORTRAIT_EYE_OPEN_BASE_STEPS` 的成員註解補上 fd2_wait_input_with_chapter_dialog_blink（設計第 9 項）。依據：0002d94a, 0002d953, 0002d955, 0002d95d, 0002d964, 0002d96c, 0002d96e, 0002d978, 0002d97d, 0002d981
14. rest_input_input（同上第 3 項之（2），第一次的倒數 `% 0x32 + 8` 要不要加成員由本單位決定）：加成員。0x2D88F `CALL 0x4e893`、0x2D896 `MOV ESI,0x32`、0x2D89B `SAR EDX,0x1f`、0x2D89E `IDIV ESI`、0x2D8A0 `LEA EDI,[EDX+0x8]`，結果存進 EDI，就是 0x2D978-0x2D97D 遞減、到 0 時畫閉眼幀的同一個倒數；是同一個眨眼的第一次倒數，只是範圍與基數不同。本 enum 已把只出現一次的 10 具名為 `PROMPT_EYE_REOPEN_BASE_STEPS`，同樣理由加 `CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS = 0x32`、`CHAPTER_EYE_FIRST_OPEN_BASE_STEPS = 8`（設計第 9 項），並在 enum 註解寫明第一次倒數的例外；`src/input/input.c` 第 162 行的改寫交給 rest_input_input（「## 交出的事項」）。依據：0002d88f, 0002d896, 0002d89e, 0002d8a0, 0002d978

## 重大翻案

- `src/dialog/dialog.c` 的 `fd2_display_dialog_scene` 標頭與分支註解、KB `program_info/dialog.md` 說控制碼 −0x11／−0x12 載入「敵方」、−0x13／−0x14 載入「友方」的肖像，這不對：前兩個是以角色編號（`char_id`）找出說話的單位、用它的形態當肖像，後兩個是直接取戰場角色陣列的第幾個單位，兩組都不分敵我。依據：00016183, 000161ad, 0001626d, 00016292, 000163a1-000163b5, 0001641d-00016433
- KB `resource_info/fdtxt.md` 說 −0x11／−0x12 的運算元是肖像編號，實際是角色編號；只有運算元 0x27（而且只在 −0x11）會直接當肖像編號用。依據：0001617e-00016188, 000161a2-000161b1, 00012c91
- `fd2_text_dialog_typewriter_loop` 的名稱與標頭說它逐字打出文字（「打字機」、字形間隔），實際上它只讓說話者肖像在等鍵時隨機眨眼：倒數到 0 時畫閉眼幀，下一步畫回睜眼幀並重抽倒數。依據：0001997c-0001998d, 00019b9a-00019ba2, 00019be0-00019bf1, 00019bfb-00019c07

## 交出的事項

下列各項中其他單位的位址，除了註明讀過 asm 的以外，都是依第 1 階段說明或其他紀錄列出，本單位沒有讀那些位置的 asm；寫法由各該單位讀 asm 後決定。

- 給第 36 張（逐函式改寫）：（1）`fd2_display_dialog_scene` 標頭第 41、42 行「load ENEMY／ALLY sprite」改成依角色編號／依戰場陣列索引（本單位只改分支後的單行註解，不動標頭）。依據 0x16183、0x163A1-0x163B5。（2）`fd2_text_dialog_typewriter_loop` 的標頭、區域變數 `glyph_src`、`char_phase`、`pace_counter` 的名稱依眨眼的實際行為改寫（閉眼旗標、眨眼倒數），函式名稱本身也是誤導（「typewriter」）。依據 0x19B91-0x19C46（本單位讀過）。（3）`fd2_backup_dialog_area_to_buffer`、`fd2_restore_dialog_area_from_buffer`、`fd2_scroll_portrait_dialog_text_up_one_line`、`fd2_close_intro_dialog_with_slide_out` 標頭中的 0x48、0x5A00、0xD、0x70 等數字可改用本單位的常數名。
- 給知識庫翻新：`program_info/dialog.md` 第 89、90 行（敵方／友方）與 `resource_info/fdtxt.md` 第 105～108 行（運算元是 portrait_id）依「重大翻案」前兩項改正。另外兩份文件把 0x728 稱為「左側槽」、0x9017 稱為「右側槽」；dialog.h 已審核的 `DIALOG_PORTRAIT_POS_TOP` 是第 5 列第 232 欄、`DIALOG_PORTRAIT_POS_BOTTOM` 是鏡射肖像最右欄的第 115 列第 87 欄，推論上方肖像在畫面右側、下方肖像在左側，與 KB 相反（本單位沒有讀貼圖函式 0x4E8AF／0x4E8E1 的 asm，pending verify）。
- 給編排者：DATO.DAT 第 0x27 張肖像是誰，需要看圖辨認（例如以 `tools/` 中既有的 DATO.DAT 解碼工具輸出那一張）；辨認出來後在 `enum char_id` 或另一個肖像編號 enum 取名，`src/dialog/dialog.c` 0x161A2 的 `portrait_target != 0x27` 改用該名稱（I:000161a2:1 目前寫成字面 0x27）。依據：000161a2-000161b1
- 給 `rest_input_input`：fd2_wait_for_input_dialog_with_blink 的眨眼倒數（本單位讀過 asm）：0x16CA0、0x16D70 `MOV EBP,0x1e` 請寫 `(int)PORTRAIT_EYE_OPEN_RANDOM_STEPS`，0x16CAA、0x16D7A `LEA EBP,[EDX+0x2]` 請寫 `PORTRAIT_EYE_OPEN_BASE_STEPS`（`src/input/input.c` 第 354、392 行的 `% 30) + 2`）；fd2_wait_input_with_chapter_dialog_blink 睜眼後的重抽（0x2D964 `MOV ESI,0x1e`、0x2D96E `LEA EDI,[EDX+0x2]`，第 196 行 `% 0x1E) + 2`）同樣寫這兩個名稱；同一函式第一次的倒數（0x2D896 `MOV ESI,0x32`、0x2D8A0 `LEA EDI,[EDX+0x8]`，第 162 行 `    blink_countdown = (int)(rng_val % 0x32) + 8;`，即該單位的 I:0002d896:1、D:0002d8a0:1）請改寫成 `    blink_countdown = (int)(rng_val % (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS) + CHAPTER_EYE_FIRST_OPEN_BASE_STEPS;`（本單位在 `enum portrait_eye_blink_timing` 新增的成員，有號 IDIV 0x2D89E，除數轉 `(int)` 與另外兩處一致）；0x16CB9／0x16CC2 的 0xA0B4F／0xA951F 可與本單位同樣寫 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9)`／`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`。
- 給 `rest_ui_menu_status`：fd2_close_status_screen_with_slide_out 的每格下移列數 0xD（0x196E9）與畫格上界 6（0x196F9）請沿用本單位的 `DIALOG_SLIDE_ROWS_PER_FRAME`、`DIALOG_SLIDE_OUT_FRAME_END`（`enum dialog_slide_out`）；起點列若同為 0x70 可寫 `DIALOG_FRAME_BOTTOM_ROW`。
- 給 `rest_rsrc_rsrc`：fd2_dialog_open_speaker_portrait 滑入動畫的每格列數 0xD（0x196B5 附近）請沿用 `DIALOG_SLIDE_ROWS_PER_FRAME`。
- 給 fd2_text_dialog_typewriter_loop 回傳值的比較者：0x17053 `CMP EBX,0x1`（本單位讀過）請寫 `DIALOG_PROMPT_CONFIRMED`，0x2F2AE `CMP dword ptr [ESP+0x50],-0x1`（本單位讀過）請寫 `DIALOG_PROMPT_CANCELLED`；其餘呼叫處（`src/field/chtrans.c` 第 427、507 行、`src/ui_menu/chintro.c` 第 333 行、`src/ui_menu/menu.c` 第 91、144 行、`src/ui_menu/menufld.c` 第 69、115、306、367、389 行、`src/ui_menu/promote.c` 第 599、965、1031 行、`src/ui_menu/shop.c` 第 349、414、570 行）與 1、−1 的比較同樣適用，所屬單位由編排者對照。
- 給 `rest_ui_menu_chintro`、`rest_ui_menu_promote`、`rest_save_save`：object2_00053a81 交來的選單結果碼（0x2E8B1、0x31367、0x30DA5、0x30711）若與本單位的 1（確認）、−1（取消）同義，可沿用 `enum dialog_prompt_result`；0（繼續）不在本 enum 中，要加成員請在該單位的紀錄寫出並以本單位的定義為準。
- 給 `param_memmove`：本單位套用第 6 步把 `src/dialog/dialog.c` 第 790 行的 `0x48);` 改成 `DIALOG_AREA_BACKUP_WIDTH);`，即該單位已審核的 I:00017687:0 的寫法（HEAD 漏套）；該單位不必另做。
- 給 `params_dialog_dialog`（或 `fd2_play_dialog_open_animation` 的逐函式改寫）：本單位在「個別決定」認領了 fd2_assemble_dialog_frame_layered 第 3 個參數 `col_offset` 的五筆 5（I:00016722:0 等），寫成 `WIDE_PANEL_MARGIN`；`fd2_dialog_open_speaker_portrait`（0x195E1 附近）、`fd2_play_final_chapter_30_ending`、`fd2_render_status_screen_static_layout` 傳的 `col_offset` 若也是寬面板的第 5 欄，可同樣寫（本單位沒有讀那些位置）。

## 套用

src/ 的修改只新增 enum 與成員、把字面值換成同值的常數或運算式（加轉型），並改四行分支註解；FD2.EXE 預期逐 byte 不變，以關卡判定。前置單位：無。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到（或處數與這裡寫的不同）就停下回報 blocked。函式標頭註解不動。

1. （共用定義，與 rest_battle_btl_ai 相同）`src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

   ```c
   /* Character slot index that names no unit: fd2_find_char_by_id_or_template
    * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
   enum char_idx_sentinel {
       CHAR_IDX_NONE = -1
   };
   ```

2. `src/include/ui_menu.h`：把 `    DIALOG_CHOICE_NO  = 1  /* right box */` 這一行換成下面兩行：

   ```c
       DIALOG_CHOICE_NO  = 1, /* right box */
       DIALOG_CHOICE_COUNT = 2 /* boxes of the prompt, drawn in this order */
   ```

3. `src/include/dialog.h`：
   - 把 `    PORTRAIT_DIALOG_TEXT_LAST_LINE = 3      /* index of the bottom one of the four text lines (0-3), DIALOG_LINE_HEIGHT rows apart */` 這一行換成下面兩行：

   ```c
       PORTRAIT_DIALOG_TEXT_LAST_LINE   = 3,     /* index of the bottom one of the four text lines (0-3), DIALOG_LINE_HEIGHT rows apart */
       PORTRAIT_DIALOG_TEXT_SCROLL_ROWS = 0x48   /* rows moved up per scroll pass; the row below them is then refilled with DIALOG_TEXT_BG_COLOR */
   ```

   - 在 `/* ---- globals ---- */` 這一行之前插入下面這一段（段前段後各留一個空行）：

   ```c
   /* Control codes of the int16 opcode stream (an FDTXT.DAT page) that
    * fd2_display_dialog_scene interprets; every other, non-negative value is a
    * glyph of data_fd2_chinese_font_sheet. A code is one int16; the four
    * speaker codes are followed by one uint16 operand. */
   enum dialog_opcode {
       DIALOG_OP_END                       = -1,     /* close the open speaker box and return */
       DIALOG_OP_LINE_ADVANCE              = -2,     /* next line, no key wait */
       DIALOG_OP_PAGE_BREAK                = -3,     /* next line, then wait for a key */
       DIALOG_OP_EMBED_LAST_ACTION_TEXT    = -4,     /* draw page data_fd2_dialog_last_action_text_id_param of data_fd2_all_game_text_ptr here */
       DIALOG_OP_EMBED_DROP_SWAP_TEXT      = -5,     /* draw page data_fd2_dialog_drop_swap_text_id_param of data_fd2_all_game_text_ptr here */
       DIALOG_OP_EMBED_NUMBER              = -6,     /* draw data_fd2_dialog_last_action_value_param in decimal */
       DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID    = -0x11,  /* open the top box; operand: char_id of the speaker (fd2_find_char_by_id_or_template), portrait = its form_id */
       DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID = -0x12,  /* open the bottom box, portrait mirrored; operand as above */
       DIALOG_OP_SPEAKER_TOP_BY_SLOT       = -0x13,  /* open the top box; operand: index into data_fd2_battle_runtime_char_array_ptr */
       DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT    = -0x14   /* open the bottom box, portrait mirrored; operand as above */
   };

   /* Eye blink of the speaker portrait while a dialog waits for a key
    * (fd2_wait_for_input_dialog_with_blink, fd2_wait_input_with_chapter_dialog_blink,
    * fd2_text_dialog_typewriter_loop): the eyes stay open for a countdown of
    * base + fd2_advance_rng_state() % PORTRAIT_EYE_OPEN_RANDOM_STEPS steps, then
    * the eyes-closed frame (frame 3) is shown for one step. The one exception is
    * the first countdown of fd2_wait_input_with_chapter_dialog_blink, which is
    * CHAPTER_EYE_FIRST_OPEN_BASE_STEPS +
    * fd2_advance_rng_state() % CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS. */
   enum portrait_eye_blink_timing {
       PORTRAIT_EYE_OPEN_RANDOM_STEPS      = 0x1E,  /* random part of the countdown: 0..29 steps */
       PORTRAIT_EYE_OPEN_BASE_STEPS        = 2,     /* base of every countdown of fd2_wait_for_input_dialog_with_blink, of each one after a blink of fd2_wait_input_with_chapter_dialog_blink and of the first one of fd2_text_dialog_typewriter_loop */
       PROMPT_EYE_REOPEN_BASE_STEPS        = 10,    /* base of the countdown after each blink of fd2_text_dialog_typewriter_loop */
       CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS = 0x32,  /* random part of the first countdown of fd2_wait_input_with_chapter_dialog_blink: 0..49 steps */
       CHAPTER_EYE_FIRST_OPEN_BASE_STEPS   = 8      /* base of the first countdown of fd2_wait_input_with_chapter_dialog_blink */
   };

   /* Result of fd2_text_dialog_typewriter_loop: how the yes/no prompt was left.
    * The chosen box (enum dialog_choice) is in data_fd2_ui_menu_cursor_idx. */
   enum dialog_prompt_result {
       DIALOG_PROMPT_CANCELLED = -1,  /* a cancel key */
       DIALOG_PROMPT_CONFIRMED = 1    /* a confirm key */
   };

   /* Slide of the dialog band down off the screen
    * (fd2_close_intro_dialog_with_slide_out): frame f = 1 ..
    * DIALOG_SLIDE_OUT_FRAME_END - 1 draws the band with its top row at
    * DIALOG_FRAME_BOTTOM_ROW + f * DIALOG_SLIDE_ROWS_PER_FRAME. */
   enum dialog_slide_out {
       DIALOG_SLIDE_ROWS_PER_FRAME = 0xD,  /* 13 rows further down each frame */
       DIALOG_SLIDE_OUT_FRAME_END  = 6     /* frames 1..5 */
   };
   ```

   - 第 234 行 `int fd2_text_dialog_typewriter_loop(void);` 改成 `int /* enum dialog_prompt_result */ fd2_text_dialog_typewriter_loop(void);`。

4. `src/dialog/dialog.c` fd2_display_dialog_scene（只改下列程式碼行與分支後的單行註解）：
   - 第 92 行 `        if (opcode == -1) {                         /* END */` → `        if (opcode == DIALOG_OP_END) {`（0x16310）。
   - 第 103 行 `        if (opcode == -2) {                         /* LINE ADVANCE (silent) */` → `        if (opcode == DIALOG_OP_LINE_ADVANCE) {`（0x16319）。
   - 第 106、119 行（兩行原文相同）`                (line_count == 3)) {` → `                (line_count == PORTRAIT_DIALOG_TEXT_LAST_LINE)) {`（0x1633A、0x15FE5）。
   - 第 112、125、166 行（三行原文相同）`            cur_op += 2;` → `            cur_op += sizeof(int16);`（0x16362、0x1600D、0x16362）。
   - 第 116 行 `        if (opcode == -3) {                         /* PAGE BREAK (wait + clear) */` → `        if (opcode == DIALOG_OP_PAGE_BREAK) {`（0x15FC4）。
   - 第 135 行 `        next_op = cur_op + 2;` → `        next_op = cur_op + sizeof(int16);`（0x16049）。
   - 第 137 行 `        if ((opcode == -4) || (opcode == -5)) {     /* recursive sub-dialog */` → `        if ((opcode == DIALOG_OP_EMBED_LAST_ACTION_TEXT) || (opcode == DIALOG_OP_EMBED_DROP_SWAP_TEXT)) {`（0x16050、0x16086）。
   - 第 138 行 `            sub_idx = (opcode == -4)` → `            sub_idx = (opcode == DIALOG_OP_EMBED_LAST_ACTION_TEXT)`（同上）。
   - 第 149 行 `        if (opcode == -6) {                         /* literal number */` → `        if (opcode == DIALOG_OP_EMBED_NUMBER) {`（0x160A5）。
   - 第 154 行 `                                                 (uint32)((uint8)digit_buf[i] - 0x30),` → `                                                 (uint32)((uint8)digit_buf[i] - '0'),`（0x1610F）。
   - 第 170 行 `        if (opcode == -0x11) {                       /* ENEMY sprite slot1 */` → `        if (opcode == DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID) {`（0x16140）。
   - 第 180 行 `            portrait_flip = (found == -1) ? 0 : DIALOG_FRAME_TOP_ROW;` → `            portrait_flip = (found == CHAR_IDX_NONE) ? 0 : DIALOG_FRAME_TOP_ROW;`（0x1618B）。
   - 第 199、265 行（原文相同）`            render_base = 0xa0b4f;` → `            render_base = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);`；第 200、266 行 `            render_pos  = 0xa0b4f;` → `            render_pos  = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);`（0x16218、0x16220）。
   - 第 203、236、269、301 行（四行原文相同）`            cur_op += 4;` → `            cur_op += 2 * sizeof(int16);`（0x1630A）。
   - 第 207 行 `        if (opcode == -0x12) {                       /* ENEMY sprite slot2 */` → `        if (opcode == DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID) {`（0x1622A）。
   - 第 217 行 `            portrait_flip = (found == -1) ? 0 : DIALOG_FRAME_BOTTOM_ROW;` → `            portrait_flip = (found == CHAR_IDX_NONE) ? 0 : DIALOG_FRAME_BOTTOM_ROW;`（0x16275）。
   - 第 232、297 行（原文相同）`            render_base = 0xa951f;` → `            render_base = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);`；第 233、298 行 `            render_pos  = 0xa951f;` → `            render_pos  = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);`（0x162FD、0x16305）。
   - 第 240 行 `        if (opcode == -0x13) {                       /* ALLY sprite slot1 */` → `        if (opcode == DIALOG_OP_SPEAKER_TOP_BY_SLOT) {`（0x16367）。
   - 第 273 行 `        if (opcode == -0x14) {                       /* ALLY sprite slot2 */` → `        if (opcode == DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT) {`（0x163E3）。
   - 第 181 行 `            if (portrait_target != 0x27) {` 不動。

5. `src/dialog/dialog.c` fd2_play_dialog_open_animation 與 fd2_close_dialog_panels_then_slide_out_to_cursor：
   - 第 409 行 `                           ((int)(cursor_x_pixel - 5) * step) / total_steps;` → `                           ((int)(cursor_x_pixel - WIDE_PANEL_MARGIN) * step) / total_steps;`（0x1661E）。
   - 第 430 行 `    width = dst_origin * 0x140 + 5;` → `    width = dst_origin * 0x140 + WIDE_PANEL_MARGIN;`（0x166FC；`0x140` 不動）。
   - 第 435、441、447、453、459 行的 `fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, 5, dst_origin,` 中的 `5` → `WIDE_PANEL_MARGIN`（五行，其餘引數不動；0x16722、0x16768、0x167AE、0x167F4、0x1683A）。
   - 第 526 行 `                interp_y = 5 - ((5 - (src_x_px + BATTLE_VIEW_SCREEN_X)) * frame) / total_frames;` → `                interp_y = (int)WIDE_PANEL_MARGIN - (((int)WIDE_PANEL_MARGIN - (src_x_px + BATTLE_VIEW_SCREEN_X)) * frame) / total_frames;`（0x16BEC、0x16BD9）。

6. `src/dialog/dialog.c` fd2_backup_dialog_area_to_buffer、fd2_scroll_portrait_dialog_text_up_one_line、fd2_restore_dialog_area_from_buffer：
   - 第 708、787 行（原文相同）`    for (row = 0; (int32)row < 0x48; row++) {` → `    for (row = 0; (int32)row < (int32)DIALOG_AREA_BACKUP_HEIGHT; row++) {`（0x1763B、0x176AC）。
   - 第 709 行 `        memmove((void *)(row * 0x48 + (uint32)data_fd2_dialog_area_backup_buffer),` → `        memmove((void *)(row * DIALOG_AREA_BACKUP_WIDTH + (uint32)data_fd2_dialog_area_backup_buffer),`；第 789 行 `                (void *)(row * 0x48 + (uint32)data_fd2_dialog_area_backup_buffer),` → `                (void *)(row * DIALOG_AREA_BACKUP_WIDTH + (uint32)data_fd2_dialog_area_backup_buffer),`（列距，0x17619-0x17620、0x17689-0x17691）。
   - 第 790 行 `                0x48);` → `                DIALOG_AREA_BACKUP_WIDTH);`（param_memmove 已審核的 I:00017687:0）。
   - 第 739 行 `            fb_offset = 0xa0b4f;` → `            fb_offset = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);`（0x16E59）；第 742 行 `            fb_offset = 0xa951f;` → `            fb_offset = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);`（0x16E60）。
   - 第 745 行 `            for (row_iter = 0; (int32)row_iter < 0x48; row_iter = row_iter + 1) {` → `            for (row_iter = 0; (int32)row_iter < (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS; row_iter = row_iter + 1) {`（0x16E96）。
   - 第 749 行 `            memset((void *)(fb_offset + 0x5a00),` 與第 756 行 `        memset((void *)(fb_offset + 0x5a00),` 中的 `0x5a00` → `PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH`（0x16EA2、0x16EF8）。
   - 第 752 行 `        for (iVar1 = 0; iVar1 < 0x48; iVar1 = iVar1 + 1) {` → `        for (iVar1 = 0; iVar1 < (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS; iVar1 = iVar1 + 1) {`（0x16EEC）。

7. `src/dialog/dialog.c` fd2_animate_dialog_page_advance_collapse：
   - 第 853 行 `        for (row = 0; (int32)row < 0x56; row++) {` → `        for (row = 0; (int32)row < (int32)DIALOG_BAND_HEIGHT; row++) {`（0x1989C）；第 876 行 `    for (row = 0; (int32)row < 0x56; row++) {` → `    for (row = 0; (int32)row < (int32)DIALOG_BAND_HEIGHT; row++) {`（0x19949）。
   - 第 862 行 `        for (i = 0; i < 2; i++) {` → `        for (i = 0; i < (int)DIALOG_CHOICE_COUNT; i++) {`（0x198CA）。
   - 第 877 行 `        memmove((void *)(row * 0x140 + 0xA8C05),` → `        memmove((void *)(row * 0x140 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)),`（0x1993A）。
   - 第 878 行 `                (void *)((uint32)data_fd2_ui_slide_composed_target_buf_ptr + 5` → `                (void *)((uint32)data_fd2_ui_slide_composed_target_buf_ptr + WIDE_PANEL_MARGIN`（0x1992A）。

8. `src/dialog/dialog.c` fd2_text_dialog_typewriter_loop：
   - 第 929 行 `int fd2_text_dialog_typewriter_loop(void)` → `int /* enum dialog_prompt_result */ fd2_text_dialog_typewriter_loop(void)`。
   - 第 947 行 `    pace_counter    = (int)fd2_advance_rng_state() % 0x1E + 2;` → `    pace_counter    = (int)fd2_advance_rng_state() % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS + PORTRAIT_EYE_OPEN_BASE_STEPS;`（0x19983、0x1998D）。
   - 第 975 行 `        for (i = 0; i < 0x56; i++) {` 與第 1063 行 `                for (i = 0; i < 0x56; i++) {` 中的 `i < 0x56` → `i < (int)DIALOG_BAND_HEIGHT`（0x19A8F、0x19C95）。
   - 第 979 行 `                             + (uint32)i * 0x140 + 0x8C05),` 與第 1067 行 `                                     + (uint32)i * 0x140 + 0x8C05),` 中的 `0x8C05` → `PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`（0x19A67、0x19C6D）。
   - 第 983 行 `        for (i = 0; i < 2; i++) {` 與第 1072 行 `            for (i = 0; i < 2; i++) {` 中的 `i < 2` → `i < (int)DIALOG_CHOICE_COUNT`（0x19ABD、0x19D05）。
   - 第 1034 行 `                pace_counter = (int)fd2_advance_rng_state() % 0x1E + 10;` → `                pace_counter = (int)fd2_advance_rng_state() % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS + PROMPT_EYE_REOPEN_BASE_STEPS;`（0x19BE7、0x19BF1）。
   - 第 1102 行 `            return -1;` → `            return DIALOG_PROMPT_CANCELLED;`（0x19DC1）；第 1112 行 `    return 1;` → `    return DIALOG_PROMPT_CONFIRMED;`（0x19DA3）。
   - 第 1003 行 `if (tick_diff < 2 && tick_diff >= 0) {` 不動。

9. `src/dialog/dialog.c` fd2_close_intro_dialog_with_slide_out：
   - 第 1198 行 `    for (frame_iter = 1; (int)frame_iter < 6; frame_iter++) {` → `    for (frame_iter = 1; (int)frame_iter < (int)DIALOG_SLIDE_OUT_FRAME_END; frame_iter++) {`（0x2D349）。
   - 第 1199 行 `        fd2_slide_panel_down_step(frame_iter * 0xd + 0x70,` → `        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,`（0x2D339、0x2D33C）。

10. `src/battle/btl_turn.c` fd2_process_battle_drop_entries：HEAD 第 742 行 `                if (typewriter_result == 1 &&` 中的 `typewriter_result == 1` → `typewriter_result == DIALOG_PROMPT_CONFIRMED`（0x1AAC7；只換這一段文字，同行與下一行的 `data_fd2_ui_menu_cursor_idx == 0` 不動；以原文 `typewriter_result == 1` 定位，檔中應恰有一處，行號若因其他單位的套用而移動以原文為準）。該檔以 `#include "fd2.h"` 取得 dialog.h 的宣告，不加 include。
11. tests/ 與其他 .c 沒有要改的地方（沒有改名；新常數只用在上列各行）。

### 手動

- 無（新增與擴充的 enum、回傳值的 enum 型別由腳本依 header 建立與套用；沒有全域、標籤、參數名或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0x2 | 2 | sizeof(int16) | 0001600d, 00016362, 0001630d | opcode 流的元素是 int16，游標前進一個碼 |
| local:fd2_display_dialog_scene:line_count | 0x3 | 2 | PORTRAIT_DIALOG_TEXT_LAST_LINE | 00015fe5-00015ff1, 0001633a-00016346 | 行數到最下面一行時先上捲一行 |
| local:fd2_text_dialog_typewriter_loop:iVar5 | 0x2 | 2 | DIALOG_CHOICE_COUNT | 00019966-0001996c, 00019abd, 00019d05, 00019d16 | 是非提示框的框數，有號比較，src/ 寫成 (int)DIALOG_CHOICE_COUNT |
| local:fd2_text_dialog_typewriter_loop:iVar5 | 0x56 | 2 | DIALOG_BAND_HEIGHT | 00019a51, 00019a8f, 00019c58, 00019c95 | 對話框列帶的列數，有號比較，src/ 寫成 (int)DIALOG_BAND_HEIGHT |
| ret:fd2_find_char_by_id_or_template | 0xffffffff | 2 | CHAR_IDX_NONE | 0001618b, 00016275, 00012ce1 | fd2_find_char_by_id_or_template 找不到時的回傳值 |
| expr:INT_MULT | 0xa0b4f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 00016218 | 上方肖像對話框文字起點（第 9 列第 15 欄） |
| expr:INT_MULT | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 000162fd | 下方肖像對話框文字起點（第 119 列第 95 欄） |
| expr:INT_SDIV | 0x5 | 1 | WIDE_PANEL_MARGIN | 00016bec, 00016bf1, 00016c19 | 對話框面板的起始欄；有號運算，src/ 寫成 (int)WIDE_PANEL_MARGIN |
| expr:INT_SUB | 0x2 | 1 | 2 | 00019b21-00019b2e | 步進的 BIOS tick 門檻，只在這一個比較出現，保留字面 |
| local:fd2_animate_dialog_page_advance_collapse:iVar2 | 0x56 | 1 | DIALOG_BAND_HEIGHT | 00019913, 00019949 | 對話框列帶的列數，有號比較，src/ 寫成 (int32)DIALOG_BAND_HEIGHT |
| local:fd2_animate_dialog_page_advance_collapse:iVar2 | 0xa8c05 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 0001993a-00019940 | 對話框列帶左上角在畫面上的位址 |
| local:fd2_animate_dialog_page_advance_collapse:iVar3 | 0x2 | 1 | DIALOG_CHOICE_COUNT | 000197f8-000197fe, 000198ca | 是非提示框的框數，有號比較，src/ 寫成 (int)DIALOG_CHOICE_COUNT |
| local:fd2_animate_dialog_page_advance_collapse:row_iter | 0x56 | 1 | DIALOG_BAND_HEIGHT | 0001985d, 0001989c | 對話框列帶的列數，有號比較，src/ 寫成 (int32)DIALOG_BAND_HEIGHT |
| local:fd2_animate_dialog_page_advance_collapse:row_iter | 0x8c05 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 00019872 | 320 寬合成緩衝區中對話框列帶的左上角 |
| local:fd2_backup_dialog_area_to_buffer:row | 0x48 | 1 | DIALOG_AREA_BACKUP_HEIGHT | 00017616, 0001763b | 備份區的列數，有號比較，src/ 寫成 (int32)DIALOG_AREA_BACKUP_HEIGHT |
| local:fd2_close_intro_dialog_with_slide_out:frame_iter | 0x6 | 1 | DIALOG_SLIDE_OUT_FRAME_END | 0002d326, 0002d349 | 滑出畫格的上界（畫格 1～5），有號比較，src/ 寫成 (int)DIALOG_SLIDE_OUT_FRAME_END |
| local:fd2_close_intro_dialog_with_slide_out:frame_iter | 0xd | 1 | DIALOG_SLIDE_ROWS_PER_FRAME | 0002d339-0002d340 | 滑出時每格下移的列數 |
| local:fd2_close_intro_dialog_with_slide_out:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 0002d33c-0002d340 | 下方對話框的頂列，滑出的起點 |
| local:fd2_restore_dialog_area_from_buffer:row | 0x48 | 1 | DIALOG_AREA_BACKUP_HEIGHT | 00017687, 000176ac | 備份區的列數，有號比較，src/ 寫成 (int32)DIALOG_AREA_BACKUP_HEIGHT |
| local:fd2_scroll_portrait_dialog_text_up_one_line:fb_offset | 0x5a00 | 1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH | 00016ef8-00016eff | 上捲區下方那一列的位移（0x48 列 × 0x140） |
| local:fd2_scroll_portrait_dialog_text_up_one_line:iVar1 | 0x48 | 1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS | 00016ebf, 00016eec | 每趟上捲的列數，有號比較，src/ 寫成 (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS |
| local:fd2_scroll_portrait_dialog_text_up_one_line:iVar1 | 0xa0b4f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 00016e59, 00016e7b | 上方肖像對話框文字起點 |
| local:fd2_scroll_portrait_dialog_text_up_one_line:iVar1 | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 00016e60, 00016e7b | 下方肖像對話框文字起點 |
| local:fd2_scroll_portrait_dialog_text_up_one_line:row_iter | 0x48 | 1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS | 00016e69, 00016e96 | 每趟上捲的列數，有號比較，src/ 寫成 (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS |
| local:fd2_text_dialog_typewriter_loop:frame_or_pace | 0x1e | 1 | PORTRAIT_EYE_OPEN_RANDOM_STEPS | 0001997c-0001998d | 眨眼倒數的亂數範圍（有號除數），src/ 寫成 (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS |
| local:fd2_text_dialog_typewriter_loop:iVar5 | 0x8c05 | 1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 00019c6d | 320 寬合成緩衝區中對話框列帶的左上角 |
| m:b:expr:INT_ADD+0x0 | 0xffffffec | 1 | DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT | 000163e3, 000163a1-000163b5, 0001641d-00016433 | 控制碼 −0x14：下方框，說話者是戰場陣列的索引 |
| m:b:expr:INT_ADD+0x0 | 0xffffffed | 1 | DIALOG_OP_SPEAKER_TOP_BY_SLOT | 00016367, 000163a1-000163b5 | 控制碼 −0x13：上方框，說話者是戰場陣列的索引 |
| m:b:expr:INT_ADD+0x0 | 0xffffffee | 1 | DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID | 0001622a, 0001626d, 00016292 | 控制碼 −0x12：下方框，說話者依 char_id 尋找 |
| m:b:expr:INT_ADD+0x0 | 0xffffffef | 1 | DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID | 00016140, 00016183, 000161ad | 控制碼 −0x11：上方框，說話者依 char_id 尋找 |
| m:b:expr:INT_ADD+0x0 | 0xfffffffa | 1 | DIALOG_OP_EMBED_NUMBER | 000160a5, 000160ae-000160be | 控制碼 −6：輸出 0x53AE1 的十進位數值 |
| m:b:expr:INT_ADD+0x0 | 0xfffffffb | 1 | DIALOG_OP_EMBED_DROP_SWAP_TEXT | 00016086, 0001609d | 控制碼 −5：遞迴輸出 0x53ADD 指定的一頁 |
| m:b:expr:INT_ADD+0x0 | 0xfffffffc | 1 | DIALOG_OP_EMBED_LAST_ACTION_TEXT | 00016050, 00016067-00016073 | 控制碼 −4：遞迴輸出 0x53AD9 指定的一頁 |
| m:b:expr:INT_ADD+0x0 | 0xfffffffd | 1 | DIALOG_OP_PAGE_BREAK | 00015fc4, 00016034 | 控制碼 −3：推進一行後等鍵 |
| m:b:expr:INT_ADD+0x0 | 0xfffffffe | 1 | DIALOG_OP_LINE_ADVANCE | 00016319, 0001634a-00016360 | 控制碼 −2：推進一行、不等鍵 |
| m:b:expr:INT_ADD+0x0 | 0xffffffff | 1 | DIALOG_OP_END | 00016310, 000164ac | 控制碼 −1：收框並返回 |
| m:b:expr:INT_ADD+0x2 | 0x27 | 1 | 0x27 | 000161a2-000161b1, 00012c91 | 直接當 DATO.DAT 肖像編號的說話者編號；肖像是誰無 asm 證據，保留字面（交出辨認） |
| m:g:data_fd2_battle_cursor_screen_x | 0x5 | 1 | WIDE_PANEL_MARGIN | 00016bd9-00016bea | 對話框面板的起始欄（滑回游標的起點）；有號運算，src/ 寫成 (int)WIDE_PANEL_MARGIN |
| m:stack[] | 0x30 | 1 | '0' | 0001610f, 00016112 | 數字字元換成字形編號 0～9 |
| ptr:b:m:g:data_fd2_ui_slide_composed_target_buf_ptr+0x0[]\|ret:fd2_dialog_sprite_blit_mirrored | 0x1e | 1 | PORTRAIT_EYE_OPEN_RANDOM_STEPS | 00019be0-00019bf1 | 睜眼後重抽倒數的亂數範圍（有號除數），src/ 寫成 (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS |
| ret:fd2_display_dialog_scene | 0xa0b4f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 00016220 | 上方肖像對話框文字起點（目前輸出位址） |
| ret:fd2_display_dialog_scene | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 00016305 | 下方肖像對話框文字起點（目前輸出位址） |
| ret:fd2_text_dialog_typewriter_loop | 0x1 | 1 | DIALOG_PROMPT_CONFIRMED | 00019d83-00019da3, 00017053 | 是非提示框以確認鍵結束 |
| ret:fd2_text_dialog_typewriter_loop | 0xffffffff | 1 | DIALOG_PROMPT_CANCELLED | 00019dad-00019dc1, 0002f2ae | 是非提示框以取消鍵結束 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00016049:1 | sizeof(int16) | LEA EDX,[ESI+0x2]：下一個碼的位置，opcode 流的元素是 int16 |
| D:00016ea2:1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH | LEA EAX,[ESI+0x5A00]：上捲區下方那一列（0x48 列 × 0x140） |
| D:0001998d:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：第一次眨眼倒數的基數 |
| D:00019a67:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | LEA EAX,[EBX+0x8C05]：320 寬合成緩衝區中對話框列帶的左上角 |
| D:00019bf1:1 | PROMPT_EYE_REOPEN_BASE_STEPS | LEA EBP,[EDX+0xA]：睜眼後眨眼倒數的基數 |
| I:0001630a:1 | 2 * sizeof(int16) | 說話者碼與一個 int16 運算元，游標前進 4 byte；plain_value，非候選，與同函式的 sizeof(int16) 一致而認領 |
| I:0001661e:1 | WIDE_PANEL_MARGIN | 開框精靈滑向的 x 終點（對話框面板的起始欄）；plain_value，非候選，與關框 0x16BD9 一致而認領 |
| D:000166fc:1 | WIDE_PANEL_MARGIN | LEA ESI,[EAX+0x5]：外框存檔起點的第 5 欄；param_malloc 與 params_gfx_blitspr 交給本單位 |
| I:00016722:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 1 階段外框）：對話框列帶的起始欄；plain_value，非候選 |
| I:00016768:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 2 階段外框）；plain_value，非候選 |
| I:000167ae:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 3 階段外框）；plain_value，非候選 |
| I:000167f4:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 4 階段外框）；plain_value，非候選 |
| I:0001683a:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（完整外框，寬 0x13 格 = 0x136 byte）；plain_value，非候選 |
| I:0001992a:1 | WIDE_PANEL_MARGIN | 收尾迴圈來源的起始欄 +5；plain_value，非候選，param_memmove 交給本單位 |
| I:0001aac7:1 | DIALOG_PROMPT_CONFIRMED | CMP dword ptr [ESP],0x1：fd2_process_battle_drop_entries 比較 fd2_text_dialog_typewriter_loop（0x1AABA）的回傳值是否為確認；rest_battle_btl_turn 退回本單位 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00015fc4:1 | DIALOG_OP_PAGE_BREAK | 控制碼 −3：推進一行後等鍵 |
| I:00015fe5:1 | PORTRAIT_DIALOG_TEXT_LAST_LINE | 行數到最下面一行時先上捲一行 |
| I:0001600d:1 | sizeof(int16) | opcode 流的元素是 int16，游標前進一個碼 |
| D:00016049:1 | sizeof(int16) | LEA EDX,[ESI+0x2]：下一個碼的位置，opcode 流的元素是 int16 |
| I:00016050:1 | DIALOG_OP_EMBED_LAST_ACTION_TEXT | 控制碼 −4：遞迴輸出 0x53AD9 指定的一頁 |
| I:00016086:1 | DIALOG_OP_EMBED_DROP_SWAP_TEXT | 控制碼 −5：遞迴輸出 0x53ADD 指定的一頁 |
| I:000160a5:1 | DIALOG_OP_EMBED_NUMBER | 控制碼 −6：輸出 0x53AE1 的十進位數值 |
| I:0001610f:1 | '0' | 數字字元換成字形編號 0～9 |
| I:00016140:1 | DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID | 控制碼 −0x11：上方框，說話者依 char_id 尋找 |
| I:0001618b:1 | CHAR_IDX_NONE | fd2_find_char_by_id_or_template 找不到時的回傳值 |
| I:000161a2:1 | 0x27 | 直接當 DATO.DAT 肖像編號的說話者編號；肖像是誰無 asm 證據，保留字面（交出辨認） |
| I:00016218:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 上方肖像對話框文字起點（第 9 列第 15 欄） |
| I:00016220:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 上方肖像對話框文字起點（目前輸出位址） |
| I:0001622a:1 | DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID | 控制碼 −0x12：下方框，說話者依 char_id 尋找 |
| I:00016275:1 | CHAR_IDX_NONE | fd2_find_char_by_id_or_template 找不到時的回傳值 |
| I:000162fd:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 下方肖像對話框文字起點（第 119 列第 95 欄） |
| I:00016305:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 下方肖像對話框文字起點（目前輸出位址） |
| I:0001630a:1 | 2 * sizeof(int16) | 說話者碼與一個 int16 運算元，游標前進 4 byte；plain_value，非候選，與同函式的 sizeof(int16) 一致而認領 |
| I:00016310:1 | DIALOG_OP_END | 控制碼 −1：收框並返回 |
| I:00016319:1 | DIALOG_OP_LINE_ADVANCE | 控制碼 −2：推進一行、不等鍵 |
| I:0001633a:1 | PORTRAIT_DIALOG_TEXT_LAST_LINE | 行數到最下面一行時先上捲一行 |
| I:00016362:1 | sizeof(int16) | opcode 流的元素是 int16，游標前進一個碼 |
| I:00016367:1 | DIALOG_OP_SPEAKER_TOP_BY_SLOT | 控制碼 −0x13：上方框，說話者是戰場陣列的索引 |
| I:000163e3:1 | DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT | 控制碼 −0x14：下方框，說話者是戰場陣列的索引 |
| I:0001661e:1 | WIDE_PANEL_MARGIN | 開框精靈滑向的 x 終點（對話框面板的起始欄）；plain_value，非候選，與關框 0x16BD9 一致而認領 |
| D:000166fc:1 | WIDE_PANEL_MARGIN | LEA ESI,[EAX+0x5]：外框存檔起點的第 5 欄；param_malloc 與 params_gfx_blitspr 交給本單位 |
| I:00016722:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 1 階段外框）：對話框列帶的起始欄；plain_value，非候選 |
| I:00016768:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 2 階段外框）；plain_value，非候選 |
| I:000167ae:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 3 階段外框）；plain_value，非候選 |
| I:000167f4:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（第 4 階段外框）；plain_value，非候選 |
| I:0001683a:0 | WIDE_PANEL_MARGIN | fd2_assemble_dialog_frame_layered 的 col_offset（完整外框，寬 0x13 格 = 0x136 byte）；plain_value，非候選 |
| I:00016bd9:1 | WIDE_PANEL_MARGIN | 對話框面板的起始欄（滑回游標的起點）；有號運算，src/ 寫成 (int)WIDE_PANEL_MARGIN |
| I:00016bec:1 | WIDE_PANEL_MARGIN | 對話框面板的起始欄；有號運算，src/ 寫成 (int)WIDE_PANEL_MARGIN |
| I:00016e59:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 上方肖像對話框文字起點 |
| I:00016e60:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 下方肖像對話框文字起點 |
| I:00016e96:1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS | 每趟上捲的列數，有號比較，src/ 寫成 (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS |
| D:00016ea2:1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH | LEA EAX,[ESI+0x5A00]：上捲區下方那一列（0x48 列 × 0x140） |
| I:00016eec:1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS | 每趟上捲的列數，有號比較，src/ 寫成 (int32)PORTRAIT_DIALOG_TEXT_SCROLL_ROWS |
| I:00016ef8:1 | PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH | 上捲區下方那一列的位移（0x48 列 × 0x140） |
| I:0001763b:1 | DIALOG_AREA_BACKUP_HEIGHT | 備份區的列數，有號比較，src/ 寫成 (int32)DIALOG_AREA_BACKUP_HEIGHT |
| I:000176ac:1 | DIALOG_AREA_BACKUP_HEIGHT | 備份區的列數，有號比較，src/ 寫成 (int32)DIALOG_AREA_BACKUP_HEIGHT |
| I:00019872:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 320 寬合成緩衝區中對話框列帶的左上角 |
| I:0001989c:1 | DIALOG_BAND_HEIGHT | 對話框列帶的列數，有號比較，src/ 寫成 (int32)DIALOG_BAND_HEIGHT |
| I:000198ca:1 | DIALOG_CHOICE_COUNT | 是非提示框的框數，有號比較，src/ 寫成 (int)DIALOG_CHOICE_COUNT |
| I:0001992a:1 | WIDE_PANEL_MARGIN | 收尾迴圈來源的起始欄 +5；plain_value，非候選，param_memmove 交給本單位 |
| I:0001993a:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 對話框列帶左上角在畫面上的位址 |
| I:00019949:1 | DIALOG_BAND_HEIGHT | 對話框列帶的列數，有號比較，src/ 寫成 (int32)DIALOG_BAND_HEIGHT |
| I:00019983:1 | PORTRAIT_EYE_OPEN_RANDOM_STEPS | 眨眼倒數的亂數範圍（有號除數），src/ 寫成 (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS |
| D:0001998d:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：第一次眨眼倒數的基數 |
| D:00019a67:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | LEA EAX,[EBX+0x8C05]：320 寬合成緩衝區中對話框列帶的左上角 |
| I:00019a8f:1 | DIALOG_BAND_HEIGHT | 對話框列帶的列數，有號比較，src/ 寫成 (int)DIALOG_BAND_HEIGHT |
| I:00019abd:1 | DIALOG_CHOICE_COUNT | 是非提示框的框數，有號比較，src/ 寫成 (int)DIALOG_CHOICE_COUNT |
| I:00019b27:1 | 2 | 步進的 BIOS tick 門檻，只在這一個比較出現，保留字面 |
| I:00019be7:1 | PORTRAIT_EYE_OPEN_RANDOM_STEPS | 睜眼後重抽倒數的亂數範圍（有號除數），src/ 寫成 (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS |
| D:00019bf1:1 | PROMPT_EYE_REOPEN_BASE_STEPS | LEA EBP,[EDX+0xA]：睜眼後眨眼倒數的基數 |
| I:00019c6d:1 | PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) | 320 寬合成緩衝區中對話框列帶的左上角 |
| I:00019c95:1 | DIALOG_BAND_HEIGHT | 對話框列帶的列數，有號比較，src/ 寫成 (int)DIALOG_BAND_HEIGHT |
| I:00019d05:1 | DIALOG_CHOICE_COUNT | 是非提示框的框數，有號比較，src/ 寫成 (int)DIALOG_CHOICE_COUNT |
| I:00019da3:1 | DIALOG_PROMPT_CONFIRMED | 是非提示框以確認鍵結束 |
| I:00019dc1:1 | DIALOG_PROMPT_CANCELLED | 是非提示框以取消鍵結束 |
| I:0001aac7:1 | DIALOG_PROMPT_CONFIRMED | CMP dword ptr [ESP],0x1：fd2_process_battle_drop_entries 比較 fd2_text_dialog_typewriter_loop（0x1AABA）的回傳值是否為確認；rest_battle_btl_turn 退回本單位 |
| I:0002d339:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 滑出時每格下移的列數 |
| I:0002d33c:1 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框的頂列，滑出的起點 |
| I:0002d349:1 | DIALOG_SLIDE_OUT_FRAME_END | 滑出畫格的上界（畫格 1～5），有號比較，src/ 寫成 (int)DIALOG_SLIDE_OUT_FRAME_END |
