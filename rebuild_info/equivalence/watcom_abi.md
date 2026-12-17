# Watcom ABI（FD2.LE）

FD2.LE 是 **Watcom C/C++ 9.5a 編譯**的 32-bit DOS LE executable（遊戲函式是 C++ 編譯器 WPP386 的輸出，原始碼是 C 風格，見 `rebuild_info/original_compiler.md`）。本檔是 Watcom
ABI 的結論參考，供維護 src/ 時推導每個 function 的 C signature（calling convention、
參數數量、回傳值放置、shared epilogue 的還原方式）。

## Watcom 32-bit register-based ABI 摘要

Watcom 對 32-bit DOS / OS/2 / Windows target 的預設呼叫慣例是 `__watcall`
（register-based）。FD2.LE 觀察到的實際情況是**混用**：

- 自寫 game logic：多數採 cdecl 風格（純 stack args + caller cleanup）——
  編譯時偏向 `-3s`（stack-based）或函式級指定 `__cdecl`
- soft-FP / 部分 helper：採 watcall 風格（register input + callee cleanup `RET N`）
- 標準 C runtime 入口（fopen / fread / malloc / printf 等）：cdecl，與 ANSI C 相容

因此 cc 必須 **per-function disasm 判定**，不能假設整體使用同一個 cc。

### 三種 Watcom cc 的核心差異

| 項目 | `__watcall`（Watcom register） | `__cdecl`（stack, caller cleanup） | `__stdcall`（stack, callee cleanup） |
| --- | --- | --- | --- |
| 前 4 個整數/指標 args | EAX, EDX, EBX, ECX（依序） | 全部 push 到 stack | 全部 push 到 stack |
| 第 5 個及以後 args | push 到 stack（右到左） | 同 | 同 |
| Stack cleanup | callee（`RET N`） | caller（`ADD ESP, K`） | callee（`RET N`） |
| Args push 順序 | 右到左 | 右到左 | 右到左 |
| Return value（int / pointer） | EAX | EAX | EAX |
| Return value（long long） | EDX:EAX | EDX:EAX | EDX:EAX |
| Return value（float / double） | 8087 stack（ST(0)） | 同；CRT 數學函式的 C 入口例外，見「CRT 數學函式的 double 回傳」 | 同 |
| Callee-saved registers | EBP, ESI, EDI（**EBX 不保**，是 arg reg） | EBP, EBX, ESI, EDI | EBP, EBX, ESI, EDI |
| `this`（C++ member） | EAX = `this`（同 watcall 第一 arg） | 第 0 個 stack arg | 第 0 個 stack arg |

表中的 `__cdecl` 是 Ghidra 的名稱，對應 `-3s` 編譯的一般函式（堆疊傳參、呼叫者清除、保存 EBX）。原始碼以 Watcom 9.5a 的 `cdecl` 關鍵字或 `#pragma aux (cdecl)` 宣告的函式不同：
被呼叫者可以改動 EAX、EBX、ECX、EDX，編譯出的函式不保存 EBX，呼叫者也不把值留在 EBX 跨越呼叫。原版中這樣宣告的有被 C 呼叫的 43 個手寫組語函式，音效程式庫支援模組 `DLLLOAD.C` 的 18 個函式（`src/ail/dllload.c`）則是這樣定義的（src/ 的原型以 `#pragma aux … modify [eax ebx ecx edx]` 表達）；證據見 `../original_compiler.md`「手寫組語函式在 C 這一邊的宣告」與「音效程式庫的 `DLLLOAD.C` 模組」。

### 可變參數函式（varargs）

任何含 varargs（`...`）的函式必須使用 `__cdecl` —— caller cleanup 是 ANSI C
varargs 的 ABI 強制要求（callee 不知道 stack arg 數量，無法自己 cleanup）。

### CRT 數學函式的 double 回傳

FD2.LE 連結的 Watcom 數學函式庫（MATH387S）中，回傳 double 的 C 入口都是 `__cdecl`：參數全部在堆疊（double 佔 8 byte），結果放在 EDX:EAX（EAX 是低 32 位元），結尾是空的 `RET`，沒有隱藏的回傳指標參數。典型的結尾是把 ST(0) `FSTP` 到堆疊再 `POP EAX`、`POP EDX`。

| 位址 | 簽章 |
| --- | --- |
| 0x3c6fc | `double sqrt(double x)` |
| 0x3c885 | `double cos(double x)` |
| 0x3c898 | `double sin(double x)` |
| 0x3c914 | `double tan(double x)` |
| 0x45cc3 | `double __math87_err(double x, int err_code)` |
| 0x49660 | `double __math1err(int err_code, double *arg)` |
| 0x4968a | `double __math2err(int err_code, double *arg1, double *arg2)` |
| 0x4ccee | `double _matherr(void *exc)` |
| 0x4d14c | `double strtod(char *str, char **endptr)` |
| 0x4d450 | `double fabs(double x)` |
| 0x4d4b8 | `double log(double x)` |
| 0x4d4cb | `double log10(double x)` |
| 0x4d53c | `double _Scale10V(double x, int n)` |
| 0x4d8f1 | `double __log87_err(double x, int err_flags)` |
| 0x4db0a | `double frexp(double x, int *exp)` |
| 0x4db64 | `double modf(double x, double *ipart)` |

`__cnvs2d`（0x498b3）是 `void __cnvs2d(char *str, double *out)`，把 `strtod` 的結果存進 `*out`。名稱以 `IF@` 開頭的內部入口（`IF@COS`、`IF@LOG` 等）在 ST(0) 收參數與回傳結果，不屬於這一類。

Ghidra 的 `__cdecl` 對 double 回傳值會自動加上一個堆疊上的 `__return_storage_ptr__` 參數，使所有參數的位移多 4，呼叫者反編譯出 `extraout_EDX`。這類函式在 Ghidra 一律用 custom storage：回傳值指定為 EDX:EAX，參數從 `Stack[0x4]` 起依序排列。

## Stack-probe helper（`__CHK` @ 0x36cd7）

Watcom CRT 在每個有 stack frame 的函式入口插入一段 stack-overflow check 序列：

```
PUSH <framesize_imm>            ; 預留的 frame 大小
CALL 0x36cd7                    ; CRT 端 stack-check helper
```

`__CHK @ 0x36cd7` 的內部邏輯：

```
00036cd7  XCHG dword ptr [ESP + 0x4], EAX   ; 把 framesize 換到 EAX，原 EAX 保到 stack
00036cdb  CALL 0x36cea                       ; 真正的 stack-check routine
00036ce0  MOV EAX, dword ptr [ESP + 0x4]    ; 還原 EAX
00036ce4  RET 0x4                            ; pop 那個 framesize arg
```

`0x36cea` 是 inner check `__STK`（`void __watcall __STK(uint framesize)`），
用 `CMP AX, SS` + 與 stack-limit global 比較，溢出時 trap。相關 global：
saved SS 為 `data_crt_stk_check_saved_ss @ 0x52794`，stack limit 為
`data_crt_stk_check_stack_limit @ 0x52814`。

probe 完成後 callee 才接 callee-saved register push（`PUSH EBX/ESI/EDI/EBP`）與
local-variable allocation（`SUB ESP, N`）。**辨識 prologue 時要跳過這 2 條 stack
probe 指令** —— 它們不是 cc 訊號。

`CALL __CHK` 本身 **preserve** EAX/EDX/ECX/EBX 全部四個：EAX 由 `XCHG [ESP+0x4],EAX` 存進
stack、`CALL __STK` 之後再 `MOV EAX,[ESP+0x4]` 還原，而 `__STK` 只讀寫 EAX/AX、EDX/ECX/EBX 從
不碰。這是刻意設計，讓 watcall register 引數安然通過 entry stack-probe（也正是下方判斷規則能靠
register 存活反推 cc 的前提）。因此 prologue 偵測「callee 在 frame setup 前讀取 EAX/EDX/EBX/ECX」
時，把 CALL 視為那 4 個 register 之 implicit write 的假設**只適用一般 prologue CALL，不適用
`__CHK` probe**。

（`src/` 的 stack-check 分布與 `__CHK` 誤觸 Stack Overflow 的來龍去脈見
`../build_test/`；本檔只描述 helper 的 ABI 機制。）

## Ghidra 的堆疊框架資訊

框架位移以獨立的 ESP 推算為準（`tools/frame/`：從每個遊戲函式入口沿控制流以 raw p-code 追蹤
「入口 ESP + k」，`CALL` 後加回推入量與 callee 的 `RET n`，不用 Ghidra 的 stack reference、深度分析、
清除量與 flow override）。全部遊戲函式的 4377 個堆疊運算元逐筆比對的結論：

- **`CallDepthChangeInfo` 的 ESP 深度是對的**：兩邊都有值的 4219 處全部相同。它在間接呼叫之後是未知
  （158 處）。
- **存下的 stack reference 不能當框架位移**，與獨立推算不同或缺值的 527 筆各有成因：
  - `LEA` 運算元上從不存（189 筆）；
  - 帶索引暫存器的運算元，有存的 32 筆把某個索引猜測值併了進去（與「基底 + 位移」差比例的整數倍，
    例如 0x1DDC9 `PUSH [ESP + ESI*4 + 8]` 存的是 −152、實際基底是 −140，相當於 ESI=−3），沒存的 131 筆；
  - 間接呼叫之後深度未知，沒存（146 筆）；
  - `fd2_animate_party_addition_with_appear_effect` 的 17 個一般運算元缺 reference，是存下的分析結果過時：在目前狀態重跑 Ghidra 自己的堆疊分析
    （`NewFunctionStackAnalysisCmd`）會產生與獨立推算完全相同的位移；
  - 12 筆是 EBP 已不是堆疊位址的運算元（見下方 blit 函式），兩邊都沒有位移。

  有值且不帶索引的，與獨立推算全部相同。
- **Ghidra 的堆疊分析推不出本體內沒有 RET 的函式的清除量**（存成未知，重跑也不變）：有 9 個遊戲函式的 RET 都在
  尾端跳入或落入的片段裡（下方清單中共用片段的函式，例如 `fd2_load_save_and_init_engine`、
  `fd2_assemble_dialog_frame_layered`），依指令推算清除量是 0，Ghidra 中以人工設成 0。仍是未知的只有不返回的
  `fd2_chapter_30_end`。
- **遊戲函式唯一清除量不為 0 的 callee 是 `__CHK`（`RET 4`）**；其餘直接呼叫的 callee 都是 `RET`，
  呼叫端以 `ADD ESP,n` 自行清除；Ghidra 存有 callee 清除量的直接呼叫，兩邊的值都相同。
- **間接呼叫的清除量是 0**：遊戲函式的 34 個間接呼叫都是 `CALL dword ptr [索引暫存器*比例 + 表]`（其中
  3 個沒有比例，如 `[EAX + 0x523b9]`），經 7 張表
  （0x51B19、0x51B91、0x51D01、0x51D71、0x51DE9、0x523B9、0x5276A）。在可重定位的 LE 映像中，表位址
  與表中每個程式碼位址都有 fixup：呼叫指令內那筆 fixup 存的就是表位址，候選目標是含表位址、間距 4、
  連續存著指令位址的 fixup 段（相鄰的表會連成一段，多納入的目標只讓結論更嚴）。各段的候選目標都只以
  `RET` 返回，唯一例外 `fd2_chapter_30_end` 不返回；以 0 推算，含間接呼叫的函式每個合流點與 RET 前的
  ESP 都一致。走訪跳進 CRT 的 `exit`／`_exit` 後走到的 4 個 `CALL dword ptr [0x527D8]`～`[0x527E0]`
  同樣依 fixup 段取得候選（3 個，都以 `RET` 返回）。CRT 的 `delay` 進入點跳入的 `__delay` 以 `INT 0x21`
  呼叫 DOS：中斷推入的返回資訊由 `IRET` 彈回，對 ESP 的淨效果是 0。
- **呼叫是否間接要看指令本身的流程型態，不能看 Ghidra 存的流程參考**：Ghidra 在部分間接 `CALL` 上存了
  一個目標，例如 `fd2_main_menu_dispatcher` 0x25F10 的 `CALL dword ptr [EAX*0x4 + 0x51d71]` 存了指向
  `fd2_chapter_01_init` 的參考；依參考判定會把它當成直接呼叫，漏掉同一段 fixup 的其他候選（全段
  88 個位址、85 個不同函式）。
- 有 `MOV EBP,ESP` 的函式不一定一直以 EBP 當框架指標：5 個 blit 函式（如 `fd2_tile_blit_24x24_remap`）
  隨後以 `MOV EBP,[EBP+0x14]` 把 EBP 換成參數指標，之後的 `[EBP+reg]` 不是堆疊存取。
- **帶著框架被進入的片段有 13 個**（下方「Shared epilogue / out-of-line tail」清單中的 12 個 fd2 片段，
  加上模式 C 的 `fd2_spawn_group_1_and_show_dialog_page_1 @ 0x34be7`）：都沒有 CALL 指向它們、也沒有
  fixup 存著它們的入口；從片段自己的入口走時 RET 前 ESP 不為 0，而每個進入者帶進來的 ESP 正好是那個值
  取負，從進入者看 RET 前都是 0。Ghidra 與獨立推算對片段內的運算元都以片段自己的入口正規化，要換算成
  進入者的框架；目前這 13 個片段內都沒有堆疊運算元。
- 遊戲函式離開自己範圍的邊有 324 條（落在函式入口 53、函式中段 271），中段目標 119 個，其中被多個函式
  進入的是共用尾段與結尾，例如 0x10B46（`fd2_noop_stub_b43` 內，10 個函式以 26 條邊、ESP −24 進入）、
  0x1317D（`fd2_walk_step_left` 內，8 個函式以 18 條邊、ESP −28 進入）。從真正的進入者看
  （片段的走訪換算成進入者的觀點），只有 0x10056 被以不同 ESP 進入：它是 `fd2_load_save_and_init_engine` 裡
  共用的致命錯誤出口（進入者先推入訊息，0x10056 `CALL printf` 後以 `exit(1)` 結束），不返回。0x22BBE 從片段 `fd2_score_item_candidate_tail_15983` 自己的入口看是 0、
  從它的進入者看是 −20，與其他 11 個進入者相同。
- **CRT 的 `exit` 以 `JMP` 進入，狀態碼在進入時的堆疊頂端**：指向 `exit @ 0x36de4` 的 3 個參考
  （0x10060、0x215f6、`__CMain` 的 0x45d95）都是 `PUSH 狀態碼` 之後的 `JMP`，沒有返回位址；`exit` 在自己的
  `PUSH EBP`／`MOV EBP,ESP` 之後以 `[EBP+4]` 讀狀態碼（0x36df3），也就是進入時的 `[ESP]`。Ghidra 中 `exit` 因此
  使用 custom storage，參數 `status` 放在 `Stack[0x0]`，三個 `JMP` 帶 `CALL_RETURN` override；依一般
  `__cdecl` 的 `Stack[0x4]` 解讀會把進入者的區域變數或保存的暫存器誤當成狀態碼。

## ABI 判斷規則（disasm signal-based）

| 情境 | cc 判定 |
| --- | --- |
| 末指令 `RET 0`（caller cleanup）+ caller 一致做 `ADD ESP, K` | `__cdecl`，N stack args = K/4 |
| 末指令 `RET 0` + caller 不做 cleanup + caller 一致設 EAX/EDX/EBX/ECX | `__watcall`，K reg args |
| 末指令 `RET N` + callee prologue 讀 EAX/EDX/EBX/ECX | `__watcall`，含 reg + N/4 stack |
| 末指令 `RET N` + 無 reg evidence | `__stdcall`，N/4 stack args |
| 末指令 `TAIL_JMP` 直接到已知 function | 沿用 jump target 的 cc |
| Thunk | 沿用 thunked target 的 cc |
| 以 `IRETD` 返回的中斷處理程式（由中斷向量進入，沒有 CALL 呼叫端，例如 `__int7`、`__int7_pl3`） | 上列呼叫端信號都不適用；宣告為無參數的 `__cdecl`，plate 註明以 `IRETD` 返回 |
| 名稱含 `printf`\|`sprintf`\|`scanf`\|`format` 或 varargs 證據 | 強制 `__cdecl` 並設 VarArgs flag |

判斷信號**強度排序**：

1. **Caller 一致 `ADD ESP, K`** → `__cdecl` 最強訊號（caller cleanup 是 ABI 強約束）
2. **Callee 末指令 `RET N`** → callee-cleanup 訊號（`__stdcall` 或 `__watcall`）
3. **Caller pre-CALL 設定 EAX / EDX / EBX / ECX**（不是 push 出來再讀的）→ `__watcall` 訊號
4. **Callee prologue 在 stack-probe 後立刻讀 EAX/EDX/EBX/ECX**（且不是先被 CALL 汙染）→ `__watcall` 訊號（fallback）
5. **EBX 在 entry 被當輸入讀（沒有先 PUSH EBX 保留）** → 強烈 `__watcall` 信號
   （cdecl/stdcall callee 視 EBX 為 callee-saved，一定先 `PUSH EBX` 再讀；
   只有 watcall 把 EBX 當第 3 個 reg arg 直接讀）

### Watcall 的特例：register count 由 caller 集合決定

Watcom 的 `__watcall` 允許函式只用前 K 個 register（K = 0..4）作 reg arg，其餘走
stack。判定 K 時要看所有 caller 對 EAX/EDX/EBX/ECX 的設定一致性：

- 若所有 caller 都設 EAX 但不設 EDX → K = 1
- 若所有 caller 都設 EAX, EDX, EBX 但不設 ECX → K = 3
- 若 caller 對某 register 有時設有時不設 → 該 register 不算 reg arg

## Parameter 數量規則（caller-derived）

宣告的 param 數量必須與 caller 行為一致：

```
__cdecl    : N_params = max(callers_add_esp_K) / 4
             若無 caller cleanup 訊號 → N_params = 0
__stdcall  : N_params = RET_N / 4
__watcall  : N_reg   = max consecutive prefix of (EAX, EDX, EBX, ECX) that
                       ALL callers agree on (K = 0..4)
             N_stack = RET_N / 4
             N_params = N_reg + N_stack
```

宣告 param 數**少於**實際 ABI → callee 從 stack 讀垃圾，crash。
宣告 param 數**多於**實際 ABI → caller 多 push 不會被 callee 用到的 args，浪費但
不破。**少報比多報危險。**

## Special-case function（pinned）

| 地址 | 名稱 | cc | 說明 |
| --- | --- | --- | --- |
| `0x36cd7` | `__CHK` | `__stdcall` | Watcom CRT stack-check helper；1 個 stack arg = framesize；`RET 4` |

`__CHK` 在 cc classifier 內 hardcode 為 `pinned: true`，避免被 re-classify 誤判。

## Function-pointer dispatch table callees 的 signature

透過 dispatch table 間接呼叫的 callee，其 C signature 由 dispatch site 是否 push
args 決定。function pointer table 的型別必須統一，即使某些 handler 不讀該 arg 仍需
宣告成 table 的一致型別。各群組的成員數以
`search_functions_enhanced(name_pattern=..., regex=true)` 即時 dump，不在此固定。

### 0-arg dispatch callees — `void __cdecl func(void)`

| 群組 | dispatch 表 |
| --- | --- |
| `fd2_chapter_NN_init` | `data_fd2_chapter_init_handler_table @ 0x51D71`（30 slot） |
| `fd2_chapter_NN_end` | `data_fd2_chapter_end_handler_table @ 0x51DE9`（30 slot） |

dispatch sites（`fd2_main_menu_dispatcher @ 0x25f10/0x260f5`,
`main @ 0x25e3a/0x25e23`）皆 `CALL dword ptr [EAX*4 + table]`，無 PUSH / ADD ESP，
故 callee 為 0-arg signature。

### 1-arg dispatch callees — `void __cdecl func(uint event_arg)`

| 群組 | dispatch 表 |
| --- | --- |
| `fd2_chapter_NN_post_action` | `data_fd2_chapter_post_action_handler_table @ 0x51B19`（30 slot） |
| `fd2_chapter_event_handler_*` | `data_fd2_chapter_event_handler_table @ 0x51B91`（90 slot） |

`0x51B19` dispatch sites（5）：`fd2_game_main_loop @ 0x1197b`,
`fd2_tick_status_effects_and_show_messages @ 0x1a94d`,
`fd2_npc_turn_phase_team1 @ 0x1d8a0`,
`fd2_enemy_turn_phase_team0 @ 0x1d96c/0x1d9fc`，皆 PUSH 1 arg + ADD ESP, 0x4（K=1 cdecl）。

`0x51B91` dispatch sites（3）：`fd2_handle_tile_event_interaction @ 0x19511`,
`fd2_fire_chapter_turn_events_for_phase @ 0x1a85a`,
`fd2_process_battle_drop_entries @ 0x1ac1a`，皆 PUSH 1 arg + ADD ESP, 0x4（K=1 cdecl）。

### 3-arg dispatch callees — `void __cdecl func(uint caster_unit_id, uint num_targets, byte *target_id_array)`

| 群組 | dispatch 表 |
| --- | --- |
| `fd2_cast_*` | `data_fd2_battle_spell_handler_table @ 0x51D01`（28 slot） |

dispatch sites：`fd2_execute_ai_offensive_spell @ 0x1541f`,
`fd2_spell_selection_menu_main @ 0x1d479`，皆 PUSH 3 args + ADD ESP, 0xc（K=3 cdecl）。

## Shared epilogue / out-of-line tail —— 不可獨立宣告的 function

Ghidra 自動分析把一批 parent function 的共用 epilogue 或 out-of-line tail 各 carve
成獨立 Function entity。它們不是真實 callable entity：caller 透過 fall-through 或
tail-JMP（`e9` rel32）進入。Ghidra 把遊戲函式中 26 個落在 function entry 上的 tail-JMP
設了 flow override `CALL_RETURN`，所以它們顯示為 `UNCONDITIONAL_CALL`／`CALL_TERMINATOR`，
p-code 也被改成 `CALL` + `RETURN`；依指令本身分析時要用不套 override 的流程型態
（`getPrototype().getFlowType(...)`）與 `getPcode(false)`。Watcom C 對相同 frame layout 的
多個函式會共用同一段 stack-cleanup 尾段以節省 code size，因此同一段 epilogue 常被
多個 source 共用。

還原成 C source 時：把這些 fragment 的 logic 收回各 parent 末尾（epilogue 的
`ADD ESP / POP regs / RET` 由各 parent 自己的 frame layout 重新生成，帶回傳值者由
各 parent 的 `return` 重新生成），**不**把 fragment 宣告成獨立 function。這些 fragment 的 plate
comment 都帶「NOT a callable C function」警告；其中四個（`0x10b43` / `0x11452` / `0x17ee8` /
`0x15983`）用完整標記 `DECOMPILER FRAGMENT — DO NOT DECLARE INDEPENDENTLY`，其餘用等義措辭。

完整清單（合併純 RET-only shared epilogue stub 與帶少量 logic 的 out-of-line tail）：

| 地址 | 名稱 | pool | 結構 | 共用它的 source / 對應 parent frame |
| --- | --- | --- | --- | --- |
| `0x10b43` | `fd2_noop_stub_b43` | fd2 | ADD ESP 0x4 + ADD ESP 0x8 + POP EBP/EDI/ESI/EBX + RET（locals=0xC + 4 saved regs） | `fd2_load_chapter_battle_data`（fall-through）+ `fd2_play_rising_pre_cast_effect`（JMP）+ `fd2_play_variant_b_slide_pre_effect`（JMP） |
| `0x10c49` | `fd2_noop_stub_c49` | fd2 | ADD ESP 0x4 + POP EDI/ESI/EBX + RET（locals=0x4 + 3 saved regs） | `fd2_load_chapter_portraits_and_dump_tmp`（fall-through）+ `fd2_convert_battle_tiles_to_24px` / `fd2_open_party_status_overview_screen` / `fd2_equip_unequip_inventory_menu`（JMP） |
| `0x11011` | `fd2_noop_stub_1011` | fd2 | ADD ESP 0x34 + POP EBP/EDI/ESI/EBX + RET（locals=0x34 + 4 saved regs） | `fd2_init_runtime_char_for_battle`（fall-through）+ `fd2_ai_walk_to_target_tile`（JMP） |
| `0x11452` | `fd2_noop_stub_1452` | fd2 | ADD ESP 0x20 + POP EBP/EDI/ESI/EBX + RET（locals=0x20 + 4 saved regs） | `fd2_init_runtime_char_from_base_growth`（fall-through）+ `fd2_assemble_dialog_frame_layered` / `fd2_render_inventory_item_grid` / `fd2_animate_spell_projectile_paths`（JMP） |
| `0x13994` | `fd2_noop_stub_13994` | fd2 | ADD ESP 0x5C + POP EBP/EDI/ESI/EBX + RET（locals=0x5C + 4 saved regs） | `fd2_cutscene_event_trigger`（fall-through）+ `fd2_title_attract_and_main_menu`（JMP） |
| `0x35c15` | `fd2_set_battle_anim_phase_to_1` | fd2 | ADD ESP 0xc + MOV data_fd2_battle_cursor_overlay_mode(0x51a83)=CURSOR_OVERLAY_CURSOR_ONLY + RET（沒有框架；名稱沿用舊名） | `fd2_chapter_event_handler_48__ch29_portrait_cutscene`（fall-through）+ `fd2_chapter_event_handler_52__ch30_major_cinematic`（2 個 JMP）；`fd2_chapter_event_handler_17__ch6_captain_defeat` / `fd2_chapter_event_handler_25__ch12_orc_leader_defeat` 以 JMP 進 0x35c18，handler_17 另以 JGE 進 0x35c22 |
| `0x35318` | `fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash` | fd2 | `CALL fd2_cinematic_chapter_portrait_dump_with_white_flash` + ADD ESP 0xc + RET（進入時 `[ESP+0]`、`[ESP+4]`、`[ESP+8]` 是進入者推好的三個參數，沒有片段自己的返回位址） | `fd2_chapter_event_handler_34__ch23_portrait_cutscene`（0x35316 後 fall-through）+ `fd2_chapter_event_handler_3f__ch27_portrait_cutscene`（0x358E5 JMP） |
| `0x21190` | `fd2_composite_then_animate_projectiles` | fd2 | `fd2_composite_battle_frame(0)` + `CALL fd2_animate_spell_projectile_paths` + POP EBP/EDI/ESI/EBX + RET（locals=0 + 4 saved regs） | `fd2_apply_attack_spell_damage` / `fd2_execute_offensive_targeted_spell` / `fd2_execute_offensive_targeted_spell_variant_b` / `fd2_execute_offensive_full_screen_flash_spell`（條件跳躍）+ `fd2_cast_group_hp_heal_spell` / `fd2_execute_variant_b_heal_cast`（JMP） |
| `0x22bb7` | `fd2_composite_battle_frame_zero` | fd2 | `fd2_composite_battle_frame(0)` + POP EBP/EDI/ESI/EBX + RET（locals=0 + 4 saved regs；`0x22bbe` 起的 `ADD ESP,4 / POP×4 / RET` 另有 12 個函式以 22 處跳躍進入） | `fd2_cast_status_cure_spell`（條件跳躍）+ `fd2_play_chapter_21_hidden_stage_unlock_cinematic`（JMP） |
| `0x37f05` | `AIL_internal_log_decrement_nesting` | ail | ADD ESP 0xc + DEC nesting(0x54178) + POP EBP/EDI/ESI + RET | 多 source 透過 fall-through / tail-JMP |
| `0x3cbc4` | `__GETDS` | crt | MOV DS,CS:[0x3c9d8] + RET（DS-selector reloader thunk，經 CALL 呼叫、非 fall-through epilogue；byte-match Watcom CLIB3S `cstart.obj`，vendor-linked） | 1 caller：`__int7`（2 CALL sites）；此段隨 vendor lib 連入，不重寫 |
| `0x114fb` | `fd2_set_runtime_char_evade` | fd2 | 1 logic op + ADD ESP 0x10 + POP EDI/ESI/EBX + RET | `fd2_recompute_runtime_char_total_stats`（fall-through）+ `fd2_recalculate_combat_stats`（JMP）；兩者 locals=0x10 |
| `0x17ee8` | `fd2_wrapper_clear_keyboard_buffer` | fd2 | `CALL fd2_clear_keyboard_buffer` + POP EBX + RET（locals=0 + 1 saved reg EBX） | `fd2_open_status_screen_with_slide_in @ 0x17e0b`（JL fall-through at 0x17ec8）+ `fd2_init_battle_state_for_chapter @ 0x205da`（tail JMP at 0x20678） |
| `0x15983` | `fd2_score_item_candidate_tail_15983` | fd2 | `MOV EAX,EDI` + `JMP 0x22bbe`（帶回傳值 tail）| `fd2_score_item_candidate @ 0x15880`（EDI=total_score）+ `fd2_alloc_and_blit_indexed_sprite_chunk @ 0x15f0e`（tail JMP at 0x15f7f，EDI=malloc buffer pointer） |

`0x15983` 是**帶回傳值**的 return-tail：`MOV EAX,EDI` 先把 parent 的回傳值載入 EAX，
再 `JMP 0x22bbe` 落入共用的 `ADD ESP,4 / POP×4 / RET` 尾段（該尾段亦為
`fd2_composite_battle_frame_zero @ 0x22bb7` 的 epilogue）。它不是「進入別的 function」的
prologue adapter，`0x22bbe` 只是被多個函式共用的 stack-cleanup 尾段。

## helper 型別：`long_double_80`

`long_double_80`（10 bytes）是 Watcom C++ 80-bit extended precision long double 的
struct 表示：`dwMantissa_lo: uint32 @+0`、`dwMantissa_hi: uint32 @+4`、
`wSign_exp: uint16 @+8`。它供 `__int7`（EMU387 software-FPU emulator，body
0x49d98..0x4cbcd）內部的 soft-FP long-double 運算使用；`__int7` 的歸屬與內部
subroutine 見 `../crt/symbol_inventory.md`。

## 型別版面與常數的 codegen

以正式建置的旗標實際編譯得到的事實。除非另外註明，遊戲檔的編譯器 WPP386 與 C 編譯器 WCC386 相同。小型測試是 `tools/compiler_id/micro/` 的 `layout.c`、`anon.c`、`anonst.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試 `test_type_layout` 固定；陣列大小形式的斷言另有 `micro/dimok.c`、`dimneg.c`，`src/include/` 實際的斷言由 `tools/header_split/assert_probe.py` 實測。

- **`enum` 的大小隨值域變動**：取能容納全部列舉值的最小整數型別。值都在 -128–255 而不同時有負值與大於 127 的值是 1 byte；同時有負值與大於 127 的值、或最大值到 0xFFFF 是 2 byte；超過 0xFFFF 是 4 byte。
  - **號性兩個編譯器不同**：WPP386 只要值都放得進有號型別就用有號型別，0–127 是有號 1 byte（讀取用 `MOVSX`）、0–0x7FFF 是有號 2 byte；最大值超過 127（到 255）或超過 0x7FFF（到 0xFFFF）才是無號（`MOVZX`）。WCC386 沒有負值時一律無號。有負值時兩者都是有號。
  - `-ei`（把全部 enum 強制成 `int`）只有 WCC386 有；WPP386 報 `W366: support for switch 'ei' is not implemented`，enum 的大小不變。正式旗標沒有它。
  - 值域到 200 的 enum（無號 1 byte）當 pack(1) 結構的欄位時，讀、寫、複製、比較、`switch`、索引的指令與 `uint8` 欄位逐條相同；`uint8` 欄位與 enum 常數或 `#define` 常數比較，指令也逐條相同。src/ 的欄位與全域不宣告成 enum 型別（`src_conventions.md`「列舉、旗標與常數」），enum 常數在運算式中與字面常數不同的兩種用法也見該節。
- **bitfield**：`#pragma pack(1)` 下 `unsigned char` 基底的 bitfield 可用，從最低位元開始配置；`unsigned int` 基底的 bitfield 單位佔 4 byte。設定、清除、測試單一 bit，以及把 bit 0 讀成值，指令與遮罩寫法相同；把 bit 0 以外的 bit 讀成 0／1 值時，bitfield 產生 byte 暫存器上的 `SHL`／`SHR`，遮罩寫法產生 `MOVZX` 加 `SAR`（加 `AND`），`(x & 遮罩) != 0` 則是 `TEST byte ptr` 加 `SETNE`；寫入變數值時，bitfield 在記憶體上做 `AND`／`OR`，遮罩寫法先載入暫存器再存回。
- **`#pragma pack(1)` 下奇數位移的 `uint16`／`uint32` 欄位**照宣告順序擺放、沒有填充，讀寫就是對該位移直接做 word／dword 存取。
- **`offsetof`**（`<stddef.h>`）用在 pack(1) 結構上是常數運算式：當回傳值、函式引數、`case` 標籤、陣列的初值都只產生立即數，也可以寫在陣列大小裡：`typedef char a[offsetof(s, f) == 6 ? 1 : -1];` 條件成立時能編譯、沒有訊息，`.obj` 的每個區段都是空的、沒有符號（不產生程式碼、不佔資料）；條件不成立時陣列大小是 -1，WPP386 以 `E035: dimension cannot be negative` 失敗（WCC386 是 `E1020`）、不產生 `.obj`（`assert_probe.py` 對 `src/include/` 的實際斷言把位移與大小各改錯 1）。同樣的條件寫成檔案範圍的 `char a[...];` 是一個物件，會配置 1 byte 的全域，放在 header 裡每個模組都會多一個。
- **匿名 union 可以用，匿名 struct 不行**：pack(1) 結構中的匿名 union 兩個編譯器都能編譯、沒有訊息，成員就在 union 的位置。匿名 struct（直接放在結構中，或放在匿名 union 裡）只有 WCC386 接受；WPP386 報 `E308: an anonymous class without a declarator is useless`，不產生目的檔，所以 src/ 不能用。
- **`const` 全域**：WPP386 在定義它的模組裡把 `const` 純量的值折進指令，並且把不是陣列的 `const` 物件放進程式碼段；src/ 因此只寫 `const` 陣列，要編成立即數的常數寫成 `enum` 常數。規定與實測見 `src_conventions.md`「唯讀資料的 `const` 與擺放」。

## 寫程式碼時的速查

要復刻 FD2 function 的 C 簽名時：

1. **看 callee 末指令**：
   - `RET 0` → 候選 cdecl 或 watcall（0 stack arg）
   - `RET N` → 候選 stdcall 或 watcall（N/4 stack args + 可能 reg）
2. **看 caller 端**：
   - CALL 前用 `MOV EAX/EDX/EBX/ECX` 設定 register（不是先 PUSH 再 POP 的）→ watcall，前 K 個 arg 是這些 register
   - CALL 後 `ADD ESP, K` → caller cleanup，K/4 = stack args
3. **看 callee 入口**：跳過 `PUSH framesize; CALL 0x36cd7` 的 stack probe，再看
   callee 是否在第一個 PUSH/SUB ESP 之前讀取 EAX/EDX/EBX/ECX（注意排除 CALL 的
   回傳值汙染）。**EBX 被讀但沒 PUSH EBX 保留** → 強烈 watcall 信號
4. **C++ member function**：用 watcall + EAX = `this`；或宣告為 free function 加
   顯式 `void *this` 第一參數（FD2 的原始碼是 C 風格，沒有成員函式的痕跡，實際不會遇到）
5. **varargs（`...`）**：強制 `__cdecl`，禁用 watcall

## cc 分布（觀察結論）

FD2 編譯時整體偏向 `-3s`（stack-based），絕大多數 function 是 `__cdecl`。
`__watcall` 集中出現於 Watcom CRT soft-FP / long-double family（`0x4b400-0x4dfff`
一帶）、AIL internal `*_inner` helper，以及少數手寫 register-passing helper。
`__stdcall` 極罕見，`__CHK @ 0x36cd7` 是代表案例。C++ `__thiscall` 不採用（FD2 沒有類別成員函式的痕跡）。
實時 cc 分布直接從 Ghidra 拉或 grep `build_call_graph.py` 產出的 call graph，不固定
數字以免 stale。
