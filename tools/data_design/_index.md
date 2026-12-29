# data_design — 資料物件紀錄的檢查、改名與套用

「資料物件」是一個 struct 型別、一個全域或一張表、一組常數，或一批零散的 Ghidra 標籤；每個資料物件的設計由判斷者寫在 `rebuild_info/records/data/<單位>.md`（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `data/` 一節）。這裡的工具只產生證據、轉換格式、檢查與套用，不決定任何寫法。

## 平常要用的

改了 src/ 的識別字，或改了 `rebuild_info/records/` 的 `classify/`、`functions/`、`data/` 紀錄之後，下面兩個指令都要以結束碼 0 結束（驗證關卡見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)）：

```
python tools/data_design/transcribe.py --complete --settled
python tools/data_design/renames.py
```

前者需要 Ghidra 開著 FD2.LE，約一分鐘；後者不需要 Ghidra，約幾秒。兩者讀的是哪個版本的紀錄、失敗時怎麼處理，見 [`usage.md`](usage.md)。

| 檔案 | 內容 |
| --- | --- |
| `usage.md` | 各工具的旗標、輸入、輸出、結束碼與限制 |
| `transcribe.py` | 檢查逐筆歸類紀錄的 `target` 是否就是資料物件紀錄認領的 src/ 寫法；`--write` 把寫法寫進逐筆歸類紀錄 |
| `renames.py` | 找出逐筆歸類與函式層級判斷中已經不存在的識別字；`--write` 把同位址改了名的標籤換成新名 |
| `ghidra_apply.py`、`GhidraApply.java` | 依一份資料物件紀錄與 src/ 的 header，把型別、標籤、引用、全域與函式簽章套用到 Ghidra |
| `unit.py` | 一個單位的展開、檢查與 commit；取得資料點名事實的快取也在這裡，`transcribe.py` 與 `plan.py` 也用它 |
| `decisions.py` | 決定表（`## 決定`、`## 個別決定`）與 `## 紀錄對應` 之間的格式轉換，由 `unit.py` 使用 |
| `plan.py` | 依單位清單為每個單位列出候選紀錄與 Ghidra 項目；`unit.py` 的 `expand`、`check`、`commit` 讀它的輸出 |
| `consistency.py` | 列出跨單位寫法不一致的可疑群組、退回紀錄的去處與不合命名規則的 header 識別字，只產生證據；用法 `python tools/data_design/consistency.py --units <單位清單>`，先執行 `plan.py`，需要 Ghidra。有任何要判斷的項目時結束碼是 1 |
| `fix_off32_purge.py`、`PurgeFixupLabels.java` | 檢查 Ghidra 自動產生的 `fix_off32_` 標籤；不加旗標只檢查，`--apply` 才刪除並存檔，之後要重新匯出文字快照 |
| `GhidraState.java` | 回報 Ghidra 目前程式有沒有未存的修改、修改序號與存檔時間；參數 `digest` 另外印出全部引用與 equate 的雜湊（文字快照不含這兩者）。`tools/emu/` 也使用它 |
| `test_transcribe.py`、`test_renames.py`、`test_ghidra_apply.py`、`test_data_design.py` | 測試，執行條件見 `usage.md`「測試」 |
