# 38：fd2_execute_ai_item_use 的原型改成回傳 int、第 2 個參數改名 team

## 提議寫法

- `src/include/battle.h` 的 `void fd2_execute_ai_item_use(uint32 char_idx, uint32 ctx);` 改成 `int fd2_execute_ai_item_use(uint32 char_idx, uint32 team);`。參數名與同一區的 fd2_attack_action_dispatch、fd2_execute_ai_offensive_spell、fd2_execute_ai_physical_attack 一致。
- `src/battle/btl_ai.c` 的定義跟著改成 `int fd2_execute_ai_item_use(uint32 caster_idx, uint32 team)`，結尾加上 `return 0;`。
- 不新增名稱。Ghidra 的原型在合併後由對齊佇列改成同樣的寫法。

## 理由與 asm 位址（提出者）

- 原版在 0x15307 以 `XOR EAX,EAX` 回傳 0，接著是 0x15309 的結尾（`ADD ESP,0x24`、四個 `POP`、`RET`）。重建版宣告成 void，少了這一條指令；提出者在 worktree 建置後以 fndiff 比對，這是本函式與原版唯一的差別（原版 199 條、重建版 198 條，其餘逐條相同）。
- 呼叫者只有 fd2_attack_action_dispatch 的兩個呼叫點，都不讀回傳值，呼叫者的機器碼不變。
- 依 original_compiler.md，行為相同的寫法照原版 asm 選；先例是請求 30 把 fd2_require_char_id_in_active_party 改成回傳 int。
- 第 2 個參數：0x1509B 判斷它是否為 0（`TEAM_ENEMY`）；兩個呼叫點原樣轉傳 fd2_attack_action_dispatch 的第 2 個參數，該參數在 header 已叫 team。

## 相關的 key

- 函式 fd2_execute_ai_item_use @ 0x15055：原型在 `src/include/battle.h`，定義在 `src/battle/btl_ai.c`。
- 呼叫者 fd2_attack_action_dispatch @ 0x14EF0，呼叫點 0x15006、0x15039。
- 工作包第 1 階段後續事項第 456 則。
- 紀錄：`functions/fd2_execute_ai_item_use.md` 的「回傳值 EAX」一項與痕跡候選。`data/` 中沒有陳述本函式回傳型別的紀錄。

## 提出者

單位 fd2_execute_ai_item_use 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動一起由單位 fd2_execute_ai_item_use 在它的 worktree 中做，不在主線先改（理由見下）。

## 審核結果

審核者獨立讀了 0x15055-0x150A7（開頭到參數判斷）、0x152F0-0x15310（結尾）與呼叫者 0x14FF8-0x15054。get_xrefs_to 0x15055 只有 0x15006、0x15039 兩筆，都在 fd2_attack_action_dispatch；0x15307 沒有任何跳入，只由前一條指令順序執行到。

| 位址 | 內容 |
| --- | --- |
| 0x1505F-0x15063 | `PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP`、`SUB ESP,0x24`：入口後堆疊深 0x34，第 1 個參數在 `[ESP+0x38]`、第 2 個在 `[ESP+0x3C]` |
| 0x15066 | `MOV EBP,[ESP+0x38]`：第 1 個參數（施用者索引） |
| 0x1509B-0x150A0 | `CMP dword ptr [ESP+0x3C],0`、`JNZ`：第 2 個參數整個 dword 與 0 比較，0 時把道具的 `target_side` 反轉（0x150A2 起） |
| 0x15307 | `XOR EAX,EAX`：回傳 0 |
| 0x15309-0x15310 | `ADD ESP,0x24`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`（fd2_display_dialog_scene 0x164E3、fd2_draw_spell_selection_list 0x1CFA8 也跳到這個共用結尾，跳進的是 0x15309，不經過 0x15307） |
| 0x15004-0x1500B | `PUSH EDI`、`PUSH ESI`、`CALL 0x15055`、`JMP 0x1503E`：不讀 EAX |
| 0x15037-0x1503E | `PUSH EDI`、`PUSH ESI`、`CALL 0x15055`、`ADD ESP,8` |
| 0x15041-0x1504B | 清 0x51A83 後 `MOV EAX,1`：呼叫者自己的回傳值覆寫 EAX，兩條路徑都沒讀過本函式的 EAX |

判斷：

- 回傳值：本函式在唯一的結尾前明確把 EAX 設成 0，這是 `return 0;` 的寫法，void 函式不會產生這條指令。呼叫者不讀，行為相同，依 original_compiler.md 照原版 asm 選 `int`。呼叫者的原始碼不必改；機器碼由單位在 worktree 的關卡確認不變。
- 第 2 個參數：兩個呼叫點推入的 EDI 就是 fd2_attack_action_dispatch 的第 2 個參數（header 宣告為 `uint32 team`），本函式只拿它與 0 比較，與 fd2_execute_ai_offensive_spell 的同一寫法（params_battle_btl_aitg.md 第 1 項列出的 0x150AA、0x15340）相同。名稱 team 符合；這是把 header 中沒有意義的 `ctx` 換成已在同一區使用的名稱，沒有推翻任何先前的說法（fd2_attack_action_dispatch 等定義中的 `ctx_flag` 只是定義內的參數名，header 已是 team）。
- 不能只在主線改 header：只把 `battle.h` 的原型改成回傳 int 而保留 btl_ai.c 的 void 定義，兩者衝突，建置失敗；同時改 btl_ai.c 會改變本函式的機器碼（多一條 `XOR EAX,EAX`），要走完整路徑的關卡，只能經 worktree 與合併佇列。所以這次的通過就是單位 fd2_execute_ai_item_use 改 `battle.h` 這一行的授權。

交給單位 fd2_execute_ai_item_use 在它的 worktree 中一起做的事：

- `src/include/battle.h`：原型改成 `int fd2_execute_ai_item_use(uint32 char_idx, uint32 team);`。
- `src/battle/btl_ai.c`：定義改成 `int fd2_execute_ai_item_use(uint32 caster_idx, uint32 team)`，函式內的 `ctx_flag` 改成 `team`，結尾加 `return 0;`；標頭中「ctx_flag == 0 -> AI usage」「Caller discards the result (Ghidra: returns int 0)」等說法依新寫法改寫（team 為 `TEAM_ENEMY` 時反轉 `target_side`；回傳 0，呼叫者不用）。
- 紀錄：`functions/fd2_execute_ai_item_use.md` 與本函式的 review 紀錄依新寫法更新相關列。
- 走完整路徑的關卡後送件；Ghidra 的原型由對齊佇列在合併後改成 `int fd2_execute_ai_item_use(uint32 caster_idx, uint32 team)`。

## 意義被推翻而受影響的函式

無。回傳值原本就固定為 0 且沒人使用；第 2 個參數的意義（行動方隊伍）與呼叫者 header 的說法一致，只是 header 中的名稱由 `ctx` 換成 team。
