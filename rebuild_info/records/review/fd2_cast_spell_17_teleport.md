# fd2_cast_spell_17_teleport

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002218a-00022194 | src/spell/spelleff.c:432-436 | 行為相同 | 編譯器序言 `PUSH 0x1c` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；只保存 EBX，沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_17_teleport(uint32, uint32, uint32)` 相符；入口 +8 的 `target_count` 沒有任何指令讀取，src/ 也不用它。重建版的探測量同為 0x1c，同樣只保存 EBX |
| 00022195-000221a2 | src/spell/spelleff.c:440 | 行為相同 | 入口 +0xC 的 `p_target_byte` 載入 EBX（之後整個函式都留在 EBX），`MOVZX EAX,byte [EBX]` 零擴充讀陣列第 0 項，推入後呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4` 清除。src/ 寫 `(uint32)*(uint8 *)p_target_byte`，同為 uint8 零擴充 |
| 000221a5-000221b0 | src/spell/spelleff.c:441 | 行為相同 | `PUSH 0x17`（`SPELL_TELEPORT`）與入口 +4 的 `caster`（PUSH EBX 與一次推入後位於 ESP+0xC），呼叫 0x1CA89 fd2_deduct_caster_mp（cdecl 兩個參數：施法者索引、法術編號），`ADD ESP,8` 清除。呼叫前沒有比較施法者的 MP |
| 000221b3-000221c6 | src/spell/spelleff.c:443 | 行為相同 | 從陣列重讀第 0 項（`MOVZX EDX,byte [EBX]`，不沿用 0x22199 讀到的值），`SHL 2`、`ADD`、`SHL 4` 得 ×0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值（在兩次呼叫之後才讀），EAX 是被傳送角色的紀錄。src/ 以 `runtime_char *` 的索引取址、索引寫成再讀一次陣列，重建版同為 `MOVZX EDX,byte [EBX]` 與同一組 ×0x50；不檢查索引 |
| 000221c8-000221e0 | src/spell/spelleff.c:444-449 | 行為相同 | `MOVZX EDX,byte [EAX+0x21]` 零擴充讀 `level`，`MOVZX ECX,byte [EAX+0x20]` 零擴充讀 `job_id`（只讀一次）；`CMP ECX,8`／`JLE`、`CMP ECX,0x19`／`JGE` 是有號比較（值域 0-255，與無號結果相同），職業 9～0x18 才 `ADD EDX,0x1e`（`ADVANCED_JOB_LEVEL_BONUS`）；`IMUL EDX,EDX,0xa` 取低 32 位元後 `ADD [0x53EC8],EDX` 加進 `data_fd2_battle_pending_xp_credit`。src/ 的 `> (int)JOB_BASIC_LAST && < (int)JOB_ADVANCED_END` 編成同樣的 `JLE`／`JGE`，`exp_level * 10` 同為 `IMUL`；等級來自被傳送角色，不是施法者 |
| 000221e6-00022202 | src/spell/spelleff.c:452-454 | 行為相同 | 由右至左推入：`MOVZX` 讀 +1 `pos_y`、+0 `pos_x`（角色目前所在格，在呼叫前讀出），兩個 `PUSH 0xff`（`BATTLE_POS_OFF_MAP`，新 y、新 x），再從陣列重讀第 0 項（`MOVZX EAX,byte [EBX]`）當第 1 個參數；呼叫 0x22253 fd2_animate_warp_teleport_char（cdecl 五個參數：角色索引、新 x、新 y、動畫格 x、動畫格 y），`ADD ESP,0x14` 清除。src/ 的五個引數順序與零擴充相同，重建版的推入順序相同 |
| 00022205-00022205 | src/spell/spelleff.c:456 | 行為相同 | `MOV dword [0x51A83],0` 把 `data_fd2_battle_cursor_overlay_mode` 寫成 `CURSOR_OVERLAY_NONE`（32 位元寫入） |
| 0002220f-00022220 | src/spell/spelleff.c:458-460 | 行為相同 | 推入 0x51CFD `data_fd2_battle_teleport_dest_world_y`、0x51CF9 `data_fd2_battle_teleport_dest_world_x`（各 32 位元，直接從記憶體推入），呼叫 0x12CEA fd2_pan_cursor_to_tile_animated（cdecl 兩個參數 x、y），`ADD ESP,8` 清除。src/ 的 `(int)` 轉型只為了符合原型，推入的是同樣的 32 位元值；不檢查目的格 |
| 00022223-00022244 | src/spell/spelleff.c:464-469 | 行為相同 | 呼叫回來後重讀兩個目的格全域：依序推入 y、x、y、x（動畫格與新座標相同），再從陣列重讀第 0 項（`MOVZX EAX,byte [EBX]`）當第 1 個參數，呼叫 0x22253 fd2_animate_warp_teleport_char，`ADD ESP,0x14` 清除。src/ 四個引數各寫一次全域、第 1 個引數再讀一次陣列，重建版同為四次 `PUSH dword [mem]` 與 `MOVZX EAX,byte [EBX]` |
| 00022247-00022252 | src/spell/spelleff.c:471-472 | 行為相同 | `MOV dword [0x51A83],1` 把 `data_fd2_battle_cursor_overlay_mode` 寫成 `CURSOR_OVERLAY_CURSOR_ONLY`；`POP EBX`、不帶位元組數的 `RET`（呼叫者清除參數），不設定 EAX，對應 void 回傳 |
