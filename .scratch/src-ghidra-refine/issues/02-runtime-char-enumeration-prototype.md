# runtime_char 完整列舉與逐筆歸類試做

Type: prototype
Status: resolved
Blocked by: 16

## Question

「指令層完整列舉 + 逐筆歸類 + 機械點名」能不能實際做到？只拿 `runtime_char` 一個型別跑完整流程，回答：

- 怎麼從 Ghidra 取出全部 `fd2_` 函式中存取非堆疊記憶體的 p-code `LOAD` / `STORE` 全集（`run_script_inline` 走 raw p-code 或 high p-code？堆疊存取如何排除？），以及立即數運算元全集；全集筆數多少。
- 其中哪些屬於 `runtime_char`（基底來自 `data_fd2_battle_runtime_char_array_ptr` 等）？把 struct 型別套到相關全域與參數後，Ghidra 能自動判定欄位的比例多少？殘餘要人工歸類的有多少、每筆成本多高？
- 歸類紀錄用什麼格式存（以指令位址為主鍵？）、點名腳本怎麼寫；`find_code_gaps` 能否確認全集涵蓋全部遊戲程式碼（含 8 個共用尾碼片段）。
- `runtime_char` 欄位語意衝突（+0x3C、+0x4E 等）以 asm 證據裁決的結果。

產出可供使用者檢視的試做結果與量測數字，作為推廣到全部資料物件的依據。

## 試做結果

全集可機械產生且涵蓋全部遊戲程式碼；型別正確後，反編譯器能把 99% 的候選存取顯示成具名欄位，供判斷者逐筆歸類時當證據；需要特別注意的情況有明確的類別與成因。依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），反編譯器解析出的欄位只是證據，每筆的歸類仍由判斷者依 asm 決定。判斷者逐筆歸類的做法與成本見第 5 節，位址來源規則見第 6 節，點名腳本見第 7 節；欄位語意的裁決拆成 [runtime_char +0x3C／+0x4E 欄位語意裁決](17-runtime-char-field-verdict.md)。

試做腳本（一次性，`proto_` 開頭）：`tools/src_ghidra_refine/proto_enum_raw.java`（指令層全集）、`proto_enum_high.java`（high p-code 歸屬回溯與反編譯器欄位解析）、`proto_coverage.java`（涵蓋率）、`proto_retype_locals.java`（依清單改區域變數型別）、`proto_rollcall.py`（產生試做紀錄 + 點名）。輸出在 `workspace/src_ghidra_refine/`。

### 1. 全集怎麼取

- **raw p-code 為全集、high p-code 為證據來源。** raw p-code 逐指令產生、與反編譯器無關，適合當全集；high p-code 提供型別解析與跨指令資料流，作為判斷者歸類時的證據。兩者以指令位址連接。
- **主鍵是「指令位址 + 讀/寫」，不是 p-code 操作序號。** Sleigh 對讀改寫指令（`AND byte ptr [EBX+5],1`）會重複產生 LOAD，筆數不穩定。
- **直接位址存取不是 LOAD/STORE。** `MOV EAX,[0x53a45]` 在 raw p-code 是 ram 空間 varnode，必須另外收；跳躍與呼叫目標（BRANCH/CBRANCH/CALL 的 input0）也是 ram varnode，要排除。
- **堆疊排除規則**：位址運算的葉節點含 ESP，或函式有 `MOV EBP,ESP`（42 個函式）時含 EBP，即為堆疊存取。其餘函式的 EBP 是一般暫存器（Watcom 常見）。經暫存器指向堆疊陣列的存取（`LEA reg,[ESP+x]` 後解參考）在指令層排不掉，要靠 high p-code 標為堆疊緩衝區。
- **筆數**（641 個遊戲函式 = 640 個 `fd2_` + `main`，46581 條指令）：非堆疊記憶體存取 6905 筆（經暫存器 2671、直接位址 4234）；立即數運算元 17489 筆；`LEA` 位址運算元的非堆疊常數 326 筆（見第 14 張）。整個 Ghidra 腳本執行時間：raw 約 2 秒、全部反編譯 + 分析約 13 秒。

### 2. runtime_char 歸屬與反編譯器欄位解析比例

- **歸屬的證據要用資料流回溯，候選根用不動點迭代找出。** 從每個 high p-code LOAD/STORE 的指標往回追到根全域的讀取，並累計常數位移（欄位 = 位移 mod 0x50）。只給 0x53A45 一個種子，迭代就找到另外兩個候選根：`data_fd2_dialog_current_speaker_char_ptr`（0x53C1B）與 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7，角色樣板陣列）。src/ 兩者都宣告成 `uint32`。迭代找到的是「值來自根」這個資料流事實；它是否真的指向 `runtime_char` 版面，要由判斷者依 asm 確認後才能當根使用。
- **回溯證據還要和反編譯器的欄位解析一起看。** 反編譯器會把「從全域重新載入的指標」化簡成先前寫入全域的值（例如 malloc 回傳值 `dst`），讓回溯斷掉；這種情況以「反編譯器有解析、回溯沒有」出現，需逐筆確認（本次 9 筆，都在 `fd2_load_chapter_battle_data`，確認正確）。
- **回溯與反編譯器欄位指出的 runtime_char 候選存取共 844 筆，全部落在全集內**，分布在 179 個函式。這是證據的量測，不是「屬於 runtime_char 的存取」的筆數：每一筆是否屬於 runtime_char 由判斷者依 asm 決定，全集中其他存取（例如經 `uint` 型別全域、經參數傳遞而回溯中斷者）也可能屬於 runtime_char。
- **反編譯器能解析出欄位的比例取決於區域變數型別，不是全域型別。** 全域本來就是 `runtime_char *`，但前人把接收它的區域變數標成 `uint`，欄位資訊全失。現況約 70%（560 筆 `runtime_char` 加上巢狀 `inventory_slot`）。殘餘 284 筆只對應 56 個根變數；把其中 50 個區域變數改成 `runtime_char *` 後升到 **838/844 = 99.3%**。剩下 6 筆的根都是 0x53BF7 這個 `uint` 全域，要等判斷者決定這個全域的型別後，反編譯器才能解析。
- **型別決策以「變數」為單位**：每個變數的型別由判斷者依該變數的 asm 證據決定，不能批次套用。試做中依清單改型別，有 4 個改錯並已改回：2 個其實是索引（`index * 0x50`），2 個指向結構中段（元素開頭 + 2i）。「被乘以步距」「帶非零偏移」這類事實可以由腳本列出，提醒判斷者特別注意，但不能用來代替逐一確認。
- **三類需要判斷者特別注意的情況**（試做點名時標 `needs_review`，共 83 筆；其餘各筆同樣要由判斷者逐筆決定，只是反編譯器已提供欄位證據）：
  - **隱藏欄位（21 筆）**：src/ 的 byte 區塊裡藏著 16 位元欄位，+0x32、+0x37（基礎 AP）、+0x39（基礎 DP）、+0x3E（基礎 DX）都以 word 存取，卻包在 `combat_aux_block[21]`、`ai_target_and_dx_block[3]` 中。腳本可以列出「在陣列欄位內、存取大小 ≠ 元素大小」這個事實；結構怎麼重新設計由判斷者決定。
  - **動態位移（53 筆）**：大多是合法的陣列索引（`inventory_slots[i]`、`spells_known_bitmap[i]`），但約 7 筆是「欄位選擇器」，也就是欄位位移由參數或索引決定，例如 `fd2_apply_item_stat_modifier_with_anim`、`fd2_cast_status_cure_spell` / `_inflict_spell`、`fd2_tally_chars_with_zero_at_field`。**這幾筆反編譯器解析出的欄位是錯的**，會指到 `sprite_state` 等不相干欄位；這是反編譯器的欄位解析只能當證據、不能當答案的實例。
  - **位移不明（9 筆）**：回溯斷掉、只有反編譯器解析的那 9 筆；讓腳本同時輸出反編譯器解析出的欄位位移，判斷者就有位移證據可看。
- **立即數**：以資料流把「與欄位值比較、遮罩、加減的常數」及「直接寫入欄位的常數」連到欄位，得到 496 筆連結，對應全集中 283 個立即數，可整理成 enum 候選供判斷者設計列舉時參考。例如 +0x05 flags（0x01/0x80/0x7F/0x81/0x85）、+0x06 team（0/1/2）、+0x07 portrait_id（0x1C、0x79…）、+0x20 job_id、+0x34 AI 模式（0..0xB）。全集其餘部分：堆疊調整 4257、`__CHK` 堆疊大小 553、位移量 1259、類似位址的值 445（正式版要改用 LE fixup 表精確判定），剩下 **10975 筆「其他數值」還沒有可規模化的歸類法**，另開票處理。

### 3. 紀錄格式、點名、涵蓋率

- **紀錄格式**：每個資料物件一個 TSV（`records/<object>.tsv`），欄位為 `key  class  target  evidence  note`。
  - `key`：`M:<指令位址>:<R|W>`（記憶體）或 `I:<指令位址>:<運算元索引>`（立即數）。
  - `class`：`struct_field` / `array_elem` / `field_selector` / `field_const` / `needs_review` 等。
  - `evidence`：判斷依據的 asm 位置與證據種類（反編譯器欄位解析、回溯位移等）。正式紀錄還要記下判斷者；腳本可以填入證據欄，`class` 與 `target` 只能由判斷者填。
- **點名腳本**（`proto_rollcall.py rollcall`）：從全集重建所有 key，報告已歸類、待確認、未歸類、重複、過時（紀錄的 key 已不在全集）的筆數；重複或過時就失敗。runtime_char 試做的紀錄由腳本依反編譯器解析與回溯位移產生，只用來驗證點名機制（記憶體 761 + 待確認 83 = 844、立即數 283，重複 0、過時 0），不算歸類結果；正式紀錄要由判斷者重新逐筆決定。
- **`find_code_gaps` 不能用**：FD2.LE 四個記憶體區塊都沒有可執行屬性，工具回傳 0 筆，等於沒掃。改用自寫的涵蓋率檢查：.object1 共 76825 條指令，不屬於任何函式的只有 2 條（CRT `__GETDS` 之後、AIL 對齊 NOP）；未定義位元組 101 個，只有 0x360FF 的 8 個位元組（`20 20 00 00 20 20 00 00`，資料樣式）夾在遊戲碼與 CRT 之間，其餘都在 CRT/AIL 區。
- **共用尾碼都在全集內**：遊戲函式跳出自身範圍的 285 處中，284 處落在其他遊戲函式內（13 處跳到函式入口，例如 `fd2_noop_stub_1452`、`fd2_composite_then_animate_projectiles`；271 處跳到函式中段，最多的是 `fd2_noop_stub_b43`、`fd2_walk_step_left`、`fd2_composite_battle_frame_zero`），1 處跳到 CRT `__delay`。共用尾碼只在宿主函式裡算一次，以指令位址為鍵就不會重複；但它的歸類是借用它的各函式共享的。

### 4. 欄位語意的 asm 證據（尚未定案）

下列存取來自回溯的候選清單，不保證包含所有存取 +0x3C／+0x4E 的指令（例如位移由參數決定的欄位選擇器、跨欄位的寬存取），所以裁決尚未定案，見文末「重做範圍」。

- **+0x3C**：候選清單中的 9 筆存取都與經驗值餘數（src/ 的 `exp_carry`）一致，沒有一筆符合 Ghidra 的「移動順序」（`bMovement_order`）：
  - `fd2_process_xp_and_level_up_for_char` 讀 +0x3C 加上待發經驗（0x53EC8），升級迴圈結束後把餘數寫回（0x1E309 / 0x1E517）。
  - `fd2_init_runtime_char_for_battle` 對我方寫 0、其餘寫 0xFF（0x10FD7 / 0x10FDD）；`fd2_init_runtime_char_from_base_growth` 與 `fd2_execute_class_promotion_with_dialog` 寫 0（轉職重置）。
  - `fd2_render_full_char_stat_panel` 以 2 位數顯示（EX 欄）。
  - `fd2_apply_use_effect_dispatch` 先存再還原：該處以 16 位元加法寫 +0x3B，會順帶碰到 +0x3C（0x20F25 / 0x20F57）。
- **+0x4E**：候選清單中的存取都與物理閃避一致（src/ 與 Ghidra 語意相同，只是名稱問題）：`fd2_recompute_runtime_char_total_stats` 以基礎 DX 加上裝備的閃避加成寫入（0x114FB）；`fd2_calculate_combat_hit_outcome` 與 `fd2_execute_attack_damage_calculation` 以攻擊方 +0x4C 對防守方 +0x4E 計算命中（0x2A007 / 0x1ED30）；速度術對 +0x4C 和 +0x4E 各加 15（0x22A4C）。src/ 的 `stat4_current` 名稱要在詞彙設計中改成描述性名稱。

### 對下游的影響

- 第 08 張（寫法慣例）要處理這些具體情況：拆解 byte 區塊裡的隱藏 16 位元欄位、欄位選擇器（以 offset 當參數）的表達方式、指標全域在 src/ 宣告成 `uint32`、以及欄位常數的 enum 候選。
- 立即數「其他數值」10975 筆的歸類法另開 prototype 票，第 08 張的常數種類清單依賴它。

### 5. 判斷者逐筆歸類的實測（重做第 1 項）

- **範圍**（與使用者決定）：8 個代表性函式，涵蓋一般欄位、欄位選擇器、跨欄位寬存取、+0x3C／+0x4E 的使用者與一般 runtime_char 迴圈：`fd2_tally_chars_with_zero_at_field`、`fd2_apply_item_stat_modifier_with_anim`、`fd2_recompute_runtime_char_total_stats`、`fd2_apply_use_effect_dispatch`、`fd2_render_full_char_stat_panel`、`fd2_process_xp_and_level_up_for_char`、`fd2_calculate_combat_hit_outcome`、`fd2_init_runtime_char_for_battle`，加上被其中一個函式落入的共用尾碼 `fd2_set_runtime_char_evade`（0x114FB）。範圍內每個函式的**全部**非堆疊存取與立即數都歸類，不只候選。
- **做法**：全集以 `proto_enum_raw.java` 重跑（641 函式、46581 條指令，與前次相同）；`proto_worklist.py` 列出每個函式的 key；判斷者（agent）逐行讀該函式的 asm 與 src/，必要時讀 callee 的 asm，逐筆寫下 `class`／`target`／`basis`（依據的 asm 位址）／`note`；`proto_put_records.py` 只把手寫列原樣轉成 TSV，並檢查 key 與工作清單完全相同。紀錄在 `workspace/src_ghidra_refine/judge/judge_<func>.tsv`，手寫原稿在 `judge/rows/`。
- **結果**：604 筆全部有決定與依據（記憶體 226：struct 欄位 142、全域 40、陣列元素 41、欄位選擇器 3；立即數 378：封閉事實清單內 104、具名常數候選 127、單純數值 57、旗標值 11、步距算式的一部分 26、欄位位移 18、編譯器慣用法 12、需要 callee 語意才能決定 23）。這些決定尚未經使用者檢查。
- **成本**：604 筆約 15 萬 token（約 250 token／筆；依函式 140–700 不等，callee 要讀得多的函式較高），單一 agent 約 10 分鐘。其中寫紀錄的輸出約 6 萬字元（約 1.5–2 萬 token），其餘是讀 asm、src/ 與 callee；讀 asm 本來就是逐函式 asm review 的工作，所以歸類相對於 asm review 的邊際成本約為總量的一成多。
- **外推**：全集 29307 筆（記憶體 6905、堆疊 4392、立即數 17489、`LEA` 位移 326、堆疊 `LEA` 位移 195）。以本次單價約 730 萬 token；封閉事實清單的筆數（本次占立即數 28%）可由腳本記錄，判斷者負擔相應減少。堆疊 key 的單價見 [全集加入堆疊存取 key 與框架位移證據](16-universe-stack-keys-and-frame-offsets.md) 第 4 節（單獨做約 360 token／筆，併入同一次 asm review 時主要只剩寫紀錄）。這是規模粗估，不同函式型態的單價差異很大。

**實測發現的問題**

- **原本的全集漏收 `LEA` 的位移**：`LEA` 不存取記憶體，位移又不算立即數，兩邊都不收（例如 0x1E45B 等 5 處把 runtime_char 欄位位址傳給 callee）。[全集補上 LEA 位移與其他漏收的指令常數](14-universe-lea-and-uncovered-constants.md) 新增了 `D:` key，並把本節 8 個函式補齊到 638 筆（新增 34 筆 `D:`）；欄位引用除了 `M:`／`D:`／`I:` 三種 key，還有區塊範圍引用（CRT `memmove`／`memset` 與字串指令，範圍內欄位只靠起點與長度被引用）與堆疊存取，細節見第 14 張；堆疊存取依 [堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md) 收進全集（`S:` key），由 [全集加入堆疊存取 key 與框架位移證據](16-universe-stack-keys-and-frame-offsets.md) 落實。
- **常數的種類常常要看 callee 才能決定。** 23 筆立即數是傳給 callee 的參數，callee 沒讀就無法判斷種類（例如 0x15F84 的第 5–7 個參數）；本次為了判斷 0x5E／0x69、0x17／0x1A、0x2A／0x77 總共讀了 9 個 callee，狀態面板一個函式的成本有三分之一花在 callee。由 callee 往 caller 的順序處理，可以讓 caller 判斷時直接引用已定案的參數意義。
- **函式邊界不等於程式碼歸屬。** `fd2_recompute_runtime_char_total_stats` 的最後一筆寫入（+0x4E，0x114FB）在 Ghidra 中屬於另一個函式 `fd2_set_runtime_char_evade`，而 `fd2_recalculate_combat_stats` 以 `JMP 0x114FB` 也落入同一段；判斷者必須同時看兩條進入路徑。另有共用的結尾（0x10B46、0x1317D）釋放各函式自己的堆疊框。以指令位址為鍵不會重複計數，但判斷者的閱讀單位必須跨出 Ghidra 的函式範圍。
- **0x53BF7 指向 runtime_char 版面的陣列**：共用尾碼 0x114FB 對兩條路徑的 EDI 做同樣的欄位存取，一條來自 0x53BF7、一條來自 0x53A45，兩邊的堆疊框與欄位用法完全相同。
- **src/ 的參數名稱有誤的實例**：`fd2_render_decimal_number_to_buffer` 的第 4 個參數在 src/ 叫 `x`，asm（0x1885E–0x18879）顯示它是數字 sprite 的基底編號。

### 試做對 Ghidra 的變更（已還原）

試做時曾依清單把 45 個函式中共 50 個區域變數由 `uint` / `int` 改成 `runtime_char *`（清單依據是 src/ 的對應變數宣告為 `runtime_char *`），上面 99.3% 的量測就是在這個狀態下取得的。使用者已把 Ghidra 還原到本研究開始前的狀態；試做型別清單中的 52 個變數已逐一確認，現在都是原本的型別（`uint` 50 個、`int` 2 個），沒有任何一個是 `runtime_char *`。src/ 沒有改動。

### 6. 位址來源規則：以指令事實記錄存取位址從哪裡來

- **做法**：`proto_addr_source.java` 對每個遊戲函式沿指令層控制流（raw p-code，不用反編譯器）做抽象解譯，把每個一般暫存器表示成「各來源項 × 係數 + 常數」。來源項有四種：直接讀出的 4 byte 全域值 G、帶 LE fixup 的靜態位址常數、不透明值（任何沒有模型化的運算結果，以定義位置識別，可當索引）、路徑會合時常數不同所產生的歸納項。模型化的指令只有 `MOV LEA ADD SUB INC DEC SHL IMUL XOR`（運算經 p-code 精確計算，常數運算會摺疊）；其他指令寫入的暫存器、部分暫存器寫入、經暫存器讀記憶體、`POP` 都產生新的不透明值；`CALL` 之後全部暫存器視為新的不透明值；從函式外進入的位置（共用尾碼、資料參照）全部暫存器視為未知。`proto_addr_source_report.py` 把結果對上全集並套用規則；執行約 3 秒。
- **規則的最終定義**：
  - 直接位址條款：位址直接寫在指令裡的存取，若位址上有標籤、存取的範圍內沒有其他符號、位址不在起點不同的已定義資料項目中段，記成該標籤。
  - 經暫存器條款：位址形式為「G + 索引 × S + c」，只有一個 G 且係數為 1、沒有靜態常數或堆疊來源、至多一個索引項且 S > 0、0 ≤ c < S（沒有索引時 c ≥ 0）；不透明索引必須 S > 1，因為 S = 1 時無法從指令事實分辨 G 與索引哪個是指標（實例：0x2F20B `[EAX+EBP]` 的 EAX 是 `data_fd2_ui_menu_saved_cursor_idx` 讀出的索引、EBP 才是指標）；歸納項是常數步進，允許 S = 1。
  - `D:` key 一律不適用：`LEA` 的結果不一定是位址（實例：0x111A8 `LEA EAX,[EDX+1]` 的 EDX 是計數）；被解參考時它的常數已併入該 `M:` key 的形式（0x10D79 的 +0x83 與 0x10D7F 的 +0x84 合成 c）。
- **涵蓋率**（全集非堆疊 `M:` 6905 筆、`D:` 326 筆）：

  | 種類 | 筆數 | 適用 | 主要的不適用原因 |
  |---|---|---|---|
  | 直接位址 | 4234 | 4156 | 範圍內有其他符號 13、在資料項目中段 65 |
  | 經暫存器 | 2671 | 467（17%） | 沒有 G 1099（多半是經過 `CALL`）、路徑會合衝突 636、靜態常數基底 205、源自堆疊 116、多個基底 70、多個索引 29、不透明索引 S = 1 24、c 超出範圍 21、G 係數不為 1 4 |
  | `LEA` 位移 | 326 | 0 | 一律不適用 |

  量測用的變體假設 `CALL` 保留 ESI／EDI／EBP（三種呼叫慣例共同的被呼叫端保存暫存器），經暫存器的適用也只升到 616 筆。適用的 467 筆基底集中在 20 個 G，其中 `data_fd2_battle_runtime_char_array_ptr` 占 314 筆，步距 0x50 的有 283 筆。
- **與判斷者紀錄逐筆比對**：判斷範圍的 `M:`／`D:` 共 260 筆，規則適用 24 筆、直接位址 40 筆。這 64 筆逐筆讀 asm 確認基底全域、步距、位移，與判斷者的決定零不一致；判斷者紀錄只寫「runtime_char」的列，基底都是 asm 中讀 0x53A45（`fd2_recompute_runtime_char_total_stats` 為 0x53BF7）再加索引 × 0x50。
- **執行期對照**：`proto_addr_source_emu.java` 在原版第 1 章戰場快照上以 Ghidra 模擬器執行判斷範圍的 8 個函式共 740 組參數（命中判定 21 × 21 組全部角色配對，其餘函式各跑全部 21 個角色），記錄每次非堆疊存取的實際位址；`proto_addr_source_emu_check.py` 檢查規則適用的 key「實際位址 − 存取當下 G 的值 − c」是 S 的整數倍，直接位址的 key 等於靜態位址搬到執行時物件後的位址。經驗值、使用效果、初始化、物品增減 4 個函式在 CRT 的 DOS 呼叫處停止（Ghidra 不模擬軟體中斷），只檢查停止前執行到的存取。實際執行到 35 個函式，規則適用 key 41 個（16737 次存取）、直接位址 key 142 個（129342 次存取），零違反。
- **會讓規則出錯的情況，實際發生的狀況**：
  - 資料項目邊界不正確：會發生。932 筆直接存取讀寫 2 或 4 byte，Ghidra 卻只把那個位址定義成 1 byte 的 `undefined`（指標全域多半如此）；13 個 key（15 筆存取）的範圍跨到另一個符號：0x53A8D 的 word 寫入蓋到 +1 的 `data_fd2_input_key_input_mode`、0x51A93 的 dword 蓋到 +3 的標籤、0x53A04 以 dword 讀 byte 全域而蓋到 `data_align_53a05`、0x5204A 的 dword 蓋到 `data_orphan_5204d_v_byte_1b_final_unreachable_unknown`、0x539F0 的 word 蓋到 +1 的標籤；65 個 key 落在陣列項目中段而該處另有標籤（例如 `data_fd2_dialog_frame_layer_save_buffer_ptrs` 的 `pointer[5]` 內有 `dialog_frame_layer_extra_a`、`dialog_open_anim_state`）。直接位址條款的三個條件就是為此而設，這些都交給判斷者。
  - 常數位移併入基底而指到相鄰符號：只可能出現在以靜態位址常數為基底的形式，規則不涵蓋這類（全部交給判斷者）；出現的 187 個不同常數都落在 `data_fd2_` 標籤上，但標籤是否就是被存取的物件要由判斷者確認。
  - 同一全域在不同時期指向不同用途的緩衝區：規則只記「位址來自 G 的值」，這個事實不受影響；影響的是判斷者從 G 的型別推欄位，而這只當證據。規則用到的 G 中有多處寫入的例如 0x53A5D（11 個函式寫入）、0x53A65 與 0x53A85（各 6 個）、0x54147（5 個），是否指向不同用途的緩衝區由判斷者看 asm 決定。
  - 共用尾碼與跳出函式範圍的路徑：89 個函式共 120 個從函式外進入的位置，進入時暫存器全部視為未知，所以這類路徑上的存取一律不適用（例如 0x114FB 的兩條進入路徑），不會產生錯誤事實。
- **使用者的決定**：直接位址條款加入封閉事實清單（[終點與基本原則](01-destination-and-principles.md) 已更新），符合三個條件的 4156 筆由腳本記錄，依試做單價約省下 100 萬 token。經暫存器條款不加入；「判斷者決定 G 的型別後以算式推出各筆存取的欄位」不符合原則，位址來源與算式結果只顯示在工作清單上當證據。

### 7. 點名腳本

- **紀錄格式**：每個函式一個 `judge_<func>.tsv`，欄位為 `key class target basis judge note range`。`basis` 是逗號分隔的指令位址或「位址-位址」範圍；`judge` 寫判斷者，`script` 只能出現在封閉事實類別；`range` 表達區塊範圍引用，寫在起點那筆，格式為 `len=<key>[*<單位 byte 數>]`（長度是那個 key 的值）或 `len=0x<n>`。
- **類別清單是封閉的**：決定 15 種（`struct_field array_elem field_selector global local_var stack_param local_array_elem spill named_const plain_value flag_value field_offset stride_part compiler_idiom block_range`）、待決 2 種（`needs_callee needs_review`）、封閉事實 4 種（`fact_fixup fact_stack_adj fact_chk_stack fact_ret_n`，直接位址類別待第 08 張定名後加入）。要新增類別就得改腳本。
- **檢查項目**（`proto_rollcall.py`，任何一項失敗即回傳失敗並逐筆列出）：key 在全集內且全部檔案中只出現一次；類別在清單內；`target`／`judge`／`basis` 不為空；`basis` 每個位址都是指令起點（`proto_instr_addrs.java` 匯出的 76825 條指令）且範圍遞增；立即數的封閉事實雙向一致（依 `imm/imm_uses.tsv` 的 fixup 與堆疊調整／`__CHK` 事實及 `RET` 助記符）；非事實類別不得由 `script` 判斷；區塊範圍的長度 key 在全集內、已記錄、不是待決、與起點在同一函式；有任何紀錄的函式，它的每個全集 key 都要有紀錄。報告依 key 種類列出全集／已決定／待決／事實／未記錄的筆數與每個區塊範圍算出的長度。
- **以判斷者實際寫出的紀錄測試**：884 筆、11 個函式全部通過。測試資料是第 5 節的 877 筆，加上兩組補充：一是把 3 筆 `memset`／`memmove` 引用補上 `range`（長度分別是 6、4、4 byte）；二是另外逐筆歸類兩個函式，補足判斷範圍沒有的情況，即 `fd2_save_block_loop` 的 4 個 key（`REP MOVSB`，長度來自全域 `data_fd2_graphics_rle_blit_cur_width` 的 `M:` key，屬於動態長度）與 `fd2_get_char_base_entry` 的 3 個 key（含一筆 fixup 立即數）。`proto_rollcall_test.py` 再對同一份紀錄逐一注入 19 種錯誤（空依據、依據不是指令起點、依據不是位址、範圍遞減、空對象、空判斷者、未知類別、`script` 判斷一般決定、過時 key、重複 key、函式缺 key、封閉事實記成一般決定、fixup 記成一般決定、沒有事實卻用事實類別、事實類別用在記憶體 key、區塊範圍格式錯、長度 key 不在全集、長度 key 待決、長度 key 在別的函式），每一種都被擋下，且沒有誤報其他錯誤。整個遊戲程式碼沒有帶 n 的 `RET`，所以 `fact_ret_n` 不會出現。

## Answer

可行，且已定出推廣到全部資料物件時的做法：

- 全集可以從指令層機械列舉，並涵蓋全部遊戲程式碼。`find_code_gaps` 對本程式無效，要改用自寫的涵蓋率檢查。
- 判斷者逐筆歸類的成本約 250 token／筆，由 callee 往 caller 處理可以降低成本（第 5 節）。
- 位址直接寫在指令裡的存取，在三個條件下屬於封閉事實，共 4156 筆，由腳本記錄。經暫存器的位址來源（只涵蓋 17%）與「由 G 的型別推欄位」都只當證據（第 6 節）。
- 點名腳本已能以判斷者實際寫出的紀錄，檢查每筆的決定、依據的指令位址、封閉事實的雙向一致與區塊範圍引用（第 7 節）。
- 紀錄格式與事實類別名稱交給 [全域詞彙的寫法慣例與 header 組織](08-vocabulary-conventions.md) 定案。+0x3C／+0x4E 的裁決在 [runtime_char +0x3C／+0x4E 欄位語意裁決](17-runtime-char-field-verdict.md)。

## Comments

- 重新開啟：原結論把回溯與反編譯器指出的 844 筆當成 `runtime_char` 的存取，並在這份候選清單上做欄位語意裁決，判斷者逐筆歸類也沒有實際做過；已刪除「可行」與裁決的結論，其餘試做結果保留。
