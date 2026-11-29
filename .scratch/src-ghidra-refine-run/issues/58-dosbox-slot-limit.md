# 58: DOSBox-X 同時數的共用上限

Status: resolved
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

- [x] `rg` 搜尋 repo 中啟動 DOSBox-X 的程式碼：每一處不是經過名額機制，就是在豁免清單中；有測試比對兩者
- [x] 排隊等名額超過原本的逾時長度時，工作不會因此逾時；有測試
- [x] 兩個以上 worktree 同時跑時，實際同時存在的 DOSBox-X 程序從不超過上限（以程序清單取樣驗證）
- [x] 強制結束一個持有名額的程序後，名額在不需人工處理的情況下釋放
- [x] 每次等待的時間有紀錄，可依 worktree 與工具彙總
- [x] 工具放在 `tools/<工作名稱>/`，`_index.md` 寫明上限、範圍、等待紀錄的位置與格式

依據：[spec](../spec.md)。

## Comments

- 結案（2026-11-30）：工具在 `tools/dosbox_slots/`（機制、規則與等待紀錄格式見其 `_index.md`）。名額是共用快取下 `dosbox_slots/slot-<編號>.lock` 的檔案鎖，由作業系統在持有程序結束時解除；經由名額啟動的程序放在 kill-on-close 的 Windows job object，持有者被強制結束時它的 DOSBox-X 一併結束。票上列的 5 個啟動點都經由名額啟動，另外把主線建置（`shared_cache._build_commit`）也接上：它由父程序持有名額、以 `spawn` 執行匯出的 commit 的 `build_fd2.py`，子程序靠環境變數沿用名額（匯出的樹沒有這個資料夾，舊 commit 也不會自己取名額）。其餘 12 個直接啟動的檔案列在 `exempt.tsv`；其中 4 個原本用 `build_fd2.DOSBOX` 取執行檔名稱，`build_fd2.py` 改經名額啟動後沒有這個常數，改成直接寫 `"dosbox-x"`。
  - 驗證：`test_dosbox_slots.py` 全部 26 項、`test_shared_cache.py` 全部 43 項通過；`build_fd2.py` 建置出的 FD2.EXE 與 baseline 逐 byte 相同（`hash_check.py` PASS），src/ 沒有改動。量到的時間：`build_fd2.py`、`build_replay.py` 含關卡各約 60 秒，golden `boot` 約 5 秒。
  - 審查（Standards 與 Spec 兩軸）後的修正：偵測規則改成不分大小寫、認得整條命令字串與 `dosbox-x.exe` 字樣，並禁止其他 script 取用模組的執行檔查找與沿用名額的環境變數；等待紀錄記排隊時實際用的上限；`build_test.py` 在任何結束方式下都還原 `testmain.c`（原本只有啟動失敗與正常結束兩條路徑會還原）；豁免理由不寫計畫階段。不改的：`build_fd2`／`build_replay` 與 `run_play`／`build_test` 的輪詢迴圈本來就重複，這張票只把它們移進名額區塊，不另外合併。
