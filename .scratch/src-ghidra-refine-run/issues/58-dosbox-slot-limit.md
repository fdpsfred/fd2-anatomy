# 58: DOSBox-X 同時數的共用上限

Status: ready-for-agent
Blocked by: 49

## What to build

第 3 階段多個 worktree 同時進行時，所有 worktree 合起來**同時最多 4 個 DOSBox-X**，超過就排隊等名額。依據 [測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)「DOSBox-X 的同時數」：這台 8 核機器同時 8 個 DOSBox-X 時，每個執行比同時 4 個慢 3.9 倍、總吞吐量只有約一半，快照變稀疏而判定不出來，還有案例超過牆鐘上限被中止。

- 範圍是每一個啟動 DOSBox-X 的地方：整局差分（`tools/wgd/dosrun.py`）、`emu`／`timing`／`func_io` 的快照、golden（`run_play.py`）、單元測試（`build_test.py`），以及建置（`build_fd2.py`、`build_replay.py` 與各工具自己的建置，因為 Watcom 在 DOSBox-X 裡執行）。
- 名額的狀態放在共用快取的位置（實作票 49），所有 worktree 看到同一份。
- 持有名額的程序異常結束（被中止、當掉）時，名額要自動釋放，不能留下要人工清的鎖。
- 每次取得名額時記下等了多久，供策略試跑（實作票 35）把「等 DOSBox-X 名額」的時間與工作時間分開量。
- 上限 4 是預設值，可以用設定改，但不在工具裡另外放寬。

## Acceptance criteria

- [ ] 上列每個啟動 DOSBox-X 的地方都經過同一個名額機制；`rg` 搜尋 repo 中啟動 DOSBox-X 的程式碼，沒有繞過它的
- [ ] 兩個以上 worktree 同時跑時，實際同時存在的 DOSBox-X 程序從不超過上限（以程序清單取樣驗證）
- [ ] 強制結束一個持有名額的程序後，名額在不需人工處理的情況下釋放
- [ ] 每次等待的時間有紀錄，可依 worktree 與工具彙總
- [ ] 工具放在 `tools/<工作名稱>/`，`_index.md` 寫明上限、範圍、等待紀錄的位置與格式

依據：[spec](../spec.md)。

## Comments
