# 29：移除 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash 的原型（0x35318 是共用尾段，不是函式）

## 提議寫法

- 刪除 `src/include/field.h` 的 `void fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash(int target_origin_x, int target_origin_y, uint32 spawn_group);`（在 `fd2_cinematic_chapter_portrait_dump_with_white_flash` 原型的下一行）。
- 不新增任何名稱。0x35318 依 `rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」與 `equivalence/rules.md` 模式 A 處理：不宣告成獨立函式，邏輯收回兩個進入者，並記進 `rebuild_info/records/ghidra/no_src.tsv`（Ghidra 端由對齊佇列處理）。
- 定義的移除與呼叫端的改寫由單位 fd2_chapter_event_handler_34__ch23_portrait_cutscene 在續做時處理：`src/field/chevt2.c` 刪除定義，handler_3f 改成直接呼叫 `fd2_cinematic_chapter_portrait_dump_with_white_flash(0xF, 0x1B, 2)`。提出者認為原型先移除時，chevt2.c 裡的定義仍是合法的宣告，主線在單位續做前也能建置；也可以由審核者把 header 與 chevt2.c 一起改。

## 理由與 asm 位址（提出者）

- 0x35318 `CALL 0x35822`（fd2_cinematic_chapter_portrait_dump_with_white_flash）、0x3531D `ADD ESP,0xC`、0x35320 `RET`。片段沒有序言，也不推入自己的返回位址。
- fd2_chapter_event_handler_34__ch23_portrait_cutscene 在 0x35313 `PUSH EAX`（出場群組值 =（回合計數低 byte − 0xE）× 2 + 1）、0x35314 `PUSH 0xB`、0x35316 `PUSH 0x1A` 之後直接落入 0x35318。
- fd2_chapter_event_handler_3f__ch27_portrait_cutscene 在 0x358DF `PUSH 0x2`、0x358E1 `PUSH 0x1B`、0x358E3 `PUSH 0xF` 之後，以 0x358E5 `JMP 0x35318` 進入。get_xrefs_to 0x35318 只有這一筆。
- 進入時 [ESP+0]、[ESP+4]、[ESP+8] 就是 CALL 0x35822 的三個參數，RET 直接回到 handler 的呼叫者。這是編譯器合併兩個進入者共同尾段的結果。宣告成 cdecl 函式時參數會錯位一格，Ghidra 對齊不可能零差異（問題帳本第 49 則）；同類的 fd2_wrapper_clear_keyboard_buffer（0x17EE8）已記在 no_src.tsv、沒有原型。

## 相關的 key

- 函式 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash @ 0x35318：原型在 `src/include/field.h`；定義與唯一的呼叫在 `src/field/chevt2.c`。
- 紀錄：`rebuild_info/records/` 的 functions/、review/、classify/ 中三個成員的檔案；`data/params_field_chevt2.md`；`rebuild_info/equivalence/watcom_abi.md` 的共用尾段清單。
- 工具資料：`tools/code_emit/data/routing.md`、`tools/compiler_id/data/no_probe.tsv`。
- Ghidra：0x35318，以及 0x358E5 的 CALL_RETURN override（`ghidra/flow_overrides.tsv`）。

## 提出者

單位 fd2_chapter_event_handler_34__ch23_portrait_cutscene 的改寫者（第 36 張，重看問題帳本第 49 則）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 的刪除與 chevt2.c 的改動一起由單位 fd2_chapter_event_handler_34__ch23_portrait_cutscene 在它的 worktree 中做，不在主線先改（理由見下）。

## 審核結果

審核者獨立讀了 0x352E2-0x35320（handler_34 全部）、0x358C7-0x358E9（handler_3f 全部）、0x35822-0x35846（callee 的開頭），以及 0x35318、0x35822 的引用。

| 位址 | 內容 |
| --- | --- |
| 0x352E2-0x352E7 | handler_34：`PUSH 0x10`、`CALL 0x36CD7`（`__CHK`，消耗推入的 0x10），之後沒有保存暫存器、沒有區域變數 |
| 0x352FD-0x35302 | 第一次 `CALL 0x35822`、`ADD ESP,0xC` |
| 0x35313-0x35316 | `PUSH EAX`、`PUSH 0xB`、`PUSH 0x1A`，之後沒有跳躍，直接落入 0x35318 |
| 0x35318-0x35320 | `CALL 0x35822`、`ADD ESP,0xC`、`RET`，前面沒有序言 |
| 0x358C7-0x358CC | handler_3f：`PUSH 0x10`、`CALL 0x36CD7`，同樣沒有框架 |
| 0x358D1-0x358DC | 第一次 `PUSH 0x1`／`0x1B`／`0x3`、`CALL 0x35822`、`ADD ESP,0xC` |
| 0x358DF-0x358E5 | `PUSH 0x2`、`PUSH 0x1B`、`PUSH 0xF`、`JMP 0x35318`；handler_3f 的本體到 0x358E9 為止 |
| 0x35822-0x35842 | callee：`__CHK` 之後 0x3582C／0x35830 兩次 `PUSH [ESP+0x8]` 取第 1、2 個參數，0x3583C `MOVZX EAX,byte ptr [ESP+0xC]` 取第 3 個參數，由呼叫者以 `ADD ESP,0xC` 清除：一般 cdecl 三參數 |

- 兩個進入者都沒有框架（`__CHK` 會清掉自己的參數），所以到達 0x35318 時 [ESP] 依序是三個參數，[ESP+0xC] 是 handler 自己的返回位址。0x35318 的 `CALL` 把這三格當成 callee 的參數，`ADD ESP,0xC` 清掉、`RET` 回到 handler 的呼叫者。0x35318 自己沒有返回位址，也不讀 [ESP+4] 起的「參數」。
- get_xrefs_to 0x35318 只有 0x358E5（Ghidra 標成 UNCONDITIONAL_CALL，就是那筆 CALL_RETURN override）；0x35316 的落入沒有引用紀錄。get_xrefs_to 0x35822 共 16 筆，其中一筆就是 0x35318。

判斷：

- 0x35318 是兩個 handler 合併後的共同結尾，不是可以獨立呼叫的函式：以 cdecl 函式呼叫它，參數會錯位一格，回到的也不是呼叫者。這符合 `watcom_abi.md`「Shared epilogue / out-of-line tail」與 `rules.md` 模式 A 的規定，src/ 不應宣告它。請求通過：刪除 `field.h` 的原型與 `chevt2.c` 的定義，handler_3f 改成直接呼叫 callee，不新增名稱。三個成員的行為說法都沒有被推翻。
- 不能只在主線刪原型：審核者試過只刪 `field.h` 那一行而保留 chevt2.c 的定義，建置失敗——WPP386 把沒有 `extern "C"` 宣告的定義編成 C++ 名稱，`build_fd2.py` 回報「1 public symbols with a C++ name」（`verification.md`「改動 src/ 後的驗證關卡」把這當成建置失敗）。要讓主線建置得過，就得同時刪掉 chevt2.c 的定義、改寫 handler_3f 的呼叫；這會改變機器碼（少一個函式、handler_3f 的呼叫目標不同），屬於「改到 code 或 data」，要走完整路徑的關卡，而 src/ 的這類改動只能經 worktree 與合併佇列（`tools/rewrite_run/queues.md`）。所以 header 的刪除與 chevt2.c 的改動由單位 fd2_chapter_event_handler_34__ch23_portrait_cutscene 在自己的 worktree 一起做，這次的通過就是它改 `field.h` 的授權。

交給單位 fd2_chapter_event_handler_34__ch23_portrait_cutscene 的事：

- `src/include/field.h`：刪除上述原型。
- `src/field/chevt2.c`：刪除 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash 的標頭與定義；handler_3f 的第二次呼叫改成直接呼叫 `fd2_cinematic_chapter_portrait_dump_with_white_flash(0xF, 0x1B, 2)`；handler_34 與 handler_3f 標頭中「0x35318 是 fd2_wrap_…」「source writes that tail as …」的說法改成「原版兩者共用 0x35318 的尾段，它不是獨立函式」；`fd2_cinematic_chapter_portrait_dump_with_white_flash` 標頭的呼叫點計數（16 個呼叫點）改成 15 個在 10 個函式中、另 1 個是 0x35318 尾段的 CALL，不再提「forwarding wrapper」。
- 紀錄與工具資料（`records/functions/`、`review/`、`classify/` 中 fd2_wrap_… 的檔案、兩個 handler 紀錄中「進 fd2_wrap_… 」的說法、`data/params_field_chevt2.md`、`tools/compiler_id/data/no_probe.tsv` 等）依問題帳本第 49 則處理；Ghidra 端 0x35318 依其他共用尾段的做法記進 `ghidra/no_src.tsv`、0x358E5 的 override 記進 `flow_overrides.tsv`，由 Ghidra 對齊佇列處理。
- 走完整路徑的關卡後送件。

## 意義被推翻而受影響的函式

無。三個成員的行為說法沒有改變，0x35318 只是改用共用尾段的表示法。
