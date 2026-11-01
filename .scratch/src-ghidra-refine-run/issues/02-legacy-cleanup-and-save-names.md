# 02: 舊資料整理與存檔改章號

Status: resolved
Blocked by: (none)

## What to build

清掉已全部 closeout 的舊議題檔，並把測試存檔的檔名從 0 起算改成章號，讓章號在整個 repo 一致（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 7、10 節）。

## Acceptance criteria

- [x] `src_issues.json` 已刪除，所屬工具資料夾的 `_index.md` 已更新
- [x] 4 處殘留（`spelleff.c` 等的 sleep 註解殘留、0x2CF71 與 0x344C2 的 plate、0x51B91 多餘的標籤）寫進實作票 36 的「殘留提醒」一節，每處附檔案、函式名與位址
- [x] `tests/saves/` 的檔名改成 `ch01`～`ch30`；讀這些檔的工具、測試與文件同步修改
- [x] 改名後讀存檔的工具與既有回歸測試都實際跑過、結果與改名前相同

依據：[spec](../spec.md)。

## Comments

- 完成。`src_issues.json` 已刪除，`tools/src_refine/_index.md` 與 `tools/_index.md` 已更新；`merge_shards.py` 不改（shard 已刪，無法重跑），文件註明重跑會再產生該檔、`src_info.json` 的 `issue_ids` 已無對應檔案。
- 4 處殘留逐處重新查證現況後寫進[實作票 36](36-phase3-rewrite-all-functions.md)「殘留提醒」。sleep 殘留不只 `spelleff.c`：src/ 有 8 處、Ghidra 註解有 24 個函式或資料，全部列表；0x2CF71 的殘留是 plate「Globals touched」段仍用方向相反的舊 pose 表名稱並留著 NOTE 段（名稱本身已改正）；0x344C2 是 plate 的流水帳句；0x51B91 是非 primary 的 `ai_post_action_consequence_table` 標籤。
- 存檔改名：戰場 `ch00`～`ch29` → `ch01`～`ch30`（含 `.keys.txt`），城鎮 `ch01-04` → `ch02-05` 等、`ch29` → `ch30`。`gen_battle_saves.py`、`verify_battle_saves.py`、`proto_range_snap.py` 的檔名、`--only`／`--ch`、報告鍵與進度訊息改用章號，內部流程仍用 chapter_id；`verify_battle_saves.py` 新增檢查「原版載入的 chapter_id = 檔名章號 − 1」，報告中原版載入章節的欄位由 `chapter` 改名為 `chapter_id`。review 後的程式修正以 CH01、CH30 重跑，產出與全量執行逐 byte 相同、驗證 2/2 通過。
- 改名前後各跑一次（同一個 FD2RP）：`gen_battle_saves.py` 30/30，產出存檔與按鍵紀錄逐 byte 相同；`verify_battle_saves.py` 30/30，報告除只供參考的畫面像素數外相同，檔名檢查 30 章全過；`proto_range_snap.py --state idle` 每章讀回的狀態相同（快照序號與 BIOS tick 依真實時間而變）；`proto_town_macro.py`、`proto_town_dead_save.py` 輸出相同；`build_test.py` 29 passed / 0 failed；`run_all.py` 5/5。
- 重產存檔與 repo 版本在 3 章有地形事件表尾端 8 bytes 的差異（改名前就存在，原因寫在 `tests/saves/_index.md`）。
- `.scratch/src-ghidra-refine/` 的規劃票（03、04、09、22、23）仍寫舊檔名與 0 起算的命名說明；規劃票是定稿的決策紀錄，不改。`proto_town_macro.py --chapter`、`sweep_chapters.py --chapters` 明寫收 chapter_id、不讀 `tests/saves/` 的檔名，不在本票範圍；`tools/fd2_play/_index.md` 的「0..29 章」等文件說法由第 4 階段的票（42、46～48）處理。
