# 37：片尾名單的項數 ENDING_CREDIT_ROLL_ENTRY_COUNT

## 提議寫法

1. `src/include/anim.h` 新增 enum 常數 `ENDING_CREDIT_ROLL_ENTRY_COUNT = 20`：片尾名單的項數，每一項是一場預先安排的決鬥，加上一格 `FDOTHER_ENDING_CREDITS_SPRITES` 圖。提出者建議放在新的匿名 enum，位置在 aniend 相關宣告附近，註解 `/* entries of the ending credit roll (fd2_play_game_ending_cinematic): one scripted duel and one FDOTHER_ENDING_CREDITS_SPRITES frame each */`。
2. `src/anim/aniend.c` 的 `fd2_play_game_ending_cinematic`：三個區域陣列宣告成 `uint8 top_form[ENDING_CREDIT_ROLL_ENTRY_COUNT]`、`bottom_form[...]`、`duel_mode[...]`，初值不變；迴圈上限從 `i < (int)sizeof(top_form)` 改成 `i < ENDING_CREDIT_ROLL_ENTRY_COUNT`（`i` 是 `int`，不轉型）。
3. 紀錄同步：`classify/fd2_play_game_ending_cinematic.tsv` 的 I:0002c313:1 的 `target` 改成 `` `ENDING_CREDIT_ROLL_ENTRY_COUNT` ``；`data/rest_anim_aniend.md` 第 21、32、110 行與「紀錄對應」第 148、210 行的 `(int)sizeof(top_form)` 改成同一個寫法；單位 review 紀錄 0x2C313 段的理由同步修改。

## 理由與 asm 位址（提出者）

- 第 36 則通過的寫法 `(int)sizeof(top_form)` 套用後，`python tools/rollcall/rollcall.py --overlap --transcribed` 的檢查 4 失敗：「classify/fd2_play_game_ending_cinematic.tsv I:0002c313:1: identifier top_form of target '`(int)sizeof(top_form)`' is in no header of src/」。檢查 4 只接受 header 的識別字，`top_form` 已是區域陣列。前例：第 16、19 則把全域表改成區域陣列時，都改用 header 的具名常數（`SUMMON_PRE_ANIM_SLOT_COUNT`、`SUMMON_AURA_RING_SLOT_COUNT`、`SUMMON_VARIANT_E_SLOT_COUNT`）。
- 0x2C251 `XOR EBX,EBX`、0x2C312 `INC EBX`、0x2C313 `CMP EBX,0x14`、0x2C316 `JGE 0x2C33B`（有號），共 20 圈。三個區域陣列各 20 byte，由 0x2BD16／0x2BD26／0x2BD36 的 `MOV ECX,5` 與 `REP MOVSD` 複製，0x2C268、0x2C26F、0x2C29C 以 EBX 索引讀取。0x2C2E2 以 EBX 當 `FDOTHER_ENDING_CREDITS_SPRITES` 的格號。
- 值在一個 byte 內，比較對象是有號 `int`，有號跳躍不變；`REP MOVSD` 的 5 由陣列大小產生，仍是 5。

## 相關的 key

classify I:0002c313:1（target）；I:0002bd16:1、I:0002bd26:1、I:0002bd36:1（compiler_idiom，不變）；`rebuild_info/records/data/rest_anim_aniend.md`（`local:fd2_play_game_ending_cinematic:uVar5` 0x14 那一列與 I:0002c313:1 的紀錄對應）。

## 提出者

單位 fd2_play_game_ending_cinematic 的改寫者。

## 狀態

通過（常數放在具名 enum `ending_credit_roll`，不用匿名 enum）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x2C24C-0x2C343 的全部指令：

| 位址 | 內容 |
| --- | --- |
| 0x2C251、0x2C253 | `XOR EBX,EBX`，`JMP 0x2C313`：先判斷再進迴圈 |
| 0x2C268 | `MOV CL,byte [ESP+EBX+0x28]` 寫 [0x53A45]+0x7：top 副本 |
| 0x2C26F、0x2C295 | `MOVZX ESI,byte [ESP+EBX+0x14]`／`MOV CL,byte [ESP+EBX+0x14]`：bottom 副本 |
| 0x2C29C | `MOVZX ECX,byte [ESP+EBX]` 寫 [0x540FF]：duel_mode 副本 |
| 0x2C2D6-0x2C2E7 | 推入 -1、0x140、0xA0000、EBX、`[ESP+0x54]`（四次推入後即框架 +0x44，res_3a），呼叫 0x2935B（`fd2_blit_indexed_sprite`）：EBX 是 `FDOTHER_ENDING_CREDITS_SPRITES` 那份資源的格號 |
| 0x2C312-0x2C316 | `INC EBX`、`CMP EBX,0x14`、`JGE 0x2C33B`：有號比較，20 圈 |
| 0x2C31E | `MOVZX ECX,byte [ESP+EBX+0x28]`：top 副本 |

三份副本的長度（0x2BD16-0x2BD42 各 `MOV ECX,5` 個 dword，見第 36 則的審核表）、迴圈圈數與名單精靈的格號範圍都是同一個 20，是「片尾名單有幾項」這一個量，不是某一張表各自的長度，所以以一個具名常數同時當三個陣列的長度與迴圈上限是正確的寫法，與第 19 則 `SUMMON_VARIANT_E_SLOT_COUNT` 的處理相同。`rsrc.h` 對 `FDOTHER_ENDING_CREDITS_SPRITES` 的註解「one sprite per credit-roll entry」與此一致。

判斷：

- **新增 `ENDING_CREDIT_ROLL_ENTRY_COUNT = 20`：通過。** 名稱採提出者的寫法。`src/include/anim.h` 的 enum 全部有名稱，所以放在具名 enum `ending_credit_roll`，位置在 `title_menu_choice`（`fd2_title_attract_and_main_menu`，同在 aniend.c）之後；註解內容依提議，改成標頭註解的格式。
- **迴圈上限不轉型：通過。** 迴圈變數是 `int`，與 enum 常數比大小屬 `src_conventions.md`「與有號數比較……不必加」，原版 0x2C316 是有號的 `JGE`，兩者一致。值 20 在一個 byte 內，enum 型別佔一個 byte，但比較對象是 32 位元有號數，指令與字面常數相同。
- **陣列長度用常數：通過。** 宣告的長度不產生指令；`REP MOVSD` 的 dword 數仍由 20 byte 得出，I:0002bd16:1、I:0002bd26:1、I:0002bd36:1 的 compiler_idiom 歸類不變。
- 檢查 4 的失敗是第 36 則審核時沒有發現的：第 36 則以 `(int)sizeof(top_form)` 認領，但點名只接受 header 的識別字。本則改用 header 常數，即修正該處；檢查 4 的規則本身沒有問題，不需改工具。

**通過。**

## 套用的分工

- 審核者在主線新增 `enum ending_credit_roll`（`src/include/anim.h`）。只新增不配置儲存的 enum 常數，建置 0 警告，`eqcheck.py` `PASS[STRICT]`，`hash_check.py` 與 baseline 相同；主線還沒有引用者，單獨成立。
- 主線的 `fd2_play_game_ending_cinematic` 仍是讀三個全域的舊版本，classify 與 `rest_anim_aniend.md` 的寫法現在仍對應主線的 src/，第 36 則的改動也還在單位的 worktree，所以以下由單位 fd2_play_game_ending_cinematic 的改寫者在 worktree 接上主線後、放進同一個改寫 commit：
  1. `src/anim/aniend.c`：三個區域陣列宣告成 `uint8 top_form[ENDING_CREDIT_ROLL_ENTRY_COUNT]`、`uint8 bottom_form[ENDING_CREDIT_ROLL_ENTRY_COUNT]`、`uint8 duel_mode[ENDING_CREDIT_ROLL_ENTRY_COUNT]`，初值不變；迴圈上限寫成 `i < ENDING_CREDIT_ROLL_ENTRY_COUNT`。
  2. `rebuild_info/records/classify/fd2_play_game_ending_cinematic.tsv`：I:0002c313:1 的 `target` 改成 `` `ENDING_CREDIT_ROLL_ENTRY_COUNT` ``（取代第 36 則的 `` `(int)sizeof(top_form)` ``），`note` 的理由改成「片尾名單的項數，等於三個區域陣列的長度與名單精靈的格數」。
  3. `rebuild_info/records/data/rest_anim_aniend.md`：第 21、32、110 行與「紀錄對應」的 `local:fd2_play_game_ending_cinematic:uVar5` 列、I:0002c313:1 列，第 36 則要寫成 `(int)sizeof(top_form)` 的地方都改成 `ENDING_CREDIT_ROLL_ENTRY_COUNT`；第 32 行「有號比較在 src/ 的寫法」中 0x2C316 那一項改成不轉型的 `i < ENDING_CREDIT_ROLL_ENTRY_COUNT`，並說明與有號數比較不必加 `(int)`。
  4. 單位的 review 紀錄 0x2C313 段的理由依改寫後的 src/ 改寫。
  5. 改完後跑 `rollcall.py --overlap --transcribed`、`transcribe.py --complete --settled`，再走完整路徑的關卡。

沒有識別字改名，沒有改 Ghidra。

## 意義被推翻而受影響的函式

無。0x14 的意義（片尾名單的項數，等於三張每場決鬥表的長度）沒有變，只是寫法由 `sizeof` 改成具名常數。
