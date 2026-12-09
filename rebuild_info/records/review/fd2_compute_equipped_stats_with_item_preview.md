# fd2_compute_equipped_stats_with_item_preview

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002efb7-0002efbc | src/ui_menu/status.c:28-31 | 行為相同 | 編譯器序言 `PUSH 0x2C`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值 |
| 0002efc1-0002efc5 | src/ui_menu/status.c:28-41 | 行為相同 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0x14` 配置區域變數（紀錄位址、預覽類型、AP、命中、閃避五個 4 byte；DP 留在 EBP）；沒有記憶體寫入 |
| 0002efc8-0002efd7 | src/ui_menu/status.c:43-44 | 行為相同 | 推入入口 +8 的 item_id 呼叫 fd2_get_item_effect_entry（0x4E56C），`ADD ESP,4` 由呼叫者清除；回傳指標 +0 的 `type` 以 `MOVZX` 零延伸後存成 32 位元的 preview_type，src/ 的 `(int)preview_effect->type` 由 uint8 提升，值相同（0～255） |
| 0002efdb-0002eff1 | src/ui_menu/status.c:46 | 行為相同 | 入口 +4 的 char_idx 以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`sizeof(runtime_char)`），加到 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 讀出的指標，結果存在 [ESP]，即 `unit`；不檢查範圍，32 位元乘法溢位時兩邊同樣回繞 |
| 0002eff4-0002effe | src/ui_menu/status.c:47 | 行為相同 | `unit->base_ap`（+0x37）與 `preview_effect->ap`（+1）都以 `MOVSX` 由 int16 有號延伸後相加，存成 32 位元的 ap |
| 0002f002-0002f00d | src/ui_menu/status.c:48 | 行為相同 | 讀回 `unit`，`unit->base_dp`（+0x39）與 `preview_effect->dp`（+5）都以 `MOVSX` 有號延伸後相加，dp 之後一直留在 EBP |
| 0002f00f-0002f01d | src/ui_menu/status.c:49 | 行為相同 | `unit->base_dx`（+0x3E）與 `preview_effect->ht`（+3）都以 `MOVSX` 有號延伸，`LEA EDI,[EDX+ESI]` 相加後存成 hit；EDX 仍保有 base_dx |
| 0002f021-0002f027 | src/ui_menu/status.c:50 | 行為相同 | `preview_effect->ev`（+7）以 `MOVSX` 有號延伸後加到 EDX 中同一個 base_dx，存成 evade；src/ 再讀一次 `unit->base_dx`，中間沒有寫入，值相同 |
| 0002f02b-0002f033 | src/ui_menu/status.c:52 | 行為相同 | slot_idx（EDI）由 0 開始，0x2F02F `INC`，`CMP EDI,8`／`JGE` 是有號比較；src/ 的 slot_idx 是 int、上限寫成 `(int)INVENTORY_SLOT_COUNT`（8），固定跑 8 次；0x2F050、0x2F066、0x2F06E、0x2F08E 跳回 0x2F02F 都經過遞增 |
| 0002f035-0002f03b | src/ui_menu/status.c:53 | 行為相同 | `LEA EAX,[EDI+EDI]` 得 slot_idx×2（`sizeof(inventory_slot)`），加 `unit` 與 0xA（`offsetof(runtime_char, inventory)`）得第 slot_idx 格的位址，放在 ESI |
| 0002f03e-0002f04a | src/ui_menu/status.c:54 | 行為相同 | 格的 +1 `item_id` 以 `MOVZX` 零延伸後推入，呼叫 fd2_get_item_effect_entry，`ADD ESP,4` 清除；每一格都呼叫，在測試旗標之前，src/ 的順序相同。0x2F048 `MOV EDX,EAX` 寫入的 EDX 在被讀之前就由 0x2F059、0x2F068 或 0x2F070 覆寫，沒有作用 |
| 0002f04d-0002f050 | src/ui_menu/status.c:55-57 | 行為相同 | `TEST byte ptr [ESI],0x40`：格的 +0 `flags` 沒有 `SLOT_EQUIPPED` 位元時 `JZ` 換下一格；只看這一個位元，其他位元不影響。src/ 寫成 `slot->flags & (int)SLOT_EQUIPPED`（`src_conventions.md` 的 enum 常數遮罩寫法），測試的是同一個位元 |
| 0002f052-0002f06e | src/ui_menu/status.c:60-63 | 行為相同 | 四個比較都是與 0x14（`ITEM_TYPE_WEAPON_LAST`）的 32 位元有號比較：preview_type ≤ 0x14（0x2F057 `JG` 不成立）而且 `slot_effect->type`（`MOVZX` 零延伸）> 0x14（0x2F05F `JG`）時加總；否則 preview_type > 0x14（0x2F066 `JLE` 不成立）而且格的類型 ≤ 0x14（0x2F06E `JG` 不成立）時加總，其餘換下一格。src/ 的兩邊都是 int、常數寫成 `(int)ITEM_TYPE_WEAPON_LAST`，短路順序與 asm 相同；只在走到的那一側讀 `slot_effect->type` |
| 0002f070-0002f08e | src/ui_menu/status.c:64-69 | 行為相同 | `slot_effect` 的 `ap`（+1）、`dp`（+5）、`ht`（+3）、`ev`（+7）各以 `MOVSX` 有號延伸後，依序加到 ap（[ESP+0xC]）、dp（EBP）、hit（[ESP+0x10]）、evade（[ESP+8]），32 位元加法；然後 `JMP` 回 0x2F02F |
| 0002f090-0002f0a8 | src/ui_menu/status.c:71-74 | 行為相同 | 入口 +0xC 的 stats_out 放在 EDX，四個 32 位元合計不截斷地寫到 +0 `ap`、+4 `dp`、+8 `hit`、+0xC `evade`；除此之外函式沒有記憶體寫入 |
| 0002f0ab | src/ui_menu/status.c:75 | 行為相同 | `JMP 0x2D7B5`：跳到與 fd2_animate_chapter_intro_dialog_wings 共用的尾段（`ADD ESP,0x14`、還原 EBP、EDI、ESI、EBX、`RET`），是編譯器的尾段合併；不清除參數（cdecl），沒有回傳值 |
