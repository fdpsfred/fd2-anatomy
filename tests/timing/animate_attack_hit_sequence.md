# 攻擊命中動畫的逐次呼叫計數

`fd2_animate_attack_hit_sequence(attacker_idx, defender_idx)`（`src/anim/anicombt.c`，原版 0x1E98C）是時序敏感的一般 C 函式：快速模式的攻擊動畫，每一步直接在畫面上畫命中精靈，只等 `delay(80)`（0x1EA8D）就還原，本函式的指令直接加進每一步的長度。執行的路徑取決於武器的道具種類所選的腳本（步數，以及哪幾步沒有音效）與命中旗標。

驅動：CH12 待命快照，以 0 號單位為防禦者（在戰場視窗內），攻擊者取七個單位，已裝備武器的種類是多件武器共用的全部七種（1、3～8），涵蓋腳本池的全部六筆腳本；先以命中、再以沒有命中各呼叫一輪。其餘 12 種武器（9～20，例如光束劍與怪物的天生武器）各只有一件，用的也是這六筆腳本，沒有新的路徑，所以不另外呼叫。

| 攻擊者 | 武器種類 | 腳本（步數；有音效的步，從 0 起算） |
| --- | --- | --- |
| 0 | `ITEM_TYPE_SWORD` 1 | +0（6；第 1 步） |
| 2 | `ITEM_TYPE_SPEAR` 3 | +13（6；第 0～2 步） |
| 4 | `ITEM_TYPE_AXE` 4 | +26（6；第 1 步） |
| 5 | `ITEM_TYPE_BOW` 5 | +39（8；第 0～2 步） |
| 11 | `ITEM_TYPE_STAFF` 6 | +56（8；第 0～2 步） |
| 9 | `ITEM_TYPE_CLAW` 7 | +73（5；第 1 步） |
| 3 | `ITEM_TYPE_MECH_ARM` 8 | +56（8；第 0～2 步） |

命中時第 0 步畫剪影（0x1EA47）、第 1 步畫回原色（0x1EAFC），其餘各步兩個條件都不成立；沒有命中時，有音效的步改播音效 4（0x1EA16），剪影與原色都不畫。兩輪合起來，本函式的每條指令與每個條件跳躍的兩個方向都走到。

不執行的函式：

| 函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT |
| `malloc` | 回傳測試緩衝區 0 | `fd2_alloc_and_blit_indexed_sprite_chunk` 在 0x15F4C 配置備份緩衝區；CRT 搜尋空閒區塊的次數取決於 heap 的狀態（0x3D2A5-0x3D2C0），與本函式無關。回傳的位址不影響路徑，每一步都先還原才配置下一塊，所以可以共用同一個緩衝區 |
| `free` | 無 | 釋放上一列的區塊（0x15E94）；測試緩衝區不是 heap 的區塊，不能交給它 |
| `fd2_play_sfx_with_handle` | 無 | 有音效驅動時進入 AIL 音效程式庫；待命快照沒有音效驅動（0x53EF1 是 0），也沒有載入快速模式的音效庫（0x53B0F 是 0）。沒有回傳值，不寫本函式讀的狀態 |
| `fd2_paint_char_sprite_at_world_with_mode` | 無 | 有自己的計數規格（`paint_char_sprite_at_world_with_mode.md`），沒有回傳值 |

取武器與腳本的四個查詢函式、`fd2_alloc_and_blit_indexed_sprite_chunk` 與 `fd2_cleanup_dialog_sprite_buffer` 照常執行並計入；精靈表 `data_fd2_resource_effect_sheet_ptr` 是遊戲啟動時載入的那一張。原版的 `fd2_alloc_and_blit_indexed_sprite_chunk` 多一條進入共用尾段的 `JMP`（0x15F7F，`epilogue`）。本函式自己以 0x1EAAD 的 `JGE` 直接跳到共用結尾（0x1317D），重建版的 `JGE` 跳到同一個檔中前一個函式 `fd2_animate_combat_hit_with_hp_drain` 的相同結尾，條數相同。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_attack_hit_sequence` | 兩個參數的值與命中旗標 | 攻擊者決定武器與腳本（0x1E9A3-0x1E9D3），防禦者決定精靈位置（0x1E9DA-0x1EA0C），旗標決定音效與閃爍（0x1EA32、0x1EAC5、0x1EADA）；單位資料兩邊的快照相同 |
| `fd2_get_attack_anim_pattern_for_weapon` | 參數的值 | 使結果列出每次呼叫的武器種類 |

```timing
snapshots idle 12
# hit
set data_fd2_battle_last_hit_or_miss_flag 0x00
call fd2_animate_attack_hit_sequence 0 0
call fd2_animate_attack_hit_sequence 2 0
call fd2_animate_attack_hit_sequence 4 0
call fd2_animate_attack_hit_sequence 5 0
call fd2_animate_attack_hit_sequence 11 0
call fd2_animate_attack_hit_sequence 9 0
call fd2_animate_attack_hit_sequence 3 0
# miss
set data_fd2_battle_last_hit_or_miss_flag 0x01
call fd2_animate_attack_hit_sequence 0 0
call fd2_animate_attack_hit_sequence 2 0
call fd2_animate_attack_hit_sequence 4 0
call fd2_animate_attack_hit_sequence 5 0
call fd2_animate_attack_hit_sequence 11 0
call fd2_animate_attack_hit_sequence 9 0
call fd2_animate_attack_hit_sequence 3 0
marker delay
stub malloc eax=buf0
stub free
stub fd2_play_sfx_with_handle
stub fd2_paint_char_sprite_at_world_with_mode
track fd2_animate_attack_hit_sequence arg0:v arg1:v mem:data_fd2_battle_last_hit_or_miss_flag+0:1
track fd2_get_attack_anim_pattern_for_weapon arg0:v
epilogue fd2_alloc_and_blit_indexed_sprite_chunk
```
