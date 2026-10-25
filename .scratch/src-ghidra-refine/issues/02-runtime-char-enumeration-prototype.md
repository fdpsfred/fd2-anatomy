# runtime_char 完整列舉與逐筆歸類試做

Type: prototype
Status: open
Blocked by: (none)

## Question

「指令層完整列舉 + 判斷者逐筆歸類 + 機械點名」能不能實際做到？只拿 `runtime_char` 一個型別跑完整流程，回答：

- 怎麼從 Ghidra 取出全部 `fd2_` 函式中存取非堆疊記憶體的 p-code `LOAD` / `STORE` 全集（`run_script_inline` 走 raw p-code 或 high p-code？堆疊存取如何排除？），以及立即數運算元全集；全集筆數多少。
- 腳本能為判斷者提供哪些證據（哪些存取的指標可能來自 `runtime_char` 根、反編譯器顯示的欄位、位移與大小）？依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），每一筆的歸屬與欄位都由判斷者依 asm 決定，所以要回答的是：判斷者實際逐筆歸類的做法、每筆成本，以及這些證據能省下多少閱讀成本。
- 歸類紀錄用什麼格式存（以指令位址為主鍵？證據欄與決定欄怎麼分開）、點名腳本怎麼寫（如何確認決定欄是判斷者填的）；`find_code_gaps` 能否確認全集涵蓋全部遊戲程式碼（含 8 個共用尾碼片段）。

產出可供使用者檢視的試做結果與量測數字，作為推廣到全部資料物件的依據。

## 已確認的事實（重做時沿用）

以下只包含列舉、指令層事實與量測，不含任何歸類結論。試做腳本（一次性，`proto_` 開頭）在 `tools/src_ghidra_refine/`，輸出在 `workspace/src_ghidra_refine/`。

### 全集怎麼取

- **raw p-code 為全集、high p-code 為證據來源。** raw p-code 逐指令產生、與反編譯器無關，適合當全集；high p-code 提供型別解析與跨指令資料流，只當判斷者的證據。兩者以指令位址連接。
- **主鍵是「指令位址 + 讀/寫」，不是 p-code 操作序號。** Sleigh 對讀改寫指令（`AND byte ptr [EBX+5],1`）會重複產生 LOAD，筆數不穩定。
- **直接位址存取不是 LOAD/STORE。** `MOV EAX,[0x53a45]` 在 raw p-code 是 ram 空間 varnode，必須另外收；跳躍與呼叫目標（BRANCH/CBRANCH/CALL 的 input0）也是 ram varnode，要排除。
- **堆疊排除規則**：位址運算的葉節點含 ESP，或函式有 `MOV EBP,ESP`（42 個函式）時含 EBP，即為堆疊存取。其餘函式的 EBP 是一般暫存器（Watcom 常見）。經暫存器指向堆疊陣列的存取（`LEA reg,[ESP+x]` 後解參考）在指令層排不掉，留在全集內，由判斷者歸類。
- **筆數**（641 個遊戲函式 = 640 個 `fd2_` + `main`，46581 條指令）：非堆疊記憶體存取 6905 筆（經暫存器 2671、直接位址 4234）；立即數運算元 17489 筆（頂層切分以 [立即數全集歸類試做](12-immediate-classification-prototype.md) 為準）。Ghidra 腳本執行時間：raw 約 2 秒、全部反編譯加分析約 13 秒。

### 涵蓋率

- **`find_code_gaps` 不能用**：FD2.LE 四個記憶體區塊都沒有可執行屬性，工具回傳 0 筆，等於沒掃。改用自寫的涵蓋率檢查（`proto_coverage.java`）：.object1 共 76825 條指令，不屬於任何函式的只有 2 條（CRT `__GETDS` 之後、AIL 對齊 NOP）；未定義位元組 101 個，只有 0x360FF 的 8 個位元組（`20 20 00 00 20 20 00 00`）夾在遊戲碼與 CRT 之間，其餘都在 CRT/AIL 區。
- **共用尾碼都在全集內**：遊戲函式跳出自身範圍的 285 處中，284 處落在其他遊戲函式內（13 處跳到函式入口，271 處跳到函式中段），1 處跳到 CRT `__delay`。共用尾碼只在宿主函式裡算一次，以指令位址為鍵就不會重複；它的每一筆仍要由判斷者考慮所有借用它的函式後決定。

### 證據來源的性質

- **資料流回溯**：從每個 high p-code LOAD/STORE 的指標往回追到根全域的讀取，並累計常數位移。以 0x53A45 為種子做不動點迭代，會再找到 `data_fd2_dialog_current_speaker_char_ptr`（0x53C1B）與 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7）兩個「值來自根」的全域。這只是資料流事實；它們是否指向 `runtime_char` 版面，要由判斷者依 asm 決定。src/ 兩者都宣告成 `uint32`。
- **回溯會被反編譯器的化簡打斷**：反編譯器會把「從全域重新載入的指標」化簡成先前寫入全域的值（例如 malloc 回傳值），回溯因此斷掉；這種筆在證據上表現為「反編譯器有欄位、回溯沒有位移」。
- **回溯與反編譯器欄位指出的候選筆數**：844 筆，分布在 179 個函式。這是證據的量測，不是「屬於 `runtime_char` 的存取」的筆數；全集中其他存取是否也屬於 `runtime_char`，同樣要由判斷者決定。
- **反編譯器顯示欄位的比例取決於區域變數的型別**：現況約 70% 的候選筆有欄位顯示；試做依清單把 50 個區域變數改成 `runtime_char *` 後升到 838/844。這是反編譯器顯示的量測；那 50 個型別沒有經過判斷者確認（見下方「試做留下的 Ghidra 變更」），而且依清單改型別時有 4 個改錯（2 個其實是索引 `index * 0x50`，2 個指向結構中段），所以這個比例只說明「型別正確時反編譯器能顯示多少欄位證據」。
- **反編譯器的欄位在欄位選擇器處是錯的（已以 asm 確認一例）**：`fd2_tally_chars_with_zero_at_field` 在 0x15DE0 以 `MOVZX EAX,byte ptr [ESI+EAX]` 讀取，ESI 是第 3 個參數（欄位位移），反編譯器卻顯示成 `pSprite_state[field_offset - 2]`。另外幾個位移由參數或索引決定的函式（`fd2_apply_item_stat_modifier_with_anim`、`fd2_cast_status_cure_spell` / `_inflict_spell`）是試做時列出的候選，尚未逐一以 asm 確認。
- **腳本可以列出、但不能下結論的事實**（試做中的筆數）：存取大小與 src/ 宣告的元素大小不同的 21 筆（位移 +0x32、+0x37、+0x39、+0x3E 以 word 存取，src/ 宣告在 byte 陣列 `combat_aux_block[21]`、`ai_target_and_dx_block[3]` 內）；位移不是常數的 53 筆；回溯斷掉、只有反編譯器欄位的 9 筆。這些欄位實際是什麼、結構怎麼重新設計，由判斷者決定。
- **與欄位相連的立即數**：資料流把「與欄位值比較、遮罩、加減的常數」及「直接寫入欄位的常數」連到候選欄位，共 496 筆連結、對應 283 個立即數。這只是證據，常數種類與列舉設計由判斷者決定。

### 已知的欄位語意證據（尚未定案）

src/ 與 Ghidra 對 +0x3C、+0x4E 的名稱衝突，試做讀過候選清單中下列存取的 asm。候選清單來自資料流回溯，不保證包含所有存取 +0x3C／+0x4E 的指令（例如位移由參數決定的欄位選擇器、跨欄位的寬存取），所以裁決要等判斷者把 `runtime_char` 的全部存取歸類完成後才能定案，屬於詞彙設計階段的工作。

- +0x3C：`fd2_process_xp_and_level_up_for_char` 讀 +0x3C 加上待發經驗（0x53EC8），升級迴圈後寫回（0x1E309 / 0x1E517）；`fd2_init_runtime_char_for_battle` 對我方寫 0、其餘寫 0xFF（0x10FD7 / 0x10FDD）；`fd2_init_runtime_char_from_base_growth` 與 `fd2_execute_class_promotion_with_dialog` 寫 0；`fd2_render_full_char_stat_panel` 以 2 位數顯示；`fd2_apply_use_effect_dispatch` 以 16 位元存取 +0x3B 時連帶碰到 +0x3C（0x20F25 / 0x20F57）。這些都與 src/ 的 `exp_carry`（經驗值餘數）相符。
- +0x4E：`fd2_recompute_runtime_char_total_stats` 寫入（0x114FB）；`fd2_calculate_combat_hit_outcome` 與 `fd2_execute_attack_damage_calculation` 以攻擊方 +0x4C 對防守方 +0x4E 計算命中（0x2A007 / 0x1ED30）；速度術對 +0x4C 和 +0x4E 各加 15（0x22A4C）。

### 試做留下的 Ghidra 變更（已存檔，未經判斷者確認）

45 個函式中共 50 個區域變數由 `uint` / `int` 改成 `runtime_char *`，是依「src/ 對應變數是 `runtime_char *`」的清單批次改的，違反「語意判斷不交給機械」。這 50 個型別都要由判斷者逐一依 asm 決定（保留、改回或改成其他型別），見下方重做範圍。改錯的 4 個已改回原型別。當時的檢查結果：無 error bookmark，呼叫慣例都維持 `__cdecl`。src/ 沒有改動。

## 重做範圍

1. **判斷者逐筆歸類的實際做法與成本**：判斷者對一個範圍內的每一筆存取，依該筆的 asm 決定是否屬於 `runtime_char`、屬於哪個欄位或陣列元素，並記下依據的 asm 位置；量測每筆實際花費的成本，以及上述證據（候選根、反編譯器欄位、位移與大小）在多少筆上真的省下閱讀。範圍怎麼選（例如完整處理若干個函式的全部存取）在重做時與使用者決定。
2. **紀錄格式**：證據欄（腳本填）與決定欄（判斷者填：歸類、目標、依據的 asm 位置、判斷者）分開，與 [全域詞彙的寫法慣例與 header 組織](08-vocabulary-conventions.md) 的紀錄格式問題一致。
3. **點名腳本**：`proto_rollcall.py gen` 目前由腳本依反編譯器與回溯填 `class` / `target`，要改成只產生證據欄；點名改為檢查每筆決定欄都有判斷者的決定與 asm 依據，並以判斷者實際寫出的紀錄測試（未歸類的筆要被正確報成未歸類）。
4. **Ghidra 中的 50 個區域變數型別**：判斷者逐一依 asm 決定，逐項印 n/N；改完檢查 error bookmark 與呼叫慣例並存檔。`proto_retype_locals.java`（依清單批次改型別）刪除。
5. **+0x3C、+0x4E 的裁決**：不在本票定案，移到詞彙設計階段，在 `runtime_char` 全部存取歸類完成後依 asm 裁決。

## Comments

- 重新開啟：原結論把「回溯 + 反編譯器指出的 844 筆」當成 `runtime_char` 的存取、以腳本產生的紀錄驗證點名、依清單批次改 Ghidra 型別，並在候選清單上宣稱「完整列舉後裁決」，都沒有經過判斷者逐筆決定；判斷者逐筆歸類的成本也沒有量測。已刪除這些結論，保留列舉與量測的事實。
