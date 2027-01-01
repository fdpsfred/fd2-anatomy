# tools/_index.md

判斷者：agent
commit：fd166e868

## L3-3 1:dca5ed62e1f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是 Python 腳本、Ghidra 腳本與 Workflow | repo tools/rewrite_run/rewrite.wf.js；repo tools/emu/EmuRun.java；run `git ls-files tools`，有 `.py`、`.java`、`.wf.js` | 修改 | 補上 Ghidra 腳本；刪掉「每個 script 自帶路徑常數、不依賴 legacy/」，這是寫作規定而不是使用者找工具要的資訊 |
| 重用功能時直接 import 別的工具的模組 | repo tools/code_compare/code_compare.py；repo tools/fd2_diff/run_original.py；repo tools/kb_overhaul/gen_ch_encounters.py | 保留 |  |
| 遊戲檔與共用快取的位置由 shared_cache/ 決定 | repo tools/shared_cache/shared_cache.py；run `git grep -n fd2_game_files -- "tools/*.py"`，其他工具只在說明、測試規格與命令列範例寫到這個名稱 | 保留 |  |

## L5-5 1:c7fd8c24abe2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令以各工具的文件為準，不要用 `--help` 試 | repo tools/header_split/assert_probe.py；repo tools/t108_86box/build.py；repo tools/fd2_diff/make_pro_obj.py；run 搜尋 `tools/` 中有 `__main__` 而沒有 argparse 的腳本，三十多支，上列三支都不讀參數 | 修改 | 原寫「CLI 用法看 python <script> --help」；不少腳本不解析參數，加 `--help` 會直接執行，包括會開 DOSBox-X 的 |

## L9-16 8:980bb45b9388

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_build/`：只用 src/ 與 libs/ 產出 FD2.EXE | repo tools/fd2_build/build_fd2.py；repo tools/fd2_build/_index.md；run `python tools/fd2_build/build_fd2.py`，exit 0 | 修改 | 原寫「只用 src/」「不依賴 tests/」；連結還用到 libs/，連結後的組語關卡會讀 tests/asm_align/ 的紀錄 |
| `src_refine/`：hash_check.py 只比對，eqcheck.py 判定是否只差資料位置並重產 baseline | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py；run `python tools/src_refine/hash_check.py`，exit 0 | 修改 | 原寫 hash_check.py 會更新 baseline，它只比對；「另有已完成階段的 workflow」已刪除 |
| `asm_align/`：組語關卡，正式與 replay 建置自動執行，涵蓋率版除外 | repo tools/asm_align/asm_align.py；repo tools/fd2_build/build_fd2.py；repo tools/fd2_play/build_replay.py | 修改 | 補上涵蓋率版不執行 |
| `shared_cache/`：共用快取、遊戲檔位置與指定 commit 的建置 | repo tools/shared_cache/shared_cache.py | 修改 | 原寫「含主線每個 commit 的建置」；prune 只留主線最新與各工作目錄所接的 commit，其他用到時才建置 |
| `dosbox_slots/`：啟動 DOSBox-X 的工具都經由名額，例外列在 exempt.tsv | repo tools/dosbox_slots/exempt.tsv；run `python tools/dosbox_slots/test_dosbox_slots.py`，檢查直接啟動的 `UnitLaunchSites` 四項通過 | 修改 | 原寫「任何」工具都要經由它，漏了豁免清單 |
| `ghidra_slot/`：送腳本的工具都經由名額 | repo tools/ghidra_slot/test_ghidra_slot.py；run `python tools/ghidra_slot/test_ghidra_slot.py`，11 項通過，含掃描全部送腳本的工具 | 保留 |  |

## L20-33 14:9186ea8c3178

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `code_compare/`：比對兩次建置；vs-original 比指定的資料 | repo tools/code_compare/code_compare.py；repo rebuild_info/verification.md | 修改 | 補上 vs-original，資料要與原版核對時用它 |
| `code_emit/`：單元測試的建置、執行與範圍判定 | repo tools/code_emit/build_test.py；repo tools/code_emit/unit_scope.py | 修改 | 刪掉「另有已完成階段的函式產出 workflow」，檔案已經不在 |
| `fd2_play/`：以 replay 建置跑場景並與 golden 比對 | repo tools/fd2_play/run_play.py；repo tools/fd2_play/compare.py | 保留 |  |
| `wgd/`：原版與重建版的整局差分、區塊涵蓋率、挑案例 | repo tools/wgd/wgd.py；repo tools/wgd/blockcov.py；repo tools/wgd/cases.py | 保留 |  |
| `emu/`：從戰場或補拍的快照執行同一函式並比對 | repo tools/emu/emu.py；repo tools/state_snap/state_snap.py | 修改 | 原來只寫戰場快照；規格也可以用補拍的快照 |
| `timing/`：計數比對用於手寫組語與時序敏感函式 | repo tools/timing/timing.py；repo rebuild_info/verification.md | 修改 | 原來漏了手寫組語函式 |
| `key_timing/`：以 7800 cycles 列出處理時間不同的鍵 | repo tools/key_timing/key_timing.py | 保留 |  |
| `func_io/`：手寫組語函式 C 版的輸入輸出差分 | repo tools/func_io/func_io.py | 保留 |  |
| `state_snap/`：補拍快照供三個工具用；reach.py 列出進得去的函式 | repo tools/state_snap/state_snap.py；repo tools/state_snap/reach.py | 保留 |  |
| `fd2_diff/`：執行原版、讀狀態、雙邊載入戰場存檔 | repo tools/fd2_diff/run_original.py；repo tools/fd2_diff/extract_state.py；repo tools/fd2_diff/verify_battle_saves.py；repo tools/fd2_diff/_index.md | 修改 | 原來沒有 _index.md，逐支腳本的說明寫在這一列；已新增 `tools/fd2_diff/_index.md`，細節移過去 |
| `oob_index_audit/`：掃描越界索引 | repo tools/oob_index_audit/scan_oob_index.py | 保留 |  |
| `header_split/`：實測 struct 版面斷言 | repo tools/header_split/assert_probe.py；run `python tools/header_split/assert_probe.py`，RESULT: PASS，exit 0 | 修改 | 原列在「已完成階段的工具」並寫著拆 header；拆 header 的腳本已刪，留下的是現在仍要用的斷言實測 |

## L37-45 9:359e013706c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `rewrite_run/`：派工、兩條佇列、改名、問題帳本 | repo tools/rewrite_run/merge_queue.py；repo tools/rewrite_run/ghidra_sync.py；repo tools/rewrite_run/rename.py；repo tools/rewrite_run/problems.py | 修改 | 刪掉「第 3 階段」；「改名轉錄」改成遊戲識別字改名 |
| `ghidra_align/`：比對的項目 | repo tools/ghidra_align/ghidra_align.py；repo tools/ghidra_align/_index.md | 保留 |  |
| `data_comments/`：資料註解改寫的派工、檢查、套用 | repo tools/data_comments/data_comments.py；repo tools/data_comments/data_comments.wf.js | 保留 |  |
| `ghidra_snapshot/`：匯出進版控的文字快照 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java；repo ghidra_snapshot/_index.md | 保留 |  |
| `english_check/`：列出英文以外的文字，註解中的專有名詞放行 | repo tools/english_check/english_check.py；repo tools/english_check/rules.md | 保留 |  |
| `proper_noun_inventory/`：合併名稱表與識別字表，產生對照表的內容 | repo tools/proper_noun_inventory/extract_names.py；repo tools/proper_noun_inventory/render_table.py | 修改 | 原寫「產出 assets/proper_nouns.md」；它寫到 workspace/，由人複製過去 |
| `proper_noun_occurrences/`：列出錯誤寫法的每一處 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 保留 |  |

## L49-62 14:087e62d8480e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `universe/`：列舉運算元與記憶體存取 | repo tools/universe/universe.py；repo tools/universe/EnumerateUniverse.java | 修改 | 補上記憶體存取 |
| `coverage/`：檢查遊戲程式碼都在函式之內，取代 find_code_gaps | repo tools/coverage/coverage.py；repo rebuild_info/link/code_coverage.md | 保留 |  |
| `frame/`：獨立推算框架位移並與 Ghidra 比對 | repo tools/frame/frame.py | 保留 |  |
| `evidence/`：立即數的使用點與非堆疊記憶體存取的位址來源 | repo tools/evidence/evidence.py；repo tools/evidence/EvidenceFacts.java；repo tools/worklist/worklist.py | 修改 | 原寫「每個記憶體存取」；位址來源只收非堆疊的存取，堆疊存取的證據由 `frame/` 產生 |
| `worklist/`：接成工作清單並依呼叫關係排序 | repo tools/worklist/worklist.py | 保留 |  |
| `classify_run/`：單位與順序、檢查與 commit，現由其他工具引用 | repo tools/classify_run/plan.py；repo tools/classify_run/unit.py；repo tools/rewrite_run/plan.py | 修改 | 原寫派工 workflow；workflow 已刪，留下的是被引用的單位工具 |
| `rollcall/`：點名逐筆歸類、函式層級與靜態 review 紀錄 | repo tools/rollcall/rollcall.py；repo tools/rollcall/_index.md | 修改 | 補上靜態 review 紀錄 |
| `data_evidence/`：資料項目被哪些指令存取 | repo tools/data_evidence/data_evidence.py | 保留 |  |
| `data_design/`：紀錄的檢查、改名與套用 | repo tools/data_design/transcribe.py；repo tools/data_design/renames.py；repo tools/data_design/ghidra_apply.py | 修改 | 設計流程的一次性工具已刪，改寫用途並補上什麼時候要跑 |
| `data_rollcall/`：點名資料紀錄與定義例外 | repo tools/data_rollcall/data_rollcall.py | 保留 |  |
| `kb_rollcall/`：點名核對紀錄與引用，比對資料表與對話 | repo tools/kb_rollcall/kb_rollcall.py；repo tools/kb_rollcall/table_compare/table_compare.py；repo tools/kb_rollcall/text_compare/text_compare.py | 保留 |  |
| `cut_content/`：線索、條目檢查與素材 | repo tools/cut_content/survey.py；repo tools/cut_content/clue_list.py；repo tools/cut_content/entries.py；repo tools/cut_content/media.py | 保留 |  |

## L63-63 1:84e9a39ce0a9

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `shown_text/`：點名文字會不會顯示的紀錄 | repo tools/shown_text/rollcall.py；repo tools/shown_text/_index.md | 修改 | 新增 |

## L67-79 13:040e0f47fd82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `decoders/`：各資源檔的解碼器；對話全文的檢查與改寫 | repo tools/decoders/_index.md；repo tools/decoders/fdtxt_dialog_decoder.py | 修改 | 補上對話全文的檢查與改寫 |
| `dialog_speakers/`：說話者紀錄的點名與證據 | repo tools/dialog_speakers/speakers.py；repo tools/dialog_speakers/evidence.py | 保留 |  |
| `media_convert/`：轉成 PNG、MIDI、WAV | repo tools/media_convert/convert.py | 保留 |  |
| `glyph/`：畫出字模並與倚天字型比對 | repo tools/glyph/render_glyph_atlas.py；repo tools/glyph/et3_pixel_match.py | 修改 | 原寫「glyph id 與 Big5 的對照」；輸出的是編號對應的字，不是 Big5 碼 |
| `rsrc_unresolved/`：列出 FDOTHER.DAT 的載入處，統計四個資源檔 | repo tools/rsrc_unresolved/verify_dead.py；repo tools/rsrc_unresolved/analyze.py | 修改 | 原寫驗證四種檔案的格式結論；analyze.py 只統計，結論以 resource_info/ 為準 |
| `chevt_audit/`：列舉會觸發的章節事件編號，寶物位置也由它取得，沒有 _index.md | repo tools/chevt_audit/enum_live_consequence.py；repo tools/kb_overhaul/gen_ch_encounters.py；run `python tools/chevt_audit/enum_live_consequence.py`，exit 0，列出編號、章與來源；run `python tools/chevt_audit/test_enum_live_consequence.py`，3 項通過 | 修改 | 原寫它判斷 `__unref_` handler 是否用得到；腳本只列編號與依據，對到函式與判斷由人做 |
| `program_analysis/`：CRT 辨識、fixup 表、呼叫圖與 pool | repo tools/program_analysis/_index.md；repo tools/program_analysis/build_call_graph.py；repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/program_analysis/function_audit/sync_check.py；repo tools/program_analysis/realfile_groundtruth/dump_real.py | 修改 | 函式、資料、跳躍表的檢查與遊戲檔期望值的腳本已刪 |
| `compiler_id/`：編譯器與語言的證據、fndiff、號性 | repo tools/compiler_id/_index.md；repo tools/compiler_id/fndiff.py；repo tools/compiler_id/signedness.py | 保留 |  |
| `ail_extract/`：抽出 AIL 並重建、驗證 | repo tools/ail_extract/_index.md；repo tools/ail_extract/verify_lib.py | 保留 |  |
| `growth_table/`：角色成長數值表網頁 | repo tools/growth_table/build_page.py；repo tools/growth_table/page_template.html | 修改 | 原寫「角色屬性數值比較」，網頁的名稱是「角色成長數值表」 |
| `kb_overhaul/`：產生章節文件三段的底稿 | repo tools/kb_overhaul/gen_ch_section3.py；repo tools/kb_overhaul/gen_ch_shops.py | 修改 | 改用章節文件的段名，並說明是底稿，不會寫進章節文件 |

## L83-87 5:6d39a172b155

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snd_kbd_diag/`：播放音效並錄音，判斷有沒有聲音 | repo tools/snd_kbd_diag/run_sfxdiag.py；repo tools/snd_kbd_diag/sfxdiag.c | 修改 | 原寫也診斷鍵盤；鍵盤的腳本已經不在 |
| `t108_86box/`：檢查圓形亮光特效當機 | repo tools/t108_86box/build.py；repo tools/t108_86box/check.c | 修改 | 「白光柱特效」改用工具文件的稱呼，並寫明是查當機原因 |
| `stkdiag/`：找出觸發堆疊探測的函式 | repo tools/stkdiag/gen_stkdiag.py | 修改 | 補上是重建版顯示的訊息 |

## L91-94 4:da4f1ac41697

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `data_emit/`：歷史紀錄與改名腳本；現在用 vs-original 與 ghidra_align 核對 | repo tools/data_emit/_index.md；repo tools/data_emit/rename_global.py | 修改 | 原寫以 verify_real.py 逐 byte 驗證；該腳本的結論不可靠，已刪 |
| `src_ghidra_refine/`：仍被引用的試做腳本 | repo tools/src_ghidra_refine/_index.md；repo tools/fd2_play/test_golden_cov.py；repo tools/asm_align/test_asm_align.py | 修改 | 指令層歸類、模擬差分、按鍵注入的試做腳本已刪，依留下的檔案改寫 |

## L98-101 4:c22527300248

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| data/ 放進版控的輸入與紀錄 | repo tools/src_refine/data/baseline_eq.json；repo tools/compiler_id/data/no_probe.tsv；repo tools/code_emit/data/routing.json；repo tools/program_analysis/crt_fid_match/data/observations_all.json | 修改 | 原寫「無法靠 script 重產的輸入」；baseline 是腳本產生的，另有歷史紀錄 |
| workspace/{tool}/ 放中間檔與輸出，少數用別的名稱 | repo tools/program_analysis/build_call_graph.py；repo tools/fd2_diff/run_original.py | 修改 | 原寫一切輸出都在同名資料夾；呼叫圖寫到 workspace/call_graph/ |

## L103-107 4:9b49d70f62db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 進版控的產物直接寫到 repo 中的位置 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java；repo tools/rewrite_run/merge_queue.py；repo tools/cut_content/media.py；repo tools/cut_content/survey.py；repo tools/growth_table/build_page.py | 修改 | 改成舉例，補上網頁；刪掉「第 3 階段」與說不完整的「例外有兩種」 |
| 共用快取放哪些結果，規則見 usage.md | repo tools/wgd/origcache.py；repo tools/emu/origout.py；repo tools/dosbox_slots/dosbox_slots.py；repo tools/ghidra_slot/ghidra_slot.py；repo tools/rewrite_run/rewrite_common.py；repo tools/rewrite_run/problems.py；repo tools/shared_cache/usage.md | 修改 | 補上 Ghidra 排隊的等待紀錄、問題回報與署名；規則已從 _index.md 移到 usage.md |
| 單元測試的輸出在 tests/OUT/，不進版控 | repo tools/code_emit/build_test.py；run `git check-ignore tests/OUT`，印出 tests/OUT | 修改 | 原來沒有寫 |

## L109-109 1:a9a352250c62

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要時重跑，不留快照；呼叫圖的例子 | repo tools/program_analysis/build_call_graph.py；repo CLAUDE.md | 保留 |  |
| 放進知識庫的結果由工具寫入，或由人複製 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；repo tools/proper_noun_inventory/render_table.py | 修改 | 原以 build_final_lookup.py 為例；它已不能重新產生現在的對照檔，改用專有名詞對照表 |
