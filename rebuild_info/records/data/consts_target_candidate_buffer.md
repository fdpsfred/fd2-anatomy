# consts_target_candidate_buffer
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

一個常數：候選目標緩衝區的大小。玩家選普通攻擊的對象、選「給予道具」的對象，以及 AI 替物理攻擊評分時，都先向堆積配置一塊 100 byte 的緩衝區，交給 `fd2_compute_aoe_targets`（0x14818）填入「範圍內符合條件的單位」在 `runtime_char` 陣列中的索引（每項 1 byte），用完就釋放。三處配置的大小都是同一個數 0x64（100）。

新增一組列舉常數 `enum target_candidate_buffer`，放在 `src/include/battle.h`（緩衝區由 src/battle/ 的 `fd2_compute_aoe_targets` 填寫；Ghidra 型別放 `/fd2/battle`）：

| 常數 | 值 | 意義 |
| --- | --- | --- |
| TARGET_CANDIDATE_BUFFER_SIZE | 100 | 向堆積配置的候選目標緩衝區的 byte 數；每項是 1 byte 的 `runtime_char` 陣列索引，所以也是它能容納的候選數 |

三筆紀錄的 asm 都逐筆讀過，都是 `PUSH 0x64` 緊接 `CALL malloc`（0x36D16），回傳的位址當 `fd2_compute_aoe_targets` 的第 3 個參數（輸出緩衝區）：

- `fd2_ai_score_physical_attack`：0x1437A `PUSH 0x64`、0x1437C 呼叫 malloc、0x14384 把位址存進 [ESP+0x34]；0x1443C 把它推成 `fd2_compute_aoe_targets` 的第 3 個參數（0x14448 呼叫）；0x1450C-0x14512 以「位址 + 內層迴圈索引」逐 byte 讀回單位索引，索引小於回傳的目標數（0x14502-0x14506）；0x1459F-0x145A3 釋放。
- `fd2_player_inline_action_menu_dispatch`：0x18F41 `PUSH 0x64`、0x18F43 呼叫 malloc、0x18F48 位址放 ESI；0x18F5D 推成 `fd2_compute_aoe_targets` 的第 3 個參數（0x18F6A 呼叫）；0x18F72-0x18F76 把同一個位址與回傳的目標數交給 `fd2_wait_for_action_target_input`（模式 0）；0x18F8E-0x18F8F 釋放。
- `fd2_item_command_menu_dispatch`：0x1BEB0 `PUSH 0x64`、0x1BEB2 呼叫 malloc、0x1BEB7 位址放 EDI；0x1BEC2 推成 `fd2_compute_aoe_targets` 的第 3 個參數（0x1BECF 呼叫，範圍 1、陣營條件 3）；0x1BED7-0x1BEDB 把同一個位址與回傳的目標數交給 `fd2_wait_for_action_target_input`（模式 3）；0x1BF0C-0x1BF0D 釋放。

第 1 階段的三種說法（「目標單位索引緩衝區」「給予對象候選索引緩衝區」「候選目標緩衝區」）只是依所在函式的用途取的稱呼，緩衝區的內容、填寫者與每項的寬度都相同，同義，用同一個名稱。

裁決的幾處：

- **具名，而不是保留字面。** 100 等於緩衝區的長度（`named_const` 的定義中「等於陣列或結構長度的數」），三處是同一種緩衝區，以同一個名稱表示。
- **值寫成十進位 100。** src/ 三處原本都寫成 `malloc(100)`，asm 的立即數只有值、沒有進位制；沿用 src/ 的寫法。
- **不寫成由其他常數組成的算式。** 緩衝區每項 1 byte、最多寫入「單位數」項（見下一節），而戰鬥單位陣列的容量是 `BATTLE_CHAR_CAPACITY`（0x60 = 96）。100 比 96 多 4，asm 中沒有任何指令把 100 與 0x60 連在一起；「100 是取一個放得下全部 96 個單位的整數」是推論，只有算術依據，所以值直接寫 100。
- **不設計 struct 或陣列型別。** 緩衝區是 malloc 得到的 byte 陣列，沒有欄位；src/ 的區域變數（`pTarget_id_buf`、`target_ids_buf`、`give_buf`）的型別不屬於本單位。
- **只涵蓋向堆積配置的三處。** 其他呼叫者把堆疊上的陣列交給 `fd2_compute_aoe_targets`，大小各不相同（見「交出的事項」），那些大小是堆疊框架的版面，不是立即數，本單位不替它們命名。

## 型別、長度、邊界與依據

- 常數是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum target_candidate_buffer */` 註記，也不影響任何版面。Watcom 9.5a 把 enum 常數當立即數，`malloc(TARGET_CANDIDATE_BUFFER_SIZE)` 與 `malloc(100)` 產生相同的 `PUSH 0x64`，FD2.EXE 不變。
- 沒有用在比較：三筆都是呼叫引數（`PUSH 0x64`），沒有「enum 常數用在有號比較時要轉型」的地方。
- 每項的寬度 1 byte：`fd2_compute_aoe_targets` 在 0x149DF-0x149E6 以「緩衝區位址 + 已找到的個數」寫入 `MOV byte ptr [EAX],BL`（BL 是單位索引），0x149E8 個數加 1；緩衝區位址是 0 時不寫（0x149D8-0x149DD）。讀回的一方都以 `MOVZX` 讀 1 byte：0x14512、`fd2_wait_for_action_target_input` 的 0x115FA（第 0 項）與 0x11784（第 ESI 項）。
- 邊界：`fd2_compute_aoe_targets` 的單位迴圈從 0 數到 `data_fd2_battle_party_member_count`（0x53BEB）為止（0x14940-0x1494B），每個單位最多寫入一項，函式中沒有任何指令拿寫入的個數與緩衝區大小比較。所以寫入的項數上限是 0x53BEB 的值，緩衝區大小 100 沒有被任何指令檢查；「0x53BEB 不超過戰鬥陣列容量 0x60，所以 100 byte 一定夠」是推論（依據是 `runtime_char` 紀錄中戰鬥陣列以 `BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE` 配置，本單位沒有另外核對 0x53BEB 的全部寫入者）。
- `fd2_wait_for_action_target_input` 只讀不寫，讀的索引小於候選數（0x11779-0x1177E 加 1 後等於候選數就歸 0），候選數為 0 時不讀（0x115EE-0x115F0、0x11775-0x11777）。
- 以 `PUSH 0x64` 緊接 `CALL 0x36D16` 的樣式在 src/ 對應 `malloc(100)`；src/ 中 `malloc(100)` 只有三處（`src/battle/btl_aisc.c`、`src/ui_menu/menu.c`、`src/ui_menu/status.c`），正好是這三筆。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有分派給本單位的事項。已 commit 的其他設計紀錄中，只有 `data/runtime_char.md` 提到本單位：它把 `param:malloc#0` 值 0x64 的一組（I:0001437a:0、I:00018f41:0、I:0001beb0:0）退回給本單位，三筆都在本單位的候選中，已在「決定」表認領；各紀錄的「交出的事項」中沒有交給本單位、或提到這三個 key 與位址的項目。

## 重大翻案

無

## 交出的事項

- 逐函式改寫（`fd2_spell_selection_menu_main`）：這個函式把堆疊上框架 −0xE8 起 0x64 byte 的陣列當候選目標緩衝區，交給 `fd2_compute_aoe_targets` 與 `fd2_wait_for_action_target_input`（位置依 `functions/fd2_spell_selection_menu_main.md`「只以位址傳出的堆疊實體」：0x1D1B8、0x1D1D1、0x1D200 等），大小與本單位的常數相同。`src/spell/spellsel.c` 的 `uint8 target_buf[100]` 可以改寫成 `uint8 target_buf[TARGET_CANDIDATE_BUFFER_SIZE]`，值不變。「兩者在原始碼是同一個常數」是推論：堆疊陣列的大小只能從框架版面看出，沒有立即數。同一函式緊接著的 `drops_buf[100]`（框架 −0x84 起 0x64 byte，每筆 3 byte 的死亡掉落紀錄）是另一種緩衝區，不適用這個名稱。
- 知識庫翻新（`fd2_compute_aoe_targets` 的說明）：這個函式不檢查輸出緩衝區的大小（0x14940-0x149EB，寫入項數的上限是 0x53BEB 的單位數），而呼叫者準備的緩衝區大小不一：向堆積配置的三處是 100 byte；`fd2_item_command_menu_dispatch` 使用道具的分支用堆疊上 ESP+0 起 0x34（52）byte 的陣列（0x1BD32-0x1BD36、0x1BD82-0x1BD86 的 `LEA EAX,[ESP+0xc]` 在推入 3 個參數後指向 ESP+0；下一個區域變數在 ESP+0x34，0x1BC72 的 `LEA EAX,[ESP+0x38]` 在推入 1 個參數後指向它）；src/ 中 AI 的法術與道具評分用 32 byte 的堆疊陣列（`src/battle/btl_ai.c`、`src/battle/btl_aisc.c` 的 `target_buf[32]`、`target_idxs[32]`、`tgt_buf[32]`，本單位沒有讀這幾個函式的 asm）。範圍內符合條件的單位多於緩衝區大小時會寫出界，這是原版的行為，重建版保持相同。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；第 2 項不增減行數。

1. `src/include/battle.h`：在第 6 行的註解 `/* Types, constants, globals and prototypes of the src/battle/ subsystem. */` 之後、`/* ---- globals ---- */` 之前加入（前後各空一行）：

```c
/* The heap buffer that receives the candidate targets of an action: the
 * attack target menu, the give-item recipient menu and the AI physical
 * attack scoring each malloc one, pass it to fd2_compute_aoe_targets, which
 * stores one runtime_char array index (1 byte) per unit that qualifies, and
 * free it afterwards. fd2_compute_aoe_targets does not check the size. */
enum target_candidate_buffer {
    TARGET_CANDIDATE_BUFFER_SIZE = 100  /* bytes, one candidate index each */
};
```

2. 字面值換成 TARGET_CANDIDATE_BUFFER_SIZE：下列三行的 `malloc(100)` 改成 `malloc(TARGET_CANDIDATE_BUFFER_SIZE)`，其餘不動：
   - `src/battle/btl_aisc.c` 第 531 行：`pTarget_id_buf = (uint32)malloc(100);`（`fd2_ai_score_physical_attack`，0x1437A）
   - `src/ui_menu/menu.c` 第 561 行：`target_ids_buf = (uint32)malloc(100);`（`fd2_player_inline_action_menu_dispatch`，0x18F41）
   - `src/ui_menu/status.c` 第 786 行：`give_buf = (uint32)malloc(100);`（`fd2_item_command_menu_dispatch`，0x1BEB0）
3. 不改的地方：其他的 100（`fd2_delay_ms(100)`、百分比換算的 `/ 100`、道具編號 100、`src/crt/crt.c` 的 `page_base_table[100]`、`src/spell/spellsel.c` 的 `target_buf[100]` 與 `drops_buf[100]`）；其他大小的 malloc（同函式的 `malloc(0x20)`、`malloc(0x800)` 等）。
4. 三個檔都 include `fd2.h`（`src/battle/btl_aisc.c` 第 5 行、`src/ui_menu/menu.c` 第 6 行、`src/ui_menu/status.c` 第 5 行），由它帶入 `battle.h`，不需新增 include。
5. tests/ 不需修改：本設計只新增名稱，沒有改名；tests/ 中沒有 `malloc(100)`。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `target_candidate_buffer`（`/fd2/battle`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:malloc#0 | 0x64 | 3 | TARGET_CANDIDATE_BUFFER_SIZE | 0001437a, 0001437c, 0001443c, 00018f41, 00018f43, 00018f5d, 0001beb0, 0001beb2, 0001bec2, 000149e6 | 配置候選目標緩衝區，交給 fd2_compute_aoe_targets 當輸出緩衝區，每項 1 byte |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001437a:0 | TARGET_CANDIDATE_BUFFER_SIZE | 配置候選目標緩衝區，交給 fd2_compute_aoe_targets 當輸出緩衝區，每項 1 byte |
| I:00018f41:0 | TARGET_CANDIDATE_BUFFER_SIZE | 配置候選目標緩衝區，交給 fd2_compute_aoe_targets 當輸出緩衝區，每項 1 byte |
| I:0001beb0:0 | TARGET_CANDIDATE_BUFFER_SIZE | 配置候選目標緩衝區，交給 fd2_compute_aoe_targets 當輸出緩衝區，每項 1 byte |
