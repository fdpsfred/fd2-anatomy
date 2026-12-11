# fd2_show_miss_indicator

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e1dc-0001e1e7 | src/anim/anicombt.c:755-765 | 行為相同 | 入口 `PUSH 0xc`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；`PUSH EBX`、`SUB ESP,0x4`：框架只有 4 byte 的區域陣列 `sprite_ids`。函式是堆疊呼叫、呼叫者清除（cdecl），結尾 `RET` 不帶參數 |
| 0001e1ea-0001e1f3 | src/anim/anicombt.c:755-762 | 行為相同 | `MOV ECX,[ESP+0xc]` 取第 1 個參數 `target_idx`（整個 dword）；`MOV EAX,[0x5204a]`、`MOV [ESP],EAX`：4 byte 以一次 dword 搬進框架。src/ 是帶初值的區域陣列，初值 `UI_SPRITE_FLOAT_MISS_M`、`_I`、`_S`、`_S` 即 0x74、0x75、0x76、0x76，與 0x5204A 的內容逐 byte 相同；搬移排在裁切檢查之前，被裁掉時也照樣搬，沒有可見的副作用 |
| 0001e1f6-0001e20a | src/anim/anicombt.c:767-768 | 行為相同 | `target_idx` × 0x50（×5 再 ×16）加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX EBX,byte [..]`（`pos_x`）、`MOVZX EDX,byte [..+1]`（`pos_y`），零延伸成 `int` |
| 0001e20f-0001e217 | src/anim/anicombt.c:771 | 行為相同 | `[0x53aa9]` `data_fd2_battle_view_window_origin_x` 減 1，`CMP EBX,EAX`、`JLE` 到結尾（有號；src/ 的 `(int)` 轉型使比較為有號）：`pos_x` ≤ 原點X−1 就不入列 |
| 0001e21d-0001e22a | src/anim/anicombt.c:772-773 | 行為相同 | 原點X 加 `[0x51a87]` `data_fd2_battle_view_window_width_tiles`，`JGE`（有號）到結尾：`pos_x` ≥ 原點X＋視窗寬就不入列 |
| 0001e22c-0001e234 | src/anim/anicombt.c:774 | 行為相同 | `[0x53aad]` `data_fd2_battle_view_window_origin_y` 減 1，`CMP EDX,EAX`、`JL`（有號）到結尾：`pos_y` < 原點Y−1 才不入列，原點Y−1 本身放行 |
| 0001e236-0001e243 | src/anim/anicombt.c:775-777 | 行為相同 | 原點Y 加 `[0x51a8b]` `data_fd2_battle_view_window_height_tiles`，`JG`（有號）到結尾：`pos_y` > 原點Y＋視窗高才不入列，等於時放行 |
| 0001e245-0001e247 | src/anim/anicombt.c:780 | 行為相同 | `XOR EDX,EDX`（`slot` = 0）、`JMP 0x1E260` 先到測試 |
| 0001e249-0001e258 | src/anim/anicombt.c:794-799 | 行為相同 | 重讀 `[0x53ec4]` `data_fd2_battle_spell_aoe_count_and_fx_queue_idx`；`MOV [EDX+EAX+0x53dfc],CL` 寫 `data_fd2_battle_floating_damage_target_char_idx_queue`（`target_idx` 的低 byte）；`MOV BL,[ESP+EDX]` 讀框架上的 `sprite_ids[slot]`，`MOV [EDX+EAX+0x53c6c],BL` 寫 `data_fd2_battle_floating_damage_sprite_id_queue`。佇列長度不檢查上限 |
| 0001e25f-0001e263 | src/anim/anicombt.c:780 | 行為相同 | `INC EDX`、`CMP EDX,0x4`、`JGE 0x1E286`（有號）：迴圈固定 4 次（`FLOATING_DAMAGE_SPRITES_PER_ENTRY`），不會 0 次 |
| 0001e265-0001e284 | src/anim/anicombt.c:784-792 | 行為相同 | EBX = 佇列長度 + `slot`；`MOV AL,DL`、`MOV AH,5`、`MUL AH`：`slot` × `FLOATING_DAMAGE_SPRITE_STEP_X` 以 byte 計算；`CMP EDX,1`、`JNZ`：`slot` 為 1 時加 3、其餘加 2，`MOV [EBX+0x53d34],AL` 寫 `data_fd2_battle_floating_damage_x_offset_queue`（值 2、8、12、17），再 `JMP 0x1E249`。src/ 在兩個分支各寫一次乘積與存入，重建版編成相同的單一乘法與共用存入 |
| 0001e286 | src/anim/anicombt.c:802 | 行為相同 | `ADD dword [0x53ec4],4`：佇列長度加 `FLOATING_DAMAGE_SPRITES_PER_ENTRY` |
| 0001e28d-0001e291 | src/anim/anicombt.c:777、803 | 行為相同 | `ADD ESP,0x4`、`POP EBX`、`RET`：本體內的結尾，裁切失敗的四個跳躍與迴圈結束都到這裡；沒有回傳值 |
