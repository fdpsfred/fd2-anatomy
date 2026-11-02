# 05: 框架位移

Status: resolved
Blocked by: 03

## What to build

為每個堆疊運算元算出獨立的框架位移，不依賴 Ghidra 不完整的 stack reference（[規劃票 16](../../src-ghidra-refine/issues/16-universe-stack-keys-and-frame-offsets.md)）。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [x] 從每個遊戲函式入口沿控制流推算 ESP，`CALL` 後依 callee 的 `RET n` 調整，間接呼叫的清除量依 fixup 目標取得
- [x] 與 Ghidra 的框架位移逐筆比對，每筆不一致或缺值都以指令事實寫出成因，沒有成因就失敗
- [x] 帶著框架被進入的片段，列出從每個進入者看的位移；離開函式範圍的邊與 flow override 都列出
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。工具在 `tools/frame/`：`FrameFacts.java`（Ghidra script，只讀）做獨立的 ESP 推算，並列出同一批運算元的 Ghidra stack reference、`CallDepthChangeInfo` 深度、flow override，以及在不 commit 的 transaction 中重跑 Ghidra 堆疊分析的結果；`frame.py` 每次重新列舉全集（`tools/universe/`）、逐筆比對 4416 個堆疊運算元、做五項檢查，產生證據 `workspace/frame/frame.tsv` 與 `report.txt`；`test_frame.py` 對執行中的 Ghidra 實跑 34 項全過，與推算不使用的資料交叉比對（反組譯文字的位移、Ghidra 的 callee 清除量、以 `tools/coverage/` 的獨立 LE 解析器讀 `fd2_game_files/FD2.LE` 的 fixup），並注入 20 種錯誤各被對應的檢查擋下。
- 結果：3813 筆相同，其餘 603 筆的成因都通過事實條件檢查：`LEA` 195、間接呼叫之後深度未知 146、帶索引沒存 131、存下的 reference 過時 87、帶索引存了猜測值 32、EBP 已不是堆疊位址 12。`CallDepthChangeInfo` 與推算兩邊都已知的 4258 處全部相同。結論寫進 `rebuild_info/equivalence/watcom_abi.md`「Ghidra 的堆疊框架資訊」。
- 間接呼叫：33 個都是經 7 張表的 `CALL [索引 + 表]`。規則改成逐個呼叫取 fixup 目標：呼叫指令內的 fixup 給出表位址，候選是含表位址、間距 4 的連續 fixup 段；候選都以 `RET` 返回（不返回的 `fd2_chapter_30_end` 不計），清除量 0。試做以「全部 fixup 目標」為候選，正式版改為逐個呼叫，避開 `__int7` 內部 190 個算不出清除量、與遊戲間接呼叫無關的 fixup 目標。
- 試做中 52 筆「成因無法確定」的缺值，正式版以重跑 Ghidra 自己的堆疊分析判定：重跑後 87 筆全部產生與推算相同的位移，所以是存下的分析結果過時（`stale`）。這是 Ghidra 狀態的事實而不是指令事實；在目前的指令上 Ghidra 的分析就算得出正確位移，指令層面沒有更深的成因，所以把它當成封閉的成因（spec review 指出這點，判斷為可接受並寫進 `tools/frame/_index.md`）。重跑在讀完所有存下的資訊之後進行，transaction 不 commit；兩次執行輸出逐 byte 相同，重新匯出的 Ghidra 快照與 HEAD 相同。
- 片段與離開函式範圍的邊：13 個帶框架被進入的片段都沒有 CALL 或 fixup 指向它們，進入者帶入的 ESP 都正好抵銷片段自己的 RET 前 ESP；這 13 個片段內都沒有堆疊運算元，所以 `frame.tsv` 的 `other_walks` 只出現在共用的中段程式碼，片段的進入者列在 `report.txt` 與 `exits.tsv`（供實作票 07 參考）。324 條離開邊、26 個 CALL_RETURN override 都列在報告；從真正的進入者看，只有不返回的致命錯誤出口 0x10056 被以不同 ESP 進入。規劃票列的情況都涵蓋：EBP 框架 42 個函式、呼叫 `__CHK` 550 個、沒有 `SUB ESP` 且有堆疊運算元 224 個、0x114FB、0x10B46（26 條邊、−24）、0x1317D（18 條邊、−28）。
- 排進實作票 36 殘留提醒：第 6 節，7 個函式共 87 筆過時的 stack reference（處理時重跑堆疊分析）；第 7 節，9 個本體內沒有 RET 的函式在 Ghidra 存的清除量是未知，實際為 0。
- review（標準面與規格面各一個 agent）指出的問題都已修正：知識庫說 `INT 0x21` 不推入返回位址是錯的（改為由 `IRET` 彈回、淨效果 0）、知識庫夾英文 purge／parent、間接呼叫寫法沒涵蓋無比例的 3 個、測試以固定數量當下限、`read_tsv`／遊戲函式判定／中段目標分組重複、報告缺共用尾段的摘要、片段沒有堆疊運算元這件事沒寫明。`frame.tsv` 的列在程式內以位置索引存取，判斷為可接受（輸出欄位固定在 `FRAME_COLS`）。
