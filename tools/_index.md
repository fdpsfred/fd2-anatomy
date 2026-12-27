# tools/

可重複利用的 Python script 與 Workflow。每個 script 自帶路徑常數、不依賴 `legacy/`，不另外抽出共用 lib：要重用另一個工具已經測過的讀法時（例如 `asm_align/` 的 LE 映像與 map 讀法），直接 import 那個工具的模組。真實遊戲檔的位置與 repo 外的共用快取一律由 `shared_cache/` 決定。

先在下表找到工具，再讀它自己的 `_index.md`；沒有 `_index.md` 的在表中註明。CLI 用法看 `python <script> --help`。

## 建置與執行環境

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `fd2_build/` | 正式建置：只用 src/ 產出 `FD2.EXE`，不依賴 `tests/`。每次改動 src/ 後都要跑 |
| `src_refine/` | 建置後確認 `FD2.EXE` 與 baseline 相同並更新 baseline（`hash_check.py`）、判定兩次建置是否只差資料位置（`eqcheck.py`）；另有已完成階段的名稱與註解精煉 workflow |
| `asm_align/` | 組語逐條比對關卡：確認寫成內嵌組語的函式與原版的指令序列相同。正式建置與 replay 建置會自動執行 |
| `shared_cache/` | 所有 worktree 共用的 repo 外快取與遊戲檔位置，含主線每個 commit 的建置。寫工具要存共用結果或讀遊戲檔時用 |
| `dosbox_slots/` | DOSBox-X 同時執行數的共用上限，超過的排隊。任何啟動 DOSBox-X 的工具都要經由它 |
| `ghidra_slot/` | Ghidra 腳本的共用排隊。任何送腳本給 Ghidra 的工具都要經由它 |

## 驗證重建版的行為

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `code_compare/` | 比對重建版的兩次建置，列出機器碼或資料改變的函式。改動 src/ 後用它決定要過哪些關卡、哪些函式受影響 |
| `code_emit/` | 單元測試的建置與執行（`build_test.py`），並判斷改動要不要跑單元測試（`unit_scope.py`）；另有已完成階段的函式產出 workflow |
| `fd2_play/` | 決定論 playthrough 測試：以 replay 建置跑場景，與 golden 比對畫面與狀態 |
| `wgd/` | 整局差分：原版與重建版吃同一個存檔與按鍵排程，在檢查點比對狀態；也量區塊涵蓋率，並依受影響函式挑案例 |
| `emu/` | 函式級模擬差分：在 Ghidra 模擬器中以戰場快照執行兩邊的同一函式，比對寫入與回傳值 |
| `timing/` | 逐次呼叫的指令計數比對，用於時序敏感的函式 |
| `key_timing/` | 整局計時：原版與重建版以 7800 cycles 跑同一個 `wgd/` 案例，列出處理時間不同的鍵 |
| `func_io/` | 手寫組語函式的 C 版與原版的輸入輸出差分 |
| `state_snap/` | 依規格補拍狀態快照，供 `emu/`、`timing/`、`func_io/` 使用。既有快照進不了要測的函式時用；`reach.py` 列出哪些函式進得去 |
| `fd2_diff/` | 執行未修改的原版並保留每張快照（`run_original.py`，測試 `test_run_original.py`）、從快照讀出狀態（`extract_state.py`）、對 30 章戰場存檔做雙邊載入比對（`verify_battle_saves.py`），以及產生覆蓋率儀器用的 OBJ（`make_pro_obj.py`）。沒有 `_index.md`，說明在各 script 開頭 |
| `oob_index_audit/` | 靜態掃描 src/ 對全域表的越界索引，抓「折疊基底被歸到前一個符號」的還原錯誤 |

## 逐函式改寫與 Ghidra 對齊

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `rewrite_run/` | 第 3 階段逐函式改寫的派工、worktree、合併佇列、Ghidra 對齊佇列、改名轉錄與問題帳本。先讀它的 `_index.md`，它指出做哪件事要讀哪一份 |
| `ghidra_align/` | 比對 Ghidra 與 src/ 的函式簽章、plate、區域變數、型別、常數、全域與資料位址的註解，列出每一筆差異。改過 Ghidra 或 src/ 的名稱、型別、標頭後用 |
| `data_comments/` | 逐則改寫 src/ 全域標頭與 Ghidra 資料註解的派工、檢查與套用 |
| `ghidra_snapshot/` | 把 Ghidra 的分析狀態匯出成進版控的文字快照 `ghidra_snapshot/`。改過 FD2.LE 並存檔後要跑 |
| `english_check/` | 列出 src/ 與 Ghidra 中還沒改成英文的文字；註解中的遊戲專有名詞放行 |
| `proper_noun_inventory/` | 由遊戲檔解出名稱表，與人工撰寫的識別字表合併，產出 `assets/proper_nouns.md` |
| `proper_noun_occurrences/` | 列出專有名詞的錯誤寫法在 src/、Ghidra 與知識庫中的每一處，供判斷者逐處決定 |

## 指令層證據與判斷者紀錄

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `universe/` | 列舉全部遊戲函式中需要歸類的指令運算元（全集） |
| `coverage/` | 檢查遊戲程式碼全部都在遊戲函式之內，取代對本程式無效的 `find_code_gaps` |
| `frame/` | 獨立推算每個堆疊運算元的框架位移，並與 Ghidra 的結果比對 |
| `evidence/` | 每個立即數的使用點與每個記憶體存取的位址來源 |
| `worklist/` | 把上面的證據接成每個處理單位的工作清單，並依呼叫關係排出順序 |
| `classify_run/` | 逐筆歸類的派工 workflow，以及判斷者寫紀錄、點名與 commit 的單位工具 |
| `rollcall/` | 點名 `rebuild_info/records/` 的逐筆歸類與函式層級紀錄是否完整、合乎規則。改過這些紀錄後用 |
| `data_evidence/` | 每個資料項目被哪些指令、以什麼寬度與位移存取。決定全域或 struct 的型別時用 |
| `data_design/` | 第 2 階段資料物件設計的單位、派工、套用到 src/ 與 Ghidra、一致性檢查與紀錄轉錄 |
| `data_rollcall/` | 點名 `rebuild_info/records/data/` 的紀錄與資料定義例外。改過這些紀錄後用 |
| `kb_rollcall/` | 點名知識庫文件的核對紀錄（`rebuild_info/records/kb/`）與正文引用，並比對大型資料表、對話全文與遊戲資料。核對或改動知識庫文件後用 |
| `cut_content/` | 刪減與未用的線索：找出遊戲檔與執行檔資料中沒有任何路徑會用到的內容，並把各種來源的線索合併、分桶、核對初判有沒有漏；檢查條目紀錄、主題檔與總表是否一致；產生條目引用的素材並檢查與條目一致 |

## 原版的分析與資源檔

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `decoders/` | DAT archive 與各資源檔的解碼器（FDTXT、FDFIELD、FDSHAP、DATO、FDMUS、BG、FDICON、RLE） |
| `dialog_speakers/` | 對話說話者的紀錄（`rebuild_info/records/dialog_speakers/`）：點名、列出判斷用的證據。改了說話者的紀錄後用 |
| `media_convert/` | 把一張圖、一組圖、一首樂曲或一個音效從遊戲檔轉成 PNG、標準 MIDI 或 WAV |
| `glyph/` | 渲染中文字 glyph，並與倚天字型比對，得出 glyph id 與 Big5 的對照 |
| `rsrc_unresolved/` | 以真實遊戲檔驗證 FDOTHER、ANI、FDSHAP、TAI 的格式結論 |
| `chevt_audit/` | 由 FDFIELD.DAT 與 FDSHAP.DAT 列舉 30 章實際引用到的章節事件 handler，判斷 `__unref_` handler 是否用得到。沒有 `_index.md`，說明在 `enum_live_consequence.py` 開頭，測試是 `test_enum_live_consequence.py` |
| `program_analysis/` | FD2.LE 的結構性分析：CRT 辨識、函式、資料與跳躍表的檢查、呼叫圖，以及遊戲檔的期望值 |
| `compiler_id/` | 驗證原版用哪個 Watcom 編譯器與原始碼語言；也可列出指定函式與原版不同的指令，並找出與原版只差條件跳躍號性的地方 |
| `ail_extract/` | 從 FD2.LE 抽出 Miles AIL，重建成 `ailv3.lib` 與 `ailv3.h` 並驗證 |
| `growth_table/` | 產生「角色屬性數值比較」互動網頁，發佈到 `docs/`（GitHub Pages） |
| `kb_overhaul/` | 由 FDFIELD 等資料表產生各章的敵人、寶物與商店段落 |

## 診斷

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `snd_kbd_diag/` | 實機執行時音效與鍵盤問題的診斷 |
| `t108_86box/` | 在 86Box 上檢查 `FTST` 與 `sqrt` 的小程式，連同白光柱特效修正前的遊戲建置 |
| `stkdiag/` | 出現 Stack Overflow 時，找出觸發堆疊探測的函式 |

## 已完成階段的工具

現在的工作通常用不到，要查當時的做法或重跑時才讀。

| 資料夾 | 做什麼 |
|---|---|
| `data_emit/` | 把 global data 從 FD2.LE 落地到 src/，並以 `verify_real.py` 逐 byte 驗證 |
| `src_ghidra_refine/` | 指令層歸類、模擬差分與按鍵注入的試做腳本；多數已有正式版，對應寫在它的 `_index.md`；部分測試仍會用到其中的 `proto_*.py` |
| `header_split/` | 把 `globals.h`、`protos.h` 拆成子系統 header，並實測 struct 版面斷言 |

## 資料儲放慣例

| 位置 | 用途 |
|---|---|
| `tools/{tool}/data/` | 無法靠 script 重產的輸入（外部 snapshot、人工撰寫的判斷） |
| `workspace/{tool}/` | script 的一切中間檔與輸出 |

例外有兩種：

- 本身就要進版控的產物：Ghidra 文字快照寫到 repo 根目錄的 `ghidra_snapshot/`；第 3 階段合併佇列寫的名單與「只做靜態 review」清單在 `tests/wgd/blocks/`、`tests/play/functions/` 與 `rebuild_info/records/review/static_only.tsv`；`cut_content/` 的線索與候選條目清單在 `.scratch/src-ghidra-refine-run/`，條目的素材在 `cut_content/media/`。
- 要讓所有 git worktree 共用的結果：原版那一邊的結果、主線每個 commit 的建置、DOSBox-X 名額的等待紀錄、第 3 階段兩條佇列的耗時紀錄，放在 repo 外的共用快取，位置與存取規則見 `shared_cache/_index.md`。

知識庫（`rebuild_info/`、`program_info/`、`resource_info/`、`assets/`）不能假設 `workspace/` 下的東西會永久存在，那些都是暫時的。需要最新資料時直接重跑 script（如 `build_call_graph.py`），不在知識庫留快照；少數混合多個來源的結果（如 `build_final_lookup.py`）寫到 workspace 後由人工複製進知識庫。
