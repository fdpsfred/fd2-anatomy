# fd2_fire_chapter_turn_events_for_phase

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001a813-0001a825 | src/battle/btl_turn.c:762-766 | 行為相同 | 堆疊探測 `PUSH 0x10`／`CALL __CHK`，保存 EBX、ESI；唯一參數 `phase` 是堆疊參數（cdecl，呼叫者 fd2_run_full_turn_cycle 以 `ADD ESP,4` 清除），PUSH 兩個暫存器後在 `[ESP+0xC]` 載入 ESI，之後只做 32 位元相等比較，號性無從區分，宣告成 `uint32`；取 `enum team` 的值（TEAM_NPC、TEAM_ENEMY、TEAM_PLAYER），寬度不同於 `runtime_char.team` 的 byte，依 src_conventions.md 不加註解而在標頭說明。`int i` 由 `XOR EBX,EBX` 歸零後跳到測試。函式沒有回傳值，不設定 EAX。 |
| 0001a827-0001a82b | src/battle/btl_turn.c:766 | 行為相同 | `INC EBX`、`CMP EBX,0x10`／`JGE` 有號比較，對應 `i < (int)CHAPTER_TURN_EVENT_COUNT`（16），跑 16 次、不會 0 次。原版離開迴圈的 `JGE 0x190A9` 跳進另一個檔中 fd2_player_inline_action_menu_dispatch 的 `POP ESI`／`POP EBX`／`RET` 尾段，重建版有自己同樣的三條指令，行為相同。 |
| 0001a831-0001a84a | src/battle/btl_turn.c:767-768 | 行為相同 | 每一輪重新 `MOV ECX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`（fixup 指向它），EAX＝EBX×3＋ECX，`MOVZX` 讀 `[EAX+3]`＝`turn_events[i].turn`（`chapter_battle_setup` +0x03 起、每項 3 byte 的 +0），與 dword 的 `data_fd2_battle_turn_counter`（0x53BEF，fixup 指向它）以 `CMP`／`JNE` 比較相等，不等就換下一項；byte 零擴展後與 `int32` 比較相等，與 src 的整數提升相同。寫成欄位存取時指令與原版逐條相同（fndiff 0 差）。 |
| 0001a84c-0001a852 | src/battle/btl_turn.c:769 | 行為相同 | `MOVZX` 讀 `[EAX+5]`＝`turn_events[i].phase`（+2），與 ESI（`phase`）`CMP`／`JNE` 相等比較；byte 零擴展後與 `uint32` 比較，相等的結果與號性無關。`&&` 短路：回合不符時不讀這個 byte。 |
| 0001a854-0001a864 | src/battle/btl_turn.c:770-771 | 行為相同 | `MOVZX` 讀 `[EAX+4]`＝`turn_events[i].handler_idx`（+1）作索引，`PUSH 0`、`CALL dword ptr [EAX*4+0x51B91]`（fixup 指向 `data_fd2_chapter_event_handler_table`，`void (*const[90])(uint32)`，cdecl），`ADD ESP,4` 由呼叫者清除；索引沒有範圍檢查，src 同樣不檢查。呼叫後 `JMP` 回 `INC EBX`；處理函式可能改寫表中的回合 byte，下一輪重新讀指標與該項，src 同樣每輪重讀。沒有其他全域寫入或 I/O。 |
