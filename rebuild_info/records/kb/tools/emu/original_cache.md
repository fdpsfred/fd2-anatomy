# tools/emu/original_cache.md

判斷者：agent
commit：a521c3f59

## L5-5 1:4a4314d0b30a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個工具原版那一邊的快照與模擬輸出不依賴重建版，指紋中沒有重建版的輸入 | repo tools/emu/battlesnap.py:213-225；repo tools/emu/origout.py:89-124；repo tools/state_snap/state_snap.py:304-319；repo tools/emu/emu.py:817-827；repo tools/timing/timing.py:983-991；repo tools/func_io/func_io.py:762-774 | 保留 | |
| 結果存在 repo 外、所有 worktree 共用的快取 | repo tools/shared_cache/shared_cache.py:71-74；run `python tools/shared_cache/shared_cache.py where`，位置在使用者的 Documents 之下、repo 之外 | 修改 | 原寫「存在 `tools/shared_cache/`」；那是管理快取的程式，結果不在這個資料夾裡。加上用法文件的連結 |
| 指紋輸入改變就重新產生並存入，不必手動清除 | repo tools/shared_cache/shared_cache.py:142-146,184-194 | 保留 | |
| 重建版每次照常執行 | repo tools/emu/battlesnap.py:257-264；repo tools/emu/emu.py:822-828；repo tools/timing/timing.py:986-988；repo tools/func_io/func_io.py:771-773 | 保留 | |

## L7-11 5:e825e438505a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個 namespace 的名稱，戰場快照每章兩張 | repo tools/emu/battlesnap.py:57,61,201-202；repo tools/state_snap/state_snap.py:55；repo tools/emu/emu.py:85；repo tools/timing/timing.py:79；repo tools/func_io/func_io.py:67 | 保留 | |
| 原版執行的輸入有哪些 | repo tools/wgd/origcache.py:55-68,109-161；repo tools/wgd/keyinj.py:125-133 | 修改 | 補上組譯 TSR 的 LLVM、DOSBox-X 的設定，以及解碼時從 `src/` 取得的位址、寬度與配置長度；原來沒寫，改 `src/` 造成重拍時看不出原因 |
| 戰場快照：拍攝與檢查的程式改變就重拍，註解不算 | repo tools/emu/battlesnap.py:75-76,213-225；repo tools/wgd/origcache.py:71-101 | 保留 | |
| 戰場快照：檢查所讀的符號換了位址，或全域的寬度改變 | repo tools/emu/battlesnap.py:205-210 | 修改 | 原來只寫位址；指紋也包括 `src/include/` 宣告的寬度，並列出 `__GETDS` |
| 補拍快照：規格的區塊（連同註解）與原版函式的入口位址 | repo tools/state_snap/state_snap.py:112-116,292-319 | 修改 | 原寫「改名不算」；規格自己提到的函式改名會使規格也要改，仍會重拍，所以限定為沒有提到的函式。補上區塊內的註解也算，以及規格提到的符號與堆疊上下限的位址 |
| 模擬輸出的四項指紋輸入，Ghidra script 連註解都算 | repo tools/emu/origout.py:49-56,99-104；repo tools/emu/emu.py:635-644；repo tools/func_io/func_io.py:559-560 | 修改 | 補上工作檔中快照與輸出的路徑不算、引用的檔案看內容 |

## L13-15 3:85915bc54aa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重拍的快照不會逐 byte 相同，不同的是 BIOS tick、堆疊、畫面緩衝與動畫計數；判定為穩定的遊戲狀態相同 | run 讀出快取中同一張戰場快照的各次拍攝（30 章的 `idle` 與 `range` 共 60 張，每張至少 4 次）：RAM 每次都不同，`tools/wgd` 讀出的遊戲狀態全部相同，再逐 byte 比對其中 CH01、CH02、CH04，不同的 byte 幾乎都在 `data_fd2_graphics_work_area_ptr` 的區塊，其餘是 0x46C 的 tick、堆疊、DOS 記憶體與記錄 tick 或動畫影格的全域 | 保留 | |
| 標成 `unsettled` 的補拍快照連亂數種子都可能不同 | run 比較快取中行軍確認框與城鎮武器店選單兩張補拍快照的各次拍攝：`data_fd2_shared_rng_seed` 不同，戰場指令選單那一張（穩定）相同；repo tools/state_snap/spec.md:21 | 修改 | 原寫重拍的快照遊戲狀態都相同；對不穩定的補拍快照不成立 |
| 保存固定的一份，使用同一張快照的工具從同一份出發 | repo tools/emu/battlesnap.py:228-254；repo tools/state_snap/state_snap.py:322-349 | 修改 | 原寫「三個工具用同一組」；補拍快照也一樣，改成涵蓋兩者 |
| 出處檔的名稱 | repo tools/emu/battlesnap.py:59,239-240；repo tools/state_snap/state_snap.py:57,337-338 | 修改 | 原寫 `cached_*.json`，改成兩種快照各自的檔名 |
| 名額上限超過 4 就報錯；期間輸入改變就不存入 | repo tools/wgd/origcache.py:48,133-139；repo tools/emu/battlesnap.py:233-248；repo tools/state_snap/state_snap.py:331-343 | 修改 | 補上只有快取沒有、真的要拍時才檢查名額 |
| 名稱換成記號，改名不使輸出失效 | repo tools/timing/timing.py:920-980；repo tools/func_io/func_io.py:540-582；repo tools/emu/emu.py:610-673；repo tools/emu/origout.py:100-123 | 保留 | `emu` 的工作檔本來就只有位址，沒有遊戲的名稱 |

## L16-16 1:87195f8c7c8c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 有未存的修改或執行期間有改變時照樣執行但不存入 | repo tools/emu/origout.py:59-65,113-121；repo tools/data_design/GhidraState.java | 修改 | 原來只寫未存的修改；執行前後的狀態不同（包括執行期間存檔）也不存入。另寫明取自快取時不受影響 |

## L18-18 1:014ef5207cb6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 報告的 `original` 有四種值 | repo tools/emu/origout.py:89-124；repo tools/emu/emu.py:829；repo tools/timing/timing.py:1040-1058；repo tools/func_io/func_io.py:767-780 | 修改 | 補上 `timing` 是每張快照一項，`produced unsaved` 也包括執行期間 Ghidra 有改變 |
| 這次產生時另有 `.canonical.job` 與 `.canonical.tsv` | repo tools/emu/origout.py:110-114；repo tools/timing/output.md:37 | 修改 | 寫明 `produced unsaved` 也有這兩個檔 |

## L22-22 1:2057b1e42a69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 fixup 定出每個物件的基底，必須一致並與內容簽章相同，再逐 byte 比對 | repo tools/emu/layout.py:91-125 | 保留 | |
| 唯一允許不同的是啟動時寫入、`__GETDS` 讀回的選擇子 | ghidra 0x3CABA _cstart_；ghidra 0x3CBC4 __GETDS；ghidra 0x3C9D8；repo tools/emu/layout.py:79-88,120-125；run 以 `layout.locate` 驗證原版 CH01 到 CH09 的快照：不同的只有 0x3C9D8、0x3C9D9 | 修改 | 內容不變，補上大小與原版的位址 |
| 失敗的意思 | repo tools/emu/layout.py:98-125 | 保留 | |

## L24-24 1:25fa311f0c3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版三個物件，object 3 放不屬於 DGROUP 的遊戲資料 | ghidra 0x10000-0x4EBD8, 0x50000-0x556AF, 0x60000-0x634D1；repo rebuild_info/link/le_layout.md:48-52；run 解原版 LE 物件表：基底 0x10000、0x50000、0x60000 三個 | 修改 | 原把 object 3 稱為 FAR_DATA；LE 檔中沒有這個名稱，改用 `le_layout.md` 的說法並加連結 |
| 重建版兩個物件，遊戲資料都在 DGROUP | run 解目前建置的 `FD2.EXE` 的 LE 物件表：0x10000 與 0x50000 兩個，連結 map 的第 2 段全部屬於 DGROUP | 修改 | 原寫「FAR_DATA 併入 DGROUP」，配合上一列改寫 |
| 同名全域位址不同，以名稱對應 | repo tools/emu/symbols.py:112-142 | 修改 | 補上因此以名稱對應 |
| 堆疊上下限的對照表 | repo tools/emu/emu.py:93-96,419-421；repo tools/timing/timing.py:480；repo tools/state_snap/state_snap.py:61-63 | 修改 | 補上 `state_snap.py` 用的是自己的 `STACK` |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| cached_chNN.json | `battlesnap.py` 寫出的檔名樣式，NN 是章號，不是 repo 中的檔案 |
