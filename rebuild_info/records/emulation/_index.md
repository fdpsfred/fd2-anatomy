# records/emulation/ — 函式級模擬差分的輸入清單

每個計算類函式一份 `<函式>.md`。格式見上一層 `_index.md` 中標題以 `emulation/` 開頭的一節。檔案清單就是本資料夾內除了 `_index.md` 與 `layer2_pending.tsv` 以外的全部檔案。

`layer2_pending.tsv`（`func stub unit`）是「待補第 2 層」清單：連帶受影響而第 2 層留給自己的單位的過場類計算類函式、模擬它要換成替身的一個 callee、登記它的單位。只由合併佇列寫入與移除（`tools/rewrite_run/queues.md`「merge_queue.py」），規定見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 2 項第 4 點。
