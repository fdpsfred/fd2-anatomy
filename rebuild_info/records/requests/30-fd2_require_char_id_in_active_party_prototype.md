# 30：fd2_require_char_id_in_active_party 的原型改成回傳 int、角色編號參數改成 uint8

## 提議寫法

- `src/include/util.h` 的 `char fd2_require_char_id_in_active_party(uint32 max_chars, uint32 req_char_id);` 改成 `int fd2_require_char_id_in_active_party(uint32 max_chars, uint8 /* enum char_id */ req_char_id);`。
- `src/util/misc.c` 的定義跟著改：比較寫成 `data_fd2_battle_runtime_char_array_ptr[i + 1].char_id == req_char_id`，寫入寫成 `data_fd2_dialog_last_action_text_id_param = req_char_id + 1;`，結尾 `return found;`（found 仍是 uint8 區域變數）。
- max_chars 維持 uint32 加 `(int32)` 轉型。不新增名稱。Ghidra 的原型在合併後由對齊佇列改成同樣的寫法。

## 理由與 asm 位址（提出者）

- 回傳值：原版 0x31E77 以 `MOVZX EAX,byte ptr [ESP]` 回傳整個 EAX；呼叫者在 0x31CC1、0x31CD2 以 `MOV EDI,EAX` 接收，0x31CC3 `TEST EAX,EAX`、0x31CD4 `CMP EDI,1` 使用整個暫存器。重建版（主線建置 9b35d231）是 `MOV AL,[ESP]`（0x37BDE），呼叫者多一道 `MOVZX EDI,AL`（0x35973、0x35985）。
- req_char_id：原版只以 byte 讀取（0x31DF4、0x31E15 `MOVZX EAX,byte ptr [ESP+0x10]`）。重建版的 uint32 參數在 0x37B78 是 `MOV EAX,[ESP+0x10]` 加 `AND EAX,0xFF`。提出者以 micro.py 實測：參數是 uint8 時整個函式的指令與原版 0x31DC8-0x31E7F 逐條相同，迴圈 0x31DE0-0x31DEF 的暫存器配置也相同；參數維持 uint32、本體寫 `(uint8)req_char_id + 1` 時迴圈的暫存器配置與原版相反。
- `/* enum char_id */` 依 fd2_pin_required_char_to_party_slot1 的慣例，標在 1 byte 寬的參數上。

## 相關的 key

- 函式 fd2_require_char_id_in_active_party @ 0x31DBE：原型在 `src/include/util.h`，定義在 `src/util/misc.c`。
- 呼叫者 fd2_run_recruitment_or_branch_screen（`src/ui_menu/promote.c` 的必要角色檢查，呼叫點 0x31CB9、0x31CCA）。
- 問題帳本第 51 則。
- 紀錄：`data/params_util_misc.md`、`data/consts_char_id.md`、`review/fd2_require_char_id_in_active_party.md`、`review/fd2_run_recruitment_or_branch_screen.md`。

## 提出者

單位 fd2_require_char_id_in_active_party 的改寫者（重看問題帳本第 51 則）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動一起由單位 fd2_require_char_id_in_active_party 在它的 worktree 中做，不在主線先改（理由見下）。

## 審核結果

審核者獨立讀了 0x31DBE-0x31E7F（函式全部）、呼叫者 0x31CA0-0x31CEF，以及 0x321C8-0x321DF（fd2_pin_required_char_to_party_slot1 的開頭，對照慣例）。get_xrefs_to 0x31DBE 只有 0x31CB9、0x31CCA 兩筆，都在 fd2_run_recruitment_or_branch_screen。

| 位址 | 內容 |
| --- | --- |
| 0x31DC8-0x31DD4 | `PUSH EBX`、`SUB ESP,4`；`MOV ECX,[ESP+0xC]` 讀第 1 個參數 max_chars（整個 dword）；`MOV byte ptr [ESP],0` 是 1 byte 的找到旗標 |
| 0x31DD9-0x31DDB | `CMP EDX,ECX`、`JGE`：索引與 max_chars 做有號比較 |
| 0x31DEF-0x31DF9 | `MOVZX EBX,byte ptr [EBX+EAX+8]` 讀第 i+1 筆的 char_id；`MOVZX EAX,byte ptr [ESP+0x10]` 讀第 2 個參數的低 byte；32 位元 `CMP` |
| 0x31E15-0x31E1B | `MOVZX EAX,byte ptr [ESP+0x10]`、`INC EAX`、寫進 0x53AD9（dword） |
| 0x31E77-0x31E7F | `MOVZX EAX,byte ptr [ESP]`、`ADD ESP,4`、`POP EBX`、`RET`：把 byte 旗標零擴展成整個 EAX 回傳 |
| 0x31CB6-0x31CCF | 呼叫者以 `PUSH imm8`、`PUSH EBP` 推兩個 dword，`ADD ESP,8` 清除 |
| 0x31CC1-0x31CC5、0x31CD2-0x31CD7 | `MOV EDI,EAX`、`TEST EAX,EAX`；`MOV EDI,EAX`、`CMP EDI,1`：呼叫者沒有自己零擴展，直接用整個 EAX |
| 0x321D7 | fd2_pin_required_char_to_party_slot1：`MOV CL,byte ptr [ESP+0x14]`，src/ 已宣告成 `uint8 /* enum char_id */` |

判斷：

- 回傳值：callee 自己把 byte 旗標零擴展成 32 位元，呼叫者直接使用整個 EAX。這是回傳 32 位元整數的寫法；回傳 `char` 時零擴展落在呼叫者一側（重建版的 `MOVZX EDI,AL`）。值只有 0 或 1，行為不變，依 original_compiler.md 照原版 asm 選 `int`。
- req_char_id：callee 兩處都只讀參數的低 byte，沒有任何地方讀整個 dword，宣告成 uint8 符合原版的讀法；呼叫者推的是 dword，cdecl 下 uint8 參數同樣佔一個 4 byte 堆疊格，呼叫端不變。1 byte 寬度與 `enum char_id` 相同，依 fd2_pin_required_char_to_party_slot1 的先例加上 `/* enum char_id */`。值的意義（角色編號，取低 byte）不變。
- max_chars 以整個 dword 讀取、有號比較，維持 uint32 加 `(int32)` 轉型不影響指令，接受不改。
- 提出者以 micro.py 量到的指令差別（uint8 參數才能讓迴圈的暫存器配置與原版相同）是寫法選擇的證據，由單位在 worktree 的關卡（組語逐條比對與完整路徑）確認。
- 不能只在主線改 header：只改 `util.h` 的原型而保留 misc.c 的舊定義，兩者的回傳型別與參數型別衝突，建置失敗；同時改 misc.c 會改變 fd2_require_char_id_in_active_party 與呼叫者 fd2_run_recruitment_or_branch_screen 的機器碼，要走完整路徑的關卡，src/ 的這類改動只能經 worktree 與合併佇列。所以這次的通過就是單位 fd2_require_char_id_in_active_party 改 `util.h` 的授權。

交給單位 fd2_require_char_id_in_active_party 在它的 worktree 中一起做的事：

- `src/include/util.h`：原型改成上述寫法。
- `src/util/misc.c`：定義改成上述寫法；標頭中「only the low byte of req_char_id is compared」「stores (req_char_id & 0xFF) + 1」等說法依新的參數型別改寫（參數本身就是 1 byte）。
- `src/ui_menu/promote.c`：fd2_run_recruitment_or_branch_screen 的原始碼不需要改（result_flag 已是 int），但機器碼會變（少掉兩道 `MOVZX EDI,AL`），兩個函式一起走完整路徑的關卡。
- 紀錄：`review/fd2_require_char_id_in_active_party.md` 依新的寫法重寫相關列；`review/fd2_run_recruitment_or_branch_screen.md` 中 0x31CAD-0x31CD2 一列「重建版在兩次呼叫後各多一條 `MOVZX EDI,AL`」的說法改成重建版相同（問題帳本第 51 則已把呼叫者列為連帶走關卡的函式）；`data/params_util_misc.md`「## 型別、長度、邊界與依據」與 `data/consts_char_id.md` 第 25 行中「由詞彙補充請求 30 授權改成」的寫法，在 src/ 改完後改成直接陳述 `uint8 /* enum char_id */ req_char_id`。
- 走完整路徑的關卡後送件；Ghidra 的原型由對齊佇列在合併後改成與 src/ 相同的 `int fd2_require_char_id_in_active_party(uint32 max_chars, uint8 req_char_id)`，與 fd2_pin_required_char_to_party_slot1 在 Ghidra 的做法一致。

## 意義被推翻而受影響的函式

無。回傳值（0 或 1）與參數（角色編號，取低 byte）的意義都沒有改變，只有型別的寬度改成與原版的讀寫方式一致。
