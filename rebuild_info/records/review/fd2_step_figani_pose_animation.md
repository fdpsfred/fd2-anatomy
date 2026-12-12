# fd2_step_figani_pose_animation

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002b9a1-0002b9a6 | src/anim/anicine.c:1244-1246 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；本函式沒有堆疊區域變數 |
| 0002b9ab-0002b9ac | src/anim/anicine.c:1244-1245 | 行為相同 | 保存 EBX，入口 +4 的 pose_sheet 讀進 EBX；cdecl、四個參數都在堆疊（`watcom_abi.md`），13 個呼叫點都推入 4 個參數並自行清除，沒有回傳值（呼叫者不讀 EAX） |
| 0002b9b0-0002b9b5 | src/anim/anicine.c:1247 | 行為相同 | 入口 +8 的 palette_op 與 0（`FIGANI_POSE_ANIM_REWIND`）做 32 位元比較，`JNZ` 到繪製路徑；相等比較，號性無關。src/ 的 palette_op 是 uint32，`!= FIGANI_POSE_ANIM_REWIND` 同樣只比相等 |
| 0002b9b7-0002b9be | src/anim/anicine.c:1263-1265 | 行為相同 | 倒回路徑：byte 寫 0 到 0x540FC（`data_fd2_graphics_figani_pose_anim_subframe_idx`），`JMP 0x2ba19` 再把 0x540FD（`data_fd2_graphics_figani_pose_anim_pose_idx`）寫 0；不繪製。src/ 的 if 不成立時直接執行函式末尾的兩個歸零，兩個全域的寫入先後不同，中間沒有讀取或呼叫，結果相同 |
| 0002b9c0-0002b9da | src/anim/anicine.c:1248-1250 | 行為相同 | 由後往前推入 palette_op（入口 +8）、dst_stride（入口 +0x10）、dst_buf（入口 +0xC）、零擴展的 pose_idx（`MOVZX EAX,byte ptr [0x540fd]`）、pose_sheet（EBX），呼叫 fd2_blit_indexed_sprite（0x2935B），`ADD ESP,0x14`；五個參數的順序與值與 src/ 相同，回傳值不用。dst_stride 在兩邊都是原樣轉交的 32 位元值（src/ 的 int32 與 callee 的參數型別相同） |
| 0002b9dd-0002b9fc | src/anim/anicine.c:1251-1257 | 行為相同 | 重讀零擴展的 pose_idx，`[EBX+EAX*4+0x8]` 讀 `anim_sheet.frame_offsets[pose_idx]`（int32），`MOVZX` 讀 `[EBX+位移+0x6]` 的 `anim_frame.hold_count`（uint8 零擴展）；`INC byte ptr [0x540fc]` 把 hold 計數加 1（8 位元，255 加 1 繞回 0），再以 `MOVZX` 讀出與 hold_count 做 `CMP`、`JL` 有號比較，小於就直接到返回。兩邊都是 0～255 的非負值，有號比較與 src/ 中兩個 uint8 提升成 int 的比較相同；hold_count 為 0 或 1 時遞增後的計數 ≥ 1，一次呼叫就換姿勢。讀位移表在遞增之前，兩者互不影響 |
| 0002b9fe-0002ba17 | src/anim/anicine.c:1258-1262 | 行為相同 | byte 寫 0 到 0x540FC，`INC byte ptr [0x540fd]` 把 pose_idx 加 1（8 位元繞回），`MOVZX` 讀出後與 `MOVZX` 讀的 `[EBX]`（`anim_sheet.frame_count`，uint8）做 `CMP`、`JL` 有號比較，小於就到返回。src/ 在比較成立的分支中把 hold 計數歸零，比較不成立時落到末尾也歸零，所以兩條路都寫 0，編譯器把這次寫入移到比較之前；frame_count 為 0 時 pose_idx 1 不小於 0，倒回 0 |
| 0002ba19-0002ba19 | src/anim/anicine.c:1264-1265 | 行為相同 | byte 寫 0 到 0x540FD：倒回路徑與「最後一個姿勢播完」路徑的共同終點。最後一個姿勢的路徑中 0x540FC 已在 0x2B9FE 寫 0，src/ 第 1265 行的歸零與之相同 |
| 0002ba20-0002ba21 | src/anim/anicine.c:1266 | 行為相同 | 還原 EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
