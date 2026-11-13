# Ghidra 連續執行時的記憶體成長

Type: task
Status: resolved
Blocked by: (none)

## Question

[現行關卡每一項的實際耗時](01-current-gate-cost.md) 量到：Ghidra script 連續執行時 javaw 的記憶體會長大，曾在約 3 GB 被系統以記憶體不足中止。[差分的執行粒度與重建版快照的重拍時機](06-per-function-vs-batch.md) 決定不以定時重開 Ghidra 處理，要查清楚原因：

- 這台電腦 16 GB 記憶體、pagefile 1 GB；Ghidra 沒有設 `GHIDRA_MAXMEM`，Java 預設最大 heap 約為實體記憶體的四分之一（約 4 GB）。成長是「heap 還沒到上限、Java 不急著回收」，還是 Ghidra 中確實有東西累積不釋放？
- 查法：以 `GHIDRA_MAXMEM`（只改設定）給較小的上限，連續多次執行第 3 階段每個函式都會跑的 Ghidra 檢查（`rollcall.py`、`ghidra_align.py --only`、`english_check.py`、`proper_noun_occurrences.py`）與匯出快照，記錄每次 GC 後的 heap 用量。持平就定下上限值並寫進 Ghidra 的啟動做法；持續上升就找出是哪個 script 或 MCP 呼叫造成累積並從根本修正。
- 同時要考慮第 3 階段同時有 4 個 DOSBox-X 與建置在跑時，系統剩下的記憶體夠不夠容納 Ghidra 的上限。

## Answer

量測環境：2026-11-11，主線 94b0b44c（src/ 未改動），Ghidra 12.1.2、JDK 26.0.1（G1 回收器）。量的方法：每執行完一個工具就用 JDK 內建的 `jcmd <pid> GC.run` 強制做一次完整回收，記下回收後 heap 還剩多少（真正被留住的量）；另以 `jcmd <pid> VM.log ... what=gc` 在執行中開啟回收紀錄，看每次回收後剩多少（執行中實際需要的量）。兩者都不必重開 Ghidra。拋棄式的量測程式留在 `workspace/phase3-test-efficiency/ghidramem/`（`loop.py` 跑四支每函式檢查與匯出快照、`loop_cmd.py` 跑任意工具並取樣高峰、`syscommit.py` 取樣整台電腦的承諾記憶體）；暫存區不保證留存，結論以本票為準。

### 沒有累積

- 每函式都會跑的 `rollcall.py`、`ghidra_align.py --only`、`english_check.py`、`proper_noun_occurrences.py` 與匯出快照，連續 30 輪（150 次）：每次強制回收後都在 169～190 MB，第 1 輪與第 30 輪相同。
- 模擬類工具 `emu.py run`（fd2_calc_magic_damage、fd2_ai_score_physical_attack）、`timing.py count`、`func_io.py run`（save_compute_checksum）共 21 次：每次強制回收後都在 168～176 MB。
- 被量測的 Ghidra 在開始前已連續開著 4 天、跑過大量檢查，強制回收後一樣只剩 168 MB。
- 看起來會長大，是因為 heap 上限是預設的約 4 GB（實體記憶體的四分之一）：Java 在離上限還遠時不急著回收，就向系統多要空間。不設上限時執行中 heap 的已要空間最高約 1.9 GB，javaw 整體最高約 2.3 GB；但執行中每次回收後最多只剩 346 MB，回收停頓合計約 2 秒、單次最長 27 毫秒。

### 「約 3 GB 被系統以記憶體不足中止」沒有證據

[現行關卡每一項的實際耗時](01-current-gate-cost.md) 那次（2026-11-07）：Ghidra 的 `application.log` 沒有任何記憶體不足錯誤，01:28 的紀錄是視窗依序關閉、MCP 伺服器依序停止的正常關閉，01:29 重新啟動；Ghidra 目錄沒有那天的 Java 當機報告（唯一一份 `hs_err_pid1208.log` 是 10 月 25 日畫面元件 `awt.dll` 的當機，與記憶體無關）；Windows 系統紀錄沒有資源耗盡事件（2004），應用程式紀錄沒有 javaw 異常結束。兩張舊票的說法已依此更正。

### heap 上限定為 1 GB

- 以 `GHIDRA_MAXMEM=1G` 重開 Ghidra（啟動參數成為 `-Xmx1G`），上面全部工具各跑 3 輪：全部正常完成，耗時與不設上限相同或略快（上限 1 GB／不設上限：`emu` 131～133／138～139 秒、`fd2_ai_score_physical_attack` 241～243／252 秒、`timing` 39／41～47 秒、`func_io` 40／42 秒、`rollcall` 20～22／20～29 秒、`proper_noun_occurrences` 33／34～37 秒）；回收紀錄中所有完整回收都是 `jcmd` 觸發的，沒有一次是空間不夠被迫做的；執行中每次回收後最多 326 MB；javaw 整體最高約 1.4 GB。
- 第 3 階段的負載：整台電腦能承諾的記憶體上限是 17.3 GB（16 GB 實體＋1 GB pagefile）。同時跑兩個整局差分案例（4 個 DOSBox-X，每個最多約 140 MB，合計最多約 0.5 GB）與 `emu.py run fd2_ai_score_physical_attack`，VS Code 等照常開著，承諾總量最高 12.9 GB，剩約 4.4 GB。不設上限時 Ghidra 最多可到約 4.4 GB（heap 4 GB 加約 0.4 GB 其他），剩餘會降到約 1 GB；上限 1 GB 時 Ghidra 最多約 1.4 GB。
- 使用者決定：上限 1 GB，設成 Windows 使用者環境變數 `GHIDRA_MAXMEM=1G`（Ghidra 的 `ghidraRun.bat` 本來就讀這個變數，不改 Ghidra 的檔案）。設定前就開著的 shell 不會繼承使用者環境變數，所以 `CLAUDE.md` 的自動重啟步驟與 `tools/code_emit/emit_review.wf.js` 的重啟指令改為啟動時明確帶上 `GHIDRA_MAXMEM=1G`。
- 1 GB 只以腳本與模擬類工具驗證過，使用者在 Ghidra 視窗中的大量互動操作沒有量。

### 量測中看到的事實

負載測試時 `ch01_macro_2` 原版那一邊有 1 個檢查點判定不出來（機器忙時原版跑 271 秒、單獨跑 167 秒，快照取樣變稀疏），兩邊沒有不一致。這是 [原版結果只產生一次](04-original-result-cache.md) 記錄過的現象，改嚴的穩定判定已列在地圖「改寫文件」，沒有新項目。
