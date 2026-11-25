# 58: DOSBox-X 同時數的共用上限

Status: ready-for-agent
Blocked by: 49

## What to build

第 3 階段多個 worktree 同時進行時，所有 worktree 合起來**同時最多 4 個 DOSBox-X**，超過就排隊等名額。依據 [測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)「DOSBox-X 的同時數」：這台 8 核機器同時 8 個 DOSBox-X 時，每個執行比同時 4 個慢 3.9 倍、總吞吐量只有約一半，快照變稀疏而判定不出來，還有案例超過牆鐘上限被中止。

- 範圍是每一個啟動 DOSBox-X 的地方：整局差分（`tools/wgd/dosrun.py`）、`emu`／`timing`／`func_io` 的快照、golden（`run_play.py`）、單元測試（`build_test.py`），以及建置（`build_fd2.py`、`build_replay.py` 與各工具自己的建置，因為 Watcom 在 DOSBox-X 裡執行）。repo 中直接啟動 DOSBox-X 的檔案共 17 個；上面以外的 12 個在 `tools/ail_extract/`（3）、`tools/snd_kbd_diag/`（3）、`tools/header_split/`（1）、`tools/src_ghidra_refine/proto_*`（5）。每一個不是接上名額機制，就是列進工具的豁免清單並寫明理由（只限第 3 階段的流程不會執行的一次性腳本）。
- 逾時從取得名額之後才起算（`dosrun.py` 的牆鐘上限、`build_fd2.build()` 的 300 秒），排隊的時間不算。
- 名額的狀態放在共用快取的位置（實作票 49），所有 worktree 看到同一份。
- 持有名額的程序異常結束（被中止、當掉）時，名額要自動釋放，不能留下要人工清的鎖。
- 每次取得名額時記下等了多久，供策略試跑（實作票 35）把「等 DOSBox-X 名額」的時間與工作時間分開量。
- 上限 4 是預設值，可以用設定改，但不在工具裡另外放寬。

## Acceptance criteria

- [ ] `rg` 搜尋 repo 中啟動 DOSBox-X 的程式碼：每一處不是經過名額機制，就是在豁免清單中；有測試比對兩者
- [ ] 排隊等名額超過原本的逾時長度時，工作不會因此逾時；有測試
- [ ] 兩個以上 worktree 同時跑時，實際同時存在的 DOSBox-X 程序從不超過上限（以程序清單取樣驗證）
- [ ] 強制結束一個持有名額的程序後，名額在不需人工處理的情況下釋放
- [ ] 每次等待的時間有紀錄，可依 worktree 與工具彙總
- [ ] 工具放在 `tools/<工作名稱>/`，`_index.md` 寫明上限、範圍、等待紀錄的位置與格式

依據：[spec](../spec.md)。

## Comments
