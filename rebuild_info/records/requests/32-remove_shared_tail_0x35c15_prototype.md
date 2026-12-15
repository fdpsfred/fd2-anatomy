# 32：移除 fd2_set_battle_anim_phase_to_1 的原型與定義（0x35C15 是共用尾段，不是函式）

## 提議寫法

- 刪除 `src/include/battle.h` 的原型 `void fd2_set_battle_anim_phase_to_1(void);`。
- 不新增任何名稱。0x35C15 依 `rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」（表中已列 0x35c15）與 `equivalence/rules.md` 模式 A 處理：不宣告成獨立函式，邏輯收回各進入者，並記進 `rebuild_info/records/ghidra/no_src.tsv`（Ghidra 端由對齊佇列處理）。
- 定義的移除與呼叫端的改寫由提出的單位在自己的 worktree 與 header 一起做（理由同請求 29）：
  - `src/battle/btl_init.c`：刪除 fd2_set_battle_anim_phase_to_1 的標頭註解與定義。
  - `src/field/chevt2.c`：fd2_chapter_event_handler_52__ch30_major_cinematic 的兩處 `fd2_set_battle_anim_phase_to_1();` 改成直接寫入 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;`；handler_48、handler_17、handler_25 標頭中「借用 fd2_set_battle_anim_phase_to_1 的尾段」一類說法改成「原版共用 0x35C15／0x35C18 的尾段，它不是獨立函式」。
  - 紀錄與工具資料：`records/functions/`、`review/`、`classify/` 中 fd2_set_battle_anim_phase_to_1 的檔案，四個 handler 紀錄中提到它的說法，`data/object2_000514ca.md`，`tools/compiler_id/data/no_probe.tsv`，`tools/code_emit/data/` 的 routing／emit_issues，`tests/wgd/blocks/ch30_end_turn.txt` 列出它的那一行；依請求 29 與問題帳本第 49 則的做法處理。
  - 改動會改變機器碼，走完整路徑的關卡，經合併佇列送件。

## 理由與 asm 位址（提出者）

- 0x35C15 `ADD ESP,0xC`、0x35C18 `MOV dword ptr [0x51A83],0x1`、0x35C22 `RET`，沒有序言，沒有 CALL 指向它。
- handler_48 在 0x35C10 `CALL 0x35822` 後直接落入；handler_52 在 0x36073、0x36083 `JMP 0x35C15`；handler_17 在 0x348F7、handler_25 在 0x34D63 `JMP 0x35C18`；handler_17 在 0x3488A `JGE 0x35C22`。
- RET 回到進入者的呼叫者，不能當成 cdecl 函式呼叫。

## 相關的 key

- 函式 fd2_set_battle_anim_phase_to_1 @ 0x35C15：原型在 `src/include/battle.h`；定義在 `src/battle/btl_init.c`；唯一的呼叫者是 `src/field/chevt2.c` 的 fd2_chapter_event_handler_52__ch30_major_cinematic（兩處）。
- 全域 `data_fd2_battle_cursor_overlay_mode`（0x51A83），值 `CURSOR_OVERLAY_CURSOR_ONLY`。
- Ghidra：0x35C15 的函式本身，以及 0x36073／0x36083 的流程（對齊佇列處理）。

## 提出者

單位 fd2_chapter_event_handler_17__ch6_captain_defeat 的改寫者（第 36 張，順序 445/496），處理第 1 階段後續事項第 321 則。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 的刪除與 src/ 的改動一起由單位 fd2_chapter_event_handler_17__ch6_captain_defeat 在它的 worktree 中做，不在主線先改。

## 審核結果

審核者以唯讀方式（disassemble_bytes 乾跑、get_xrefs_to）獨立讀了下列位址。

| 位址 | 內容 |
| --- | --- |
| 0x35BF2-0x35BF7 | handler_48：`PUSH 0x10`、`CALL 0x36CD7`（`__CHK`），沒有保存暫存器、沒有區域變數 |
| 0x35BFC-0x35C07 | `PUSH 2`／`0x23`／`4`、`CALL 0x35822`、`ADD ESP,0xC` |
| 0x35C0A-0x35C10 | `PUSH 3`／`0x23`／`0xE`、`CALL 0x35822`，沒有跳躍，落入 0x35C15 |
| 0x35C15 | `ADD ESP,0xC` |
| 0x35C18 | `MOV dword ptr [0x51A83],0x1` |
| 0x35C22 | `RET`（下一條 0x35C23 `PUSH 0x4` 是下一個函式的 `__CHK` 序言） |
| 0x35F92-0x35F97 | handler_52：`PUSH 0x28`、`CALL 0x36CD7`，之後直接推參數，沒有保存暫存器 |
| 0x3605B-0x36073 | handler_52 推入三個參數、`CALL 0x33F78`，沒有清除就 `JMP 0x35C15` |
| 0x36078-0x36083 | 推入 0x14／0x14／0xB、`CALL 0x3419C`，沒有清除就 `JMP 0x35C15`；函式本體到 0x36087 為止 |
| 0x348EF-0x348F7 | handler_17：`CALL 0x32975`、`ADD ESP,4`（ESP 回到入口）、`JMP 0x35C18` |
| 0x34883-0x3488A | handler_17：`CMP dword ptr [0x53BEF],0xF`、`JGE 0x35C22` |
| 0x34D5E-0x34D63 | handler_25：`CALL 0x134E4`（無參數）、`JMP 0x35C18` |

- get_xrefs_to 0x35C15：只有 0x36073、0x36083（Ghidra 標成 UNCONDITIONAL_CALL）；0x35C18：只有 0x348F7、0x34D63；0x35C22：只有 0x3488A。

判斷：

- 0x35C15 起的十四個 byte 是四個沒有框架的 handler 合併後的共同結尾：從 0x35C15 進入的（handler_48 落入、handler_52 兩處 JMP）都帶著最後一次呼叫還沒清除的三個參數，從 0x35C18 進入的（handler_17、handler_25）ESP 已經回到入口，從 0x35C22 進入的只執行 RET。RET 回到的是進入者的呼叫者。以 cdecl 函式呼叫 0x35C15 會把呼叫者的返回位址當成參數清掉、RET 到錯的位置，所以它不能宣告成函式。符合 `watcom_abi.md`「Shared epilogue / out-of-line tail」與 `rules.md` 模式 A：請求通過，刪除原型與定義，handler_52 改成直接寫入全域，不新增名稱。
- 寫入值 1 是 `CURSOR_OVERLAY_CURSOR_ONLY`，與 handler_48／17／25 現有的直接寫入一致；五個成員的行為說法都沒有被推翻。
- 不能只在主線刪原型：理由同請求 29（只刪原型時 WPP386 把沒有 `extern "C"` 宣告的定義編成 C++ 名稱，`build_fd2.py` 判為建置失敗）；連同定義一起刪會改變機器碼，要走完整路徑的關卡，只能經 worktree 與合併佇列。這次的通過就是單位 fd2_chapter_event_handler_17__ch6_captain_defeat 改 `battle.h` 的授權。

交給單位 fd2_chapter_event_handler_17__ch6_captain_defeat 在 worktree 一併做的事：

- `src/include/battle.h`：刪除 `void fd2_set_battle_anim_phase_to_1(void);`。
- `src/battle/btl_init.c`：刪除 fd2_set_battle_anim_phase_to_1 的標頭註解與定義。
- `src/field/chevt2.c`：handler_52 的兩處呼叫改成 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;`；handler_48、handler_52、handler_17、handler_25 標頭中借用 fd2_set_battle_anim_phase_to_1 尾段的說法改成「原版共用 0x35C15／0x35C18（handler_17 另有 0x35C22）的尾段，它不是獨立函式」。
- 紀錄：`rebuild_info/records/functions/fd2_set_battle_anim_phase_to_1.md` 與 review／classify 中它的檔案；`functions/` 中 handler_17、handler_25、handler_48 的紀錄與 `classify/fd2_chapter_event_handler_48__ch29_portrait_cutscene.tsv` 提到它的說法；`data/object2_000514ca.md`「交出的事項」。
- 工具資料：`tools/compiler_id/data/no_probe.tsv`、`tools/code_emit/data/routing.md`／`routing.json`／`emit_issues.json`、`tools/src_refine/data/` 中它的項目（若是產生的資料就重新產生）、`tests/wgd/blocks/ch30_end_turn.txt` 列出它的那一行。
- Ghidra 端：0x35C15 記進 `ghidra/no_src.tsv`、0x36073／0x36083 的流程，以及 `watcom_abi.md` 共用尾段表的名稱欄，由 Ghidra 對齊佇列處理。
- 走完整路徑的關卡後送件。

## 意義被推翻而受影響的函式

無。五個成員的行為說法沒有改變，0x35C15 只是改用共用尾段的表示法。
