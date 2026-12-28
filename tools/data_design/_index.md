# data_design — 資料物件紀錄的檢查與改名、資料物件設計的工具

「資料物件」是一個 struct 型別、一個全域或一張表、一組常數，或一批零散的 Ghidra 標籤；每個資料物件的設計由判斷者寫在 `rebuild_info/records/data/<單位>.md`（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `data/` 一節）。這裡的工具分成兩類：改了 src/ 或紀錄之後仍要執行的檢查，以及當初派工設計這些紀錄的流程。它們只產生證據、轉換格式、檢查與套用，不決定任何寫法。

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
| `unit.py` | 一個單位的展開、檢查與 commit；取得資料點名事實的快取也在這裡，其他工具都用它 |
| `decisions.py` | 決定表（`## 決定`、`## 個別決定`）與 `## 紀錄對應` 之間的格式轉換，由 `unit.py` 使用 |
| `plan.py` | 依單位清單為每個單位列出候選紀錄與 Ghidra 項目；`unit.py` 的 `expand`、`check`、`commit` 讀它的輸出 |
| `GhidraState.java` | 回報 Ghidra 目前程式有沒有未存的修改、修改序號與存檔時間；參數 `digest` 另外印出全部引用與 equate 的雜湊（文字快照不含這兩者）。`tools/emu/` 也使用它 |
| `test_transcribe.py`、`test_renames.py`、`test_ghidra_apply.py`、`test_data_design.py` | 測試，執行條件見 `usage.md`「測試」 |

## 設計流程的工具

全部單位都已設計並 commit，沒有待認領的紀錄，所以下面的工具平常用不到；只有要成批設計新的資料物件時才需要。用法寫在各檔開頭的說明。

| 檔案 | 內容 |
| --- | --- |
| `draft_units.py` | 依事實替還沒有歸屬的紀錄與 Ghidra 項目排出單位清單的草稿 |
| `design.wf.js` | 派工的 workflow：每個單位設計、審核，再由同一時間只有一個的套用者套用並 commit |
| `apply.py` | 套用者的關卡：確認起點乾淨、放棄套用、判定 FD2.EXE 的變化、列出 Ghidra 相對 HEAD 的變化 |
| `assign_releases.py` | 依已 commit 紀錄中退回列寫的去處，更新各單位的 key 清單 |
| `consistency.py`、`consistency.wf.js` | 跨單位一致性檢查：前者列出可疑群組、退回紀錄的去處與 header 命名格式，後者為每個可疑群組派一位判斷者 |
| `fix_off32_purge.py`、`PurgeFixupLabels.java` | 檢查並刪除 Ghidra 中屬於封閉事實的 `fix_off32_` 標籤 |
