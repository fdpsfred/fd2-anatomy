# fd2_animate_spell_projectile_paths

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001df58-0001df66 | src/anim/anicombt.c:573-592 | 行為相同 | 入口 `PUSH 0x4c`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x20`（25 byte 的區域陣列佔 0x1C，加備份緩衝區指標）。沒有參數 |
| 0001df69-0001df77 | src/anim/anicombt.c:579-584 | 行為相同 | `MOV ECX,6`、`MOV EDI,ESP`、`MOV ESI,0x5202c`、`REP MOVSD`、`MOVSB`：資料區的 25 byte 複製到框架底，排在空佇列檢查之前。src/ 是帶初值的區域陣列 `hop_rows`，重建版同樣在入口整段複製（初值在本檔的資料段），25 個 byte 與 0x5202C 的內容逐 byte 相同 |
| 0001df78-0001df7f | src/anim/anicombt.c:594-595 | 行為相同 | `CMP dword [0x53ec4],0`（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`）、`JE 0x11452`：佇列是空的就直接到結尾（fd2_noop_stub_1452：`ADD ESP,0x20`、四個 `POP`、`RET`），什麼都不畫、不等待 |
| 0001df85-0001df92 | src/anim/anicombt.c:597 | 行為相同 | `PUSH 0x25680`（`WORK_AREA_SIZE`）呼叫 malloc（0x36D16），結果存 `[ESP+0x1C]`；不檢查是否為 0 |
| 0001df96-0001dfa7 | src/anim/anicombt.c:598 | 行為相同 | 推入 0x25680、`[0x53a49]` `data_fd2_graphics_work_area_ptr`、EAX 呼叫 memmove（0x373C4）：工作區備份到緩衝區 |
| 0001dfaa-0001dfac | src/anim/anicombt.c:600 | 行為相同 | `XOR EBP,EBP`、`JMP 0x1DFE5` 先到測試 |
| 0001dfae-0001dfd7 | src/anim/anicombt.c:619-621 | 行為相同 | 內層迴圈結束後：推入 0xC0、0x138、0x1C8、`[0x53a49]` + 0x8088、0x140、0xA0504 呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數）。這裡的「工作區 + 0x8088」與內層迴圈的那一個各自計算，src/ 兩處的型別不同（一處整數運算、一處指標運算） |
| 0001dfda-0001dfe8 | src/anim/anicombt.c:600、622-623 | 行為相同 | `PUSH 2` 呼叫 delay（0x375B2，毫秒）；`INC EBP`、`CMP EBP,0x16`、`JGE 0x1E0BD`（有號）：22 格 |
| 0001dfee-0001e002 | src/anim/anicombt.c:601 | 行為相同 | 推入 0x25680、`[ESP+0x20]`（備份）、`[0x53a49]` 呼叫 memmove：每格先還原工作區 |
| 0001e005-0001e010 | src/anim/anicombt.c:602 | 行為相同 | `XOR ESI,ESI`、先到測試；0x1E009 `INC ESI`；`CMP ESI,[0x53ec4]`、`JGE 0x1DFAE`（有號比較，src/ 的 `(int)` 轉型相同；每次從記憶體重讀佇列長度） |
| 0001e012-0001e01b | src/anim/anicombt.c:603-605 | 行為相同 | `MOVZX EDX,byte [ESI+0x53c6c]`（`data_fd2_battle_floating_damage_sprite_id_queue[i]`，零延伸）、`TEST EDX,EDX`、`JE 0x1E009`：精靈編號 0 的項目略過 |
| 0001e01d-0001e039 | src/anim/anicombt.c:606-609 | 行為相同 | `MOVZX EBX,byte [ESI+0x53dfc]`（`data_fd2_battle_floating_damage_target_char_idx_queue[i]`）×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX EBX,byte [EAX]`（`pos_x`）、`MOVZX EDI,byte [EAX+1]`（`pos_y`）。重建版把 `pos_y` 放 ECX、精靈位址放 EDI，條數相同 |
| 0001e03d-0001e049 | src/anim/anicombt.c:610-611 | 行為相同 | EDX = `[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`；`MOV ECX,[EDX+EAX*4+6]`（第「精靈編號」項位移）、`ADD ECX,EDX` |
| 0001e04b-0001e05e | src/anim/anicombt.c:612-613 | 行為相同 | EBX =（`pos_x` − `[0x53aa9]` `data_fd2_battle_view_window_origin_x`）× 0x18 + `[0x53a49]` + 0x8088 |
| 0001e060-0001e067 | src/anim/anicombt.c:614 | 行為相同 | 加 `MOVZX EAX,byte [ESI+0x53d34]`（`data_fd2_battle_floating_damage_x_offset_queue[i]`，零延伸） |
| 0001e069-0001e087 | src/anim/anicombt.c:615 | 行為相同 | 加（`pos_y` − `[0x53aad]` `data_fd2_battle_view_window_origin_y`）× 0x2AC0（×5、×4 減 1 倍、×64、×9：24 × 0x1C8） |
| 0001e089-0001e0a7 | src/anim/anicombt.c:616 | 行為相同 | ESI 有號除以 4 的餘數（`SAR EDX,0x1F`、`IDIV EDI`，EDI = 4；i 不是負數）加 EBP（畫格），`MOVZX EAX,byte [ESP+EAX]` 讀框架底的陣列（索引最大 3 + 21 = 24，在 25 項內）、減 3、`IMUL` 0x1C8、加 EBX |
| 0001e0a9-0001e0b8 | src/anim/anicombt.c:616-618 | 行為相同 | 推入 0x1C8、ECX（精靈）、EAX 呼叫 fd2_blit_sprite_with_decoded_pixels（0x4E85B，三個堆疊參數），`JMP 0x1E009`。重建版在算列位移之前就推入 0x1C8 與精靈位址（讀陣列因此是 `[ESP+EAX+8]`），推入的值與順序相同 |
| 0001e0bd-0001e0d6 | src/anim/anicombt.c:625-627 | 行為相同 | 以 `[ESP+0x1C]` 呼叫 free（0x37416）；`PUSH 0x1f4` 呼叫 delay：500 毫秒；`ADD ESP,4` 後 `JMP 0x11452`（fd2_noop_stub_1452 的結尾）。重建版是自己的同一組指令、少一條 `JMP`（`tests/timing/shared_epilogue.tsv`）；其餘指令條數與原版相同 |
