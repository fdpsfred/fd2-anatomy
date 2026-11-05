# 23: 英文檢查腳本

Status: resolved
Blocked by: (none)

## What to build

讓英文規定有可執行的關卡（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4、8 節）。

## Acceptance criteria

- [x] 列出 src/ 與 Ghidra（註解、plate、標籤等）中每一段中文
- [x] 比對專有名詞對照表的中文名欄：對得上的放行，對不上的列為待處理
- [x] 以現況跑一次，列出待處理清單
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成：`tools/english_check/`。`TextFacts.java` 唯讀列出 FD2.LE 每一筆使用者可編輯的文字（五種註解、非 DEFAULT 符號、參數與區域變數與其註解、function tag、category、型別名稱與說明、欄位、enum 成員、function definition 參數、equate、bookmark、memory block、program tree）；`english_check.py` 另掃描 src/ 每個檔案（`.c`、`.h` 先接行，再分出註解、字串、字元常數與程式碼），切出每一段連續的 CJK 文字（含假名、諺文、全形標點）。判定：在註解中且整段等於對照表中文名的放行；識別字中的中文即使對得到也待處理（規定要用對照表的識別字），`match` 欄列出該用的列；src/ 的字串與字元常數是遊戲資料，不在規定範圍，列為 `literal` 不擋；依 `GLOSSARY.md`「空槽」，`UNUSED_xx` 列的「（空白）」不算名稱。待處理段落另列標點之間對到的名稱（`inner`），分辨「只需改標點」與「名詞沒收錄」。有待處理或非 UTF-8 檔案就 exit 1。測試 23 項全過（以 Ghidra 快照雙向交叉比對註解、標籤、函式、欄位、enum 成員與全部 CJK 段落，另一套 src/ lexer 逐段比對，對照表以自己的「共 N 筆」核對）；兩軸 code review 意見已處理（例外只限註解、字串常數不擋、接行依第 2 轉譯階段處理、讀檔錯誤帶行號、相對輸出路徑、program tree、快照雙向比對）。執行前後重新匯出 Ghidra 快照都與 HEAD 相同，Ghidra 與 src/ 未改動。
- 基準（現況執行一次，待處理清單在 `python tools/english_check/english_check.py --list`）：

  | 邊 | 段落 | 放行 | literal | 待處理 | 不同文字 | 位置 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | src/ | 358 | 183 | 0 | 175 | 113 | 24 個檔案 |
  | Ghidra | 2553 | 258 | 0 | 2295 | 1458 | 193 個位址 |

  src/ 的待處理全在註解，集中在 `src/field/chinit.c`（38）、`chend1.c`（36）、`chevt1.c`（28）、`chend2.c`（23）；其中 52 段只差標點（多為「」夾著的章節副標），其餘是對照表沒有的寫法（如「召喚系」「轉職」、對白變體「賽可邦勒」「亞奇梅吉」、連寫的「武者凱麗」）。Ghidra 的待處理全在註解（PLATE 2269、PRE 26），多為中文句子，其中 49 段只差標點；名稱、型別、欄位、標籤等識別字沒有中文。依規劃票 10 第 8 節的分工，header 與資料的部分由第 2 階段（第 33 張）處理，函式的部分由第 3 階段（第 35、36 張）處理。
- 交接寫進第 33、35 張（依範圍篩選待處理）。
