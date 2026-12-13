# fd2_animate_spell_hit_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002ba22-0002ba27 | src/anim/anicine.c:1315-1322 | 行為相同 | 編譯器序言 `PUSH 0x38`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述 |
| 0002ba2c-0002ba37 | src/anim/anicine.c:1315-1326 | 行為相同 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0xc` 留三個區域變數（−0x1C last_pose_idx、−0x18 slide_dir、−0x14 jitter_row，與重建版的框架位置相同）；入口 +0x14 的 view 讀進 EBX、入口 +0x20 的 spell_id 讀進 EDI，兩者此後都不再改寫。cdecl、八個參數都在堆疊（`watcom_abi.md`），唯一呼叫點 0x2B059 推入 8 個參數後 `ADD ESP,0x20` 自行清除，0x2B05E 之後不讀 EAX，所以沒有回傳值 |
| 0002ba3b-0002ba56 | src/anim/anicine.c:1328-1333 | 行為相同 | slide_dir 寫 −1（dword）、jitter_row 寫 0（byte）；入口 +0xC 的 cast_pose_sheet 以 `MOVZX` 讀 +0 的 `anim_sheet.frame_count`（uint8 零擴展），`ADD EBX,0x49c0` 把 view 移到 `PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29)`（29×0x280＋0x140＝0x49C0），`DEC EAX` 後以 dword 存進 last_pose_idx。frame_count 為 0 時兩邊都得 −1（0xFFFFFFFF），原樣交給 fd2_blit_indexed_sprite。src/ 就地修改參數 view，與原版把參數暫存器 EBX 加上位移相同 |
| 0002ba59-0002ba75 | src/anim/anicine.c:1334-1336 | 行為相同 | 入口 +4 的 caster_idx 以 SHL 2、ADD、SHL 4 乘 0x50（`RUNTIME_CHAR_SIZE`），加上 0x53A45（`data_fd2_battle_runtime_char_array_ptr`）讀出的陣列起點，`MOVZX` 讀 +6 的 `runtime_char.team`；`TEST`／`JNZ` 等於 0（`TEAM_ENEMY`）時 slide_dir 改成 1。相等比較，號性無關 |
| 0002ba7d-0002ba82 | src/anim/anicine.c:1339 | 行為相同 | 第一個迴圈 frame（ESI）＝1，`JMP` 到 0x2BB22 先檢查條件 |
| 0002ba87-0002baa0 | src/anim/anicine.c:1349-1350 | 行為相同 | EBP＝spell_id，由後往前推入 `CAST_PHASE_HIT_BACK`（4）、`COMPOSITE_AREA_PITCH`（0x280）、view（EBX）、入口 +8 的 spell_effect_sheet、入口 +4 的 caster_idx，`CALL [EBP*4+0x523B9]`（`data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id]`），`ADD ESP,0x14`；回傳的 EAX 不讀，src/ 也不用回傳值 |
| 0002baa3-0002bab8 | src/anim/anicine.c:1351-1352 | 行為相同 | 推入 `RLE_PALETTE_OP_PASSTHROUGH`（−1）、0x280、view、last_pose_idx（框架 −0x1C 的 dword）、cast_pose_sheet（入口 +0xC），呼叫 fd2_blit_indexed_sprite（0x2935B）並清除 0x14；參數順序與值與 src/ 相同 |
| 0002babb-0002bad8 | src/anim/anicine.c:1353-1355 | 行為相同 | 推入 −1、0x280 後以 `IMUL EAX,ESI,0x23`、`IMUL EAX,[slide_dir]` 算 frame×0x23×slide_dir（32 位元有號乘法，低 32 位元與 src/ 的 int 乘法相同），加 view 後推入，再推 0 與入口 +0x10 的 target_idle_sheet，呼叫 fd2_blit_indexed_sprite 並清除 0x14 |
| 0002badb-0002baf2 | src/anim/anicine.c:1356-1357 | 行為相同 | EBP 仍是 spell_id，同一個處理表項目以 `CAST_PHASE_HIT_FRONT`（5）呼叫，其餘參數同 0x2BA89；回傳值不讀 |
| 0002baf5-0002bb14 | src/anim/anicine.c:1358 | 行為相同 | 推入 `SCREEN_HEIGHT`、`SCREEN_WIDTH`、`COMPOSITE_AREA_PITCH`、view、`SCREEN_PITCH`、`SCREEN_BASE`（0xA0000），呼叫 fd2_blit_rectangle（0x11EB0）並清除 0x18：把 view 起的 320×200 推到 VGA 畫面 |
| 0002bb17-0002bb1e | src/anim/anicine.c:1359 | 行為相同 | fd2_wait_n_bios_ticks(1)（0x17AA9），清除 4 |
| 0002bb21-0002bb25 | src/anim/anicine.c:1339 | 行為相同 | `INC ESI`，`CMP ESI,5`／`JGE` 離開第一個迴圈；有號比較與 src/ 的 int `frame < 5` 相同，共執行 frame＝1～4 四次 |
| 0002bb27-0002bb2f | src/anim/anicine.c:1342 | 行為相同 | spell_id（EDI）與 7（`SPELL_DIVINE_THUNDER`）、3（`SPELL_SKYFIRE`）做相等比較，任一相等就 `JZ` 到 0x2BB57 的抖動路徑，兩者都不等才往下執行一般複製；src/ 的 `!=`／`&&` 條件與 if／else 的先後依原版寫成同一個版面，相等比較，號性無關 |
| 0002bb31-0002bb52 | src/anim/anicine.c:1343 | 行為相同 | 推入 0xC8、0x140、0x140、入口 +0x18 的 backbuf、0x280、view，呼叫 fd2_blit_rectangle（0x2BB4A，抖動路徑也跳到這條 CALL）並清除 0x18，`JMP 0x2BA87` 進入畫格本體 |
| 0002bb57-0002bb88 | src/anim/anicine.c:1345-1347 | 行為相同 | `XOR byte ptr [jitter_row],1`（8 位元，在 0 與 1 間交替），推入 0xC8、0x140、0x140、backbuf、0x280 後以 `MOVZX` 讀 jitter_row、SHL 2、ADD、SHL 7 乘 0x280，view 減去它推入，`JMP 0x2BB4A` 共用呼叫；即 view−jitter_row×`COMPOSITE_AREA_PITCH`，與 src/ 的 uint32 運算相同 |
| 0002bb8a-0002bb8f | src/anim/anicine.c:1363 | 行為相同 | 第二個迴圈 frame（ESI）＝4，`JMP` 到 0x2BC2F 先檢查條件；jitter_row 不重設，沿用第一個迴圈結束時的值，src/ 同樣不重設 |
| 0002bb94-0002bbad | src/anim/anicine.c:1371-1372 | 行為相同 | 同 0x2BA87：EBP＝spell_id，以 `CAST_PHASE_HIT_BACK` 呼叫處理表項目，回傳值不讀 |
| 0002bbb0-0002bbc5 | src/anim/anicine.c:1373-1374 | 行為相同 | 同 0x2BAA3：畫 cast_pose_sheet 的第 last_pose_idx 張 |
| 0002bbc8-0002bbe5 | src/anim/anicine.c:1375-1377 | 行為相同 | 同 0x2BABB，精靈表改為入口 +0x1C 的 next_target_idle_sheet（四次 PUSH 後 `[ESP+0x48]`）；frame 從 4 遞減，精靈往起點滑回 |
| 0002bbe8-0002bbff | src/anim/anicine.c:1378-1379 | 行為相同 | 同 0x2BADB：以 `CAST_PHASE_HIT_FRONT` 呼叫處理表項目，回傳值不讀 |
| 0002bc02-0002bc21 | src/anim/anicine.c:1380 | 行為相同 | 同 0x2BAF5：把 view 起的 320×200 推到 VGA 畫面 |
| 0002bc24-0002bc2b | src/anim/anicine.c:1381 | 行為相同 | fd2_wait_n_bios_ticks(1)，清除 4 |
| 0002bc2e-0002bc31 | src/anim/anicine.c:1363, src/anim/anicine.c:1383 | 行為相同 | `DEC ESI`，`TEST ESI,ESI`／`JL` 小於 0 時離開：有號比較與 src/ 的 int `frame >= 0` 相同，共執行 frame＝4～0 五次。離開時跳到 fd2_play_class_promotion_cinematic 的尾段 0x2A5C8（`ADD ESP,0xc`、還原 EBP、EDI、ESI、EBX、`RET`），與本函式的序言相符；重建版有自己的同樣尾段，行為相同 |
| 0002bc37-0002bc3f | src/anim/anicine.c:1364 | 行為相同 | 同 0x2BB27：spell_id 等於 7 或 3 時跳到 0x2BC67 |
| 0002bc41-0002bc62 | src/anim/anicine.c:1365 | 行為相同 | 同 0x2BB31：backbuf 複製到 view（CALL 在 0x2BC5A），`JMP 0x2BB94` 進入畫格本體 |
| 0002bc67-0002bc98 | src/anim/anicine.c:1367-1369 | 行為相同 | 同 0x2BB57：jitter_row 交替後複製到 view−jitter_row×0x280，`JMP 0x2BC5A` 共用呼叫 |
