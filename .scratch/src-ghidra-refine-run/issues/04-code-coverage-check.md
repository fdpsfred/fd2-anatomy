# 04: 涵蓋率檢查

Status: resolved
Blocked by: 03

## What to build

證明 Ghidra 已涵蓋全部遊戲程式碼，取代對本程式無效的 `find_code_gaps`（[規劃票 02](../../src-ghidra-refine/issues/02-runtime-char-enumeration-prototype.md)）。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [x] 列出程式碼物件中不屬於任何函式的指令與未定義位元組，以及遊戲函式跳出自身範圍的目標歸屬
- [x] 以現況跑一次，結果寫成報告；有不屬於任何函式的遊戲程式碼時，逐筆寫成待處理項目並排進實作票 28 之前解決
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。工具在 `tools/coverage/`：`CoverageFacts.java`（Ghidra script，只讀）由 LE object table 的可執行旗標判定程式碼物件，列出不屬於任何函式的範圍與 code unit、函式本體內的非指令 byte、跳出函式本體的流程、指向程式碼物件的參考與 fixup；`coverage.py` 做七項封閉事實檢查並產生逐段報告；`test_coverage.py` 對執行中的 Ghidra 實跑 32 項全過，其中以 Python 獨立解析 `fd2_game_files/FD2.LE` 的 object table 與 fixup 紀錄，和 Ghidra 的結果逐筆相同，並注入 16 種錯誤各被對應的檢查擋下。
- 結論：沒有不屬於任何函式的遊戲程式碼，所以沒有要排在實作票 28 之前的待處理項目。遊戲函式本體只有指令；跳出遊戲函式的流程都落在函式內的指令起點；指向遊戲程式碼的 fixup 全是遊戲函式入口，且遊戲函式本體內沒有任何 fixup 指向程式碼。不屬於任何函式的 34 段範圍逐段判斷寫在 `rebuild_info/link/code_coverage.md`，全部是 CRT／AIL 的資料、字串與對齊填充。
- 檢查過程找到 5 處 CRT／AIL 的 Ghidra 標記錯誤，依使用者決定在第 0 階段直接修正，修正後的快照就是新的基準（spec「基準快照」已寫明）：`__ModF`（0x4D7BC，原被標成對齊資料 `byte[146]`）、`__init_387_emulator`／`__fini_387_emulator`（0x3CBCC／0x3CBD1，JMP thunk）、`__int7_pl3`（0x49D74，7 號中斷處理程式）建成函式，0x408EF 的 NOP 建成 `binary_artifact_align_nop_408ef`。身分都由 Watcom lib obj 逐 byte 確認並加入 `rebuild_info/crt/lookup_9.5a.json`。Ghidra 自動分析曾在 CALL 目標 0x4D897、0x49DB4 另建函式而切斷 `__ZBuf2F`、`__int7`，已還原並以快照 diff 確認只剩預期的改動；遊戲函式的全集重跑後與第 03 張相同（29307 筆）。順帶依 asm 改正這幾個函式相關 plate 與 XI／YI 表註解的錯誤（init／fini 不是死碼、YI 表只有 2 筆且由 `__FiniRtns` 走訪、表後沒有終止紀錄）。
- 遊戲函式中 8 個沒有 fixup 的誤建參考（0x17AD6、0x26178 指向 0x10000；四個 `PUSH 0x32a00`；兩個 `PUSH 0x36b00`）不影響涵蓋率，排進實作票 36 殘留提醒第 5 節，在第 3 階段處理該函式時刪除。
- 與試做的對照：未定義 byte 同為 101 個（函式外 21、`__int7` 本體內 80），遊戲函式跳出本體的跳躍同為 285 處（跳進其他遊戲函式中段 271、入口 13、CRT `__delay` 入口 1）；object 1 的指令從 76825 條變成 76903 條、不屬於任何函式的指令從 2 條變成 0 條，差異全部來自上述新建的 5 個函式。試做沒有檢查的部分是新增的：已定義資料也列入（試做只看指令與未定義 byte）、落入下一個函式的流程、計算跳躍是否有目標，以及參考與 fixup。
- review（標準面與規格面各一個 agent）指出的問題都已修正：知識庫的流水帳用語、LE 格式常數沒有註明出處、第 1 段漏記 4 筆非遊戲參考、XI／YI 表的說法不一致、間接呼叫的涵蓋依據要明寫前提、spec「基準快照」定義與 user story 用語衝突、`watcom_abi.md` 沒有中斷處理程式的規則。與 `tools/universe/` 的 HTTP 呼叫程式碼重複，判斷為各工具自足、可接受。
