# 全集加入堆疊存取 key 與框架位移證據

Type: task
Status: resolved
Blocked by: (none)

## Question

[堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md) 決定把堆疊存取全部收進全集。落實前要先驗證可行，只做試做規模，不做全集的正式歸類：

1. **修改列舉腳本並重跑全集。** `tools/src_ghidra_refine/proto_enum_raw.java` 輸出堆疊記憶體運算元的 key `S:<指令位址>:<R|W>`，並把取堆疊位址的 `LEA` 輸出成 `D:` key、標為堆疊。只收指令的顯式記憶體運算元，`PUSH` / `POP` / `CALL` 本身隱含的堆疊讀寫不收；區分的規則要用指令層事實，不比對助記符。重跑後與運算元普查（`proto_operand_survey.java`）逐筆對照：堆疊記憶體運算元預期 3975 筆、堆疊 `LEA` 195 筆，不一致要說明原因。其餘各列要與修改前逐 byte 相同。
2. **框架位移證據與驗證。** 同一個區域變數在 `PUSH` 前後的 `[ESP+x]` 位移不同，腳本要為每筆 `S:` 與堆疊 `D:` 附上正規化的框架位移，來源是 Ghidra 的堆疊框架分析。Ghidra 對 Watcom 程式的框架分析是否正確尚未驗證，所以要另寫一個獨立推算：依指令事實逐條追蹤 ESP 相對函式入口的位移（`PUSH` / `POP`、`SUB` / `ADD ESP,imm`、`CALL` 後由 callee 的 `RET n` 決定的清除量、caller 自行清除的情況），再與 Ghidra 的值**逐筆**比對，涵蓋全部 410 個帶堆疊存取的函式，不抽驗。不一致或任一邊算不出來的，逐筆列出並說明原因。至少要涵蓋這幾種情況：有 `MOV EBP,ESP` 的函式、呼叫 `__CHK` 的函式、共用尾碼與共用結尾（0x114FB、0x10B46、0x1317D）、跳出函式範圍的路徑、有 224 個函式沒有 `SUB ESP`。
3. **點名與工作清單。** `proto_worklist.py`、`proto_rollcall.py` 要認得 `S:` key 與堆疊 `D:` key。
4. **補齊第 02 張 8 個函式。** 對 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節的 8 個函式（加上共用尾碼 `fd2_set_runtime_char_evade`），判斷者逐筆歸類新增的 `S:` key（依運算元普查約 219 筆）與堆疊 `D:` key，追加到 `workspace/src_ghidra_refine/judge/judge_<func>.tsv`。確認紀錄格式能表達「屬於哪個區域變數」與「屬於哪個堆疊實體的哪個欄位或元素」，並量測成本，更新第 02 張全集歸類成本的外推。

依「語意判斷不交給機械」：框架位移只是事實證據；區域變數的劃分、名稱、型別，以及一段堆疊空間是不是某個結構的實體，都由判斷者逐筆決定。

## Answer

**可行。** 堆疊 key 以指令層事實精確產生，與運算元普查逐筆一致；框架位移以獨立推算為準，因為 Ghidra 存下的 stack reference 不完整、對帶索引的運算元是錯的，而獨立推算在 Ghidra 有值的每一處都與它的 ESP 深度相同；第 02 張 8 個函式的 239 筆 `S:` 已逐筆歸類，紀錄格式能表達區域變數、參數與堆疊實體的元素。

試做腳本（一次性）：`tools/src_ghidra_refine/proto_enum_raw.java`（新增 `SLOAD`／`SSTORE` 列與 `frame_ghidra.tsv`）、`proto_stack_keys_check.py`、`proto_frame_indep.java`、`proto_fixup_target_purge.java`、`proto_frame_compare.py`；`proto_worklist.py`、`proto_rollcall.py` 認得新 key。輸出在 `workspace/src_ghidra_refine/`。Ghidra 端只讀不改。

### 1. `S:` key 與重跑的全集

- **規則**：運算元 i 的位址是它自己的位址 p-code（`Instruction.getPcode(i)`）的輸出，沒有位址 p-code 時就是那個暫存器本身（`[ESP]`）。指令裡的 `LOAD`／`STORE` 若以這個 varnode 為指標、且這個 varnode 在指令內沒有被其他 op 改寫過，就屬於運算元 i；`PUSH`／`POP`／`CALL`／`RET` 隱含的存取用的是指令自己更新過的 ESP，或根本不對應任何運算元，所以自然排除。堆疊判定沿用原規則（含 ESP，或有 `MOV EBP,ESP` 的函式中含 EBP）。不比對助記符。
- **結果**：`S:` key 4392 筆（讀 3364、寫 1028），落在 4221 個運算元、406 個函式；堆疊 `D:` key 195 筆。有常數位移的堆疊運算元正好 3975 個、堆疊 `LEA` 195 個，與普查的缺口集合逐筆相同。差異的來源只有兩種：沒有位移的 `[ESP]` 運算元 246 個（普查只數帶常數者），以及讀改寫指令一個運算元產生讀、寫兩個 key（171 個）。帶堆疊存取的函式：有 `S:` key 的 406 個，加上只有堆疊 `LEA` 的共 419 個（第 15 張的 410 是帶常數的堆疊運算元所在的函式數）。
- **檢查**：其餘各列與修改前的全集逐 byte 相同；每個 `S:` key 都有同方向的堆疊 `LOAD`／`STORE`；沒有被 `S:` 涵蓋的堆疊 `LOAD`／`STORE` 只出現在 `PUSH`（寫）、`CALL`（寫）、`POP`／`RET`／`POPAD`（讀）、`PUSHAD`（寫）；讀寫方向與 Ghidra 的運算元 reference type 零不一致。
- **全集**：記憶體 6905、堆疊 4392、立即數 17489、`LEA` 位移 326、堆疊 `LEA` 位移 195，共 29307 筆。

### 2. 框架位移：Ghidra 與獨立推算的逐筆比對

- **獨立推算**（`proto_frame_indep.java`）：從每個遊戲函式入口沿控制流走（含離開函式範圍的跳躍與直接落入），以每條指令的 raw p-code 追蹤「入口 ESP + k」形式的值；`CALL` 後加回指令自己推入的量（`CALL` 為 4、`INT n` 為 0）再加 callee 的 `RET n`（callee 入口不經呼叫可達的所有 RET 只能有一個 n）；記憶體不追蹤；`CALL` 之後只保留 ESP 與 EBP。流程型態與 p-code 不採用 Ghidra 的 flow override（見下）。
- **4416 個堆疊運算元全部比對，不抽驗**：

| 結果 | 筆數 | 成因（逐筆由比對腳本以指令事實確認） |
|---|---|---|
| 兩邊相同 | 3813 | |
| Ghidra 位移不同 | 32 | 全部是帶索引暫存器的運算元。ESP 深度兩邊相同，差值是比例的整數倍：Ghidra 把某個索引猜測值併進 stack reference（例如 0x1DDC9 的 ESI 在迴圈中從 0 起，Ghidra 相當於代入 −3）。獨立推算記「基底 + 位移」並標 `idx` |
| Ghidra 沒有存 stack reference | 559 | `LEA` 運算元 195（Ghidra 從不在 `LEA` 上存）、帶索引的運算元 131、間接呼叫之後 146（Ghidra 的深度在該處也是未知）、其他 87（都在某個 `CALL` 之後；其中 35 筆前一個 callee 的返回路徑離開它自己的範圍、Ghidra 記的清除量有 2 個仍是未知，其餘 52 筆的成因無法從目前的程式狀態確定）。這 87 筆處 `CallDepthChangeInfo` 的深度已知且與獨立推算相同 |
| 兩邊都沒有值 | 12 | 5 個手寫風格的 blit 函式先 `MOV EBP,ESP`、再以 `MOV EBP,[EBP+0x14]` 把 EBP 換成參數（重映射表指標），之後的 `[EBP+EAX]` 依分界規則是 `S:`，實際不是堆疊存取；推算顯示該處 EBP 不是堆疊位址，可當證據，歸屬由判斷者記錄 |

- **`CallDepthChangeInfo`**：4258 處兩邊都已知，全部相同；158 處 Ghidra 未知（都在間接呼叫之後）。所以 Ghidra 的深度分析本身正確，問題在存下的 stack reference。**證據欄採用獨立推算的值**，Ghidra 的值與兩者不同的成因並列，供判斷者參考。
- **間接呼叫**（34 處，經函式指標表或暫存器）：清除量取 0 並在結果標 `ind0`。依據是量測的事實：在可重定位的 LE 映像中，絕對程式碼位址必有 fixup；7944 個 fixup 中有 701 個指向指令，其中 645 個只以 `RET` 返回、1 個不返回（`fd2_chapter_30_end`）、55 個在 CRT 浮點模擬器 `__int7` 內部（路徑走進非程式碼），沒有任何一個是 `RET n`。取 0 之後，這些函式的每個合流點 ESP 一致、每個 RET 前 ESP 都是 0。`fd2_delay_ms` 經 CRT `__delay` 的 `INT 0x21` 不推入返回位址，依指令事實加 0。
- **工單列出的情況**：
  - 有 `MOV EBP,ESP` 的 42 個函式：139 個運算元，127 筆相同，12 筆就是上面 EBP 被換掉的那些。
  - 呼叫 `__CHK` 的 550 個函式：`__CHK` 是遊戲函式唯一 `RET n`（n=4）的 callee；這些函式的 4238 個運算元中，不同的 32 筆全是索引運算元。
  - 沒有 `SUB ESP,imm` 的 224 個函式：791 個運算元，767 筆相同，其餘是 EBP 被換掉的 12 筆與 Ghidra 沒存的 12 筆。
  - 離開函式範圍的邊 324 條（落在其他函式入口 53、函式中段 271）。中段目標 119 個中 117 個從每個進入者看 ESP 都相同；0x10056 是共用的致命錯誤出口（推入訊息後印出再 `JMP` 到 exit，不返回），各函式帶不同 ESP 跳入；0x22BBE 從片段自身入口看是 0、從真正的進入者看是 −20，換算後一致。
  - **帶著框架被進入的片段 13 個**：`fd2_noop_stub_b43`／`_c49`／`_1011`／`_1452`／`_13994`、`fd2_set_runtime_char_evade`（0x114FB）、`fd2_score_item_candidate_tail_15983`、`fd2_wrapper_clear_keyboard_buffer`、`fd2_composite_then_animate_projectiles`（0x21190）、`fd2_composite_battle_frame_zero`（0x22BB7）、`fd2_show_chapter_dialog_with_portrait_set_1`（0x34BE7）、`fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash`（0x35318）、`fd2_set_battle_anim_phase_to_1`（0x35C15）。都沒有任何 `CALL` 參考；從自身入口走時 RET 前 ESP 不為 0，而每個進入它的函式帶進來的 ESP 正好是那個值取負，從進入者看 RET 前都是 0。共用結尾 0x10B46 從 26 處以 −24、0x1317D 從 18 處以 −28 進入，各自一致。Ghidra 與獨立推算對片段內的運算元都以片段自身入口正規化，工作清單另列從進入者看的位移（`other_walks`）。
  - **Ghidra 的 flow override**：遊戲函式中有 26 個 `JMP` 被設成 CALL_RETURN（例如 `fd2_recalculate_combat_stats` 的 `JMP 0x114FB`），p-code 變成 `CALL` + `RETURN`。依 override 走會把尾端跳躍當成呼叫後返回、看不到片段內的路徑；推算一律用指令本身的流程型態與 `getPcode(false)`。

### 3. 點名與工作清單

- `proto_rollcall.py`：`universe: memory 6905  stack 4392  immediate 17489  lea-displacement 326  stack lea-displacement 195  total 29307`，五種 key 分開報告。
- `proto_worklist.py`：列出 `S:` 與堆疊 `D:` key（`stack` 欄），並附框架位移證據：`frame`（獨立推算，含 `idx`／`ind0` 標記）、`ghidra`（stack reference）、`reason`（兩者不同或缺值的成因）、`other_walks`（片段從進入者看的位移）。沒有證據的堆疊 key 會讓腳本失敗。

### 4. 第 02 張 8 個函式的補齊

- 新工作清單中既有的 `M:`／`I:`／`D:` key 與既有紀錄逐字未變；新增 239 個 `S:` key（工單估計的約 219 是以運算元計），沒有堆疊 `D:` key。判斷者（agent）逐行讀 asm 與 src/、必要時讀 callee，手寫原稿在 `judge/rows/stack_*.txt`，與既有紀錄合併後以 `proto_put_records.py` 寫回，9 個函式的 key 都與工作清單完全相同，合計 877 筆。
- **決定**：傳入參數槽 `stack_param` 81、區域變數 `local_var` 152、src/ 沒有對應變數的編譯器暫存 `spill` 4（`fd2_init_runtime_char_for_battle` 的 abs 中間值與基礎 AP word）、堆疊實體的元素 `local_array_elem` 2（`fd2_calculate_combat_hit_outcome` 的 `tile_attr_buf[5]`）。target 寫出名稱、型別與框架位移（例如 `ap_total int32 (frame -0x18)`、`tile_attr_buf uint8[8] (frame -0x4c) [5]`）；判斷者讀 asm 算出的框架位移與腳本推算逐筆相同。這些決定尚未經使用者檢查。
- **格式**：同一格式也能表達堆疊上的結構欄位，以第 15 張的實例示範：`D:000294B5:1` 記成實體位址（`hit_outcome uint32[6] (frame -0x84)`），`S:000294DA:R` 記成同一實體的元素 [4]（+0x10）。
- **實測發現**：
  - src/ 的兩個變數在 asm 只有一個槽：`fd2_init_runtime_char_for_battle` 的 `char_id`／`record_char_id`、`level`／`record_level`。src/ 宣告 `uint8` 的 `portrait_id`、`saved_exp_carry` 在 asm 是 dword 槽。這些是逐函式處理時區域變數設計的輸入。
  - **堆疊實體可以完全沒有 key**：`fd2_apply_use_effect_dispatch` 的 `drops_buf`（25 個 dword，框架 −0x7C 起）與 `tile_attr_buf` 都以 `MOV EAX,ESP` 取位址再 `PUSH` 給 callee，取位址這一步沒有常數、不產生 key；`drops_buf` 的元素只在 callee 裡以 `M:` key 被存取。元素引用仍全部在全集內，但「擁有者函式裡有這個實體」只能由判斷者讀 asm 時記下，並在歸類 callee 的 `M:` key 時追到 caller 的堆疊。
- **成本**：239 筆約 8.5 萬 token（約 360 token／筆，大部分是讀 asm 與 src/；寫紀錄約 2.5 萬字元）。單價比第 02 張的 250 高，是因為這 8 個函式的 `M:`／`I:` 已在先前歸類完，這次為了堆疊 key 重讀了整段 asm；和其他 key 一起歸類時，邊際成本主要是寫紀錄（約 30 token／筆）。全集外推：29307 筆以第 02 張單價約 730 萬 token；堆疊 4587 筆若單獨做約 165 萬，併入同一次 asm review 約 15 萬。
