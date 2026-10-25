# runtime_char 完整列舉與逐筆歸類試做

Type: prototype
Status: resolved
Blocked by: (none)

## Question

「指令層完整列舉 + 逐筆歸類 + 機械點名」能不能實際做到？只拿 `runtime_char` 一個型別跑完整流程，回答：

- 怎麼從 Ghidra 取出全部 `fd2_` 函式中存取非堆疊記憶體的 p-code `LOAD` / `STORE` 全集（`run_script_inline` 走 raw p-code 或 high p-code？堆疊存取如何排除？），以及立即數運算元全集；全集筆數多少。
- 其中哪些屬於 `runtime_char`（基底來自 `data_fd2_battle_runtime_char_array_ptr` 等）？把 struct 型別套到相關全域與參數後，Ghidra 能自動判定欄位的比例多少？殘餘要人工歸類的有多少、每筆成本多高？
- 歸類紀錄用什麼格式存（以指令位址為主鍵？）、點名腳本怎麼寫；`find_code_gaps` 能否確認全集涵蓋全部遊戲程式碼（含 8 個共用尾碼片段）。
- `runtime_char` 欄位語意衝突（+0x3C、+0x4E 等）以 asm 證據裁決的結果。

產出可供使用者檢視的試做結果與量測數字，作為推廣到全部資料物件的依據。

## Answer

**可行。** 「指令層完整列舉 + 逐筆歸類 + 機械點名」在 `runtime_char` 上完整跑通：全集可機械產生且涵蓋全部遊戲程式碼；型別正確後，反編譯器能把 99% 的存取顯示成具名欄位，供判斷者逐筆歸類時當證據；需要特別注意的情況有明確的類別與成因；點名腳本能確認每筆都有紀錄。依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），反編譯器解析出的欄位只是證據，每筆的歸類仍由判斷者依 asm 決定。

試做腳本（一次性，`proto_` 開頭）：`tools/src_ghidra_refine/proto_enum_raw.java`（指令層全集）、`proto_enum_high.java`（high p-code 歸屬回溯與反編譯器欄位解析）、`proto_coverage.java`（涵蓋率）、`proto_retype_locals.java`（依清單改區域變數型別）、`proto_rollcall.py`（產生試做紀錄 + 點名）。輸出在 `workspace/src_ghidra_refine/`。

### 1. 全集怎麼取

- **raw p-code 為全集、high p-code 為證據來源。** raw p-code 逐指令產生、與反編譯器無關，適合當全集；high p-code 提供型別解析與跨指令資料流，作為判斷者歸類時的證據。兩者以指令位址連接。
- **主鍵是「指令位址 + 讀/寫」，不是 p-code 操作序號。** Sleigh 對讀改寫指令（`AND byte ptr [EBX+5],1`）會重複產生 LOAD，筆數不穩定。
- **直接位址存取不是 LOAD/STORE。** `MOV EAX,[0x53a45]` 在 raw p-code 是 ram 空間 varnode，必須另外收；跳躍與呼叫目標（BRANCH/CBRANCH/CALL 的 input0）也是 ram varnode，要排除。
- **堆疊排除規則**：位址運算的葉節點含 ESP，或函式有 `MOV EBP,ESP`（42 個函式）時含 EBP，即為堆疊存取。其餘函式的 EBP 是一般暫存器（Watcom 常見）。經暫存器指向堆疊陣列的存取（`LEA reg,[ESP+x]` 後解參考）在指令層排不掉，要靠 high p-code 標為堆疊緩衝區。
- **筆數**（641 個遊戲函式 = 640 個 `fd2_` + `main`，46581 條指令）：非堆疊記憶體存取 6905 筆（經暫存器 2671、直接位址 4234）；立即數運算元 17489 筆。整個 Ghidra 腳本執行時間：raw 約 2 秒、全部反編譯 + 分析約 13 秒。

### 2. runtime_char 歸屬與反編譯器欄位解析比例

- **歸屬的證據要用資料流回溯，候選根用不動點迭代找出。** 從每個 high p-code LOAD/STORE 的指標往回追到根全域的讀取，並累計常數位移（欄位 = 位移 mod 0x50）。只給 0x53A45 一個種子，迭代就找到另外兩個候選根：`data_fd2_dialog_current_speaker_char_ptr`（0x53C1B）與 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7，角色樣板陣列）。src/ 兩者都宣告成 `uint32`。迭代找到的是「值來自根」這個資料流事實；它是否真的指向 `runtime_char` 版面，要由判斷者依 asm 確認後才能當根使用。
- **回溯證據還要和反編譯器的欄位解析一起看。** 反編譯器會把「從全域重新載入的指標」化簡成先前寫入全域的值（例如 malloc 回傳值 `dst`），讓回溯斷掉；這種情況以「反編譯器有解析、回溯沒有」出現，需逐筆確認（本次 9 筆，都在 `fd2_load_chapter_battle_data`，確認正確）。
- **runtime_char 存取共 844 筆，全部落在全集內**，分布在 179 個函式。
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

### 4. 欄位語意裁決（組語證據，完整列舉全部存取後裁決）

- **+0x3C = 經驗值餘數（src/ 的 `exp_carry` 正確，Ghidra 的 `bMovement_order` 錯）。** 全部 9 筆存取都與經驗值一致，沒有任何一筆符合「移動順序」：
  - `fd2_process_xp_and_level_up_for_char` 讀 +0x3C 加上待發經驗（0x53EC8），升級迴圈結束後把餘數寫回（0x1E309 / 0x1E517）。
  - `fd2_init_runtime_char_for_battle` 對我方寫 0、其餘寫 0xFF（0x10FD7 / 0x10FDD）；`fd2_init_runtime_char_from_base_growth` 與 `fd2_execute_class_promotion_with_dialog` 寫 0（轉職重置）。
  - `fd2_render_full_char_stat_panel` 以 2 位數顯示（EX 欄）。
  - `fd2_apply_use_effect_dispatch` 先存再還原：該處以 16 位元加法寫 +0x3B，會順帶碰到 +0x3C（0x20F25 / 0x20F57）。
- **+0x4E = 物理閃避（兩邊語意一致，只是名稱問題）。** `fd2_recompute_runtime_char_total_stats` 以基礎 DX 加上裝備的閃避加成寫入（0x114FB）；`fd2_calculate_combat_hit_outcome` 與 `fd2_execute_attack_damage_calculation` 以攻擊方 +0x4C 對防守方 +0x4E 計算命中（0x2A007 / 0x1ED30）；速度術對 +0x4C 和 +0x4E 各加 15（0x22A4C）。src/ 的 `stat4_current` 名稱要在詞彙設計中改成描述性名稱。

### 對下游的影響

- 第 08 張（寫法慣例）要處理這些具體情況：拆解 byte 區塊裡的隱藏 16 位元欄位、欄位選擇器（以 offset 當參數）的表達方式、指標全域在 src/ 宣告成 `uint32`、以及欄位常數的 enum 候選。
- 立即數「其他數值」10975 筆的歸類法另開 prototype 票，第 08 張的常數種類清單依賴它。

### 試做留下的 Ghidra 變更（已存檔）

45 個函式中共 50 個區域變數由 `uint` / `int` 改成 `runtime_char *`；這些函式在 src/ 的對應變數本來就是 `runtime_char *`。這些型別是依清單改的，沒有逐一以 asm 確認，逐函式處理時要由判斷者逐一確認。改錯的 4 個已改回原型別。檢查結果：無 error bookmark，呼叫慣例都維持 `__cdecl`。src/ 沒有改動。
