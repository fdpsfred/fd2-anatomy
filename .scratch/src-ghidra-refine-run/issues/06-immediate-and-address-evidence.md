# 06: 立即數與位址來源證據

Status: resolved
Blocked by: 03

## What to build

為立即數與記憶體存取產生判斷者要讀的證據（[規劃票 12](../../src-ghidra-refine/issues/12-immediate-classification-prototype.md)、[規劃票 02](../../src-ghidra-refine/issues/02-runtime-char-enumeration-prototype.md)）。腳本只產生證據，不做歸類。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [x] 立即數：LE fixup 蓋住的列為位址，其他封閉事實類別依指令編碼標出，其餘找出使用點與主體
- [x] 位址來源：直接位址存取的標籤與範圍內的其他符號、經暫存器的位址來源形式，都只當證據
- [x] 分組與值域資料只用來排閱讀順序，輸出中標明是粗估或證據，不出現任何歸類欄位
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。工具在 `tools/evidence/`：`EvidenceFacts.java`（Ghidra script，只讀）標出立即數的四種封閉事實、找出其餘立即數的使用點與主體、以抽象解譯列出每個非堆疊存取與 `LEA` 的位址形式、列出直接位址的標籤／範圍內符號／動態符號／資料項目，並列出遊戲指令內的每筆 fixup 與每個 `CALL __CHK`；`evidence.py` 每次重新列舉全集（`tools/universe/`）、把事實對上全集的 key、做五項檢查，產生證據 `imm.tsv`、`addr.tsv`，以及只供閱讀順序的 `groups.tsv` 與標明未經 asm 驗證的延伸路徑 `links.tsv`；輸出沒有任何歸類欄位。`test_evidence.py` 對執行中的 Ghidra 實跑 45 項全過：與反組譯文字、Ghidra 函式清單、`fd2_game_files/FD2.LE` 的 fixup（獨立 LE 解析器）、Ghidra 快照的 `labels.txt`／`functions.txt`／`data.txt` 交叉比對，輸出欄名與 `_index.md` 一致，並注入 24 種錯誤各被對應的檢查擋下；兩次執行逐 byte 相同，重新匯出的 Ghidra 快照與 HEAD 相同。
- 結果：立即數 17489 筆，封閉事實 5132 筆（堆疊調整 4220、`__CHK` 堆疊大小 541、fixup 371，與試做相同；沒有 `RET n`）；其餘 12357 筆中 11324 筆找到使用點，1033 筆找不到（多半是被反編譯器併成乘法的位移量），由判斷者直接讀 asm。遊戲指令內的 4682 筆 fixup 全部有著落（立即數 371、位址運算元常數 4311）。位址證據 7231 個 key（直接位址 4234、經暫存器 2671、`LEA` 326）。
- 直接位址的封閉事實由第 08 張的點名腳本依 `addr.tsv` 即時判定；以試做的定義（Ghidra 合成的動態符號也算「其他符號」）算出正好是使用者同意的 4156 筆，欄位對應寫在第 08 張的 Comments。
- 發現並修正 Ghidra API 的呼叫順序問題：在運算元物件還沒建好的指令物件上先呼叫 `getScalar`，imm8／imm16 有時回傳 32 位元 scalar（實測 5645 個中 253 個），讓兩次執行的輸出不同。兩支 script（本工具與 `tools/universe/EnumerateUniverse.java`）都改成先取 `getOpObjects`，位元長度不一致就拋例外；全集原本因為先呼叫 `toString` 而沒有受影響，改動前後輸出逐 byte 相同，`test_universe.py`、`test_frame.py` 照樣全過。說明寫進兩個資料夾的 `_index.md`。
- `PUSH 0x28; JMP 0x34BE7`（`fd2_chapter_event_handler_05__ch13_thunk`）跳到以 `CALL __CHK` 開頭的函式入口，不是「緊接」，照封閉事實的定義交給判斷者；使用點證據為 `param:__CHK#0`。
- review（一個 agent）指出的 10 項都已修正：`MOV reg,imm` 的讀取者改為沿所有分支廣度優先搜尋（原本只走直線，把 `IDIV` 的除數標成沒被讀）；暫存器改以位元組範圍判斷重疊與覆蓋（原本 `LODSB` 寫 AL 會讓 AH 被當成覆寫）；位址事實的種類、大小、位址改由 script 從 p-code 重新推出再與全集比對（原本抄 `raw.tsv`，檢查等於自己比自己）；立即數的一對一檢查加上大小與助記符；被跳過的呼叫釋放量改由 callee 可到達的 `RET n` 推出（原本用 Ghidra 存的清除量，未知時會減掉巨大的數）；`memaddr` 只限不帶比例出現在記憶體運算元的暫存器，帶比例的另記 `memindex`，`LEA` 不算；±1 的比較近似比對改在精確比對之後；`ADD ESP,imm8` 以帶號值計算；欄名測試改為與 `_index.md` 逐檔比對、直接位址測試不再有退路；`tools/universe/_index.md` 補上說明。消耗 PUSH 的呼叫依 Ghidra 原型的參數個數判定這點保留，另加指令事實的 `released` 欄：108 筆因 Watcom 把清除合併到後面而看不出消耗量，標 `beyond` 並全數列在報告。
