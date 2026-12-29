# Watcom ABI（FD2.LE）

FD2.LE 的遊戲函式是 Watcom C++ 編譯器 WPP386 的輸出，原始碼是 C 風格；版本與編譯選項的依據見 [`original_compiler.md`](../original_compiler.md#結論)。本檔說明 FD2.LE 中各類函式怎麼傳參數、怎麼回傳、由誰清除堆疊，供維護 src/ 的原型、檢查 Ghidra 的函式簽章時使用。呼叫慣例的名稱（`__cdecl`、`__watcall`、`__stdcall`）是 Ghidra 的名稱。

## 三種呼叫慣例

Watcom 的 32 位元編譯器以 `-3r`／`-3s`（486、Pentium 是 `-4r`／`-4s`、`-5r`／`-5s`）選擇用暫存器還是堆疊傳參數。FD2.LE 中的分布：

- **遊戲函式**：以 `-3s` 編譯，在 Ghidra 都是 `__cdecl`。
- **手寫組語函式**：在 Ghidra 也標成 `__cdecl`。被 C 呼叫的從堆疊取參數；只在組語之間使用的有些以暫存器傳遞，各函式的介面寫在 src/ 的標頭。
- **C 執行期程式庫**：公開的函式（`fopen`、`malloc`、`printf` 等）是 `__cdecl`；部分內部輔助函式是 `__watcall`，例如 `__MemAllocator`（0x3d270）、`__set_errno`（0x4d3ca）、`__CmpBigInt`（0x4d93c）、`__Bin2String`（0x4d9e1）。
- **音效程式庫**：API 與 `_inner` 函式是 `__cdecl`；混音迴圈 `AIL_internal_mix_loop_*`、`AIL_internal_mix_finalize_*` 是以自訂暫存器傳參數的組語，Ghidra 標成 `__watcall` 加 custom storage（參數在 ESI、EDI、ECX、EBX、EDX 中，依函式而定），不能照 `__watcall` 的暫存器順序解讀。

| 項目 | `__cdecl` | `__watcall` | `__stdcall` |
| --- | --- | --- | --- |
| 參數 | 全部在堆疊，由右到左推入，第一個在進入時的 `[ESP+4]` | 依序放 EAX、EDX、EBX（FD2.LE 的程式庫函式最多用到三個，沒有堆疊參數） | 全部在堆疊 |
| 堆疊由誰清除 | 呼叫者（`ADD ESP,n`），被呼叫者以 `RET` 返回 | 沒有堆疊參數，以 `RET` 返回 | 被呼叫者（`RET n`） |
| 整數與指標的回傳值 | EAX | EAX | — |
| 在 FD2.LE 中 | 絕大多數函式 | 上面列的程式庫內部函式 | 只有 `__CHK`（0x36cd7）與 `__GRO`（0x36ce7） |

以 `-3s` 編譯的一般函式保存 EBX、ESI、EDI、EBP，可以改動 EAX、ECX、EDX：原版帶堆疊探測的遊戲函式只要用到前四個暫存器，都在堆疊探測之後先 `PUSH`。Ghidra 的 `__cdecl` 也假設這四個暫存器不變。

**以 `cdecl` 或等效的 `#pragma aux` 宣告的函式不同**：被呼叫者還可以改動 EBX，編譯出的函式不保存它，呼叫者也不把值留在 EBX 跨越呼叫。例如 `VMM_lock_range` 在 0x3628b、`VMM_unlock_range` 在 0x362f8、`VMM_lock` 在 0x3631f 都直接覆寫 EBX。原版中這樣宣告的有音效程式庫支援模組 `DLLLOAD.C` 的 18 個函式，以及被 C 呼叫的 43 個手寫組語函式（後者由呼叫點推論）；src/ 以 `#pragma aux … modify [eax ebx ecx edx]` 表達。證據見 [`original_compiler.md`「手寫組語函式在 C 這一邊的宣告」](../original_compiler.md#手寫組語函式在-c-這一邊的宣告)與[「音效程式庫的 `DLLLOAD.C` 模組」](../original_compiler.md#音效程式庫的-dllloadc-模組)。音效程式庫本身的公開函式多數也改動 EBX 而不還原，例如 `AIL_set_USE16_ISR` 在 0x37ef1 直接覆寫它，見 [`calling_convention.md`「呼叫後會改變的暫存器」](../ail/calling_convention.md#呼叫後會改變的暫存器)。Ghidra 沒有另外的慣例可以標示，這些函式也標成 `__cdecl`，所以看反編譯結果時不能假設它們保存 EBX。

### 可變參數函式

含 `...` 的函式（`printf`、`sprintf`、`fprintf`、`open`）一律是 `__cdecl`：被呼叫者不知道呼叫者推了幾個參數，只能由呼叫者清除。

### CRT 數學函式的 double 回傳

FD2.LE 連結的 Watcom 數學程式庫（MATH387S）中，回傳 double 的 C 入口都是 `__cdecl`：參數全部在堆疊（double 佔 8 byte），結果放在 EDX:EAX（EAX 是低 32 位元），以不帶數字的 `RET` 返回，沒有隱藏的回傳指標參數。`sqrt`、`sin`、`log` 等的結尾把 ST(0) `FSTP` 到堆疊再 `POP EAX`、`POP EDX`；其餘的從框架以 `MOV` 載入 EAX、EDX。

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
| 0x4d4de | `double log2(double x)` |
| 0x4d53c | `double _Scale10V(double x, int n)` |
| 0x4d8f1 | `double __log87_err(double x, int err_flags)` |
| 0x4db0a | `double frexp(double x, int *exp)` |
| 0x4db64 | `double modf(double x, double *ipart)` |

`__cnvs2d`（0x498b3）是 `void __cnvs2d(char *str, double *out)`，把 `strtod` 的結果存進 `*out`。名稱以 `IF@` 開頭的內部入口（`IF@COS`、`IF@LOG` 等）在 ST(0) 收參數與回傳結果，不屬於這一類。

Ghidra 的 `__cdecl` 對 double 回傳值會自動在 `Stack[0x4]` 加一個回傳指標參數，把真正的參數往後推。所以這些函式在 Ghidra 一律用 custom storage：回傳值指定為 EDX:EAX，參數從 `Stack[0x4]` 起依序排列。

## 堆疊探測（`__CHK` @ 0x36cd7）

編譯器在沒有關掉堆疊檢查的每個函式開頭插入堆疊探測，不論函式有沒有區域變數。FD2.LE 中只有遊戲函式有這一段：

```
PUSH <framesize_imm>            ; 這個函式需要的堆疊大小
CALL 0x36cd7                    ; __CHK
```

`framesize` 不只是區域變數的大小：每個遊戲函式的這個數值都比「保存的暫存器加區域變數」多 4 byte 以上。

`__CHK` 的內容：

```
00036cd7  XCHG dword ptr [ESP + 0x4], EAX   ; 把 framesize 換到 EAX，原 EAX 保到 stack
00036cdb  CALL 0x36cea                       ; 真正的檢查 __STK
00036ce0  MOV EAX, dword ptr [ESP + 0x4]    ; 還原 EAX
00036ce4  RET 0x4                            ; 清掉 framesize 參數
```

`0x36cea` 是 `void __watcall __STK(uint framesize)`。ESP 減去 `framesize` 之後仍高於下限 `data_crt_stk_check_stack_limit @ 0x52814` 就返回；否則比較 SS 與啟動時存下的 `data_crt_stk_check_saved_ss @ 0x52794`，不同就返回，相同就印出堆疊溢位訊息並結束程式。

沒有溢位時 `__CHK` 不改動 EAX、EDX、ECX、EBX：EAX 由它自己保存與還原，`__STK` 只寫 EAX。探測之後才是保存暫存器的 `PUSH EBX／ESI／EDI／EBP` 與配置區域變數的 `SUB ESP,n`，所以看函式開頭時要跳過這兩條指令：它們不是參數，也不是判斷呼叫慣例的線索。

## Ghidra 的堆疊框架資訊

框架位移以獨立的 ESP 推算為準（`tools/frame/`：從每個遊戲函式入口沿控制流以 raw p-code 追蹤
「入口 ESP + k」，`CALL` 後加回推入量與被呼叫者的 `RET n`，不用 Ghidra 的 stack reference、深度分析、
清除量與 flow override）。全部遊戲函式的 4377 個堆疊運算元逐筆比對的結論：

- **`CallDepthChangeInfo` 的 ESP 深度是對的**：兩邊都有值的 4219 處全部相同。它在間接呼叫之後是未知
  （158 處）。
- **存下的 stack reference 不能當框架位移**，與獨立推算不同或缺值的 510 筆各有成因：
  - `LEA` 運算元上從不存（189 筆）；
  - 帶索引暫存器的運算元，有存的 32 筆把某個索引猜測值併了進去（與「基底 + 位移」差比例的整數倍，
    例如 0x1DDC9 `PUSH [ESP + ESI*4 + 8]` 存的是 −152、實際基底是 −140，相當於 ESI=−3），沒存的 131 筆；
  - 間接呼叫之後深度未知，沒存（146 筆）；
  - 12 筆是 EBP 已不是堆疊位址的運算元（見下方 blit 函式），兩邊都沒有位移。

  有值且不帶索引的，與獨立推算全部相同。存下的 reference 也可能只是過時：重跑 Ghidra 自己的堆疊分析
  （`NewFunctionStackAnalysisCmd`）就會補回缺少的一般運算元，目前沒有這種情形。
- **Ghidra 的堆疊分析不一定推得出本體內沒有 RET 的函式的清除量**：很多遊戲函式的 RET 都在尾端跳入或落入的
  共用片段裡，其中 9 個（例如 `fd2_load_save_and_init_engine`、`fd2_assemble_dialog_frame_layered`）的分析結果是未知，
  依指令推算是 0，Ghidra 中以人工設成 0。仍是未知的只有不返回的 `fd2_chapter_30_end`。
- **遊戲函式呼叫的函式中，清除量不為 0 的只有 `__CHK`（`RET 4`）**；其餘直接呼叫的函式都是 `RET`，
  呼叫端自行清除；直接呼叫的清除量，Ghidra 存的與獨立推算全部相同。
- **間接呼叫的清除量是 0**：遊戲函式的 34 個間接呼叫都是 `CALL dword ptr [索引暫存器*比例 + 表]`（其中
  3 個沒有比例，如 `[EAX + 0x523b9]`），經 7 張表
  （0x51B19、0x51B91、0x51D01、0x51D71、0x51DE9、0x523B9、0x5276A）。在可重定位的 LE 映像中，表位址
  與表中每個程式碼位址都有 fixup：呼叫指令內那筆 fixup 存的就是表位址，候選目標是含表位址、間距 4、
  連續存著指令位址的 fixup 段（相鄰的表會連成一段，多納入的目標只讓結論更嚴）。各段的候選目標都只以
  `RET` 返回，唯一例外 `fd2_chapter_30_end` 不返回；以 0 推算，含間接呼叫的函式每個合流點與 RET 前的
  ESP 都一致。走訪跳進 CRT 的 `exit`／`_exit` 後走到的 4 個 `CALL dword ptr [0x527D8]`～`[0x527E0]`
  同樣依 fixup 段取得候選（3 個，都以 `RET` 返回）。
- **呼叫是否間接要看指令本身的流程型態，不能看 Ghidra 存的流程參考**：Ghidra 可能在間接 `CALL` 上存
  一個目標。遊戲函式中只有一處：`fd2_main_menu_dispatcher` 0x25F10 的 `CALL dword ptr [EAX*0x4 + 0x51d71]` 存了指向
  `fd2_chapter_01_init` 的參考；依參考判定會把它當成直接呼叫，漏掉同一段 fixup 的其他候選（全段
  88 個位址、85 個不同函式）。
- 有 `MOV EBP,ESP` 的函式不一定一直以 EBP 當框架指標：不少手寫組語函式隨後把 EBP 換成別的值，其中 5 個 blit 函式換掉之後還有以 EBP 為基底的運算元，
  例如 `fd2_tile_blit_24x24_remap` 以 `MOV EBP,[EBP+0x14]` 換成參數指標、`fd2_blit_glyph_1bpp_with_outline`
  以 `XOR EBP,EBP` 清成 0；這些運算元不是堆疊存取。
- **帶著框架被進入的片段有 13 個**（下方「合併的共同結尾」清單中除 `fd2_delay_400ms` 以外的 12 個 fd2 片段，
  加上 [`rules.md`「模式 C」](rules.md#模式-c只有開頭的入口)的 `fd2_spawn_group_1_and_show_dialog_page_1 @ 0x34be7`）：都沒有 CALL 指向它們、也沒有
  fixup 存著它們的入口；從片段自己的入口走時 RET 前 ESP 不為 0，而每個進入者帶進來的 ESP 正好是那個值
  取負，從進入者看 RET 前都是 0。Ghidra 與獨立推算對片段內的運算元都以片段自己的入口正規化，要換算成
  進入者的框架；目前這 13 個片段內都沒有堆疊運算元。
- 遊戲函式離開自己範圍的邊有 322 條（落在函式入口 52、函式中段 270），中段目標 118 個，其中被多個函式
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

## 由 asm 判斷呼叫慣例與參數個數

每個函式都要看它自己與所有呼叫端的 asm 判斷，不能從所在的程式庫或位址範圍推定：

| 看到的情形 | 判定 |
| --- | --- |
| 函式以 `RET` 結尾，從進入時的 `[ESP+4]` 起讀參數；呼叫端先 `PUSH`，之後自行清除 | `__cdecl` |
| 函式以 `RET` 結尾，直接讀 EAX、EDX、EBX 而沒有先寫入；每個呼叫端都在 `CALL` 前設定它們 | `__watcall`。暫存器不是這個順序時（手寫組語、混音迴圈）用 custom storage |
| 函式以 `RET n` 結尾，沒有以暫存器傳參數 | `__stdcall`，n／4 個堆疊參數 |
| 整個函式只有一條跳到另一個函式的 `JMP`（例如 `delay` 跳到 `__delay`） | 與跳躍目標相同 |
| 以 `IRETD` 返回的中斷處理程式（由中斷向量進入，沒有 CALL 呼叫端，例如 `__int7`、`__int7_pl3`） | 上列呼叫端線索都不適用；宣告為無參數的 `__cdecl` |

看的時候要注意：

- **`EBX` 沒有先保存就被覆寫，不代表它是參數**：以 `cdecl` 或等效的 `#pragma aux` 宣告的函式就是如此（見「三種呼叫慣例」）。要看它是不是在寫入之前就被讀取。
- **`__cdecl` 的參數個數以 `CALL` 前推入的個數為準**，不能只看 `CALL` 之後的 `ADD ESP,n`。清除可能排在 `CALL` 後的幾條指令之後，或落在跳躍的目標（例如 0x134c8 的呼叫後面是 `JMP 0x134bd`）；緊接的 `ADD ESP,n` 也可能是在釋放區域變數（例如 0x35635 呼叫沒有參數的 `fd2_tick_tile_event_animations`，後面是函式結尾的 `ADD ESP,0x10`）。
- **被呼叫者可能沒有讀取呼叫者推入的參數**，經派送表呼叫的函式尤其常見（見下一節），所以參數個數不能只看函式自己讀了哪些位置。

## 函式指標表中函式的原型

透過派送表間接呼叫的函式，簽章由呼叫點推入的參數決定，同一張表的函式型別必須一致；沒有讀取參數的函式也要照表的型別宣告。

| 表 | 項數 | 型別 | 呼叫點 |
| --- | --- | --- | --- |
| `data_fd2_chapter_init_handler_table @ 0x51D71` | 30 | `void func(void)` | `main` 0x25e3a；`fd2_main_menu_dispatcher` 0x25f10、0x260f5 |
| `data_fd2_chapter_end_handler_table @ 0x51DE9` | 30 | `void func(void)` | `main` 0x25e23 |
| `data_fd2_chapter_post_action_handler_table @ 0x51B19` | 30 | `void func(uint event_arg)` | `fd2_game_main_loop` 0x1197b；`fd2_tick_status_effects_and_show_messages` 0x1a94d；`fd2_npc_turn_phase_team1` 0x1d8a0；`fd2_enemy_turn_phase_team0` 0x1d96c、0x1d9fc |
| `data_fd2_chapter_event_handler_table @ 0x51B91` | 90 | `void func(uint event_arg)` | `fd2_game_main_loop` 0x1199c；`fd2_field_command_menu_loop` 0x1712d；`fd2_handle_tile_event_interaction` 0x19511；`fd2_fire_chapter_turn_events_for_phase` 0x1a85a；`fd2_process_battle_drop_entries` 0x1ac1a；`fd2_npc_turn_phase_team1` 0x1d890；`fd2_enemy_turn_phase_team0` 0x1d95c、0x1d9ec |
| `data_fd2_battle_spell_handler_table @ 0x51D01` | 28 | `void func(uint caster_idx, uint target_count, byte *target_idx_array)` | `fd2_execute_ai_offensive_spell` 0x1541f；`fd2_spell_selection_menu_main` 0x1d479 |
| `data_fd2_battle_spell_cast_cinematic_phase_handler_table @ 0x523B9` | 10 | `int func(uint caster_idx, uint spell_effect_sheet, uint view, uint pitch, uint phase)` | `fd2_play_spell_cast_sequence` 的 10 處、`fd2_animate_spell_hit_cinematic` 的 4 處 |
| `data_fd2_animation_ani_decoder_frame_dispatch_table @ 0x5276A` | 10 | `void func(void)` | `fd2_ani_decoder_decode_frame_bytes` 0x36cbc |

前六張表的函式都是 `__cdecl`，有參數的呼叫點推入上表的參數，之後以 `ADD ESP,4`、`ADD ESP,0xC`、`ADD ESP,0x14` 清除。最後一張表的 10 個 ANI 解碼函式是手寫組語，不用堆疊傳參數：資料流的指標放在 ESI，由各函式接著往前讀，下一個函式從那裡繼續。

## 合併的共同結尾

編譯器把多個函式相同的結尾合併成一份，Ghidra 又把其中一些切成獨立的函式。它們不是可以呼叫的函式：進入者以順序落入或跳躍
（`JMP` 或條件跳躍）進入，用的是進入者的堆疊框架。Ghidra 對遊戲函式中 26 個落在函式入口上的 `JMP`
設了 flow override `CALL_RETURN`（其中有些跳到真正的函式，例如 `exit`），所以它們顯示成呼叫，
p-code 也被改成 `CALL` + `RETURN`；依指令本身分析時要用不套 override 的流程型態
（`getPrototype().getFlowType(...)`）與 `getPcode(false)`。

還原成 C 時，把片段的內容寫回每個進入者的結尾，不把片段宣告成獨立函式；`ADD ESP`、`POP`、`RET` 由編譯器依各函式自己的框架產生，帶回傳值的由各函式的 `return` 產生。

| 地址 | 名稱 | 結構 | 進入者 |
| --- | --- | --- | --- |
| `0x10b43` | `fd2_noop_stub_b43` | `ADD ESP,4`（清掉最後一個呼叫的參數）+ `ADD ESP,8` + POP EBP/EDI/ESI/EBX + RET；區域變數 8 byte。只要後半的函式從 0x10b46 進入 | `fd2_load_chapter_battle_data`（順序落入）；`fd2_play_rising_pre_cast_effect`、`fd2_play_variant_b_slide_pre_effect`（JMP） |
| `0x10c49` | `fd2_noop_stub_c49` | `ADD ESP,4` + POP EDI/ESI/EBX + RET。這 4 byte 對前兩個進入者是最後一個呼叫的參數，對後兩個是區域變數 | `fd2_place_spawn_group_and_dump_tmp`（順序落入）、`fd2_equip_unequip_inventory_menu`（JMP）；`fd2_convert_battle_tiles_to_24px`、`fd2_open_party_status_overview_screen`（JMP） |
| `0x11011` | `fd2_noop_stub_1011` | `ADD ESP,0x34` + POP EBP/EDI/ESI/EBX + RET；區域變數 0x34 byte | `fd2_init_runtime_char_for_battle`（順序落入）；`fd2_ai_walk_to_target_tile`（JMP） |
| `0x11452` | `fd2_noop_stub_1452` | `ADD ESP,0x20` + POP EBP/EDI/ESI/EBX + RET；區域變數 0x20 byte | `fd2_init_runtime_char_from_base_growth`（順序落入）；`fd2_assemble_dialog_frame_layered`、`fd2_render_inventory_item_grid`（條件跳躍）；`fd2_animate_floating_damage_queue`（條件跳躍與 JMP） |
| `0x114fb` | `fd2_set_runtime_char_evade` | 把 AX 寫入 `[EDI+0x4e]` + `ADD ESP,0x10` + POP EDI/ESI/EBX + RET；區域變數 0x10 byte | `fd2_recompute_runtime_char_total_stats`（順序落入）；`fd2_recalculate_combat_stats`（JMP） |
| `0x13994` | `fd2_noop_stub_13994` | `ADD ESP,0x5C` + POP EBP/EDI/ESI/EBX + RET；區域變數 0x5C byte | `fd2_cutscene_event_trigger`（順序落入）；`fd2_title_attract_and_main_menu`（JMP） |
| `0x15983` | `fd2_score_item_candidate_tail_15983` | `MOV EAX,EDI`（載入回傳值）+ `JMP 0x22bbe` | `fd2_score_item_candidate`（3 處條件跳躍，EDI 是總分）；`fd2_alloc_and_blit_indexed_sprite_chunk`（JMP，EDI 是配置到的緩衝區） |
| `0x17ee8` | `fd2_wrapper_clear_keyboard_buffer` | `CALL fd2_clear_keyboard_buffer` + POP EBX + RET；沒有區域變數 | `fd2_open_status_screen_with_slide_in`（條件跳躍）；`fd2_init_battle_state_for_chapter`（JMP） |
| `0x21190` | `fd2_composite_then_animate_floating_damage` | `fd2_composite_battle_frame(0)` + `CALL fd2_animate_floating_damage_queue` + POP EBP/EDI/ESI/EBX + RET；沒有區域變數 | `fd2_apply_attack_spell_damage`、`fd2_execute_offensive_targeted_spell`、`fd2_execute_offensive_targeted_spell_variant_b`、`fd2_execute_offensive_full_screen_flash_spell`（條件跳躍）；`fd2_cast_group_hp_heal_spell`、`fd2_execute_variant_b_heal_cast`（JMP） |
| `0x22bb7` | `fd2_composite_battle_frame_zero` | `fd2_composite_battle_frame(0)` + POP EBP/EDI/ESI/EBX + RET；沒有區域變數。`0x22bbe` 起的 `ADD ESP,4`、4 個 POP、RET 另被 12 個函式（含片段 0x15983）以 22 處跳躍當成結尾 | `fd2_cast_status_cure_spell`（條件跳躍）；`fd2_play_chapter_21_hidden_stage_unlock_cinematic`（JMP） |
| `0x35318` | `fd2_wrap_cinematic_place_spawn_group_with_white_flash` | `CALL fd2_cinematic_place_spawn_group_with_white_flash` + `ADD ESP,0xC` + RET；進入時 `[ESP+0]`、`[ESP+4]`、`[ESP+8]` 是進入者推好的三個參數，沒有片段自己的返回位址 | `fd2_chapter_event_handler_34__ch23_spawn_cutscene`（順序落入）；`fd2_chapter_event_handler_3f__ch27_spawn_cutscene`（JMP） |
| `0x353cc` | `fd2_delay_400ms` | `delay(400)` + `ADD ESP,4` + RET；進入時堆疊上沒有進入者的框架或參數，所以 src/ 另把它寫成一個函式（`src/util/misc.c`） | `fd2_chapter_event_handler_36__ch24_reinforcement`（順序落入）；`fd2_cinematic_place_spawn_group_with_white_flash`（JMP）。`fd2_chapter_event_handler_1b__ch8_reinforcement`、`fd2_chapter_event_handler_1f__ch9_reinforcement` 推入自己的毫秒數後以 JMP 進入 0x353d1 |
| `0x35c15` | `fd2_set_battle_anim_phase_to_1` | `ADD ESP,0xC`（清掉最後一個呼叫的參數）+ 把 `data_fd2_battle_cursor_overlay_mode`（0x51a83）設成 1（`CURSOR_OVERLAY_CURSOR_ONLY`）+ RET；沒有框架 | `fd2_chapter_event_handler_48__ch29_spawn_cutscene`（順序落入）；`fd2_chapter_event_handler_52__ch30_fiend_warp`（2 處 JMP）。`fd2_chapter_event_handler_17__ch6_captain_defeat`、`fd2_chapter_event_handler_25__ch12_orc_captain_defeat` 以 JMP 進入 0x35c18，前者另以條件跳躍進入 0x35c22 |
| `0x37f05` | `AIL_internal_log_decrement_nesting` | `ADD ESP,0xC` + 把 `data_ail_log_call_depth`（0x54178）減 1 + POP EBP/EDI/ESI + RET | 音效程式庫的 API：`AIL_set_USE16_ISR`（順序落入），`AIL_set_sample_address` 等 9 個（JMP） |

## Ghidra 型別 `long_double_80`

x87 的 80 位元延伸精度數值，10 byte：`dwMantissa_lo`（+0，4 byte）、`dwMantissa_hi`（+4，4 byte）、`wSign_exp`（+8，2 byte）。用在 387 模擬器內部的 `crt_emu387_int7_trig_worker_4c630`；模擬器各部分的歸屬見 [`symbol_inventory.md`](../crt/symbol_inventory.md)。

## 型別版面與常數的 codegen

以下是以正式建置的旗標實際編譯得到的事實。除非另外註明，遊戲檔的編譯器 WPP386 與 C 編譯器 WCC386 相同。小型測試是 `tools/compiler_id/micro/` 的 `layout.c`、`anon.c`、`anonst.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試 `test_type_layout` 固定；陣列大小形式的斷言另有 `micro/dimok.c`、`dimneg.c`，`src/include/` 實際的斷言由 `tools/header_split/assert_probe.py` 實測。

- **`enum` 的大小隨值域變動**：取能容納全部列舉值的最小整數型別。值都在 -128–255 而不同時有負值與大於 127 的值是 1 byte；同時有負值與大於 127 的值（到 0x7FFF）、或沒有負值而最大值到 0xFFFF 是 2 byte；超過 0xFFFF 是 4 byte。
  - **號性兩個編譯器不同**：WPP386 只要值都放得進有號型別就用有號型別，0–127 是有號 1 byte（讀取用 `MOVSX`）、0–0x7FFF 是有號 2 byte；最大值超過 127（到 255）或超過 0x7FFF（到 0xFFFF）才是無號（`MOVZX`）。WCC386 沒有負值時一律無號。有負值時兩者都是有號。
  - `-ei`（把全部 enum 強制成 `int`）只有 WCC386 有；WPP386 報 `W366: support for switch 'ei' is not implemented`，enum 的大小不變。正式旗標沒有它。
  - 值域到 200 的 enum（無號 1 byte）當 pack(1) 結構的欄位時，讀、寫、複製、比較、索引的指令與 `uint8` 欄位逐條相同（`switch` 是比較指令相同）；`uint8` 欄位與 enum 常數或 `#define` 常數比較，指令也逐條相同。src/ 的欄位與全域不宣告成 enum 型別（`src_conventions.md`「列舉、旗標與常數」），enum 常數在運算式中與字面常數不同的三種用法也見該節。
- **bitfield**：`#pragma pack(1)` 下 `unsigned char` 基底的 bitfield 可用，從最低位元開始配置；`unsigned int` 基底的 bitfield 單位佔 4 byte。設定、清除、測試單一 bit，以及把 bit 0 讀成值，指令與遮罩寫法相同；把 bit 0 以外的 bit 讀成 0／1 值時，bitfield 產生 byte 暫存器上的 `SHL`／`SHR`，遮罩寫法產生 `MOVZX` 加 `SAR`（加 `AND`），`(x & 遮罩) != 0` 則是 `TEST byte ptr`（WPP386 接 `SETNE`）；寫入變數值時，bitfield 在記憶體上做 `AND`／`OR`，遮罩寫法先載入暫存器再存回。
- **`#pragma pack(1)` 下奇數位移的 `uint16`／`uint32` 欄位**照宣告順序擺放、沒有填充，讀寫就是對該位移直接做 word／dword 存取。
- **`offsetof`**（`<stddef.h>`）用在 pack(1) 結構上是常數運算式：當回傳值、函式引數、`case` 標籤、陣列的初值都只產生立即數，也可以寫在陣列大小裡：`typedef char a[offsetof(s, f) == 6 ? 1 : -1];` 條件成立時能編譯、沒有訊息，`.obj` 的每個區段都是空的、沒有符號（不產生程式碼、不佔資料）；條件不成立時陣列大小是 -1，WPP386 以 `E035: dimension cannot be negative` 失敗（WCC386 是 `E1020`）、不產生 `.obj`（`assert_probe.py` 對 `src/include/` 的實際斷言把位移與大小各改錯 1）。同樣的條件寫成檔案範圍的 `char a[...];` 是一個物件，會配置 1 byte 的全域，放在 header 裡每個模組都會多一個。
- **匿名 union 可以用，匿名 struct 不行**：pack(1) 結構中的匿名 union 兩個編譯器都能編譯、沒有訊息，成員就在 union 的位置。匿名 struct（直接放在結構中，或放在匿名 union 裡）只有 WCC386 接受；WPP386 報 `E308: an anonymous class without a declarator is useless`，不產生目的檔，所以 src/ 不能用。
- **`const` 全域**：WPP386 折算 `const` 純量、把不是陣列的 `const` 物件放進程式碼段，所以 src/ 只寫 `const` 陣列；規定與實測見 [`src_conventions.md`「唯讀資料的 `const` 與擺放」](../src_conventions.md#唯讀資料的-const-與擺放)。
