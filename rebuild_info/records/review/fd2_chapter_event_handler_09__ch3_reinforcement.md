# fd2_chapter_event_handler_09__ch3_reinforcement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000344c2-000344c7 | src/field/chevt1.c:507-509 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與尾段都不讀入口 ESP 以上的位置（src/ 以 `(void)event_arg` 表示），宣告為 void；EBX 沒有使用 |
| 000344cc-000344d8 | src/field/chevt1.c:511 | 行為相同 | 推入角色槽 6、`CALL fd2_check_char_is_dead`（0x3453E）、`ADD ESP,0x4`；`TEST EAX,EAX`／`JNZ 0x3453D` 在回傳非 0（死亡）時直接跳到 RET，與 src/ 的 `== 0` 條件包住整個區塊相同；這是唯一使用回傳值的地方，比較是 32 位元的零測試，沒有號性問題 |
| 000344da-000344e1 | src/field/chevt1.c:512 | 行為相同 | 推入出場群組 2、`CALL fd2_place_spawn_group_and_dump_tmp`（0x10B4E）、`ADD ESP,0x4`；回傳值不使用；與 handler_0f 不同，這裡沒有寫 `data_fd2_chapter_spawn_exact_position_flag`，src/ 也沒有 |
| 000344e4-000344ed | src/field/chevt1.c:513 | 行為相同 | 由右到左推入 Y 0、X 3，`CALL fd2_pan_cursor_and_window`（0x135DD），`ADD ESP,0x8` |
| 000344f0-000344fa | src/field/chevt1.c:514 | 行為相同 | 推入 0x320（800）、`CALL delay`（0x375B2，CRT 的毫秒等待），`ADD ESP,0x4` |
| 000344fd-00034506 | src/field/chevt1.c:515 | 行為相同 | 由右到左推入 Y 0x11、X 3，呼叫 0x135DD，`ADD ESP,0x8` |
| 00034509-00034513 | src/field/chevt1.c:516 | 行為相同 | 推入 0xC8（200）、呼叫 delay（0x375B2），`ADD ESP,0x4` |
| 00034516-0003453d | src/field/chevt1.c:517-520 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 4、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 清除 9 個參數，`RET`；回傳值不使用，函式沒有其他全域寫入。這段是編譯器合併的共用尾段：handler_0f 在 0x34691 以入口 ESP JMP 到 0x34516，handler_0b、0e、10、14 推好後 8 個參數 JMP 到 0x3452F，各自的 src/ 寫成直接呼叫 |
