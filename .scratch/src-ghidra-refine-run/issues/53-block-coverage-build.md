# 53: 區塊涵蓋率版建置

Status: ready-for-agent
Blocked by: 50

## What to build

一支記錄「哪些基本區塊被執行過」的重建版建置，給整局差分用（實作票 54）。做法是 [測試策略票 03](../../phase3-test-efficiency/issues/03-block-level-coverage.md) 的「單次觸發中斷點的涵蓋率版」：正式建置的同一份 src/、同一套編譯旗標，不加 `-ep`，連結時在 src 物件之後多加一個產生的 .obj。這個 .obj 經 CRT 的 `XI` 初始化表在 `main` 之前，把每個遊戲函式基本區塊的第一個 byte 換成 `INT 3`；程式第一次執行到時記一個位元、寫回原 byte、繼續執行。位元圖在執行中的映像裡，從整局差分本來就拍的快照讀出。

細節以測試策略票 03 的 Comments 為準（試做腳本在暫存區，不保證還在；不在時依該票的說明重寫）：

- **區塊起點**從正式建置的 EXE 與 map 求出：每個遊戲函式（`fd2_*`、`main`）從入口沿控制流走訪，走訪規則與實作票 50 相同（共用同一份程式碼）；另把走到的指令所引用的跳躍表的每個目標當起點。起點是入口、分支目標、條件分支的下一條、呼叫的下一條（不會返回的呼叫之後若沒有走到的指令就不算）。不能把「範圍內的任意 fixup 目標」當起點。
- **.obj** 只有一個程式碼段 `COVT`（class CODE，排在 `_TEXT` 之後），內含初始化常式、例外處理常式、變數、起點表、命中位元圖與原 byte 備份區；在 `XI` 登記一筆（near、優先序在程式庫的之後）。
- 試做確定的限制：例外 3 要用 DPMI 0203h 的例外處理常式（0205h 收不到 `INT 3`）；.obj 必須依 `XIB`、`XI`、`XIE` 的順序宣告這三段；不能用 MODEND 起始位址當進入點，也不能替換 CRT 的 `cstart`；位元圖與備份區要放在程式碼段，不能放進 `DGROUP`（放進去時執行時的物件位址會變，`AIL_internal_register_mix_globals` 多走一條分支）。
- 不是起點的 `INT 3` 交給原本的處理常式。
- 這支建置不跑組語逐條比對關卡（它的程式碼頁在執行中被寫過，比對對象是同一份 src/ 的正式建置）。

## Acceptance criteria

- [ ] 建置時自動檢查，任一項不成立就是建置失敗：
  - `XIB`／`XI`／`XIE` 的順序正確，CRT 掃得到初始化常式
  - `_TEXT` 與同一份 src/ 的正式建置相比，除了指向資料的 fixup 之外逐 byte 相同
  - 遊戲程式碼中原本沒有 `INT 3`
- [ ] 讀位元圖時自動檢查：每個命中的位元都是起點，否則報錯
- [ ] 執行時檢查：從快照確認程式碼與資料物件的實體位址與正式建置相同，不同就報錯。基準不寫死：以同一份 src/ 的正式建置實際執行取得（可取自共用快取中同一個 commit 的結果）
- [ ] 以真實案例驗證：至少一個戰場案例、一個城鎮選單案例、`ch01_new_game` 與原版比對全部一致；這些案例的「入口區塊被執行過的函式」與現有 `-ep` 涵蓋名單（`tests/wgd/coverage/`）逐一相同
- [ ] 量測並記下牆鐘相對一般重建版慢多少（試做是 14～18%）
- [ ] `tools/wgd/_index.md` 寫明做法、與正式建置的差異（`XI` 多 6 byte 使 `_BSS` 後移、執行時物件位址相同、遊戲時間可能多 0～1 tick）與上面的檢查

依據：[spec](../spec.md)。

## Comments

- 來自第 51 張：`-ep` 插樁與三個手寫組語函式（`fd2_save_compute_checksum`、`fd2_save_crypt_buffer`、`fd2_apply_palette_remap_run`）不相容。這三個函式是沒有 frame 的 C 外殼包著自己建 frame、從 `[ebp+8]` 讀參數的 `#pragma aux` 組語，`-ep` 替外殼加上 `push ebp; mov ebp,esp; call __PRO`，組語就把返回位址當成第一個參數。`tools/wgd/covbuild.py` 已改加 `-DFD2_PORTABLE_C`（這三個函式用可攜 C 版），`test_cases.py` 全過。`tools/fd2_play/build_replay.py --cov`（`-ep -DFD2_COV`，只有 `tools/src_ghidra_refine/` 的試做腳本在用）有同樣的問題、尚未修正也未驗證：本票改做不加 `-ep` 的涵蓋率版時，一併決定 replay 的涵蓋率版改加 `-DFD2_PORTABLE_C` 並以一次 replay 驗證，或隨 `-ep` 一起淘汰。本票的 `INT 3` 做法只替換區塊第一個 byte、不改 frame，沒有這個問題。
