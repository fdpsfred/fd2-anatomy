# 可以刪掉的工具、資料與文件：候選清單

使用者決定（2026-12-29）：這個階段不再要求工具完全沒有瑕疵，找出可以刪掉、沒在用的工具、資料與文件。這份是候選清單，**清單上的項目都還沒有刪，等使用者同意才動手**。

## 怎麼判斷

看「之後還會不會用到」。之後剩下的工作是：第 48 張（根目錄文件與結案）、第 71 張（使用者過目）、一張集中修正票（改程式、建置、跑全部關卡），以及日後改程式或 Ghidra 時的正常關卡。

- 刪掉的東西都能從 git 歷史找回來，下面說的「失去什麼」是指在現在的檔案中找不到。
- 引用關係是用搜尋與讀程式查出來的，沒有真的刪掉再跑一遍。實際刪除時，每一批都要重跑受影響的測試與點名。
- 檔數與大小不含核對紀錄（`rebuild_info/records/kb/`）。總表中同一個檔只算一次：C5、C7、C8 各有一支測試已算在 C1。

## 總表

| 類 | 意思 | 項數 | 檔數 | 大小 |
| --- | --- | --- | --- | --- |
| A | 可以直接刪，只要順手改掉說明文件中提到它的句子 | 10 | 61 | 約 0.7 MB |
| B | 還有保留的程式或文件用到它，或裡面有別處沒有的結論，要先處理才能刪 | 19 | 243 | 約 3.3 MB |
| C | 取決於使用者的想法或時機 | 13 | 607 | 約 5.8 MB |

整個 repo 進版控的檔案約 53 MB，所以刪除的好處主要是「少很多要看、要維護的東西」，省空間是其次。

## 需要使用者決定的事

1. **A 類全部刪除，可以嗎？** 建議可以。
2. **B 類要做到哪裡？** 建議全部同意，依下面的時機分批做；只有 B14 省下的少、要改的多，可以不做。最大的一塊是 B1～B3（逐函式改寫的派工與合併流程）：那個流程已經做完，但刪之前要先簡化一支還要用的程式並改寫關卡文件。
3. **C1：工具自己的測試要不要留？** 建議集中修正票做完後刪。
4. **C2、C3：已完成的票、工具文件的核對紀錄要不要留？** 建議第 48、71 張結案後刪。
5. **C8、C12、C13：使用者自己還用不用？** 86Box 檢查程式、攻略本查詢程式、顯示 context 用量的 skill。

## 建議的時機

| 時機 | 項目 |
| --- | --- |
| 同意後就能做 | A 全部 |
| 第 48 張結案之前（會改到關卡文件與核對紀錄，先改完再結案才不會重做） | B1～B7、B9、B10、B12、B13、B15、B16，C5、C11 |
| 集中修正票做的時候或做完 | B8、B11、B17，C1、C6、C7 |
| 第 48、71 張結案之後 | B18、B19，C2、C3、C10 |
| 看使用者 | C8、C9、C12、C13 |

## 刪除時共同要做的事

- `tools/_index.md` 中那一列要刪；該資料夾的 `_index.md` 要改。
- **核對紀錄的點名會失敗，要先處理。** 點名工具要求紀錄中沒寫行號的檔案路徑現在還存在。工具刪掉後，引用它當證據的紀錄就通不過。刪得多時，建議改規則（已刪的檔以紀錄當時的 commit 查），不逐行改紀錄。
- 刪掉一份文件時，照 `rebuild_info/records/_index.md` 的規定，它的核對紀錄只留檔頭與「刪除」一節，讓第 48 張彙整。
- `tests/test_workspace_out.py` 與 `tools/dosbox_slots/exempt.tsv` 列出個別程式，刪到其中的程式時要一起刪那一列。

---

# A 可以直接刪

除了各項寫到的以外，都沒有保留的程式使用它們。

| 編號 | 路徑 | 檔數、大小 | 用途 | 為什麼用不到 | 誰還提到它（要一起改） | 失去什麼 |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | `tools/data_comments/` | 6、38 KB | 分批改寫全域資料的註解並寫進 Ghidra | 第 76 張已全部改完；日後檢查用 `ghidra_align.py` | `tools/_index.md`、`tools/ghidra_align/_index.md` | 整批寫入註解的腳本，沒有結論 |
| A2 | `tools/data_emit/` | 2、150 KB | 當初把資料寫進 `src/` 時的分配清單，沒有程式 | 現況直接看 `src/`；清單中很多是舊名稱 | `tools/_index.md`。`records/data/` 有 7 份舊交接事項提到，不用改 | 當時的分類，沒有現行結論 |
| A3 | `tools/rsrc_unresolved/` | 3、8 KB | 確認 FDOTHER.DAT 有三筆沒有程式載入 | 只為這個問題而寫，已有答案 | `resource_info/fdother.md` 第 256 行、`open_issues.md`、`records/cut_content/C001.md` 與兩份核對紀錄的證據 | 沒有；結論在 `fdother.md`，另有 Ghidra 的證據 |
| A4 | `.claude/skills/fd2-knowledge/build_index.py`、`.claude/skills/ghidra-usage/QUICK_START_PROMPT.md` | 2、43 KB | 由攻略本網頁產生查詢資料；舊版的提示詞 | 前者需要的來源資料夾不在 repo，跑不起來；後者自己寫明已被取代 | 兩個 skill 的 `SKILL.md`，以及 `fd2-knowledge/README.md` | 重新產生的能力，產物都還在 |
| A5 | `tools/growth_table/spot_check.py` | 1、2 KB | 列出五名角色的部分等級供人對照 | 網頁已列出每個等級 | `tools/growth_table/_index.md` 兩行 | 沒有 |
| A6 | `tools/wgd/field_survey.py`、它的測試，`tools/fd2_play/sweep_chapters.py` | 3、16 KB | 統計某些欄位的差異；逐章載入存檔看會不會停住 | 例外已定案；各章載入由整局差分涵蓋 | `tools/wgd/_index.md`、`tools/fd2_play/_index.md`、`usage.md` | 沒有 |
| A7 | `tests/play/scenarios/` 的 `atk_probe.json`、`bootdown.json`、`ch05_jump.json`；`tests/dosbox_dbg.conf`；`tests/where.py` 與它的測試 | 6、7 KB | 探路用的場景；手動開視窗的設定；查測試該放哪裡 | 場景沒有標準答案，測試不跑；單元測試不再擴充 | `tests/play/_index.md`、`tests/_index.md`、`tests/naming.py` 開頭的說明 | 沒有 |
| A8 | `tests/saves/battle/chNN.keys.txt` | 30、17 KB | 產生戰場存檔時按過的鍵 | 存檔已在 repo，沒有程式讀按鍵紀錄 | `tests/saves/_index.md`、`tools/fd2_play/usage.md` | 存檔的製作過程 |
| A9 | `.scratch/src-ghidra-refine-run/` 的 `base_vocabulary.tsv`、`consistency_judged.tsv`、`header_split_decisions.tsv`、`next_batch_args.json`、`kb39_handover.tsv`、`kb46_handover.tsv`、`speaker_kb_followups.md`、`phase3_user_review.md` | 8、425 KB | 已完成的票留下的派工清單、裁決與處理表 | 所屬的票都已結案 | 只有已結案的票；`records/requests/14-*.md` 一處括號 | 逐筆的處理對照；結果已在程式、文件與紀錄中。處理表的內容是抽看，沒有逐則比對 |
| A10 | `tools/src_refine/data/baseline_hash.txt` 第 3 行以後（檔案保留） | 0、59 KB | 每次更新 baseline 的歷次說明 | 程式只用前兩行 | `rebuild_info/verification.md`「不經合併佇列的改動」改成把原因寫在 commit 訊息，否則又會變長 | 歷次說明，git 歷史中有 |

---

# B 要先處理才能刪

## B1 逐函式改寫的派工、合併佇列與問題帳本（23 檔、426 KB）

- **路徑**：`tools/rewrite_run/` 的 `rewrite.wf.js`、`run_report.py`、`plan.py`、`merge_queue.py`、`problems.py`、`census.py`、各自的測試，以及 `workflow.md`、`queues.md`、`problems.md`；`.scratch/src-ghidra-refine-run/` 的 `RUNBOOK.md`、`phase3_asm_families.tsv`、`phase3_asm_family_notes.tsv`、`phase3_reminders.tsv`、`phase3_problems.tsv`、`phase3_revisit_verified.tsv`、`phase3_kb_followups.tsv`；`rebuild_info/records/emulation/layer2_pending.tsv`（只有欄名）
- **用途**：讓很多 agent 同時改寫函式、排隊合併，並記錄過程中的問題
- **為什麼用不到**：496 個單位都已完成；問題帳本 95 則全部修正。之後改程式是一張票直接在主線改，走 `verification.md`「不經合併佇列的改動」
- **誰還用到**：`verification.md` 多段；保留的 `ghidra_sync.py`、`static_only.py`、`rename.py` 的測試；`records/` 與 `tools/` 約 12 份說明；第 47 張票連到 `phase3_kb_followups.tsv`
- **先做什麼**：
  1. 簡化 `ghidra_sync.py`。日後改函式標頭或簽章要用它寫進 Ghidra，但它現在要先跑約 16 分鐘的 `plan.py` 才肯執行，也會讀 `phase3_reminders.tsv`。改成只寫指定的函式，再用完整的 `ghidra_align.py` 檢查
  2. 把 `static_only.py` 用到的約 40 行搬進它自己
  3. 改寫 `verification.md`：合併佇列、單位、問題重看的段落刪掉，只留直接在主線改的做法
  4. **把一個只寫在派工提示裡的檢查搬進 `verification.md`**：建置後用 `tools/compiler_id/signedness.py` 查有號與無號的條件跳躍是否和原版不同（不同就是行為差異）。現在沒有任何關卡文件寫到它
  5. `RUNBOOK.md` 有兩則 Ghidra 與 Git Bash 的操作注意事項別處沒有，各搬一句
- **改動**：中等，是整份清單中最需要小心的一項
- **失去什麼**：多人同時改寫的自動化流程

## B2 逐筆歸類的工具（14 檔、196 KB）

- **路徑**：`tools/classify_run/`、`tools/worklist/`（`BodyRanges.java` 除外）、`tools/frame/`
- **用途**：把函式分單位、列出判斷用的證據、推算堆疊位移
- **為什麼用不到**：歸類已全部完成，結果在 `rebuild_info/records/classify/`；沒有關卡執行它們
- **誰還用到**：B1 的 `plan.py`；`BodyRanges.java` 由英文檢查與知識庫點名使用；`classify_run/unit.py` 的檔案鎖由三支程式使用；`rebuild_info/equivalence/watcom_abi.md` 提到 `frame/`
- **先做什麼**：先做 B1。把檔案鎖（約 35 行）與 `BodyRanges.java` 搬到保留的資料夾；幾支測試共用的輔助函式也要搬；確認 `watcom_abi.md` 已寫明堆疊位移的結論
- **失去什麼**：重新推算堆疊位移的工具，沒有結論

## B3 資料物件設計的單位工具（61 檔、304 KB）

- **路徑**：`tools/data_design/` 的 `unit.py`、`plan.py`、`decisions.py`、`test_data_design.py`；`.scratch/src-ghidra-refine-run/` 的 `data_units.tsv`、`data_unit_keys/`
- **用途**：設計全域與 struct 時分派單位、檢查與提交
- **為什麼用不到**：設計已全部完成，結果在 `rebuild_info/records/data/`
- **誰還用到**：關卡 `transcribe.py` 用到 `unit.py` 的一小部分；C7 也用到
- **先做什麼**：把 `transcribe.py` 用到的約 120 行留成小模組；改 `usage.md`、`rebuild_info/records/_index.md`。`GhidraState.java` 不能刪
- **失去什麼**：沒有結論

## B4 `tools/coverage/`（5 檔、53 KB）

- **用途**：檢查遊戲程式碼是否全部都在 Ghidra 的函式內
- **為什麼用不到**：檢查已完成，結論在 `rebuild_info/link/code_coverage.md`；只有增刪 Ghidra 函式時才會再用到
- **誰還用到**：`code_coverage.md`、`link/_index.md`；三支保留的測試借用它測試中的一個函式
- **先做什麼**：搬走那個函式；`code_coverage.md` 改寫成說明檢查方法
- **失去什麼**：重做這項檢查的能力，沒有現成的替代工具

## B5 `tools/proper_noun_occurrences/`（4 檔、56 KB）

- **用途**：找出專有名詞的錯誤寫法
- **為什麼用不到**：它的輸入是對照表的「既有寫法」欄，453 列現在都是空的
- **誰還用到**：B1 的 `plan.py`、`tools/proper_noun_inventory/_index.md`
- **先做什麼**：先做 B1。第 48 張本來就排定刪除那一欄與這個工具，併在一起做
- **失去什麼**：沒有

## B6 `tools/compiler_id/` 的調查腳本（44 檔、184 KB）

- **路徑**：`asmdecl`、`datalay`、`diffcat`、`driver`、`explain`、`fpmodel`、`memmodel`、`micro`、`noprobe`、`quirks`、`signatures`、`strings_scan`、`survey`、`traces`、`units` 共 15 支 `.py`，與 `micro/` 的 29 個小型測試檔
- **用途**：查出原版用哪個編譯器、哪些選項
- **為什麼用不到**：結論都在 `rebuild_info/original_compiler.md` 與 `toolchain_quirks.md`
- **誰還用到**：`test_compiler_id.py`；約 12 份文件寫著「由某支腳本或測試確認」
- **先做什麼**：
  - `data/no_probe.tsv`（91 個函式）與 `data/asm_decl.tsv`（43 個宣告）是**逐一判定的唯一證據，不能刪**，搬到 `rebuild_info/records/`
  - 拆掉 `test_compiler_id.py` 約四分之三，改約 12 份文件
- **要留的**：`omf.py`、`cid.py`、`compile.py`、`fndiff.py`、`signedness.py`、`wppcheck.py`、`dllload.py`
- **失去什麼**：重跑編譯器實測的能力

## B7 內嵌組語的試做腳本與 `tools/header_split/`（7 檔、79 KB）

- **路徑**：`tools/src_ghidra_refine/` 的 `proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_asmalign_auxsyntax_probe.py`、`proto_le_flatten.py`、`proto_cov_map.py`；`tools/header_split/`
- **用途**：實測編譯器的內嵌組語限制；確認 struct 版面斷言會擋下錯誤
- **為什麼用不到**：結論已在 `docs/adr/0001` 與 `rebuild_info/equivalence/watcom_abi.md`；換編譯器才需要重測
- **誰還用到**：`tools/fd2_play/test_golden_cov.py` 用 `proto_cov_map.py` 核對；`docs/adr/0001`、`build_test/workflow.md`、`watcom_abi.md`、`exempt.tsv` 兩列
- **先做什麼**：改上述文件與那支測試，改動小。`proto_asmalign_build.py` 不在內，三支測試還要用
- **失去什麼**：重測能力

## B8 辨識 Watcom 程式庫函式的流程（18 檔、133 KB）

- **路徑**：`tools/program_analysis/crt_fid_match/` 的 `build_crt_lookup.py`、`build_dedup_dir.py`、`build_final_lookup.py`、`build_manifest.py`、`compare_results.py`、`find_crt_to_nongame_calls.py`、`data/observations_all.json`、`ghidra_scripts/`；整個 `crt_callee_match/`
- **用途**：找出執行檔中哪些函式來自 Watcom 程式庫
- **為什麼用不到**：辨識完成，結果在 `rebuild_info/crt/lookup_9.5a.json`；這些腳本也已不能重新產生現在的結果
- **誰還用到**：`rebuild_info/crt/`、`link/omf_386.md` 的說明；`test_crt_fid_match.py` 一部分
- **先做什麼**：等集中修正票第 1 項（刪掉四個多餘的程式庫函式）做完；改測試與文件。`gen_matched_sources.py`、`unlisted_functions.json`、`omf_lib_extract.py`、`omf_patch_segdef.py` 要留
- **失去什麼**：38 個函式當時的讀碼筆記；現行結論另有更強的逐 byte 比對證據

## B9 `tools/program_analysis/build_call_graph.py` 與測試（2 檔、11 KB）

- **用途**：產生全部函式的呼叫圖並分四類
- **為什麼用不到**：沒有程式讀它的輸出；呼叫關係可以直接問 Ghidra
- **誰還用到**：`equivalence/pool_classification.md`、`ail/inventory.md`、`tools/_index.md`、`program_fixes.md` 第 1 項
- **先做什麼**：改這幾處，改動小
- **失去什麼**：自動檢查每個函式都有分類

## B10 `tools/snd_kbd_diag/`（3 檔、13 KB）

- **用途**：播放音效並錄音，判斷有沒有聲音
- **為什麼用不到**：當初的音效問題已解決；關卡用的是 `ail_extract/run_test.py`、`sound_run.py`
- **誰還用到**：`rebuild_info/ail/build_quirks.md`、`build_test/` 兩份、`exempt.tsv` 一列
- **先做什麼**：文件保留結論、拿掉指令
- **失去什麼**：「真的錄到聲音」的自動判斷

## B11 `tools/code_emit/data/`（3 檔、415 KB）

- **路徑**：`routing.json`、`routing.md`、`emit_issues.json`
- **用途**：當初每個函式要寫進哪個檔，以及寫的時候的疑慮
- **為什麼用不到**：沒有程式讀；現在每個函式都有靜態 review 紀錄
- **誰還用到**：`open_issues.md` 第 32 項、`tools/code_emit/_index.md`、`program_fixes.md` 第 1 項
- **先做什麼**：`fd2_blit_indexed_sprite` 為什麼放在 `anicine.c` 的理由**只寫在 `routing.md`**，先搬到 `rebuild_info/src_map.md`；`open_issues.md` 第 32 項由第 48 張先處理
- **失去什麼**：約 60 筆「為什麼不寫單元測試」的理由。疑慮只讀了種類與開頭，沒有逐筆對照 review 紀錄，刪之前要再看一次

## B12 `tools/kb_overhaul/`、`tools/chevt_audit/`（8 檔、33 KB）

- **用途**：產生各章文件中敵人、寶物、商店三段的底稿
- **為什麼用不到**：30 章都已寫好並核對
- **誰還用到**：`tools/decoders/test_fdfield_char_spawn_decoder.py` 的兩組測試、`tools/decoders/_index.md`
- **先做什麼**：刪那兩組測試，改動小
- **失去什麼**：重新產生底稿的能力

## B13 `tools/glyph/`（5 檔、404 KB）

- **用途**：把遊戲字模與倚天字型比對，得出每個編號是什麼字
- **為什麼用不到**：1,824 格的對照表已完成並核對
- **誰還用到**：`resource_info/chinese_glyph_encoding.md`「工具」一節；它的核對紀錄有 7 筆證據指到這裡
- **先做什麼**：那 7 筆證據改寫成「外部字型檔」加「當時的比對結果」
- **失去什麼**：其中的倚天字型檔是「1,722 個字與倚天字型相同」的直接證據，刪掉後不能在 repo 內重做
- **另外**：這是第三方的字型檔，而 repo 是公開的，也是傾向刪除的理由。刪檔不會讓它從 git 歷史消失

## B14 `tools/decoders/` 中已被取代的解碼器（7 檔、32 KB）

- **路徑**：`bg_tai_decoder.py`、`dato_decoder.py`、`fdicon_decoder.py`、`fdshap_decoder.py`、`fdfield_layout_inspector.py`、`test_index_range.py`、`test_fdshap_decoder.py`
- **用途**：把背景、頭像、小圖、地形圖輸出成圖檔
- **為什麼用不到**：`tools/media_convert/` 能輸出更好的 PNG
- **誰還用到**：`resource_info/` 六份文件的「工具」一節、`test_fdfield_layout.py` 的一組測試
- **先做什麼**：改這六份文件與核對紀錄
- **失去什麼**：把地形屬性表輸出成 JSON 的指令
- **建議**：省得少、改得多，可以不做

## B15 刪減內容的線索階段（24 檔、499 KB）

- **路徑**：`tools/cut_content/` 的 `clue_list.py`、`test_clue_list.py`、`clue_rules.md`；`.scratch/src-ghidra-refine-run/` 的 `cut_content_judged/`、`cut_content_clues.tsv`、`cut_content_added_clues.tsv`、`cut_content_fdps.tsv`
- **用途**：收集刪減內容的線索並初步判斷
- **為什麼用不到**：線索都已判完，結果在 `cut_content/` 與 `rebuild_info/records/cut_content/`
- **誰還用到**：保留的檢查 `entries.py` 借用 `clue_list.py` 的幾個定義；`survey.py` 的 `clues` 指令與兩支測試
- **先做什麼**：把那幾個定義搬進 `entries.py`，約改 4 個程式檔。`cut_content_candidates.tsv` 不在內，檢查還要用
- **失去什麼**：**739 則「為什麼不算刪減內容」的理由只在 `cut_content_judged/`**，與 FDPS 對照的 85 列只在 `cut_content_fdps.tsv`。沒有現行結論依賴它們；想留理由就只刪工具

## B16 測試用按鍵排程與戰場存檔的產生工具（9 檔、89 KB）

- **路徑**：`tools/wgd/` 的 `endturn.py`、`newgame.py`、`town.py`、`townmenu.py`、`test_town.py`、`settle_check.py`；`tools/fd2_play/gen_battle_saves.py`；`tools/fd2_diff/` 的 `verify_battle_saves.py`、`extract_state.py`
- **用途**：產生整局差分要用的按鍵與存檔；檢查判定規則
- **為什麼用不到**：排程與存檔都已在 repo，關卡只讀它們，不重新產生
- **誰還用到**：幾支保留的測試（`test_cases.py`、`test_newgame.py`、`test_townmenu.py`、`test_wgd.py`、`test_run_original.py`）與說明文件；`records/cut_content/C077.md` 一句
- **先做什麼**：把 `townmenu.py` 開頭寫的城鎮選單規則搬到 `tools/wgd/schedules.md`；`C077.md` 直接寫出按鍵；改測試。若 C1 決定刪測試，改測試這步免做。`macro.py`、`deadsave.py` 不能刪
- **失去什麼**：要改排程時得手改，或從歷史取回

## B17 單元測試的無用替身（1 檔、4 KB，另刪減 `tests/testglob.c`、`table.c`）

- **路徑**：`tests/include/blitprob.h`，與 `tests/testglob.c` 的大部分
- **用途**：以前測畫面函式時用的替身
- **為什麼用不到**：單元測試現在只剩亂數、存檔加解密與查表
- **誰還用到**：只有 `testglob.c`
- **先做什麼**：刪減後跑一次單元測試；改 `toolchain_quirks.md`、`tests/_index.md`。集中修正票本來就要改 `testglob.c`，一起做
- **失去什麼**：沒有

## B18 第 42 張的處理表與 bug 對照表（2 檔、143 KB）

- **路徑**：`.scratch/src-ghidra-refine-run/` 的 `kb42_handover.tsv`、`kb42_bug_map.tsv`
- **為什麼用不到**：第 42 張已結案，沒有程式讀
- **先做什麼**：裡面有 **32 列「看過、不算 bug」的結論別處找不到**，先整理成一份文件（建議 `rebuild_info/records/runtime/not_bugs.md`）
- **不處理就刪的後果**：日後有人又發現同一個可疑寫法時要重查一次

## B19 還在用的交接清單（3 檔、255 KB）

- **路徑**：`.scratch/src-ghidra-refine-run/` 的 `kb47_handover.tsv`、`kb39_followups.tsv`、`phase1_followups.tsv`
- **為什麼之後用不到**：等第 47、48 張結案就沒有人用
- **先做什麼**：`phase1_followups.tsv` 有三支程式讀（都在 B1、B3、B15），要最後刪；在 `rebuild_info/records/_index.md` 註明 `runtime/P1-<n>` 的編號出自這份清單
- **失去什麼**：線索的原文

---

# C 不確定，要使用者決定或看時機

## C1 工具自己的測試（全部 95 支 `test_*.py` 約 1.9 MB；扣掉算在 A、B、其他 C 的，連同專用資料是 78 檔、1.5 MB，含下面說要留的）

- **路徑**：`tools/` 各資料夾的 `test_*.py`、`tests/test_workspace_out.py`、`tools/wgd/testdata/settle/`、`tests/emu/`
- **用途**：檢查工具本身對不對，不是檢查遊戲
- **誰還用到**：關卡平常不執行它們。例外是 `test_compiler_id.py`（`verification.md` 引用）、`test_crt_modules.py` 與 `test_wlink_map.py`（集中修正票指定要跑），這三支要留
- **留著的後果**：改工具時能確認關卡沒有壞成「該失敗卻通過」；但要跟著維護，跑起來也慢（最長的一支約 4 小時）
- **刪掉的後果**：之後改工具沒有自動檢查，要時得從歷史取回；各 `_index.md` 的測試段落要改
- **建議**：集中修正票做完後刪。那張票要改 `tools/wgd/snapshot.py`，改錯會影響整局差分的判定，需要測試把關

## C2 已完成的票與規劃資料（146 檔、1.3 MB）

- **路徑**：`.scratch/phase3-test-efficiency/`、`.scratch/src-ghidra-refine/`，`.scratch/src-ghidra-refine-run/issues/` 中第 47、48、71 張以外的票
- **用途**：做過什麼、當時為什麼這樣決定
- **誰還用到**：沒有文件連結；紀錄中有很多「第 N 張」的文字；`clue_list.py`（B15）讀第 68 張
- **留著的後果**：不必改任何東西；但 146 份過時的文件搜尋時會混進來
- **刪掉的後果**：查當初的決定要翻 git 歷史；`rebuild_info/records/_index.md` 加一句說明
- **建議**：第 48、71 張結案後刪。刪之前再掃一次有沒有漏掉的待辦（只確認過每張票的狀態，沒有逐張讀內文）。`spec.md`、`program_fixes.md` 與 `phase3_renames.tsv`、`phase3_retired.tsv`、`cut_content_candidates.tsv` 還有人用，不在內

## C3 工具與測試文件的核對紀錄（283 檔、1.9 MB）

- **路徑**：`rebuild_info/records/kb/tools/`、`rebuild_info/records/kb/tests/`
- **用途**：第 47 張逐句核對工具文件時的證據
- **誰還用到**：只有知識庫點名。第 48 張要從中抽出被推翻的說法，結案前一定要留
- **留著的後果**：每次改工具文件都要更新紀錄
- **刪掉的後果**：工具文件不再有逐句證據，也不再自動檢查裡面的路徑；工具說明對不對，執行一次就知道
- **建議**：第 48 張結案後刪，並讓點名工具不再管這兩個資料夾。遊戲知識的 134 份核對紀錄（2.1 MB）**保留**，那是很多說法唯一的逐句證據

## C4 `rebuild_info/records/requests/`（63 檔、584 KB）

- **用途**：改寫時申請新名稱的紀錄，62 則都已通過
- **誰還用到**：約 30 份判斷紀錄引用它當命名的理由
- **失去什麼**：**部分名稱「為什麼這樣取」只寫在這裡**，例如職業 0 為什麼叫 `JOB_NONE`
- **建議**：保留

## C5 `tools/key_timing/`（5 檔、39 KB）

- **用途**：比較原版與重建版處理每個按鍵的時間
- **為什麼可能用不到**：第 38 張已量完 22 個案例，差異都有解釋；它不是每次都要過的關卡
- **誰還用到**：`verification.md` 三處與三份說明
- **取決於**：之後還要不要再量整體速度
- **建議**：刪。刪之前把「拍快照會讓讀鍵差 1 tick」的原因搬進 `verification.md`。時序敏感的函式仍由 `tools/timing/` 把關

## C6 `tools/state_snap/` 的 `reach.py`、`reach.md`、`NoCallers.java`（3 檔、18 KB）

- **用途**：列出哪些函式能從現有的快照進入
- **為什麼可能用不到**：規格都已寫好，新增函式時才需要
- **誰還用到**：`verification.md` 兩處、`test_state_snap.py`
- **失去什麼**：查「原版到不了哪些函式」的工具，結論已在紀錄中
- **建議**：與 C1 一起決定

## C7 `tools/data_design/` 的 `ghidra_apply`（3 檔、111 KB）

- **用途**：把 struct 與全域型別整批寫進 Ghidra
- **誰還用到**：B3 的 `unit.py`；`rebuild_info/records/_index.md` 一處
- **取決於**：集中修正票會不會大量改型別，目前沒有這種項目
- **建議**：集中修正票做完後刪；少量修改直接在 Ghidra 做，再以 `ghidra_align.py` 檢查

## C8 `tools/t108_86box/`（7 檔、23 KB）

- **用途**：在 86Box 上檢查圓形亮光特效當機的原因
- **取決於**：使用者有沒有在 86Box 跑完 `CHECKA.EXE`、`CHECKB.EXE`。文件現在寫的當機原因仍是推論
- **誰還用到**：`rebuild_info/build_test/playtest_bugs.md`、`tools/dosbox_slots/` 的說明與測試
- **建議**：現在留；拿到 `CHECK.TXT`、把結論寫進文件後，與 `workspace/t108_86box/` 一起刪

## C9 `tools/stkdiag/`（2 檔、8 KB）

- **用途**：遊戲顯示 Stack Overflow 時，找出是哪個函式
- **誰還用到**：`rebuild_info/build_test/` 三份文件
- **建議**：留到使用者遊玩過目結束，沒有再遇到就刪

## C10 `tools/dialog_speakers/` 的 `evidence.py`、`judging.md`（2 檔、9 KB）

- **用途**：判斷某句對話由誰說時看的證據與步驟
- **取決於**：第 71 張還有 7 個頭像名稱、5 處說話者待使用者確認，要改判就會用到
- **誰還用到**：只有它的 `_index.md`
- **建議**：第 71 張結束後刪；先逐點確認 `judging.md` 的規則在其他文件都有

## C11 `.claude/skills/ghidra-usage/` 的六份通用流程（6 檔、53 KB）

- **路徑**：`STRING_LABELING_CONVENTION.md`、`CUSTOMIZING_CONVENTIONS.md`、`ORPHANED_CODE_DISCOVERY_WORKFLOW.md`、`FUNCTION_DOC_WORKFLOW_V5_BATCH.md`、`GLOBAL_DATA_ANALYSIS_WORKFLOW.md`、`PLATE_COMMENT_EXAMPLES.md`
- **用途**：Ghidra MCP 附的通用說明，命名規則與本專案不同
- **誰還用到**：同一個 skill 的 `SKILL.md`、`README.md`
- **取決於**：使用者要不要維持原本的一整套
- **建議**：可刪

## C12 `.claude/skills/fd2-knowledge/` 的 `query.py`、`index/`（10 檔、207 KB）

- **用途**：以指令查攻略本
- **誰還用到**：只有它的說明檔。同一個 skill 的 `data/`（攻略本原文）有測試與文件使用，一定要留
- **取決於**：使用者會不會用它查。同樣的資料在知識庫有依原版核對過的版本，攻略本有已知的錯
- **建議**：保留，由第 48 張在說明檔標明「未經驗證，只當參考」

## C13 `.claude/skills/context-usage/`（2 檔、3 KB）

- **用途**：顯示目前對話用了多少 context，與遊戲無關
- **取決於**：使用者還用不用
- **建議**：沒在用就刪

---

# 看過、建議保留的

- **關卡與它們依賴的工具**：`fd2_build`、`src_refine`、`asm_align`、`code_compare`、`code_emit`（程式）、`wgd`、`emu`、`timing`、`func_io`、`state_snap`、`fd2_play`、`fd2_diff`（`run_original.py`、`make_pro_obj.py`）、`rollcall`、`data_rollcall`、`data_evidence`、`evidence`、`universe`、`ghidra_align`、`ghidra_snapshot`、`english_check`、`oob_index_audit`、`dosbox_slots`、`ghidra_slot`、`shared_cache`。
- **`tools/ail_extract/`**：音效程式庫的比對關卡要用。重建 `ailv3.lib` 的其餘步驟目前沒有要用的理由，但那是這個二進位檔唯一的產生方法，還含 1395 筆人工判定，建議留。
- **`tools/rewrite_run/` 其餘**：改名、把標頭與簽章寫進 Ghidra、在背景執行長測試。
- **`tools/kb_rollcall/`、`cut_content/`（B15 以外）、`media_convert/`、`growth_table/`、`dialog_speakers/`、`proper_noun_inventory/`**：改文件、素材或成長數值網頁時的檢查與產生工具。
- **`rebuild_info/records/`（C3、C4 以外）**：是現行結論的證據，很多說法只有這裡有。
- **`tests/` 的規格、排程、存檔與標準答案**：逐檔比對過，除了 A7、A8 都有關卡或案例表使用。
- **`rebuild_info/` 其餘文件、`program_info/`、`chapters/`、`resource_info/`、`assets/`、`cut_content/`、`docs/`、`ghidra_snapshot/`、`libs/`**：專案成果或必要檔案。

---

# 第 47 張先前已經刪除的（126 檔，約 5 MB）

在使用者這次決定之前，依票面授權刪除並 commit。都是已完成流程的腳本與資料，理由寫在各自的核對紀錄。

| 資料夾 | 檔數 | 內容 |
| --- | --- | --- |
| `tools/src_ghidra_refine/` | 61 | 沒有人引用的試做腳本 `proto_*` |
| `tools/src_refine/`（含 `data/`） | 13 | 先前逐函式整理 `src/` 的派工與對照資料 |
| `tools/program_analysis/data_audit/` | 8 | 資料稽核的派工與進度腳本 |
| `tools/program_analysis/function_audit/`、`jump_table_audit/`、`realfile_groundtruth/` | 10 | 已完成的稽核與傾印腳本 |
| `tools/program_analysis/crt_fid_match/data/` | 3 | 已合併成一份的觀察紀錄 |
| `tools/data_design/` | 8 | 資料物件設計的派工與一次性套用腳本 |
| `tools/data_emit/` | 5 | 把資料寫進 `src/` 的派工腳本 |
| `tests/include/` | 7 | 已不存在的單元測試的固定資料 |
| `tools/code_emit/` | 3 | 寫出函式的派工腳本 |
| `tools/ail_extract/` | 2 | 舊的測試程式與比對腳本 |
| `tools/snd_kbd_diag/` | 2 | 舊的診斷腳本 |
| `tools/classify_run/`、`header_split/`、`kb_overhaul/`、`rsrc_unresolved/` | 4 | 各一支：派工 Workflow、拆 header 的腳本、`rebase_row_addr.py`、`analyze.py` |
