# 3：fd2_text_dialog_typewriter_loop 改名 fd2_dialog_yes_no_prompt_loop

## 提議寫法

- 函式 `fd2_text_dialog_typewriter_loop`（0x19953）改成 `fd2_dialog_yes_no_prompt_loop`，原型不變：`int /* enum dialog_prompt_result */ fd2_dialog_yes_no_prompt_loop(void);`（src/include/dialog.h）。
- 其他詞彙都不動：`enum dialog_prompt_result`、`enum dialog_choice`、`data_fd2_dialog_prompt_expand_template`、`PROMPT_EYE_REOPEN_BASE_STEPS` 已經用「prompt」「yes/no prompt」稱呼這個確認框，新名與它們一致；這些宣告的註解中提到函式名的地方隨改名轉錄即可。
- 提出者的備案：審核者認為不必點出是／否時，用 `fd2_dialog_prompt_loop`。

## 理由與 asm 位址（提出者）

- 函式沒有任何逐字顯示文字的動作。它做的事是：0x19964-0x199BC 初始化兩個選項框的精靈組與位移、把游標設成 0；0x19A44-0x19B05 以 4 個畫格把兩個框從重疊位置左右展開（0x19AFB `SUB [ESP+8],4`、0x19B00 `ADD [ESP+0xC],4`）；0x19B07-0x19D5C 的等待迴圈每 2 tick 步進一次，重畫兩個框（0x19D16 比較框索引與 `data_fd2_ui_menu_cursor_idx`，被選中的框依閃爍相位除以 2 換畫格）；0x19D61-0x19DF2 讀鍵，確認鍵回傳 1、取消鍵回傳 −1、左右鍵把游標設成 0／1。
- 原名中的「typewriter」來自把 0x19B91-0x19C46 誤讀成逐字顯示：這一段讀的是 `data_fd2_portrait_sprite_buf_ptr` 的畫格位移表第 0 項（0x19B9F）與第 3 項（0x19C07），以 `fd2_dialog_sprite_blit_mirrored`／`fd2_dialog_sprite_blit_normal` 畫到 `data_fd2_ui_slide_composed_target_buf_ptr + data_fd2_dialog_active_portrait_blit_offset`，倒數由 `fd2_advance_rng_state() % 0x1E` 加 2 或 10 決定（0x1997C-0x1998D、0x19BE0-0x19BF1），是說話者肖像的眨眼，做法與 `fd2_wait_for_input_dialog_with_blink` 的 0x16CA0 相同。
- 17 個呼叫者都把它當成是／否確認框使用：回傳 1 後再比較 `data_fd2_ui_menu_cursor_idx` 是否為 0（例如 0x17053／0x1705C、0x2F2AE／0x2F2B9、0x1AABA-0x1AACB）。
- 第 1 階段後續事項第 254 則與資料物件紀錄 rest_dialog_dialog.md、object2_00051ee5.md 的「交出的事項」都已指出函式名與 asm 不符，object2_00051ee5 為此把新表命名為 `data_fd2_dialog_prompt_expand_template` 而不跟著現名。
- 本單位的改寫已把函式標頭與本體註解改成實際行為（worktree 分支 rewrite/fd2_text_dialog_typewriter_loop 的 commit「fd2_text_dialog_typewriter_loop 可讀性改寫」）；改名後這個分支接上主線時，src/dialog/dialog.c 的函式定義行與標頭註解會衝突，由改寫者以自己的版本套上新名解決。

## 相關的 key

- 函式 fd2_text_dialog_typewriter_loop @ 0x19953（17 個呼叫者）。
- 註解提到函式名的宣告：src/include/dialog.h 的 `enum portrait_eye_blink_timing`、`enum dialog_prompt_result`、`data_fd2_dialog_prompt_expand_template`；src/include/ui_menu.h 的 `enum dialog_choice`；src/table/dlgtab.c 的表註解。
- 引用函式名的測試文件：tests/timing/animate_dialog_page_advance_collapse.md、tests/timing/dialog_pixel_blits.md、tests/timing/snap/battle_march_prompt.md（其中 `stack fd2_text_dialog_typewriter_loop` 一行是快照規格的內容，要一起改）。

## 提出者

單位 fd2_text_dialog_typewriter_loop 的改寫者（第 64 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了函式本體（0x19953-0x19DF2 的全部指令）與 17 個呼叫點前後的指令，結論如下。

函式本體：

| 位址 | 內容 |
| --- | --- |
| 0x19964-0x1996C | 把 0x51EED 的兩個 dword（`data_fd2_dialog_prompt_expand_template`）複製到堆疊 [ESP+0]、[ESP+4]：兩個框的精靈組編號 |
| 0x1996D-0x1998D | 眨眼旗標 [ESP+0x14] 清 0；游標 [0x53C57] 設成 0；呼叫 0x4E893 抽亂數，除以 0x1E 的餘數加 2 放進 EBP（睜眼倒數） |
| 0x19990-0x19A3F | EDI = [0x53A49] + 0x1A59C（兩個框的基準位置）；把畫面與背景備份到工作緩衝區；兩個框的位移 [ESP+8]、[ESP+0xC] 設成 0 |
| 0x19A44-0x19B05 | 4 個畫格的展開：每格 [ESP+8] 減 4、[ESP+0xC] 加 4（0x19AFB、0x19B00），還原底圖後以各自精靈組的第 0 個畫格（0x19A98 精靈組編號乘 0xC）畫兩個框，再送到畫面（0x19AE6）。兩個框從同一個位置向左右各移開 16 像素 |
| 0x19B07-0x19B51 | 等待迴圈：0x10620 有鍵就到 0x19D61；否則 BIOS tick（0x46C）與 [0x53C17] 的差不到 2 就繼續等，到了就把閃爍相位 [0x53C13] 加 1（到 4 歸 0）並記下 tick |
| 0x19B91-0x19C46 | 眨眼：旗標是 1 時以 [0x53A85] 的畫格位移表第 0 項（0x19B9F，只讀低 byte）畫回睜眼畫格、重抽倒數（餘數加 0xA，0x19BF1）、旗標清 0；旗標是 0 而倒數到 0 時以第 3 項（0x19C07 的 +0xC）畫閉眼畫格、旗標設 1。目的位址是 [0x53C63] + [0x53C67]，依 [0x53A51] 是否為 0 選 0x4E8AF 或 0x4E8E1 |
| 0x19C4B-0x19D5C | 還原底圖後重畫兩個框：畫格是精靈組編號乘 3（0x19D0A-0x19D14），框的索引等於游標 [0x53C57] 時再加上閃爍相位除以 2（0x19D16-0x19D2C），所以只有被選中的框在兩個畫格之間閃爍；送到畫面後回到等待 |
| 0x19D61-0x19DF2 | 以 INT 16h（0x36D98，AH=0x10）讀鍵的掃描碼：0xE0、0x52、0x1C、0x39 把閃爍相位歸 0 並回傳 1；0x01、0x53 歸 0 並回傳 −1；0x4B（左）把游標設成 0、0x4D（右）設成 1 後回到等待；其他鍵忽略 |

整個本體沒有讀任何文字資料，也沒有呼叫字形繪製或逐字步進的函式；與提出者所述相同。提示文字是呼叫者在呼叫前以 0x15F84 顯示的（17 個呼叫點前面都有這一個呼叫）。

17 個呼叫點（位址是 CALL 指令）：每一個都先把回傳值存起來、呼叫 0x197E5（`fd2_animate_dialog_page_advance_collapse`）收起確認框，再檢查回傳值與游標。

| 呼叫點 | 函式 | 回傳值與游標的檢查 |
| --- | --- | --- |
| 0x17047、0x1720E | fd2_field_command_menu_loop | 回傳值是 1（0x17053、0x1721A）而且游標是 0（0x1705C、0x17223）才執行 |
| 0x1917E、0x192D6 | fd2_handle_tile_event_interaction | 同上（0x1918A／0x19193、0x192E4／0x192EF） |
| 0x19F58、0x1A1E8、0x1A299 | fd2_field_menu_status_save_load_quit_dispatch | 同上（0x19F64／0x19F6D、0x1A1F4／0x1A1FD、0x1A2A5／0x1A2AE） |
| 0x1AABA | fd2_process_battle_drop_entries | 同上（0x1AAC7／0x1AAD1） |
| 0x2CC71 | fd2_chapter_transition_menu | 回傳值不是 −1（0x2CC8C）而且游標是 0（0x2CC91）才執行 |
| 0x2D118 | fd2_chapter_transition_with_intro | 同上（0x2D12F／0x2D134） |
| 0x2F2A0 | fd2_run_buy_item_menu | 回傳值是 −1（0x2F2AE）或游標是 1（0x2F2B9）就回到選單 |
| 0x2F469 | fd2_run_buy_item_menu | 回傳值不是 −1（0x2F475）而且游標是 0（0x2F47A）才執行 |
| 0x2F82A | fd2_run_sell_item_menu | 回傳值是 −1（0x2F836）或游標是 1（0x2F83F）就回到選單 |
| 0x2FDF7 | fd2_run_chapter_intro_menu_typeB | 回傳值不是 −1（0x2FE03）而且游標是 0（0x2FE08）才執行 |
| 0x30F1F | fd2_run_revive_menu_main | 同上（0x30F2B／0x30F30） |
| 0x314E8 | fd2_run_class_promotion_menu_main | 同上（0x314F9／0x31502） |
| 0x31D89 | fd2_run_recruitment_or_branch_screen | 回傳值是 −1（0x31DA4）或游標不是 0（0x31DA9）走另一條路 |

17 個呼叫點全部把結果當成「確認而且選了第 0 個框」與其他情形的二選一，沒有任何一個把它當成文字顯示的進度。

結論：

- 現名的「text」「typewriter」沒有 asm 依據：本體不顯示文字，被當成逐字顯示的 0x19B91-0x19C46 是說話者肖像的眨眼。名稱必須換掉。
- 採用 `fd2_dialog_yes_no_prompt_loop`。兩個框、游標只有 0 與 1 兩個值、左右鍵切換、確認與取消兩種離開方式，17 個呼叫點都只在游標是 0 時執行所問的動作；`enum dialog_choice`（`DIALOG_CHOICE_YES`／`DIALOG_CHOICE_NO`）與 `enum dialog_prompt_result` 的註解已經用「yes/no prompt」稱呼它。備案 `fd2_dialog_prompt_loop` 說不出它固定是兩個選項，不採用。
- 其他詞彙不動；宣告的註解中提到函式名的地方由轉錄跟著改。
- 沒有意義被推翻的已改寫單位：這個函式是確認框、游標 0 是「是」的意義，header 的列舉與 13 個呼叫函式的寫法原本就是這樣；13 個呼叫函式都還沒有改寫。

套用：

- 函式名以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄、兩份名單與 Ghidra。
- `rebuild_info/verification.md`、`program_info/dialog.md`、`tools/wgd/_index.md`、`tools/wgd/townmenu.py`、`tools/src_ghidra_refine/proto_town_macro.py` 中提到函式名的地方改成新名。
- 函式自己的標頭註解、本體註解與 Ghidra plate 由單位 fd2_text_dialog_typewriter_loop 的改寫與 Ghidra 對齊處理。
- 呼叫函式中接回傳值的區域變數（`typewriter_result`、`typewriter_ret`）與註解、Ghidra plate 中「typewriter」的說法，由各自的單位在改寫與對齊時處理。
- `program_info/dialog.md` 對這個函式「打字機式逐字動畫」的描述交給第 42 張。

## 意義被推翻而受影響的函式

無。
