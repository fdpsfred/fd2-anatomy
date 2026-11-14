# 改寫驗證文件、執行規格與實作票

Type: task
Status: resolved
Blocked by: 10

## Question

把本地圖全部決定（Decisions so far 的每一張票）改寫進 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」、[執行規格](../../src-ghidra-refine-run/spec.md) 與實作票 34～38，改完後這張地圖的目的地就到了。要寫進去的項目：

- **關卡表**：每個函式跑哪些檢查、哪些只在改到相關內容時跑、哪些重複使用保存的結果、哪些只在里程碑跑；機器碼不變的快速通道；合併前只重跑建置與機器碼比對；同時最多 4 個 DOSBox-X 的共用上限；每個函式各跑整局差分、重建版快照每個函式自己重拍只拍用到的章；golden 的定位與依 commit 種類的重新凍結規則；「原版沒有呼叫者」與「案例集沒有走到」分開標示；整局差分不比畫面的理由。
- **各工具的改法**：機器碼比對正式工具（含 LE 標頭、同名 static 分辨模組）、區塊涵蓋率版正式工具（要寫成檢查：`XIB`／`XI`／`XIE` 順序正確、`_TEXT` 與正式建置除指向資料的 fixup 外逐 byte 相同、每個命中位元都是區塊起點、執行時物件位址與正式建置相同）、原版結果的共用快取（`timing` 以位址保存）、`tools/wgd` 改嚴的穩定判定、`snapshot.py` 加 9 個純量、`run_all.py` 接受場景清單、`build_test.py` 不碰受測函式時不跑、`tests/dosbox.conf` 旗標與正式建置相同（要不要重用正式建置的 .obj 由實作者決定）、12 個單元測試期望值改寫與 `test_checksum_u32_wrap` 改名。存放處與過期處理照 [保存結果的存放處、過期處理與改寫前建置的取得](10-storage-and-pre-rewrite-build.md)。
- **實作票 34**：完整案例集時一起產生原版結果存檔、全部 143 個案例的區塊涵蓋名單（含 CH02～CH30 的 87 個戰場案例），以及 `emu`／`timing`／`func_io` 共用的原版 30 章快照。
- **實作票 35 擴大為策略試跑**：純改名、機器碼有變的一般函式、計算類、時序敏感各一個走完新策略，最好在多個 worktree 同時進行；每個函式的工作時間與等待時間（等合併佇列、等 DOSBox-X 名額）分開量，合併佇列中每一步（含 agent 改 Ghidra、匯出快照）都量，並確認測試涵蓋到改動；等待多於工作時依 [差分的執行粒度與重建版快照的重拍時機](06-per-function-vs-batch.md) 的順序砍（第 2 步就是把各工具重複的建置合併成一次），砍完再量。

## Comments

## Answer

使用者決定（2026-11-14）：新工具每支各開一張實作票，不併成一張（併成一張會超出一個 session 的工作量）；`rebuild_info/verification.md` 等工具都做完才改，因為知識庫中的每條指令都要現在就能照著跑，這和實作票 25 在工具完成後才改寫驗證文件的做法相同。地圖的目的地依此改寫。

寫進的地方：

- **新的實作票**（`.scratch/src-ghidra-refine-run/issues/`）：
  - [49：共用快取的位置、有效判斷與主線建置](../../src-ghidra-refine-run/issues/49-shared-cache.md)
  - [50：每個函式的機器碼比對](../../src-ghidra-refine-run/issues/50-function-code-compare.md)（49 之後）
  - [51：整局差分改嚴的穩定判定與 9 個狀態欄位](../../src-ghidra-refine-run/issues/51-wgd-strict-settle-and-scalars.md)
  - [52：整局差分的原版結果快取](../../src-ghidra-refine-run/issues/52-wgd-original-result-cache.md)（49、51 之後）
  - [53：區塊涵蓋率版建置](../../src-ghidra-refine-run/issues/53-block-coverage-build.md)（50 之後，共用走訪程式碼）
  - [54：整局差分接上區塊涵蓋與涵蓋名單](../../src-ghidra-refine-run/issues/54-wgd-block-coverage-lists.md)（50、52、53 之後）
  - [55：模擬類工具的原版快照與輸出快取](../../src-ghidra-refine-run/issues/55-emu-timing-funcio-original-cache.md)（49 之後）
  - [56：自我回歸測試依改動挑選](../../src-ghidra-refine-run/issues/56-self-regression-selection.md)（50、57 之後）
  - [57：單元測試對齊原版組語與正式建置](../../src-ghidra-refine-run/issues/57-unit-tests-original-values-and-flags.md)
  - [58：DOSBox-X 同時數的共用上限](../../src-ghidra-refine-run/issues/58-dosbox-slot-limit.md)（49 之後；同時記下等待時間供策略試跑）
  - [59：改寫驗證關卡文件](../../src-ghidra-refine-run/issues/59-phase3-verification-gate-docs.md)（49～58 之後）：新關卡的全文（受影響函式與分流、完整路徑、合併前、合併後、里程碑、共用限制），以及同一份文件中要同步的段落（不比畫面的理由、golden 的定位）
- **既有實作票**：34 改成等 33 與 59，並在同一次完整案例集產生原版結果快取、全部案例的區塊涵蓋名單、golden 函式名單；35 擴大為策略試跑（四種函式、工作與等待分開量、太慢時依序砍）；36 補上快速通道與完整路徑、合併佇列寫名單與建置、「只做靜態 review」清單的累積；37 的清單兩種理由分開標示、完整案例集改用正式建置只跑重建版。38 不受影響。
- **執行規格**：開頭註明測試策略地圖是第 3 階段測試的定案來源；名詞加「共用快取」「區塊涵蓋率版」「快速通道」，完整案例集改為 143 個；故事 60、74、79、80、84、85、87、88 依定案改寫；新增「第 3 階段的測試策略」故事 115～125；Implementation Decisions 的「驗證」與「平行、合併與續跑」、Testing Decisions、Further Notes 的粗估同步。

本票 Question 列的項目逐一對到：關卡表 → 實作票 59；機器碼比對 → 50；區塊涵蓋率版與它的四項檢查 → 53；原版結果的共用快取 → 49、52、55（`timing` 以位址保存在 55）；改嚴的穩定判定與 `snapshot.py` 的 9 個純量 → 51；`run_all.py` 接受場景清單與 `build_test.py` 不相關時不跑 → 56；`tests/dosbox.conf` 旗標、期望值改寫與 `test_checksum_u32_wrap` 改名 → 57（要不要重用正式建置的 .obj 由實作者決定）；同時最多 4 個 DOSBox-X → 58；實作票 34、35 → 上面所列。

