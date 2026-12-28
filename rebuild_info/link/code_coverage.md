# FD2.LE 程式碼物件的函式涵蓋

FD2.LE 唯一的程式碼物件是 object 1（LE object table 中唯一帶可執行旗標 0x0004 的 object，見
[`le_layout.md`](le_layout.md)）。本文件記錄 Ghidra 的函式是否涵蓋其中全部程式碼，以及不屬於任何函式的每一段
byte 是什麼。檢查工具是 `tools/coverage/`（見它的
[`_index.md`](../../tools/coverage/_index.md)），重跑即得現況。

Ghidra MCP 的 `find_code_gaps` 對本程式無效：Ghidra 的 LE loader 沒有把任何記憶體區塊標成可執行，
這個工具只掃可執行區塊，所以回傳 0 筆、等於沒掃。

## 結論

- **全部遊戲程式碼都在遊戲函式內。** 遊戲函式（`fd2_` 開頭的函式與 `main`）的本體只含指令；
  跳出遊戲函式本體的流程（跳躍、呼叫、落入下一段）全部落在某個函式內的指令起點；整個程式中指向
  遊戲程式碼的 LE fixup 全部指向遊戲函式的入口。不屬於任何函式的 byte 沒有一段是遊戲程式碼
  （逐段判斷見下表）。
- **object 1 的每一條指令都屬於某個函式。** 不屬於任何函式的只有資料（對齊填充、CRT／AIL 的常數表
  與跳躍表、字串、音效程式庫模組 `DLLLOAD.C` 的 8 byte 初值）與少數未定義的填充 byte。
- **遊戲函式本體內沒有任何 fixup 指向程式碼，也沒有缺少 fixup 的參考指向程式碼**：遊戲取用程式位址全部經由 object 2 的分派表
  （例如 `fd2_game_main_loop` 的 `CALL dword ptr [EAX*0x4 + 0x51b19]`）。這些間接呼叫的目標不在
  指令裡。Ghidra 只在 `fd2_main_menu_dispatcher` 的 0x25F10 存了一個流程參考，它只是表中的一個候選（見
  [`watcom_abi.md`](../equivalence/watcom_abi.md#ghidra-的堆疊框架資訊)）。間接呼叫能到達的遊戲程式碼也都在函式內，依據是一個前提加一個檢查過的事實：前提是
  程式存放的每個程式位址都有 LE fixup（wlink 為每個可重定位的位址產生 fixup；工具不檢查這一點），
  事實是指向遊戲程式碼的 fixup 全部是遊戲函式入口。
- **共用尾碼**：遊戲函式跳到其他遊戲函式中段的流程，全部落在另一個遊戲函式內的指令起點（例如
  `fd2_noop_stub_b43`、`fd2_set_runtime_char_evade` 這類被多個函式落入或跳入的尾段）。這段程式碼只
  屬於它所在的函式一次，以指令位址為鍵就不會重複計算。遊戲函式進入非遊戲程式碼的
  流程都到函式的入口：除了一般的呼叫，只有 0x10060 與 0x215F6 以 `JMP` 跳到 CRT 的 `exit`。

## 不屬於任何函式的範圍

每段列出內容與引用者；「引用」指 Ghidra 的參考或 LE fixup。判斷一律「不是遊戲程式碼」，理由寫在
最後一欄。沒有任何遊戲函式的流程或 fixup 指向下列範圍。

| # | 範圍 | byte | 內容 | 引用者 | 判斷依據 |
|---|---|---|---|---|---|
| 1 | 0x10000..0x1000F | 16 | `data_crt_obj1_head_int3_trap_nop_pad`：`CC EB FD` + 13 個 `90` | CRT 版權字串 0x3C9D4 處的指標（fixup，指向 0x10003） | 與 CLIB3S `cstart.obj` 的 BEGTEXT 段逐 byte 相同（該段公開符號 `___begtext` 在偏移 3） |
| 2 | 0x360FF..0x36106 | 8 | `data_dllload_dll_size_cword_init_360ff`、`data_dllload_dll_load_cword_init_36103`（各 `char[4]`）：都是 `20 20 00 00` | `DLL_size`（0x3634D）與 `DLL_load`（0x3648B）以 dword 讀 0x360FF、0x36103（有 fixup） | 音效程式庫支援模組 `DLLLOAD.C` 的資料：兩個函式的區域陣列 `cword` 的初值，原廠以 flat 記憶體模型編譯時放在程式碼段、模組第一個函式之前（見 [`original_compiler.md`](../original_compiler.md#音效程式庫的-dllloadc-模組)） |
| 3 | 0x36CCF | 1 | `data_align_36ccf`：`00` | 無 | 對齊填充 |
| 4 | 0x375B7..0x375BF | 9 | `data_align_375b7`：全 `00` | 無 | 對齊填充 |
| 5 | 0x377A1..0x377A3 | 3 | `data_align_377a1`：全 `00` | 無 | 對齊填充 |
| 6 | 0x3C6F9..0x3C6FB | 3 | `data_align_3c6f9`：全 `00` | 無 | 對齊填充 |
| 7 | 0x3C776..0x3C7B5 | 64 | `data_align_3c776`（2）+ `data_crt_trig387_pi_extended_const_table`（30）+ `data_crt_trig387_sin_octant_dispatch_table`（`pointer[8]`） | `IF@SIN`、`IF@TAN`、`crt_fpu_reduce_trig_arg`（有 fixup） | CRT 常數表與跳躍表 |
| 8 | 0x3C962..0x3C963 | 2 | `data_align_3c962`：`00 00` | 無 | 對齊填充 |
| 9 | 0x3C966..0x3C9DD | 120 | Watcom 版權字串、3 個 `90` 與第 1 列所說的指標（合計 114）、`data_crt_initial_ds_selector_snapshot`（2）、`"con"` 字串（4） | `_cstart_` 寫、`__GETDS` 讀 DS 快照；`__exit_with_msg` 取 `"con"`（有 fixup） | CRT 資料 |
| 10 | 0x3CF6F | 1 | `data_align_3cf6f`：`00` | 無 | 對齊填充 |
| 11 | 0x3D26F | 1 | `data_align_3d26f`：`00` | 無 | 對齊填充 |
| 12 | 0x3DD08..0x3DD0F | 8 | `data_align_3dd08`：全 `00` | 無 | 對齊填充 |
| 13 | 0x3E722..0x3E723 | 2 | `data_align_3e722`：`00 00` | 無 | 對齊填充 |
| 14 | 0x3FDA5..0x3FDAF | 11 | `data_align_3fda5`：全 `00` | 無 | 對齊填充 |
| 15 | 0x40334..0x4035F | 44 | 兩張 AIL 跳躍表（各 `pointer[4]`）+ `data_align_40354_lea_nop_pad_12b`（`LEA` 形式的 NOP，以資料存放） | `AIL_internal_dig_driver_configure`（有 fixup）；NOP 段無 | AIL 跳躍表與對齊填充 |
| 16 | 0x41547..0x4155F | 25 | 未定義 `90` + AIL 跳躍表（`pointer[4]`）+ `data_align_41558_lea_nop_pad_8b` | `AIL_internal_minimum_sample_buffer_size_inner`（有 fixup） | AIL 跳躍表與對齊填充 |
| 17 | 0x4180C..0x41833 | 40 | AIL 跳躍表 `data_ail_voc_dispatcher_chunk_type_jump_table`（`pointer[10]`） | `AIL_internal_voc_dispatcher`（有 fixup） | AIL 跳躍表 |
| 18 | 0x41DB7..0x41DBF | 9 | `data_align_41db7`、`data_align_41dbf_inter_fn_zero_byte`：全 `00` | 無 | 對齊填充 |
| 19 | 0x45120..0x4531F | 512 | `data_ail_dig_pitch_bend_freq_scale_table`（`uint[128]`） | `AIL_internal_dig_apply_pitch_bend`（有 fixup） | AIL 資料表 |
| 20 | 0x45E35 | 1 | 未定義 `00`（標籤 `align_fill_45e35`） | 無 | 對齊填充 |
| 21 | 0x4651F | 1 | `data_align_4651f`：`00` | 無 | 對齊填充 |
| 22 | 0x46AA4..0x46AC8 | 37 | 字串 `0123456789abcdefghijklmnopqrstuvwxyz` | `utoa`（有 fixup） | CRT 字串 |
| 23 | 0x46B4D..0x46B71 | 37 | 同上字串 | `ultoa`（有 fixup） | CRT 字串 |
| 24 | 0x47635..0x47A37 | 1027 | 未定義 3 byte `00` + 兩張 AIL mixer 分派表（各 `pointer[128]`） | `AIL_internal_mix_dispatch_format`、`AIL_internal_mix_dispatch_sample`、`AIL_internal_register_mix_globals`（有 fixup） | AIL 分派表 |
| 25 | 0x499FA..0x49D73 | 890 | 2 byte `00` 對齊，接著是 EMU387 `emu387.obj` 的 `_TEXT` 開頭資料：80 位元常數 0.0（`data_crt_emu387_const_zero`）、常數庫（174）、四張分派表（有效位址 `pointer[24]`、SIB 有效位址 `pointer[24]`、記憶體運算元指令 `pointer[64]`、暫存器運算元指令 `pointer[64]`） | `__int7`（有 fixup） | CRT 資料。`emu387.obj` 的 `__int7` 在段內偏移 0x39C、FD2.LE 0x49D98，所以段起點是 0x499FC |
| 26 | 0x49D95..0x49D97 | 3 | `data_align_49d95`：`87 DB 90`（`XCHG EBX,EBX; NOP`） | 無 | `__int7_pl3` 與 `__int7` 之間的對齊填充 |
| 27 | 0x4CBCF | 1 | 未定義 `00`（標籤 `align_fill_4cbcf`） | 無 | 對齊填充 |
| 28 | 0x4D33D..0x4D33F | 3 | `data_align_4d33d`：全 `00` | 無 | 對齊填充 |
| 29 | 0x4D44F | 1 | `data_align_4d44f`：`00` | 無 | 對齊填充 |
| 30 | 0x4D461..0x4D463 | 3 | 未定義全 `00`（標籤 `align_fill_4d461`） | 無 | 對齊填充 |
| 31 | 0x4D7BA..0x4D7BB | 2 | `data_align_4d7ba`：`00 00` | 無 | `cvt.obj`（`__cvt`）與 `amodf.obj`（`__ModF`）之間的對齊填充 |
| 32 | 0x4D939..0x4D93B | 3 | `data_align_4d939`：全 `00` | 無 | 對齊填充 |
| 33 | 0x4DA58..0x4DB07 | 176 | `data_crt_pow10_uint64_table`（22 筆 64 位元整數，高位 dword 在前：第一筆是 0，接著是 10 的 0 次方到 19 次方，最後一筆是 0xFFFFFFFFFFFFFFFF） | 無 Ghidra 參考；`__CmpBigInt` 經 0x4D93E 的 `CALL 0x4DA53` 取得它的位址 | CRT 常數表，位於 `L_CmpBigInt_pow10_table_getip_call` 與 `L_CmpBigInt_pow10_table_getip_landing` 之間 |
| 34 | 0x4DB62..0x4DB63 | 2 | `data_align_4db62`：`00 00` | 無 | 對齊填充 |

## 函式本體內的非指令 byte

只出現在 CRT 的 `__int7`（EMU387 軟體浮點模擬器）。它的本體分成 0x49D98..0x4C62F 與 0x4C827..0x4CBCD 兩段，
中間是同一個模組的 `crt_emu387_int7_trig_worker_4c630`。本體內有它自己的跳躍表（九張 `pointer[8]`）、常數表
（反正切、自然對數、正弦、餘弦的延伸精度係數，2 的分數次方，取整數用的小數位遮罩）、供
`crt_emu387_int7_trig_worker_4c630` 查的 9 個 word（0x4C61E）與幾段 NOP 填充，全部定義成資料，其餘都是指令。
0x4BA32..0x4BA86 與 0x4CB14..0x4CB33 是指令，但沒有任何流程、參考或 fixup 從外面進入這兩段，是 `emu387.obj`
內走不到的部分。

EMU387 的狀態區塊從 0x53924 開始。`__int7` 在 0x49E1A 與 0x49EA5 把 EBP 設成這個位址，再以 EBP 加位移存取。
這些存取有一部分在 Ghidra 沒有指向狀態區塊的引用，例如 0x49F57、0x4A114、0x4AFA7..0x4AFC2，所以不能只靠引用
找出誰讀寫狀態區塊。

## 沒有直接呼叫的 CRT 函式

下列 CRT 函式沒有任何 `CALL` 直接呼叫，身分由對應的 Watcom 9.5a 程式庫模組逐 byte 確認（模組中的 fixup 欄位
除外）。對照表見 [`lookup_9.5a.json`](../crt/lookup_9.5a.json)。

| 位址 | 函式 | 來源 obj | 說明 |
|---|---|---|---|
| 0x3CBCC | `__init_387_emulator` | EMU387 `386inite.obj` | 5 byte thunk，`JMP __sys_init_387_emulator`；XI 初始化表在 0x539C4 存它的位址（見 [`symbol_inventory.md`](../crt/symbol_inventory.md)） |
| 0x3CBD1 | `__fini_387_emulator` | EMU387 `386inite.obj` | 5 byte thunk，`JMP __sys_fini_387_emulator`；YI 結束表在 0x539E2 存它的位址 |
| 0x49D74 | `__int7_pl3` | EMU387 `emu387.obj` | 7 號中斷處理程式（以 `IRETD` 返回），[0x52832] ≥ 3 時由 `crt_emu387_install_dos_vector` 安裝 |
| 0x4D7BC | `__ModF` | CLIB3S `amodf.obj` | 把 double 拆成整數與小數部分；FD2.LE 中沒有呼叫者，因同模組的 `__ZBuf2F` 被 `strtod` 用到而連結進來 |
