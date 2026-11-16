# tools/

可重複利用的 Python script 與 Workflow。每個 script self-contained — 自帶路徑常數、不
import shared lib、不依賴 `legacy/`。CLI 用法看 `python <script> --help`。

## 子資料夾

| Subfolder | 內容 |
|---|---|
| `decoders/` | LLLLLL DAT archive parser + 各資源檔解碼器（FDTXT / FDFIELD / FDSHAP / DATO / FDMUS / BG / FDICON / RLE）|
| `glyph/` | 中文字 glyph atlas 渲染 + ET3 STDFONT pixel-match，產 glyph id ↔ Big5 對照 |
| `program_analysis/` | FD2.LE 結構性分析：CRT / 函式 / 資料 / jump-table audit pipeline、call graph builder、真遊戲檔 ground-truth dump |
| `chevt_audit/` | 30 章 chevt handler 存活性列舉：走 4 條 FDFIELD.DAT dispatch 路徑列出實際引用到 90-entry consequence table（0x51B91）的 handler，判定 `__unref_` handler 是否真的 live（結論已整合進 `program_info/field.md`）|
| `ail_extract/` | 從 FD2.LE 抽 Miles AIL 重建為 `ailv3.lib` + `ailv3.h` + `fd2common.lib`，DOSBox-X 內 build / run 驗證 |
| `code_emit/` | FD2 function emit + review pipeline：`emit_review.wf.js` 編排、`build_test.py` build gate、routing scout |
| `data_emit/` | 真實 global data 從 FD2.LE 落地 `src/` 的 emit pipeline + `verify_real.py` byte-equality gate |
| `src_refine/` | `src/` 逐 symbol 解析 + refine（只改名稱/註解）+ 同步 Ghidra：worklist/partition/scout + `src_refine.wf.js` Stage 1 workflow + `hash_check` byte-identical gate + `merge_shards` 產 src_info |
| `src_ghidra_refine/` | src/ 與 Ghidra 精煉的試做：指令層完整列舉與歸類（raw p-code 全集、high p-code 結構歸屬回溯、涵蓋率檢查、歸類紀錄點名、立即數依使用點分組），函式級模擬差分（重建版匯入 Ghidra、快照轉模擬器輸入、雙邊模擬與比較、函式適用性分類），以及原版按鍵注入試做（autotype 競爭重現、客體內依 BIOS tick 送鍵的 TSR 與 turbo 驗證）（詳 `src_ghidra_refine/_index.md`）|
| `fd2_build/` | src-only FD2.EXE 正式建置（`build_fd2` 自編 src + link，編譯連結零 `tests/` 依賴，連結後跑 `asm_align/` 關卡；`analyze_undefined` 把 undefined 分類成「`src/` 還缺什麼」worklist）|
| `snd_kbd_diag/` | 實機 playtest 診斷（wlink map / lib dump / SFX 重現 / runtime audio 狀態）|
| `stkdiag/` | `__CHK` 堆疊探測診斷：產生取代 CLIB3S(stk) 的 STKDIAG.OBJ，Stack Overflow 時先印觸發函數位址與 ESP |
| `oob_index_audit/` | `src/` 全域表越界索引靜態掃描：抓「編譯器折疊基底被 Ghidra 歸錯到前一個符號」而抄成越界索引的還原陷阱，`UNKNOWN_SIZE` 歸零即代表覆蓋無缺口（詳 `oob_index_audit/_index.md`）|
| `fd2_play/` | 決定論 playthrough 整合測試工具：`build_replay.py` 編 FD2RP.EXE（src + `-DFD2_REPLAY`；`--cov` 為覆蓋率版）、`run_play`/`run_all` 跑 scenario、`compare`/`expect` 比對 framebuffer+state golden、`gen_scenario`/`sweep_chapters`/`st_dump`/`fb2png` 輔助（詳見 `fd2_play/_index.md`）|
| `fd2_diff/` | 原版 vs 重建版 runtime 狀態差分 oracle：`run_original.py` 以 `wgd/` 的送鍵 TSR 與執行器驅動未修改的原版 `FD2.EXE`，保留每張 DOSBox-X 全機快照與畫面 PNG（固定 cycles、預設 turbo，`--keep` 在程式結束後停在 DOS 提示）、`extract_state.py` 從快照（CONST 簽章定位 DGROUP）讀出 replay harness 用的 16-int32 狀態全域與戰鬥載入的堆積區塊、`verify_battle_saves.py` 對 30 章戰場起點存檔做雙邊載入逐 byte 比對、`make_pro_obj.py` 產 Watcom `-ep` 覆蓋率儀器 OBJ |
| `kb_overhaul/` | KB 翻新用產生器：`gen_ch_encounters` / `gen_ch_section3` / `gen_ch_shops` 由 byte-verified FDFIELD 表產各章 §敵人·寶物·商店、`rebase_row_addr` 跨版本資料表位址 rebase |
| `growth_table/` | 由 FD2.LE 角色基礎／成長／轉職表推導每級 HP/MP/AP/DP/DX，`gen_growth`＋`build_page` 產自足互動網頁「角色屬性數值比較」（三分頁：屬性排名／成長曲線比較／角色明細），發佈到 GitHub Pages（`docs/`）；詳 `growth_table/_index.md` |
| `proper_noun_inventory/` | 遊戲專有名詞識別字盤點：由 FDTXT.DAT 解出全部名稱表、與知識庫逐筆比對、與人工撰寫的識別字表合併並機械點名，產出 `assets/proper_nouns.md`（詳 `proper_noun_inventory/_index.md`）|
| `rsrc_unresolved/` | 資源檔格式 ground-truth 分析：`analyze.py` 對真遊戲檔驗證 FDOTHER nested/dead 內容分類、ANI 檔頭與 per-frame 欄位、FDSHAP tile-attribute 值域、TAI round-trip（結論已整合進 `resource_info/`）|
| `ghidra_snapshot/` | 把 Ghidra 對 FD2.LE 的分析狀態匯出成排序穩定的文字快照，寫到進版控的 repo 根目錄 `ghidra_snapshot/`（ADR 0004）；`test_snapshot.py` 對執行中的 Ghidra 實跑（詳 `ghidra_snapshot/_index.md`）|
| `universe/` | 指令層全集列舉：Ghidra script 逐條列出全部遊戲函式的記憶體、堆疊、立即數、`LEA` 位移四種 key 的事實與運算元普查，`universe.py` 產生全集並以普查檢查沒有漏收；`test_universe.py` 對執行中的 Ghidra 實跑（詳 `universe/_index.md`）|
| `coverage/` | 涵蓋率檢查（取代對本程式無效的 `find_code_gaps`）：Ghidra script 由 LE object table 判定程式碼物件，列出不屬於任何函式的範圍與 code unit、函式本體內的非指令 byte、跳出函式本體的流程、參考與 fixup，`coverage.py` 以封閉事實檢查遊戲程式碼全在遊戲函式內並產生逐段報告；`test_coverage.py` 對執行中的 Ghidra 實跑，並以獨立解析的 `fd2_game_files/FD2.LE` 交叉比對（詳 `coverage/_index.md`）|
| `frame/` | 堆疊運算元的框架位移：Ghidra script 從每個遊戲函式入口以 raw p-code 獨立推算 ESP（`CALL` 後依 callee 的 `RET n`、間接呼叫依指令本身的流程型態判定、依呼叫表的 fixup 目標決定清除量），並列出 Ghidra 存下的 stack reference、深度分析與在不 commit 的 transaction 中重跑堆疊分析的結果；`frame.py` 逐筆比對、每筆不一致都以事實條件驗證成因，產生證據 `frame.tsv` 與報告（片段與進入者、離開函式範圍的邊、flow override）；`test_frame.py` 對執行中的 Ghidra 實跑，並以 `fd2_game_files/FD2.LE` 的 fixup 交叉比對（詳 `frame/_index.md`）|
| `evidence/` | 立即數與位址來源的證據：Ghidra script 以指令編碼與 LE fixup 標出立即數的四種封閉事實（fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`），其餘找出使用點與主體（`PUSH` 數到消耗它的 `CALL` 並與反編譯器交叉比對、反編譯器的 op、`MOV reg,imm` 追讀取者），並以抽象解譯列出每個非堆疊存取與 `LEA` 的位址形式、直接位址的標籤與範圍內符號；`evidence.py` 對上全集、檢查 fixup 全有著落，產生證據 `imm.tsv`、`addr.tsv` 與只供閱讀順序的分組、延伸路徑，不做任何歸類；`test_evidence.py` 對執行中的 Ghidra 實跑，並以 `fd2_game_files/FD2.LE` 與 Ghidra 快照交叉比對（詳 `evidence/_index.md`）|
| `worklist/` | 判斷者的證據工作清單與處理順序：重新收集 `frame/` 與 `evidence/` 的事實，把每個 key 的指令文字、框架位移、立即數使用點、位址來源證據接成每個處理單位一份清單（附單位的上下文：呼叫邊、間接呼叫的 fixup 候選、片段的進入者與 ESP、跳進其他函式中段的邊）；處理單位由片段與進入者、ANI 解碼、`--group` 與呼叫圖上的環組成，並依直接呼叫、間接呼叫候選、跳到函式入口的邊，以及走訪跳進別人本體後遇到的呼叫排出由葉往根的順序與層級；只列舉，不做任何歸類；`test_worklist.py` 對執行中的 Ghidra 實跑，並以 capstone 反組譯 `fd2_game_files/FD2.LE` 與獨立 LE 解析器交叉比對（詳 `worklist/_index.md`）|
| `rollcall/` | 判斷者紀錄的點名：重新收集 `evidence/` 與 Ghidra script 的指令事實（全部指令起點、函式本體的流程、把堆疊位址複製到其他暫存器的指令），每次即時算出封閉事實，檢查 `rebuild_info/records/` 的逐筆歸類（不得含封閉事實、`named_const` 的反引號識別字要在 header）、函式層級判斷、堆疊位址複製都被引用、靜態 review 涵蓋本體每條指令，`--complete` 要求每個函式都有紀錄，並列出每個共用尾段是否只有封閉事實；只點名，不填寫或判斷任何紀錄；`test_rollcall.py` 對執行中的 Ghidra 實跑，以試做的判斷者紀錄注入錯誤，並以 capstone 反組譯 `fd2_game_files/FD2.LE` 交叉比對（詳 `rollcall/_index.md`）|
| `data_evidence/` | 資料證據清單：Ghidra script 列出已定義資料項目、全部標籤、指向非指令起點的非流程引用、全部 LE fixup 與記憶體區塊；`data_evidence.py` 重新收集 `evidence/`，把遊戲指令的直接存取、單一靜態位址的暫存器與 `LEA` 存取、取址的 fixup 立即數、其他函式的引用、沒有 fixup 支持的引用、資料中的指標對上所在的資料項目與位移，產生每個資料項目的存取摘要與每筆存取，不做任何歸類；`test_data_evidence.py` 對執行中的 Ghidra 實跑，以 `fd2_game_files/FD2.LE`、capstone 與 Ghidra 快照交叉比對（詳 `data_evidence/_index.md`）|
| `classify_run/` | 全集逐筆歸類的派工與單位工具：`plan.py` 點名後依共用尾段併組產生工作清單與 workflow 資料檔，`classify.wf.js` 依相依關係同時派 6 個判斷者（callee 單位都 commit 後才派、Ghidra 卡死時重啟、`redo` 把已 commit 的單位以重看提示優先重派、判斷者回報的後續事項彙整在結果、`dry` 測試模式）；`unit.py` 給一個處理單位的判斷者列出要寫紀錄的 key（不是封閉事實的）與要引用的堆疊位址複製、只對單位成員紀錄的複本跑點名並檢查單位完整性（每個成員有函式層級判斷、有待判斷 key 的成員有逐筆歸類）、在共用工作目錄以檔案鎖序列化只含成員紀錄的 commit（`Classify-Unit` trailer；`--redo` 讓重看過的已 commit 單位再 commit 一次，紀錄全部維持時不 commit），並列出已 commit 的單位供續跑跳過；不寫或修改任何紀錄；`test_plan.py`、`test_unit.py` 對執行中的 Ghidra 實跑，commit 測試在自建的 git repository（詳 `classify_run/_index.md`）|
| `data_design/` | 資料物件設計（第 2 階段）的派工、套用與跨單位一致性檢查：`plan.py` 依編排者的單位清單（種子：struct、名稱、位址範圍、參數）與 key 清單列出每個單位的候選逐筆歸類紀錄、範圍內的 Ghidra 標籤／`DAT_`／引用／缺陷、struct 位移彙整與分派的後續事項，列出還沒有單位涵蓋的紀錄、Ghidra 項目與 `uint32` 全域，寫出 workflow 資料檔；`design.wf.js` 每個單位派一個設計者、另一個審核者（退回時交回，最多 3 輪），再由單一佇列的套用者改 src/ 與 Ghidra 並 commit，可分批、可重看已 commit 的單位，Ghidra 卡死時等套用者停下再重啟，有不派 agent 的 dry 模式；`unit.py` 只對單位紀錄的複本跑資料點名（design／final 兩級，事實收集排隊並依 Ghidra 狀態共用）、存檔 Ghidra 並匯出快照、擋 error bookmark 後以 `Data-Object` trailer commit；`apply.py` 開始前以快照確認 src/ 與 Ghidra 都和 HEAD 一致、建置改動前後兩版、判定 identical／eqcheck／changed、列出換位全域與取址使用處與 Ghidra 的變化；`consistency.py` 抽出已 commit 設計的詞彙索引並列出可疑群組、點名退回的紀錄與 header 命名格式，`consistency.wf.js` 每個可疑群組派一位判斷者；`fix_off32_purge.py` 逐一檢查三個條件刪除 `fix_off32_` 封閉事實，並以 `data_evidence/` 的事實獨立驗證；不設計、不認領、不寫紀錄；`test_data_design.py` 對執行中的 Ghidra 實跑，commit 測試在自建的 git repository，workflow 以 V8 跑 dry 模式（詳 `data_design/_index.md`）|
| `data_rollcall/` | 資料點名：重新收集 `rollcall/` 與 `data_evidence/` 的事實，檢查 `rebuild_info/records/` 的 `data/` 紀錄與資料定義例外：每個資料標籤有歸宿（src/ 同名或紀錄的處置，且 Ghidra 已照做）、`DAT_` 位址與沒有 fixup 支持的引用都有紀錄、`fix_off32_` 封閉事實已刪除、資料定義沒有缺陷（超出項目、跨標籤、陣列中段標籤）或有例外、與逐筆歸類紀錄的重疊指向同一對象、不是封閉事實的直接位址都有紀錄、`data/` 紀錄的審核兩行與紀錄對應（每筆最多被一個物件認領、寫法的識別字在 header，`--complete` 要求詞彙類別全部被認領）、`data/` 紀錄的全域型別（`--complete` 要求第 2 階段開始前的每個 `uint32` 全域都已決定型別）；只點名，不填寫或判斷任何紀錄；`test_data_rollcall.py` 在模擬的 Ghidra 修改上以完整的測試紀錄與注入錯誤驗證，並以 `fd2_game_files/FD2.LE`、Ghidra 快照與 src/ 原文交叉比對（詳 `data_rollcall/_index.md`）|
| `wgd/` | 整局差分：原版與重建版吃同一個存檔與按鍵排程，在靜置檢查點比對狀態。客體內送鍵 TSR（`keyinj.S`，邏輯按鍵流）與排程文法、DOSBox-X 執行器（silent、固定 cycles）、從跑的那支 EXE 定位 LE 物件並讀出亂數種子、章節、結束碼、狀態純量、全部 runtime_char 與已配置長度的堆積區塊（原版依 `src/include/` 的宣告、重建版依 wlink map）、以已讀鍵數對齊檢查點並回報第一個不一致的檢查點與欄位、只保留第一個不一致點前後兩張快照、套用例外紀錄的整局差分表；戰場隨機選單巨集與「只按結束回合」排程產生器、涵蓋率版建置與從快照讀出進入過的函式、案例集執行與涵蓋名單、依涵蓋名單挑出總長度最短的案例集合；`test_wgd.py`、`test_cases.py` 實跑原版、重建版與涵蓋率版，以存檔本身、FDFIELD.DAT、Ghidra 快照、獨立 LE 解析器、EXE 原始 byte 與暴力搜尋交叉比對（詳 `wgd/_index.md`）|
| `emu/` | 函式級模擬差分（第 2 層）：30 章戰場起點存檔兩邊各拍一張快照、以 fixup 投票定出物件基底並把 code 物件重定位後逐 byte 驗證；以符號化的規格在 Ghidra 模擬器中兩邊大量執行同一函式，記錄寫入最終值與 live-in，分成遊戲資料與其他，比對寫入、回傳值與 live-in 一致性，套用例外紀錄的暫存全域表；`test_emu.py` 實跑兩邊，以 `src/include/` 宣告的位址、wgd 讀出的種子、快照原值與單獨重跑交叉比對（詳 `emu/_index.md`）|
| `timing/` | 逐次呼叫計數與計時快照：30 章各拍「讀檔後待命」與「`Esc`、`Enter` 顯示移動範圍」兩種快照，拍攝時與每次使用前檢查章節、回合、play-active、已讀鍵數、地圖與圖塊指標與 marker 數並記錄 BIOS tick；依規格在 Ghidra 模擬器中從快照依序執行驅動呼叫，逐指令計數（REP 反覆另計）、逐函式逐畫格歸屬，記錄被追蹤函式每次呼叫的輸入指紋與計數，比對同一函式同一指紋的計數；在原版上列出函式所在的等待 BIOS tick 或 DOS 時間的畫格迴圈當證據；`test_timing.py` 實跑原版、重建版與組語版，以手寫機器碼的已知計數、wgd 的狀態讀取、Ghidra 反組譯、ANI.DAT 目錄表與 src/ 讀 tick 的函式交叉比對（詳 `timing/_index.md`）|
| `func_io/` | 手寫組語 C 版的輸入輸出差分：在原版計時快照上以 `timing/` 的計數模擬器記下一格畫面中目標函式的每次呼叫，指標背後的 bytes 從原版快照複製進 RAM 之外的緩衝區、目的地清零，另可由判斷者以真實檔案與快照資料寫出案例；每邊在自己的同狀態快照上逐案執行（案例之間還原），記錄狀態、EAX、callee-saved 暫存器、ESP 變化、緩衝區內容雜湊、緩衝區以外的寫入與 live-in、指定全域，逐案列出每個不同的欄位，指令數只印不比；讀到未提供的緩衝區 byte、無名 RAM 或兩邊不一致的遊戲資料都算失敗；`test_func_io.py` 以手寫機器碼、計數模擬器自己的指標雜湊、`asm_align` 的 map 讀法與快照原值交叉比對（詳 `func_io/_index.md`）|
| `asm_align/` | 組語逐條比對關卡：正式建置與 replay 建置連結後都跑；src/ 中寫成整個本體內嵌組語的函式，以 capstone 切指令、以 bytes 判定（fixup 欄位比符號、相對跳躍比目標、只容許 reg,reg 方向位元對），從入口沿控制流與原版同步走訪；序列不同一律失敗，尾段合併與走不到的 bytes 必須與 `tests/asm_align/` 的判斷者例外紀錄完全吻合，過期紀錄也失敗；點名確認重建版沒有堆疊探測的遊戲函式都在判斷者名單上；`test_asm_align.py` 以試做組語版、合併版、C 版建置跑例外紀錄案例與注入錯誤，並驗證兩支建置的接線（詳 `asm_align/_index.md`）|
| `ghidra_align/` | Ghidra 對齊比對（函式層級與型別、常數、全域）：Ghidra script 列出每個遊戲函式的呼叫慣例、簽章、參數、資料庫區域變數、反編譯結果中的變數名稱與是否已提交、plate、呼叫者與 flow override，以及程式的型別、欄位、enum 值與每個 `data_fd2_` 標籤處的資料；`ghidra_align.py` 解析 src/ 的函式定義與標頭（展開 typedef、`/* enum X */` 對應 Ghidra 的指定大小 enum、預設呼叫慣例取自建置旗標），比對呼叫慣例、回傳與參數的型別與名稱、`param_N`／`undefined`、plate 與標頭、自動名稱的區域變數、未宣告的暫存器與堆疊輸入，並點名 `rebuild_info/records/ghidra/` 中保留 flow override 的理由與沒有 src/ 定義的函式；另解析 src/ 最上層的 struct、union、enum、`#define` 與全域（pack(1) 版面、declarator、常數運算式），比對同名型別的 category（`/fd2/<定義檔名主幹>`）、大小、欄位名稱與型別、enum 成員與值、Ghidra 獨有的 `/fd2` 型別、未定義的 enum 註解、應改為 enum 常數的整數 `#define`、`data_fd2_` 全域的有無、重複、資料狀態與型別；只比對，不改 Ghidra 或 src/；`test_ghidra_align.py` 對執行中的 Ghidra 實跑，以 Ghidra 快照、獨立的 src/ 掃描與標頭位址交叉比對，並在模擬的 Ghidra 修改與 src/ 複本（含 header 拆分）上注入錯誤（詳 `ghidra_align/_index.md`）|
| `proper_noun_occurrences/` | 專有名詞錯誤寫法的出現位置：解析 `assets/proper_nouns.md`「src／知識庫既有寫法」欄（嚴格文法，解析不了就拋例外），把每種寫法在 src/ 每個檔案（標出 C 區域）、Ghidra 每一筆使用者可編輯的文字（經 `english_check/` 的 script 收集）、知識庫範圍內每個 `.md`（不含該欄本身）的每一處列出：除了逐字相同的寫法，英數字寫法另以不分大小寫、空白／底線／連字號可互換或省略找出變體，每處標明是寫法本身、對照表識別字或其他變體，英數字端要在詞或駝峰的邊界，中文照子字串；只當證據，src/ 與 Ghidra 的交第 3 階段、知識庫的交第 4 階段的判斷者逐處決定；`test_proper_noun_occurrences.py` 對執行中的 Ghidra 實跑，以獨立的正規式搜尋與 Ghidra 快照交叉比對（詳 `proper_noun_occurrences/_index.md`）|
| `english_check/` | 英文檢查：Ghidra script 列出 FD2.LE 每一筆使用者可編輯的文字（註解、非 DEFAULT 符號、參數與區域變數、tag、型別、category、欄位、enum 成員、function definition 參數、equate、bookmark、memory block、program tree），`english_check.py` 另掃描 src/ 每個檔案（`.c`、`.h` 接行後分出註解、字串、字元常數與程式碼），切出每一段連續的 CJK 文字，位在註解中、整段等於 `assets/proper_nouns.md` 某個中文名的放行（`UNUSED_xx` 空槽的標記不算；識別字中的中文一律待處理），src/ 的字串與字元常數另列為遊戲資料，其餘列為待處理並標出標點之間對到的名稱，有待處理或非 UTF-8 檔案就 exit 1；只列出不改；`test_english_check.py` 對執行中的 Ghidra 實跑，以 Ghidra 快照、另一套 src/ lexer 與對照表自己的筆數交叉比對（詳 `english_check/_index.md`）|
| `header_split/` | `assert_probe.py` 實測 struct 版面斷言在位移或大小不符時讓編譯失敗；`hsplit.py` 把 `globals.h`／`protos.h` 的宣告依判斷者的紀錄搬進子系統 header：`hsplit.py evidence` 列出每個宣告單位的定義模組（wlink map）與各子系統的使用次數，不做歸類；`apply` 依判斷紀錄搬移並讓舊檔只 include 新檔；`check` 逐字確認每個宣告搬移後出現次數不變、沒有重複（詳 `header_split/_index.md`）|

## 資料儲放慣例

| 位置 | 用途 |
|---|---|
| `tools/{tool}/data/` | 無法靠 script 重產的 primary input（外部 snapshot、人工 authored verdict）|
| `workspace/{tool}/` | script 一切 intermediate / output / audit state 的目的地（scratch）|

例外是本身就要進版控的產物：Ghidra 文字快照寫到 repo 根目錄的 `ghidra_snapshot/`。

KB（`rebuild_info` / `program_info` / `resource_info` / `assets`）不引用 `workspace/` path。要 fresh
資料時直接重跑 script（如 `build_call_graph.py`），不留 KB snapshot；少數混多來源的結果
（如 `build_final_lookup.py`）寫 workspace 後人工複製進 KB。
