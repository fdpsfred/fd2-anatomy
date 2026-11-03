# 09: 資料證據清單與資料點名

Status: resolved
Blocked by: 03

## What to build

為第 2 階段的資料標籤與資料定義處置準備證據與點名（[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md) 第 3、4 節）。沒有試做腳本，要新寫。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [x] 資料證據清單：每個資料項目被哪些指令存取、從第幾 byte 開始、讀寫幾 byte、範圍內有哪些標籤
- [x] 資料點名：每個遊戲資料標籤都落在三種歸宿之一；資料定義沒有缺陷（存取不超出所在項目、不跨標籤、沒有陣列中段標籤），例外要有附 asm 理由的紀錄
- [x] 與第 1 階段紀錄的重疊規則：兩者指向同一對象才通過；原本的封閉事實不再成立時報缺紀錄
- [x] 以現況跑一次，列出全部缺陷當第 2 階段的基準
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。資料證據清單在 `tools/data_evidence/`：只讀的 `DataFacts.java` 列出已定義資料項目、全部標籤（含 `code`／`insn`／`data`／`undef`／`unmapped` 位置與 fixup）、指向非指令起點的非流程引用（含是否有 LE fixup 支持、來源是否是 fixup site）、全部 LE fixup 與記憶體區塊；`data_evidence.py` 重新收集 `tools/evidence/`，把遊戲指令的直接存取、單一靜態位址的暫存器與 `LEA` 存取、取址的 fixup 立即數、其他函式的引用、沒有 fixup 支持的引用、資料中的指標對上所在的資料項目與位移，產生 `items.tsv`（每個項目的存取摘要與範圍內標籤）與 `access.tsv`（每筆存取），沒有歸類欄位。`test_data_evidence.py` 30 項全過：以 `fd2_game_files/FD2.LE` 的獨立 LE 解析、capstone、Ghidra 快照交叉比對，並注入 12 種錯誤。
- 資料點名在 `tools/data_rollcall/`，九項檢查；紀錄格式寫進 `rebuild_info/records/_index.md` 的 `data/`（`## Ghidra 標籤` 表格與八種處置）與 `exceptions/`（`## 資料定義缺陷` 表格）。`test_data_rollcall.py` 44 項全過：真實狀態以快照、LE 解析器與 src/ 原文重新算出相同；依失敗產生完整的測試紀錄，在模擬的 Ghidra 修改上零失敗，並逐項注入錯誤。
- 重疊規則做成 `tools/rollcall/rollcall.py --overlap`（資料點名用它）：直接位址封閉事實的 key 保留紀錄，但 `target` 要以反引號寫出封閉事實的對象；立即數的封閉事實照舊不能寫。`--overlap` 不知道修正前的狀態，「封閉事實沒有被寫進紀錄」由第 1 階段不加 `--overlap` 的點名保證。原本的封閉事實不再成立時由檢查 9 報缺紀錄。`test_rollcall.py` 77 項全過（新增 6 項）。
- 使用者決定：標籤是否屬於外部函式庫、對齊空白或 LE 檔頭，不新增封閉事實，由判斷者在 `data/` 紀錄寫處置 `外部` 並附依據；所以每個資料標籤都要有歸宿。`fix_off32_` 封閉事實加進 `GLOSSARY.md`「封閉事實」。
- 實作時定的範圍：資料標籤是不在指令起點的標籤；指向 `.image` overlay 的 6262 筆引用全部從 fixup site 出發（檢查確認），是載入格式的產物，不在範圍內；「誤當位址的引用」無法機械判定，所以每筆沒有 fixup 支持的引用（1151 筆）都要判斷者寫 `保留引用` 或 `刪除引用`。規劃票 24 的 13 個跨符號 key 中，3 個只是同一項目內 Ghidra 臨時產生的 `名稱+k` 動態符號，不算 `cross` 缺陷，但仍由檢查 9 要求逐筆歸類紀錄，所以 `cross` 是 10。
- 以現況跑出的基準（第 2 階段的起點）與交接寫在實作票 32 的留言：失敗 11020 筆（標籤沒有歸宿 840、`DAT_` 5、沒有 fixup 支持的引用 1151、`fix_off32_` 封閉事實 7895、缺陷 1051、直接位址缺逐筆歸類 78）。
- review（標準面與規格面各一個 agent）指出並已修正：overlay 位址的 `mid` 缺陷寫法被拒、`fix_off32_` 封閉事實寫進 `data/` 紀錄時沒有報錯、`--overlap` 說明寫成「修正時才成為封閉事實」但程式不比對修正前的狀態、報告沒說明 7892 與 7895 的差、幾個測試用寫死的位址或筆數門檻、重疊規則在三份文件各寫一次。`test_universe.py`、`test_evidence.py`、`test_worklist.py` 照樣全過；Ghidra 只讀，重新匯出的快照與 HEAD 相同。
