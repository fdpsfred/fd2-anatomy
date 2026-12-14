# fd2_chapter_03_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000230f2-000230fe | src/field/chend1.c:121-125 | 行為相同 | `PUSH 0x50`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存字串搬移要用的 callee-saved 暫存器，`SUB ESP,0x18` 配置三份 7 byte 的區域結構（X 複本在入口 −0x10、Y 在 −0x18、面向在 −0x20）。本體不讀入口 ESP 以上的位置與傳入的暫存器，與 `void (void)` 相符。重建版的探測量、保存的暫存器與框架大小相同 |
| 00023101-0002310d | src/field/chend1.c:127 | 行為相同 | `LEA EDI,[ESP+0x10]`、`MOV ESI,0x520BA`、`MOVSD`／`MOVSW`／`MOVSB`：`data_fd2_chapter_ch03_end_scene_char_pos_x_table` 的 7 byte 整段複製到 `pos_x`。src/ 以 7 byte 結構 `ch03_scene_table` 整個指定，重建版編成相同的五條指令，fixup 指向同一張表；搬移前不設 `ES`，與原版相同 |
| 0002310e-0002311a | src/field/chend1.c:128 | 行為相同 | `LEA EDI,[ESP+0x8]`、`MOV ESI,0x520C1` 與三條字串搬移：`data_fd2_chapter_ch03_end_scene_char_pos_y_table` 的 7 byte 複製到 `pos_y` |
| 0002311b-00023125 | src/field/chend1.c:129 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x520C8` 與三條字串搬移：`data_fd2_chapter_ch03_end_scene_char_facing_table` 的 7 byte 複製到 `facing`。三張表都在分支之前複製，陣亡路徑同樣複製而不使用，與原版相同 |
| 00023126-00023126 | src/field/chend1.c:130 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值；排在陣亡判斷之前 |
| 0002312b-00023137 | src/field/chend1.c:132-134 | 行為相同 | `PUSH 6`、`CALL` 0x3453E fd2_check_char_is_dead、`ADD ESP,4`（cdecl 一個參數），`TEST EAX,EAX` 以 32 位元檢查整個回傳值，`JZ 0x23165` 在 0（存活）時跳到招募路徑。src/ 直接以 int 回傳值比較 `!= 0`，陣亡路徑寫在前，重建版同樣是 `TEST EAX,EAX`／`JE`，不截成 byte |
| 00023139-00023160 | src/field/chend1.c:135-136 | 行為相同 | 陣亡路徑：由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 6，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，不使用回傳值。0x23160 `JMP 0x2328A` 跳到共用尾段（見 000231ad 那一段）；重建版同樣以 `JMP` 進入 fd2_chapter_05_end 的同一段尾段 |
| 00023165-00023183 | src/field/chend1.c:139-141 | 行為相同 | 招募路徑，此處 EAX 為 0（`JZ` 成立）：由右至左推入 EAX（第 11 個參數 origin_y = 0）、2（origin_x）、EAX（extra_facing）、EAX（extra_y）、EAX（extra_x）、EAX（extra_char = `INTRO_NO_EXTRA_CHAR`）、6（last_char）、EAX（first_char = 0），再以 `LEA EAX,[ESP+0x20]`／`[ESP+0x2C]`／`[ESP+0x38]` 推入入口 −0x20、−0x18、−0x10，即 `facing`、`pos_y`、`pos_x` 的位址；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 11 個參數），`ADD ESP,0x2C` 清除。src/ 的 0 都寫成字面值，重建版同樣以已知為 0 的 EAX 推入，指令逐條相同。沒有額外角色時 callee 不讀 extra_x／extra_y／extra_facing |
| 00023186-000231aa | src/field/chend1.c:142-143 | 行為相同 | 同上的九個參數，頁編號 7：fd2_display_dialog_scene 顯示招募對話，`ADD ESP,0x24` 清除 |
| 000231ad-000231b7 | src/field/chend1.c:144-148 | 行為相同 | `PUSH 2`、`CALL` 0x112A5 fd2_init_runtime_char_from_base_growth、`ADD ESP,4`：參數 `CHAR_TINO`（值 2）；0x231B7 `JMP 0x2328A`。兩條路徑的 `JMP 0x2328A`（0x23160、0x231B7）進入 fd2_chapter_05_end 本體中的共用尾段（編譯器合併相同結尾）：`INC dword [0x53C03]` 把 int32 的 `data_fd2_chapter_current_chapter_id` 加 1，`ADD ESP,0x18` 釋放三份結構、`POP EDI`、`POP ESI`、`RET` 不清參數。src/ 在 src/field/chend1.c:147-148 寫出這一步；框架大小與保存的暫存器和 fd2_chapter_05_end 相同，重建版的編譯器同樣把兩條路徑的結尾併進 fd2_chapter_05_end 的這段尾段，與原版相同 |
