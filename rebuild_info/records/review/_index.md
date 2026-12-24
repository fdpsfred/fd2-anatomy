# records/review/ — 靜態 review 對照紀錄

每個函式一份 `<函式>.md`，逐函式改寫時由改寫者寫。格式見上一層 `_index.md` 中標題以 `review/` 開頭的一節。紀錄清單就是本資料夾內除了 `_index.md` 與 `static_only.tsv` 以外的全部 `.md` 檔，數量與缺漏以 `tools/rollcall/` 的點名報告為準。

`static_only.tsv`（`func reason unit`）是「只做靜態 review」的函式清單：改變的基本區塊沒有被任何案例執行到（`reason` 為「案例集沒有走到」），或原版沒有呼叫者（「原版沒有呼叫者」）的函式，只有第 1 層驗證。改寫者送件時列出（`tools/rewrite_run/merge_queue.py submit --static-only`），合併佇列合併時寫入，同一個函式以最新一次合併為準。里程碑重產涵蓋名單後以 `tools/rewrite_run/static_only.py check` 核對：沒有任何案例進入、也沒有第 2 層規格的函式都要在清單上（這樣補上的列 `unit` 寫 `-`），全部區塊都已被案例集執行到的函式要移除。原版的共用結尾片段在 src/ 沒有函式（`records/ghidra/no_src.tsv`），不列入。分派表中有位置、但遊戲資料從不選用的函式，理由同樣是「原版沒有呼叫者」。
