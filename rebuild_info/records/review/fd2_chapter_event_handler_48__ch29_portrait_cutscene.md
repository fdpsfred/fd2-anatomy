# fd2_chapter_event_handler_48__ch29_portrait_cutscene

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035bf2-00035bf7 | src/field/chevt2.c:1059-1061 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與落入的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有保存暫存器、沒有區域變數，沒有回傳值 |
| 00035bfc-00035c07 | src/field/chevt2.c:1063 | 行為相同 | 依 cdecl 由右到左推入出場群組值 2、目標 Y 0x23、目標 X 4，與 src/ 的三個引數順序相同；`CALL 0x35822`（fd2_cinematic_chapter_portrait_dump_with_white_flash，cdecl）後 `ADD ESP,0xc` 清除，沒有回傳值 |
| 00035c0a-00035c10 | src/field/chevt2.c:1064-1066 | 行為相同 | 推入出場群組值 3、目標 Y 0x23、目標 X 0xE，`CALL 0x35822`；本體在 0x35C10 的 CALL 結束，返回後順序落入共用尾段 0x35C15 的 `ADD ESP,0xc`（清除這次呼叫的三個參數）、`MOV dword ptr [0x51A83],1`、`RET`（那三條指令歸片段 fd2_set_battle_anim_phase_to_1 的紀錄）。0x35C15～0x35C22 是 handler_17、25、48、52 共用的尾段，不是獨立函式（`rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」），src/ 沒有它的定義；src/ 第二次直接呼叫後寫 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY`（值 1、32 位元）再返回，callee 收到的參數、清除後的 ESP 與全域寫入都相同；沒有分支、迴圈與亂數抽取 |
