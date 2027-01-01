# tools/

可重複利用的 Python 腳本、Ghidra 腳本（`.java`）與 Workflow。要用另一個工具已經有的功能時（例如 `asm_align/` 的 LE 映像與 map 讀法），直接 import 那個工具的模組，不另外抽出共用程式庫。真實遊戲檔與 repo 外共用快取的位置一律由 `shared_cache/` 決定。

先在下表找到工具，再讀它的 `_index.md`；沒有 `_index.md` 的在表中註明。指令與旗標也以 `_index.md` 或它指到的文件為準，不要用 `--help` 試：有些腳本不解析參數，加了 `--help` 仍會直接執行。

## 建置與執行環境

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `fd2_build/` | 正式建置：只用 `src/` 與 `libs/` 產出 `FD2.EXE`。每次改動 `src/` 後都要跑 |
| `src_refine/` | 建置後確認 `FD2.EXE` 與 baseline 相同（`hash_check.py`），或判定兩者是否只差資料的位置並重產 baseline（`eqcheck.py`） |
| `asm_align/` | 組語逐條比對關卡：確認寫成內嵌組語的函式與原版的指令序列相同。正式建置與 replay 建置會自動執行（涵蓋率版除外） |
| `shared_cache/` | 所有 worktree 共用的 repo 外快取與遊戲檔位置，也能取得指定 commit 的建置。寫工具要存共用結果或讀遊戲檔時用 |
| `dosbox_slots/` | DOSBox-X 同時執行數的共用上限，超過的排隊。啟動 DOSBox-X 的工具都要經由它，例外列在它的 `exempt.tsv` |
| `ghidra_slot/` | Ghidra 腳本的共用排隊。任何送腳本給 Ghidra 的工具都要經由它 |

## 驗證重建版的行為

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `code_compare/` | 比對重建版的兩次建置，列出機器碼或資料改變的函式；也能把指定的資料與原版比對（`vs-original`）。改動 `src/` 後用它決定要過哪些關卡、哪些函式受影響 |
| `code_emit/` | 單元測試的建置與執行（`build_test.py`），並判斷改動要不要跑單元測試（`unit_scope.py`） |
| `fd2_play/` | 決定論 playthrough 測試：以 replay 建置跑場景，與 golden 比對畫面與狀態 |
| `wgd/` | 整局差分：原版與重建版吃同一個存檔與按鍵排程，在檢查點比對狀態；也量區塊涵蓋率，並依受影響函式挑案例 |
| `emu/` | 函式級模擬差分：在 Ghidra 模擬器中，從戰場快照或補拍的快照執行兩邊的同一函式，比對寫入與回傳值 |
| `timing/` | 逐次呼叫的指令計數比對，用於手寫組語函式與時序敏感函式 |
| `key_timing/` | 整局計時：原版與重建版以 7800 cycles 跑同一個 `wgd/` 案例，列出處理時間不同的鍵 |
| `func_io/` | 手寫組語函式的 C 版與原版的輸入輸出差分 |
| `state_snap/` | 依規格補拍狀態快照，供 `emu/`、`timing/`、`func_io/` 使用。既有快照進不了要測的函式時用；`reach.py` 列出哪些函式進得去 |
| `fd2_diff/` | 執行未修改的原版並保留每張快照、從快照讀出遊戲狀態、讓原版與重建版載入同一份戰場存檔並比對 |
| `oob_index_audit/` | 靜態掃描 `src/` 對全域表的越界索引，抓「折疊後的基底被歸給前一個符號」的還原錯誤 |
| `header_split/` | 實測 `src/include/` 的 struct 版面斷言會擋下錯誤的位移與大小（`assert_probe.py`）。改了斷言的巨集、編譯器或編譯旗標後用 |

## 逐函式改寫與 Ghidra 對齊

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `rewrite_run/` | 逐函式改寫的派工、worktree、合併佇列、Ghidra 對齊佇列、遊戲識別字改名與問題帳本。先讀它的 `_index.md`，它指出做哪件事要讀哪一份 |
| `ghidra_align/` | 比對 Ghidra 與 src/ 的函式簽章、plate、區域變數、型別、常數、全域與資料位址的註解，列出每一筆差異。改過 Ghidra 或 src/ 的名稱、型別、標頭後用 |
| `data_comments/` | 逐則改寫 src/ 全域標頭與 Ghidra 資料註解的派工、檢查與套用 |
| `ghidra_snapshot/` | 把 Ghidra 的分析狀態匯出成進版控的文字快照 `ghidra_snapshot/`。改過 FD2.LE 並存檔後要跑 |
| `english_check/` | 列出 src/ 與 Ghidra 中還沒改成英文的文字；註解中的遊戲專有名詞放行 |
| `proper_noun_inventory/` | 由遊戲檔解出名稱表，與人工撰寫的識別字表合併，產生 `assets/proper_nouns.md` 的內容 |
| `proper_noun_occurrences/` | 列出專有名詞的錯誤寫法在 src/、Ghidra 與知識庫中的每一處，供判斷者逐處決定 |

## 指令層證據與判斷者紀錄

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `universe/` | 列舉全部遊戲函式中需要歸類的指令運算元與記憶體存取（全集） |
| `coverage/` | 檢查遊戲程式碼全部都在遊戲函式之內，取代對本程式無效的 `find_code_gaps` |
| `frame/` | 獨立推算每個堆疊運算元的框架位移，並與 Ghidra 的結果比對 |
| `evidence/` | 每個立即數的使用點與每個非堆疊記憶體存取的位址來源 |
| `worklist/` | 把上面的證據接成每個處理單位的工作清單，並依呼叫關係排出順序 |
| `classify_run/` | 逐筆歸類的單位工具：排出單位與順序，檢查並 commit 一個單位。逐筆歸類已經完成，現在由 `rewrite_run/` 等工具引用 |
| `rollcall/` | 點名 `rebuild_info/records/` 的逐筆歸類、函式層級與靜態 review 紀錄是否完整、合乎規則。改過這些紀錄後用 |
| `data_evidence/` | 每個資料項目被哪些指令、以什麼寬度與位移存取。決定全域或 struct 的型別時用 |
| `data_design/` | 資料物件紀錄的檢查、改名與套用到 Ghidra。改過 `src/` 的識別字或逐筆歸類、函式層級、資料物件的紀錄後用 |
| `data_rollcall/` | 點名 `rebuild_info/records/data/` 的紀錄與資料定義例外。改過這些紀錄後用 |
| `kb_rollcall/` | 點名知識庫文件的核對紀錄（`rebuild_info/records/kb/`）與正文引用，並比對大型資料表、對話全文與遊戲資料。核對或改動知識庫文件後用 |
| `cut_content/` | 刪減與未用的線索：找出遊戲檔與執行檔資料中沒有任何路徑會用到的內容，並把各種來源的線索合併、分桶、核對初判有沒有漏；檢查條目紀錄、主題檔與總表是否一致；產生條目引用的素材並檢查與條目一致 |
| `shown_text/` | 點名「遊戲文字會不會顯示」的判定紀錄（`rebuild_info/records/shown_text/`）有沒有漏、格式與證據對不對 |

## 原版的分析與資源檔

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `decoders/` | DAT 檔與各資源檔的解碼器（FDTXT、FDFIELD、FDSHAP、DATO、FDMUS、BG、FDICON、RLE）；FDTXT 的那一支也用來檢查與改寫知識庫的對話全文 |
| `dialog_speakers/` | 對話說話者的紀錄（`rebuild_info/records/dialog_speakers/`）：點名、列出判斷用的證據。改了說話者的紀錄後用 |
| `media_convert/` | 把一張圖、一組圖、一首樂曲或一個音效從遊戲檔轉成 PNG、標準 MIDI 或 WAV |
| `glyph/` | 渲染中文字 glyph，並與倚天字型比對，得出每個字模編號是什麼字 |
| `rsrc_unresolved/` | 從 `src/` 列出 FDOTHER.DAT 的每個載入處，確認列為沒有使用的條目真的沒有地方載入；也統計四個資源檔的內容 |
| `chevt_audit/` | 由 FDFIELD.DAT 與 FDSHAP.DAT 列舉 30 章實際會觸發的章節事件編號與依據，用來判斷某個章節事件函式是否用得到；`kb_overhaul/` 也用它取得寶物的位置。沒有 `_index.md`，說明在 `enum_live_consequence.py` 開頭，測試是 `test_enum_live_consequence.py` |
| `program_analysis/` | FD2.LE 的 CRT 函式辨識、fixup 表的解析，全部函式的呼叫圖與 pool 分類，以及搜尋舊名稱、印出真實遊戲檔的值 |
| `compiler_id/` | 驗證原版用哪個 Watcom 編譯器與原始碼語言；也可列出指定函式與原版不同的指令，並找出與原版只差條件跳躍號性的地方 |
| `ail_extract/` | 從 FD2.LE 抽出 Miles AIL，重建成 `ailv3.lib` 與 `ailv3.h` 並驗證 |
| `growth_table/` | 產生「角色成長數值表」互動網頁，發佈到 `docs/`（GitHub Pages） |
| `kb_overhaul/` | 由原版遊戲檔產生各章文件「敵人配置」、「寶物」、「商店」三段的底稿 |

## 診斷

| 資料夾 | 做什麼、什麼時候用 |
|---|---|
| `snd_kbd_diag/` | 音效初始化與播放的診斷：在 DOSBox-X 中播放音效並錄音，判斷有沒有聲音 |
| `t108_86box/` | 在 86Box 上檢查圓形亮光特效當機的原因：`FTST` 與 `sqrt` 的檢查程式，以及修正前的遊戲建置 |
| `stkdiag/` | 重建版顯示 Stack Overflow 時，找出觸發堆疊探測的函式 |

## 已完成階段留下的檔案

| 資料夾 | 內容 |
|---|---|
| `data_emit/` | 把全域資料寫進 `src/` 時的歷史紀錄，與仍可使用的識別字改名腳本。現在要核對資料用 `code_compare/` 的 `vs-original` 與 `ghidra_align/` |
| `src_ghidra_refine/` | 仍被測試、其他工具或文件引用的試做腳本（`proto_*.py`），正式工具寫在它的 `_index.md` |

## 資料儲放慣例

| 位置 | 用途 |
|---|---|
| `tools/{tool}/data/` | 進版控的輸入與紀錄：人工撰寫的判斷、外部工具的結果、baseline、歷史紀錄 |
| `workspace/{tool}/` | 腳本的中間檔與輸出；少數工具用別的資料夾名稱，見各工具的文件 |

不寫在 `workspace/` 的有三種：

- 本身就要進版控的產物，由工具直接寫到它在 repo 中的位置，例如 `ghidra_snapshot/` 的文字快照、`rewrite_run/` 的合併佇列寫的涵蓋名單（`tests/wgd/blocks/`、`tests/play/functions/`）與「只做靜態 review」清單（`rebuild_info/records/review/static_only.tsv`）、`cut_content/` 的素材（`cut_content/media/`）與線索清單（`.scratch/src-ghidra-refine-run/`）、`growth_table/` 的網頁（`docs/`）。
- 要讓所有 git worktree 共用的結果，放在 repo 外的共用快取：原版那一邊的結果、指定 commit 的建置、DOSBox-X 名額與 Ghidra 排隊的等待紀錄、`rewrite_run/` 的問題回報、署名與耗時紀錄。位置與存取規則見 [`shared_cache/usage.md`](shared_cache/usage.md)。
- 單元測試的建置與輸出在 `tests/OUT/`（不進版控）。

知識庫不能假設 `workspace/` 下的東西會一直存在。需要最新的結果時重跑腳本（例如產生呼叫圖的 `program_analysis/build_call_graph.py`），不在知識庫留快照；要放進知識庫的結果，由工具直接寫入，或寫到 `workspace/` 後由人複製過去（例如 `proper_noun_inventory/` 產生的 `assets/proper_nouns.md`）。
