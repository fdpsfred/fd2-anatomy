# fd2_resolve_terrain_for_aoe_targets

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002b5e1-0002b5f1 | src/battle/btl_aitg.c:884-890 | 行為相同 | 堆疊探測 `PUSH 0x24`／`__CHK`、保存 ESI、EDI、EBP，`SUB ESP,0x8` 配置 8 byte 的 `tile_info tile`；第 2 個堆疊參數（入口 +8）`target_idx_array` 載入 EBP，全程不變；`-3s` 堆疊呼叫，與原型 `uint32 (int, uint8 *)` 相符 |
| 0002b5f5-0002b5fb | src/battle/btl_aitg.c:892-893 | 行為相同 | 讀 dword `data_fd2_chapter_current_chapter_id`（0x53C03）當索引，MOVZX 讀 `data_fd2_chapter_combat_cinematic_default_terrain_table`（0x52363）的 byte，零擴展存進 EDI＝`backdrop`（uint32） |
| 0002b602-0002b609 | src/battle/btl_aitg.c:894 | 行為相同 | 第 1 個堆疊參數（入口 +4）`target_count` 讀進 ESI 後 DEC，`TEST`／`JL` 是有號比較 `i >= 0`；`target_count` ≤ 0 時 i ≤ −1，迴圈 0 次直接到 0x2B650；`i--` 在 0x2B606 與條件共用同一段 |
| 0002b60b-0002b61e | src/battle/btl_aitg.c:895 | 行為相同 | `target_idx_array[i]` 以 MOVZX 讀無號 byte，乘 0x50（SHL 2、ADD、SHL 4＝`runtime_char` 的大小）加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的值，得 `target` |
| 0002b620-0002b631 | src/battle/btl_aitg.c:896-897 | 行為相同 | 由右而左推入 `&tile`（ESP，即入口 −0x14）、`target->pos_y`（+1，MOVZX）、`target->pos_x`（+0，MOVZX），呼叫 `fd2_read_tile_attribute_at_pos`（0x12E38），呼叫者以 `ADD ESP,0xC` 清除 |
| 0002b634-0002b643 | src/battle/btl_aitg.c:898 | 行為相同 | 重讀 `target_idx_array[i]`（MOVZX，零擴展成 uint32）推入，呼叫 `fd2_check_char_is_flying`（0x1F183），`ADD ESP,4` 清除；回傳值為 0 時直接跳到指定（`\|\|` 左項成立即短路，不再測右項） |
| 0002b645-0002b647 | src/battle/btl_aitg.c:899 | 行為相同 | 回傳非 0 時才測 `backdrop == 0`（TEST EDI,EDI）：非 0 時跳回迴圈的遞減，不指定 |
| 0002b649-0002b64e | src/battle/btl_aitg.c:900-902 | 行為相同 | MOVZX 讀 `tile` +6＝`tile.attr.cinematic_terrain`（`tile_info.attr` 在 +4、`cinematic_terrain` 在 `tile_attribute` +2），零擴展存進 `backdrop`；JMP 回 0x2B606 遞減 |
| 0002b650-0002b658 | src/battle/btl_aitg.c:903-904 | 行為相同 | `MOV EAX,EDI` 以整個 dword 回傳 `backdrop`（高 24 位元為 0），釋放 8 byte、還原 EBP、EDI、ESI，`RET` 由呼叫者清除參數；不寫任何全域、沒有 I/O 與亂數 |
