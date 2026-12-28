# tools/dosbox_slots/ -- DOSBox-X 同時數的共用上限

所有 git worktree 合起來，同時最多執行**上限**個 DOSBox-X（預設 4），超過的排隊等名額。啟動 DOSBox-X 的工具先取得名額，再經由名額啟動；名額機制以外不啟動 DOSBox-X，例外只有 `exempt.tsv` 列出的一次性腳本。

上限定為 4，是因為在這台 4 核心、8 執行緒的機器上同時執行 8 個時，每個執行比同時 4 個慢 3.9 倍，總吞吐量只有約一半；整局差分的快照會變稀疏，使檢查點判定不出來，還有案例超過牆鐘上限被中止。

| 檔案 | 用途 |
|---|---|
| [`usage.md`](usage.md) | 程式介面與新增啟動點的做法、各啟動點的工具名、名額的規則、等待紀錄的欄位、直接啟動的檢查 |
| `dosbox_slots.py` | 名額機制與命令列 |
| `exempt.tsv` | 豁免清單：不經名額、直接啟動 DOSBox-X 的檔案與理由。只收日常的建置、測試與差分流程不會呼叫的一次性腳本 |
| `test_dosbox_slots.py` | 測試 |

## 跑法

```bash
python tools/dosbox_slots/dosbox_slots.py status                 # 上限與目前被持有的名額
python tools/dosbox_slots/dosbox_slots.py limit 4                # 設定上限（不給數字就只顯示）
python tools/dosbox_slots/dosbox_slots.py waits                  # 依 worktree 與工具彙總等待時間
python tools/dosbox_slots/dosbox_slots.py waits --by tool --since 2026-12-01T00:00:00
python tools/dosbox_slots/dosbox_slots.py probe --seconds 10     # 以閒置的 DOSBox-X 佔一個名額 10 秒（測試用）
python tools/dosbox_slots/test_dosbox_slots.py -k Unit           # 單元測試，不需要 DOSBox-X
python tools/dosbox_slots/test_dosbox_slots.py                   # 全部
```

全部的測試需要 DOSBox-X 與 Watcom，執行期間不能有其他 DOSBox-X；`tools/` 有未 commit 的改動時，兩個 worktree 的那一項會失敗，因為它檢查的是已 commit 的 HEAD。測試的名額與等待紀錄放在暫存的快取目錄，不動真正的那一份；但各啟動點的測試會覆寫 `workspace/` 與 `tests/OUT/` 中 replay 建置與單元測試的輸出，不要與用到它們的工作同時執行。
