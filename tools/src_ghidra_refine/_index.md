# tools/src_ghidra_refine/ -- src/ 與 Ghidra 精煉的指令層列舉與歸類工具

`proto_` 開頭的都是一次性試做腳本，用來驗證「指令層完整列舉 + 逐筆歸類 + 機械點名」、「以指令事實記錄位址來源」、「立即數依使用點分組歸類」與「函式級模擬差分」、「整局差分」、「城鎮到戰場差分」、「原版按鍵注入（autotype 競爭與依模擬時間送鍵）」、「重建版與原版的執行速度差異」、「手寫組語對齊」的可行性；不是正式 pipeline。Java 腳本要複製到 Ghidra 的 `ghidra_scripts/` 目錄，再用 `run_ghidra_script` 執行。所有輸出寫到 `workspace/src_ghidra_refine/`。

| 檔案 | 用途 |
|---|---|
| `proto_enum_raw.java` | 指令層全集：逐條遊戲函式（`fd2_*` + `main`）指令，以 raw p-code 列出 LOAD/STORE（堆疊的標 `is_stack=1`）、直接位址讀寫（ram varnode，排除跳躍與呼叫目標）、立即數運算元、不存取記憶體的位址運算元（`LEA`）中的常數（`DISP` 列，堆疊的標 `is_stack=1`），以及顯式的堆疊記憶體運算元（`SLOAD`／`SSTORE` 列：運算元自己的位址 varnode 在未被改寫前被 LOAD／STORE 使用，`PUSH`／`POP`／`CALL`／`RET` 的隱含存取不算） → `enum_raw.tsv`；另把每個堆疊運算元的 Ghidra stack reference 位移、`CallDepthChangeInfo` 深度與 reference type 寫到 `frame_ghidra.tsv` |
| `proto_stack_keys_check.py` | 檢查堆疊 key：`SLOAD`／`SSTORE` 以外各列與修改前的全集（重跑列舉前自己複製一份，以參數傳入；沒給就略過）逐 byte 相同；與運算元普查逐筆對照；每個堆疊 LOAD/STORE 不是被 `S:` 涵蓋就是隱含存取（依助記符列出）；讀寫方向與 Ghidra reference type 一致 |
| `proto_frame_indep.java` | 獨立的 ESP 推算（不用 Ghidra 的框架分析與 flow override）：從每個遊戲函式入口沿控制流以 raw p-code 追蹤「入口 ESP + k」，`CALL` 後加回指令推入量與 callee 的 `RET n`，間接呼叫取清除量 0 並標記；對全集每個堆疊運算元算出框架位移 → `frame_indep.tsv`；離開函式範圍的邊 → `frame_indep_exits.tsv`；每個函式的 RET 前 ESP、問題與指令事實（EBP 框架、`SUB ESP,imm`、非 0 清除量的 callee） → `frame_indep_funcs.tsv` |
| `proto_fixup_target_purge.java` | 量測每個被 LE fixup 指到的程式碼位置的 `RET n`（不經呼叫可達的全部 RET），作為間接呼叫清除量的事實證據 → `fixup_target_purge.tsv`，摘要印到 console |
| `proto_frame_compare.py` | 逐筆比對 Ghidra 與獨立推算的框架位移（不抽驗），每筆不一致或缺值都以指令事實寫出成因，沒有成因就失敗；並印出有 `MOV EBP,ESP`、呼叫 `RET n` callee、沒有 `SUB ESP`、離開函式範圍、帶框架進入的片段各情況的統計 → `frame_compare.tsv` |
| `proto_operand_survey.java` | 運算元普查：每個遊戲函式指令的每個運算元列出 Ghidra 運算元型態、運算元物件（暫存器、scalar、位址）與該指令的 p-code 記憶體存取事實 → `operands.tsv` |
| `proto_operand_gaps.py` | 普查與全集對照：帶常數或資料位址、卻不在任何 key（`I:`／`M:`／`D:`）內的運算元，依涵蓋方式與型態分桶並舉例 → `operand_gaps.tsv`，報告印到 stdout |
| `proto_enum_high.java` | 反編譯全部遊戲函式，對每個 high p-code LOAD/STORE 做資料流回溯：是否源自結構指標根全域（以不動點迭代自動發現新根）、常數位移、是否含動態位移、反編譯器是否經結構型別解析；並列出與欄位值相連的常數 → `enum_high.tsv`、`enum_const.tsv`、`roots.txt`。參數為十六進位種子位址（逗號分隔） |
| `proto_coverage.java` | 涵蓋率檢查（取代對本程式無效的 `find_code_gaps`）：.object1 中不屬於任何函式的指令與未定義位元組，以及遊戲函式跳出自身範圍的目標歸屬 → `coverage.txt` |
| `proto_retype_locals.java` | 依 `retype_list.tsv`（函式名 TAB 變數名）把區域變數改成 `runtime_char *`，逐項印 n/N。只是試做時量測反編譯器解析比例用；正式流程的型別由判斷者逐一決定，不得用清單批次改 |
| `proto_rollcall.py` | 點名：讀 `judge/judge_*.tsv`（或指定目錄）的判斷者紀錄（`key class target basis judge note range`），逐筆檢查 key 在全集內且不重複、類別在封閉的類別清單內、對象／判斷者／依據不為空、依據的每個位址都是指令起點（`rollcall/instr_addrs.tsv`）、立即數的封閉事實（fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`）與 `imm/imm_uses.tsv` 雙向一致、`script` 只判斷事實類別、區塊範圍（`range` 欄 `len=<key>[*單位]` 或 `len=0x<n>`）的長度 key 已記錄、已決定且在同一函式、有紀錄的函式沒有缺 key；報告各 key 種類的全集／已決定／待決／事實／未記錄筆數與區塊範圍長度，任何失敗即回傳 1；不填寫、不更動任何決定 |
| `proto_worklist.py` | 列出指定函式在全集中的每個 key（`M:` 記憶體、`S:` 堆疊、`I:` 立即數、`D:` `LEA` 位移）與指令文字，堆疊 key 附 `proto_frame_compare.py` 的框架位移證據（獨立推算、Ghidra 值、兩者差異的成因、從進入者看的位移） → `judge/worklist_<func>.tsv`，供判斷者逐筆走過；只列舉，不歸類 |
| `proto_put_records.py` | 把判斷者手寫的列（`key\|class\|target\|basis\|note[\|range]`）原樣轉成 `judge/judge_<func>.tsv`，並檢查 key 與工作清單完全相同（無缺漏、多餘、重複）；不填寫、不更動任何決定 |
| `proto_rollcall_test.py` | 點名腳本的測試：未修改的判斷者紀錄必須通過；再逐一複製紀錄、注入一種錯誤（共 19 種）到 `rollcall/neg/caseNN/`，每一種都必須以預期的訊息失敗且沒有其他失敗 |
| `proto_instr_addrs.java` | 匯出程式中每條指令的起點位址、所屬函式與指令文字 → `rollcall/instr_addrs.tsv`，供點名檢查依據位址 |
| `proto_addr_source.java` | 位址來源的指令事實：對每個遊戲函式沿指令層控制流（raw p-code）做抽象解譯，把一般暫存器表示成「來源項 × 係數 + 常數」（來源項：直接讀出的全域值 G、fixup 靜態常數、以定義位置識別的不透明值、路徑會合的歸納項、堆疊），只模型化 `MOV LEA ADD SUB INC DEC SHL IMUL XOR`，`CALL` 後與從函式外進入處暫存器全部中斷；對每筆 LOAD/STORE、直接運算元與 `LEA` 結果輸出形式與靜態資料項目事實 → `addrsrc/addr_src.tsv`、`addrsrc/addr_src_funcs.tsv`；參數 `keep=ESI,EDI,EBP` 為量測用變體（`CALL` 保留這些暫存器，輸出 `_keep`） |
| `proto_abs_neighbors.java` | 每筆直接位址存取的位址標籤與存取範圍內的其他符號 → `addrsrc/abs_neighbors.tsv` |
| `proto_addr_source_report.py` | 把上兩支的輸出對上全集的 `M:`／`D:` key，套用位址來源規則（直接位址三條件、經暫存器「G + 索引 × S + c」的條件、`D:` 一律不適用），每筆給出適用或不適用的原因 → `addrsrc/keys.tsv`；並為判斷者紀錄產生逐筆對照表 → `addrsrc/judge_compare.tsv`；`--keep` 讀量測用變體 |
| `proto_addr_source_emu.java` | 位址來源的執行期對照：以 Ghidra 模擬器在原版快照（`proto_snapmap.py` 的 `.ram`／`.layout.json`）上依規格檔執行函式，記錄每筆非堆疊存取的實際位址；規則適用的 key 另記存取當下 G 的值與「位址 − G − c」，直接位址的 key 記是否等於靜態位址搬到執行時物件的位址 → trace TSV 與 `_runs.tsv`（執行在 CRT 的軟體中斷處停止） |
| `proto_addr_source_emu_check.py` | 逐筆檢查上一支的 trace：規則適用的 key 差值必須是 S 的整數倍（沒有索引時為 0），直接位址必須命中；列出每個執行到的 key 的次數與索引值、所有違反 |
| `proto_build_with_map.py` | 重用 `tools/fd2_build/build_fd2.py`，把輸出目錄改到 `workspace/src_ghidra_refine/build/`（不動正式建置產物），加 wlink map，並依 MZ 標頭的 `e_lfanew` 切出 LE 模組 |
| `proto_le_flatten.py` | 把 LE 執行檔攤平成「載入後」映像：各物件放到偏好基底、尾端補零、套用全部內部 fixup；另寫 `<out>.objects.json`。Ghidra 沒有可用的 LE 載入器，重建版以此 raw 匯入 |
| `proto_apply_map.java` | 對 raw 匯入的攤平映像：依物件表切成 `.objectN` 區塊、刪除空隙，再依 wlink map 在程式碼物件建立函式、在資料物件建立標籤（map 段號 = LE 物件編號） |
| `proto_snapshot.py` | 重用 `tools/fd2_diff/run_original.py`，以原版或重建版 FD2.EXE 載入戰場存檔並拍 DOSBox-X 全機快照（重建版只替換 FD2.EXE；autotype 依真實時間送鍵，落在片頭哪個場景會隨模擬／真實時間比漂移，重建版改以 Esc 跳過片頭再選讀檔） |
| `proto_snapmap.py` | 快照 → 模擬器輸入：取出 guest RAM（`<out>.ram`，位移 = 線性位址），以 code 物件內容定位、以 fixup 值反推各物件執行時基底，並把整個 code 物件重定位後逐 byte 驗證（`<out>.layout.json`） |
| `proto_emu_diff.java` | 函式級模擬：在快照的執行時位址空間載入整份 RAM，以符號名找入口與全域，參數／種子／欄位修改以符號表達（兩邊同一份規格）；記錄每次執行的寫入最終值與 live-in 讀取，分成遊戲資料與其他；堆積擁有者與指標欄位都由參數清單指定（判斷者依型別決定），「全域值等於區塊資料指標」只印出來當候選證據 |
| `proto_cost_index_bounds.py` | 讀真實 `FDFIELD.DAT`／`FDSHAP.DAT`，列出每個地圖欄位實際用到的地形主表索引與職業消耗列索引的範圍（資源編號規則取自原版 asm）→ `cost_index_bounds.tsv`；只列事實，供判斷尋路遞迴深度上限 |
| `proto_dump_data_symbols.java` | 匯出目前 program 所有 `data_fd2_*` 標籤（名稱、靜態位址），供比較工具查另一邊快照的值 |
| `proto_emu_compare.py` | 比較兩邊模擬輸出：狀態、回傳值（`--void` 時不比）、遊戲資料寫入須相等；live-in 須一致（只有一邊讀的位置回另一邊快照查值） |
| `proto_classify_fns.java` | 對每個遊戲函式計算遞移呼叫閉包，標出閉包中的軟體中斷、I/O 埠、VGA 顯示記憶體、間接呼叫、AIL、堆積、CRT 檔案／主控台 I/O，估計適合函式級模擬差分的函式數量 |
| `proto_wgd_orig.py` | 整局差分（原版側）：以 `tools/fd2_diff/run_original.py` 的 autotype 驅動原版跑戰場存檔，逐張快照讀出章節、回合數、play-active 旗標、結束碼、亂數種子（object3 以 FD2.LE 初始資料簽章定位）與全部 runtime_char → `wgd/<out>.json` + 各張 `.runchar` |
| `proto_wgd_rebuild.py` | 整局差分（重建版側）：replay build 載入同一存檔，`SEED` 對齊原版戰場起點種子，N 次「結束回合」（可選 `TOEMPTY`）+ `WAITTURN` + `CAP`，逐回合比對原版快照的種子與 runtime_char；並把 KEYLOG 轉成原版用的 autotype 序列（`WAITTURN` 注入的 `G` 換成定長連打） |
| `proto_kbd_heartbeat.S` | 代替遊戲的客體 .COM：無限迴圈以 INT 16h 讀光按鍵，每 0x4000 圈把「迴圈數、BIOS tick、已讀鍵數」寫進 `HB.BIN`，用來分辨停擺時客體 CPU、IRQ0、鍵盤各自是否還在動（clang + ld.lld 組成平面二進位） |
| `proto_autotype_race.py` | 重現 autotype 競爭：以 autotype 驅動 `hb`（上一支）、原版或指定的 FD2.EXE，記錄每次 autosave 寫檔與心跳；`--sample` 在 autosave 停止時暫停 dosbox-x 每條執行緒取 RIP（相對 dosbox-x.exe 的 RVA）→ `stall/<tag>/timeline.json` |
| `proto_keyinj.S` | 客體內送鍵 TSR：安裝時把 BIOS tick 歸零、掛 INT 1Ch，依附加在程式尾端的排程（標頭為鍵數與模式；每筆為 tick 延遲與 BIOS 鍵碼字組）把鍵寫進 BIOS 鍵盤緩衝區。模式 0 依 tick 定時送鍵；模式 1 是邏輯按鍵流：緩衝區空了才送、被 `fd2_clear_keyboard_buffer` 清掉就重送、被讀走才換下一鍵，延遲從前一鍵被讀走時起算。進度寫在 0040:00F0（模式 0 為已送鍵數、模式 1 為已讀鍵數），另把每個 tick 的緩衝區 head／tail 變化與每次送鍵記在 TSR 尾端（0040:00F2 段位址、0040:00F4 筆數） |
| `proto_keyinj_run.py` | 以上一支取代 autotype 驅動 `hb`／原版／指定 FD2.EXE（排程文字 `+N` 設下一鍵的 tick 間隔、`key*K` 重複；`--stream` 用模式 1），可指定 cycles、turbo；逐張複製 autosave 快照，讀出送鍵進度、BIOS tick 與緩衝區紀錄（`.keylog`），`--state` 再以 `proto_wgd_orig.read_snapshot` 讀回合、種子與 runtime_char → `stall/<tag>/` |
| `proto_keylog.py` | 解 `.keylog`（模式 0 的執行）：每個鍵送入的 tick、被讀走或被清掉、發生在哪個 tick；比較兩次執行，列出去向或時刻不同的鍵 |
| `proto_wgd_macro.py` | 固定種子的結構化隨機戰場巨集（`Esc` 選下一個未行動單位 → `Enter` → 隨機移動 → 四角選單 → 子選單 → 隨機目標 → `G` 推進對話 → `Esc Esc`，每個行動後留靜置窗口），輸出 `proto_keyinj_run.py` 的排程文字；不看遊戲狀態 |
| `proto_wgd_sym.py` | 對稱差分比對：原版與重建版 FD2.EXE 跑同一份送鍵排程後，原版快照用 `proto_wgd_orig.read_snapshot`、重建版快照用其 wlink map（`build_fd2.py --map`）的符號位址與自身 CONST／CONST2 簽章定位 DGROUP 來解碼；比對每回合起點或（`--by-sent`）每個靜置窗口的種子、章節、結束碼與全部 runtime_char |
| `proto_t2b_state.py` | 城鎮到戰場差分比對：原版與重建版跑同一份 `--stream` 排程（從城鎮存檔出發）後，在排程的靜置檢查點逐欄比對章節、回合、play-active、結束碼、種子、讀城鎮欄位寫入的純量（人數、金錢、四個設定旗標）、戰場人數，以及 `extract_state.heap_blocks` 的五個堆積區塊（地圖事件表依 FDFIELD.DAT 該章資源長度截斷）；只列出不同的欄位，不過濾 |
| `proto_keyinj_compare.py` | 比較多次 `proto_keyinj_run.py` 執行在指定送鍵數（排程靜置點）上的狀態：取各段結尾連續相同的快照為穩定狀態，回合數、結束碼、種子與完整 runtime_char 須逐 byte 相同 |
| `proto_keyinj_grid.py` | 把一次 `proto_keyinj_run.py` 執行的快照畫面依 BIOS tick 排成縮圖，供判讀片頭等場景的時序（只排圖，不分類）→ `stall/<tag>_grid.png` |
| `proto_speed_timeline.py` | 兩次 `proto_keyinj_run.py` 執行逐鍵並排：模式 0 列出去向或時刻不同的鍵與前後文（送入 tick、被讀走／清掉、延遲）；`--stream`（兩邊都用模式 1）把第 k 次讀鍵當第 k 個邏輯鍵，比較每鍵從前一鍵被讀走到自己被讀走的 tick 數（遊戲處理前一鍵的時間），印出不同的鍵與總差；只讀 TSR 緩衝區紀錄 |
| `proto_speed_emu.java` | 在目前 program（原版或重建版）上，從 `proto_snapmap.py` 的快照執行指定函式，逐指令計數並歸到所屬函式：`REP` 字串指令的額外重複另計、I/O 埠當空操作計次、遇軟體中斷停止；指定的等待函式跳過並當畫格分界、指定的替身函式跳過、指定的停止函式結束執行 → 每格每函式的指令數與字串重複次數 TSV；可另列要逐次記錄的函式與每個參數的指紋方式（取值、雜湊指向的 256／1024 bytes、忽略），每次呼叫的指令數、字串重複次數與指紋寫到 `<out>.calls`；只產生證據 |
| `proto_snap_timing.py` | 讀 `tools/fd2_diff/run_original.py` 的執行：每張快照的模擬時刻減主機時刻（BIOS tick 對快照檔時間）、BIOS 鍵盤緩衝區 head／tail、8042 傳送環內容，並排出畫面縮圖，用來判斷 autotype 按鍵落在模擬時間的哪裡 |
| `proto_build_cov.py` | `build`：涵蓋率版的正式建置（`tools/fd2_build/build_fd2.py` 的流程，輸出改到 `covexe/`，`wcc386 -ep` 加 `tools/fd2_diff/make_pro_obj.py` 的 `fd2cov.obj` 與 link map，src/ 不改）；`read --tag ...`：從各執行的最後一張快照讀出執行中映像裡的涵蓋率位元圖，以 map 對回進入過的遊戲函式，印出個數與聯集，並把名單寫成 `stall/<tag>/cov_funcs.txt` |
| `proto_cov_map.py` | 覆蓋率版 replay（`build_replay.py --cov`）的 `COV.BIN` → 以 link map 與參考函式的執行時位址對回進入過的遊戲函式名（可合併多次執行） |
| `proto_imm_uses.java` | 立即數全集逐筆查證據（不做語意判斷）：LE fixup（Ghidra relocation）蓋住即為位址；指令層事實類別（堆疊調整、`__CHK` 堆疊大小、位移指令、`RET n`）；其餘找使用點（`PUSH` 模擬堆疊深度到消耗它的 CALL 並與反編譯器交叉檢查、high p-code 同址或後兩條指令的常數 op、`MOV reg,imm` 追第一個讀取者、摺疊時退回同類 op 的主體），並輸出主體之間的值流向邊 → `imm/imm_uses.tsv`、`imm/edges.tsv` |
| `proto_imm_groups.py` | 讀上一支的輸出，只做量測：頂層切分、依（類別, 主體）分組與涵蓋率、值域合併與有方向的欄位連結（排除無身分主體）、使用樣態分桶、常數種類規模粗估（名稱與值域比對，不是歸類） → `imm/groups.tsv`、`imm/domains.tsv`，報告印到 stdout |
| `proto_asmalign_probe.py` | 手寫組語對齊方式的編譯器實測：沿用 `tools/fd2_build/build_fd2.py` 的 `CF` 旗標，在 DOSBox-X（silent）裡以 wcc386 編譯探測案例（src/ 檔以唯讀方式編譯，另附 `-DFD2_ASM_PRIMITIVES` 等額外旗標；或由腳本內文字產生的測試檔），再以 host WDISASM 反組譯各 `.obj`：memset／memcpy 在預設、`#pragma intrinsic`、`-oi`、`-ox` 下的展開，`#pragma aux` 包裝函式的程式碼，整個函式本體寫成 aux（含助記碼、byte 常數、`db` 三種編碼）的結果，以及 aux 內引用全域符號、全域表的間接呼叫、函式宣告的 `modify` 集合、往前的遠距離條件跳躍、單一區段的 byte 上限 → `asmalign/gen|obj|out|dis/`；可用案例名只跑部分案例；只產生證據 |
| `proto_asmalign_build.py` | 手寫組語對齊的試做建置：把 src/ 複製到 `asmalign/src_<變體>/`，在複本裡把目標函式包成 `#ifdef FD2_PORTABLE_C`（現有 C）／`#else`（從原版轉寫、整個本體的 aux，超過區段上限的拆段、跨段跳躍以 `db` 寫原版位移），加入 `protos.h` 的 `modify` 宣告，再以 `build_fd2.py`（`asm`／`c` 變體，附 map）或 `build_replay.py --cov`（`--replay-flags`）建置 → `asmalign/build_<變體>/out/`；src/ 不動 |
| `proto_asmalign_insncmp.java` | 在目前 program（原版或攤平匯入的重建版）輸出指定函式的每條指令：相對入口的位移、長度、Ghidra 的指令文字（記憶體區塊內的位址換成「最近標籤+位移」、函式內目標換成相對位移）與 bytes → TSV |
| `proto_asmalign_insncmp.py` | 逐函式、逐條比較上一支的兩份輸出（原版對重建版）：位移、長度、正規化文字必須相同，bytes 不同只計數；列出每個不同與多出的指令 |
| `proto_snap_symdiff.py` | 比較兩個執行檔各自快照中所有共同 `data_fd2_` 全域的內容（範圍到下一個符號），列出不同的符號與前 16 bytes；指標值本來就會不同，由讀者判斷 |
| `proto_speed_calls_cmp.py` | 比較兩份 `proto_speed_emu.java` 逐次呼叫紀錄：同一函式、同一指紋的呼叫在兩邊必須各只有一種計數且相等；只出現在一邊的指紋列出（輸入不同，不算計數錯） |
| `proto_ani_decode_emu.java` | 片頭等 ANI 動畫的解碼計數：讀真實 `ANI.DAT` 指定動畫的每一格，照播放流程設好目標全域、把該格資料寫進快照的空閒記憶體，只模擬 `fd2_ani_decoder_decode_frame_bytes`，逐格記錄每函式的指令數與字串重複次數，以及畫面 64000 bytes 與調色盤 768 bytes 的雜湊 |
| `proto_func_io_cases.py` | 由原版一格畫格的逐次呼叫紀錄（參數取值）與真實 `FD2.SAV` 產生函式輸入輸出差分的案例：各來源指標背後的 bytes 從原版快照複製出來、目的地改到清零的暫存區，RLE 精靈另跑另外兩種調色盤模式 → `asmalign/io/cases.tsv` 與輸入檔 |
| `proto_func_io_diff.java` | 在目前 program 上逐案例從快照 RAM 重新開始，把同一份輸入 bytes 放在相同位址後呼叫函式一次，記錄狀態、EAX、callee-saved 暫存器是否保留、ESP 變化、輸出區塊雜湊、指定全域的內容與指令數 |
| `proto_func_io_cmp.py` | 逐案例比較兩份上一支的輸出（原版對一個重建版變體），列出每個不同的欄位（指令數只印不比） |
