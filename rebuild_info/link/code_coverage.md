# FD2.LE 程式碼物件的函式涵蓋

FD2.LE 唯一的程式碼物件是 object 1（LE object table 中唯一帶可執行旗標 0x0004 的 object，見
`le_layout.md`）。本文件記錄 Ghidra 的函式是否涵蓋其中全部程式碼，以及不屬於任何函式的每一段
byte 是什麼。檢查工具是 `tools/coverage/`（見其 `_index.md`），重跑即得現況。

Ghidra MCP 的 `find_code_gaps` 對本程式無效：Ghidra 的 LE loader 沒有把任何記憶體區塊標成可執行，
這個工具只掃可執行區塊，所以回傳 0 筆、等於沒掃。

## 結論

- **全部遊戲程式碼都在遊戲函式內。** 遊戲函式（`fd2_` 開頭的函式與 `main`）的本體只含指令；
  跳出遊戲函式本體的流程（跳躍、呼叫、落入下一段）全部落在某個函式內的指令起點；整個程式中指向
  遊戲程式碼的 LE fixup 全部指向遊戲函式的入口。不屬於任何函式的 byte 沒有一段是遊戲程式碼
  （逐段判斷見下表）。
- **object 1 的每一條指令都屬於某個函式。** 不屬於任何函式的只有資料（對齊填充、CRT／AIL 的常數表
  與跳躍表、字串）與少數未定義 byte。
- **遊戲函式本體內沒有任何 fixup 指向程式碼**：遊戲取用程式位址全部經由 object 2 的分派表
  （例如 `fd2_game_main_loop` 的 `CALL dword ptr [EAX*0x4 + 0x51b19]`）。這些間接呼叫的目標不在
  指令裡（Ghidra 在少數間接呼叫上存的流程參考只是表中的一個候選，見
  `rebuild_info/equivalence/watcom_abi.md`「Ghidra 的堆疊框架資訊」）。間接呼叫能到達的遊戲程式碼也都在函式內，依據是一個前提加一個檢查過的事實：前提是
  程式存放的每個程式位址都有 LE fixup（wlink 為每個可重定位的位址產生 fixup；工具不檢查這一點），
  事實是指向遊戲程式碼的 fixup 全部是遊戲函式入口。
- **共用尾碼**：遊戲函式跳到其他遊戲函式中段的流程，全部落在另一個遊戲函式內的指令起點（例如
  `fd2_noop_stub_b43`、`fd2_set_runtime_char_evade` 這類被多個函式落入或跳入的尾段）。這段程式碼只
  屬於它所在的函式一次，以指令位址為鍵就不會重複計算。除了呼叫非遊戲函式的入口，遊戲函式跳進
  非遊戲程式碼的流程只有 `fd2_delay_ms`（0x375B2）這個 thunk 跳到 CRT `__delay` 的入口。

## 不屬於任何函式的範圍

每段列出內容與引用者；「引用」指 Ghidra 的參考或 LE fixup。判斷一律「不是遊戲程式碼」，理由寫在
最後一欄。沒有任何遊戲函式的流程或 fixup 指向下列範圍。

| # | 範圍 | byte | 內容 | 引用者 | 判斷依據 |
|---|---|---|---|---|---|
| 1 | 0x10000..0x1000F | 16 | `data_crt_obj1_head_int3_trap_nop_pad`：`CC EB FD` + 13 個 `90` | CRT 版權字串 0x3C9D4 處的指標（fixup，指向 0x10003）；另有 6 筆對 0x10000 的 Ghidra 參考都沒有 fixup：遊戲函式 0x17AD6、0x26178（見下文），CRT／AIL 的 `__LastFree` 0x3D493、`AIL_internal_voc_dispatcher_v2` 0x41973／0x41994、`AIL_internal_mix_dispatch_sample` 0x493C9（都是數值 0x10000 的立即數） | 與 CLIB3S `cstart.obj` 的 BEGTEXT 段逐 byte 相同（該段公開符號 `___begtext` 在偏移 3） |
| 2 | 0x360FF..0x36106 | 8 | 未定義：`20 20 00 00 20 20 00 00` | `crt_equivalent_lx_header_reader`（0x3634D）與 `crt_equivalent_lx_module_loader`（0x3648B）以 dword 讀 0x360FF、0x36103（有 fixup） | 被 CRT 等價函式當資料讀 |
| 3 | 0x36CCF | 1 | `data_align_36ccf`：`00` | 無 | 對齊填充 |
| 4 | 0x375B7..0x375BF | 9 | `data_align_375b7`：全 `00` | 無 | 對齊填充 |
| 5 | 0x377A1..0x377A3 | 3 | `data_align_377a1`：全 `00` | 無 | 對齊填充 |
| 6 | 0x3C6F9..0x3C6FB | 3 | `data_align_3c6f9`：全 `00` | 無 | 對齊填充 |
| 7 | 0x3C776..0x3C7B5 | 64 | `data_crt_trig387_pi_extended_const_table`（32）+ `data_crt_trig387_sin_octant_dispatch_table`（`pointer[8]`） | `IF@SIN`、`IF@TAN`（有 fixup） | CRT 常數表與跳躍表 |
| 8 | 0x3C962..0x3C963 | 2 | `data_align_3c962`：`00 00` | 無 | 對齊填充 |
| 9 | 0x3C966..0x3C9DD | 120 | Watcom 版權字串（114）、`data_crt_initial_ds_selector_snapshot`（2）、`"con"` 字串（4） | `_cstart_` 寫、`__GETDS` 讀 DS 快照；`__exit_with_msg` 取 `"con"`（有 fixup） | CRT 資料 |
| 10 | 0x3CF6F | 1 | `data_align_3cf6f`：`00` | 無 | 對齊填充 |
| 11 | 0x3D26F | 1 | `data_align_3d26f`：`00` | 無 | 對齊填充 |
| 12 | 0x3DD08..0x3DD0F | 8 | `data_align_3dd08`：全 `00` | 無 | 對齊填充 |
| 13 | 0x3E722..0x3E723 | 2 | `data_align_3e722`：`00 00` | 無 | 對齊填充 |
| 14 | 0x3FDA5..0x3FDAF | 11 | `data_align_3fda5`：全 `00` | 無 | 對齊填充 |
| 15 | 0x40334..0x4035F | 44 | 兩張 AIL 跳躍表（各 `pointer[4]`）+ `data_align_40354_lea_nop_pad_12b`（`LEA` 形式的 NOP，以資料存放） | `AIL_internal_dig_driver_configure`（有 fixup）；NOP 段無 | AIL 跳躍表與對齊填充 |
| 16 | 0x41547..0x4155F | 25 | 未定義 `90` + AIL 跳躍表（`pointer[4]`）+ `data_align_41558_lea_nop_pad_8b` | `AIL_internal_minimum_sample_buffer_size_inner`（有 fixup） | AIL 跳躍表與對齊填充 |
| 17 | 0x4180C..0x41833 | 40 | AIL 跳躍表 `data_ail_voc_dispatcher_v2_chunk_type_jump_table`（`pointer[10]`） | `AIL_internal_voc_dispatcher_v2`（有 fixup） | AIL 跳躍表 |
| 18 | 0x41DB7..0x41DBF | 9 | `data_align_41db7`、`data_align_41dbf_inter_fn_zero_byte`：全 `00` | 無 | 對齊填充 |
| 19 | 0x45120..0x4531F | 512 | `data_ail_dig_pitch_bend_freq_scale_lookup_uint32_127`（`uint[127]`）+ 未定義 4 byte `00 62 00 00` | `AIL_internal_dig_apply_pitch_bend`（有 fixup）；Ghidra 另記一筆 0x45640 讀 0x4531C 的參考 | AIL 資料表 |
| 20 | 0x45E35 | 1 | 未定義 `00`（標籤 `align_fill_45e35`） | 無 | 對齊填充 |
| 21 | 0x4651F | 1 | `data_align_4651f`：`00` | 無 | 對齊填充 |
| 22 | 0x46AA4..0x46AC8 | 37 | 字串 `0123456789abcdefghijklmnopqrstuvwxyz` | `utoa`（有 fixup） | CRT 字串 |
| 23 | 0x46B4D..0x46B71 | 37 | 同上字串 | `ultoa`（有 fixup） | CRT 字串 |
| 24 | 0x47635..0x47A37 | 1027 | 未定義 3 byte `00` + 兩張 AIL mixer 分派表（各 `pointer[128]`） | `AIL_internal_mix_dispatch_format`、`AIL_internal_mix_dispatch_sample`、`AIL_internal_register_mix_globals`（有 fixup） | AIL 分派表 |
| 25 | 0x499FA..0x49D73 | 890 | 2 byte `00` 對齊，接著是 EMU387 `emu387.obj` 的 `_TEXT` 開頭資料：預設狀態字、常數庫（174）、x87 opcode 分派表（`pointer[176]`） | `__int7`（有 fixup） | CRT 資料。`emu387.obj` 的 `__int7` 在段內偏移 0x39C、FD2.LE 0x49D98，所以段起點是 0x499FC |
| 26 | 0x49D95..0x49D97 | 3 | `data_align_49d95`：`87 DB 90`（`XCHG EBX,EBX; NOP`） | 無 | `__int7_pl3` 與 `__int7` 之間的對齊填充 |
| 27 | 0x4CBCF | 1 | 未定義 `00`（標籤 `align_fill_4cbcf`） | 無 | 對齊填充 |
| 28 | 0x4D33D..0x4D33F | 3 | `data_align_4d33d`：全 `00` | 無 | 對齊填充 |
| 29 | 0x4D44F | 1 | `data_align_4d44f`：`00` | 無 | 對齊填充 |
| 30 | 0x4D461..0x4D463 | 3 | 未定義全 `00`（標籤 `align_fill_4d461`） | 無 | 對齊填充 |
| 31 | 0x4D7BA..0x4D7BB | 2 | `data_align_4d7ba`：`00 00` | 無 | `cvt.obj`（`__cvt`）與 `amodf.obj`（`__ModF`）之間的對齊填充 |
| 32 | 0x4D939..0x4D93B | 3 | `data_align_4d939`：全 `00` | 無 | 對齊填充 |
| 33 | 0x4DA58..0x4DB07 | 176 | `data_crt_inline_pow10_table_inside_Bin2String_body` | 無 Ghidra 參考 | CRT 常數表，位於 `L_Bin2String_alt_72_getip_call` 與 `L_Bin2String_alt_127_getip_landing` 之間 |
| 34 | 0x4DB62..0x4DB63 | 2 | `data_align_4db62`：`00 00` | 無 | 對齊填充 |

## 函式本體內的非指令 byte

只出現在 CRT 的 `__int7`（EMU387 軟體浮點模擬器）：本體內有它自己的分派表與常數（已定義資料），
以及 0x4BA37..0x4BA86 的 80 個未定義 byte。後者內容像指令（`53 8A 78 09 51 66 8B 48 08…`），
但沒有任何流程、參考或 fixup 指向它，是 `emu387.obj` 內走不到的部分。

Ghidra 對 `__int7`（0x49D98..0x4CBCD）內部的定義有已知的不準確，刻意不整理：

- 指令被定義成資料：0x4A915、0x4AAD5..0x4ACC7、0x4ADFA..0x4AEE9、0x4AF12..0x4AF72、0x4C33C..0x4C354（例如 0x4A915 的 `E9 9A F4 FF FF`）。
- 跳躍表被反組譯成指令：0x4AF7B、0x4B184（0x4B17C `JMP CS:[EBX*4+0x4b184]` 讀的表）。
- 常數被反組譯成指令：0x4BF35、0x4BF3A 是 10 byte 延伸精度常數 +1/5（0x4BF36..0x4BF3F）的前半。
- 名稱與內容不符的標籤：0x4BF3B（常數的後半，不是 INT3 填充）、0x4BD47（32 個 dword 的遮罩，不是 16 個）、0x4C2F5 與 0x4C569（只有第 1 個 byte 是 NOP，其後是延伸精度常數）；各標籤的實際內容寫在 `rebuild_info/records/data/_unowned_object1.md`。
- 以 EBP 存取 EMU387 狀態區塊（0x53924 起）、Ghidra 沒有建立引用的指令，例如 0x49F57、0x49F68、0x4A114、0x4A12C、0x4AFA7..0x4AFC2、0x4B435（`rebuild_info/records/data/object2_00053924.md`）。

不整理的理由：EMU387 由 `wlink` 從 Watcom 的 `EMU387.LIB` 原樣連結（[`wlink_settings.md`](wlink_settings.md)），src/ 沒有對應的程式碼，重建版的 `__int7` 與 Ghidra 怎麼定義它無關；上列標籤都已在資料點名的紀錄中處置成 `外部`，點名通過；本節的涵蓋率判斷也不依賴這些定義（範圍屬於 `__int7`，不是遊戲程式碼）。要改正就得把含 57 個間接 `JMP` 的整個中斷處理程式重新反組譯並逐段核對，沒有任何工作會用到結果。

## 遊戲函式中沒有 fixup 的參考

下列遊戲函式的參考指向程式碼物件，但指令內沒有 LE fixup 存著該目標，所以運算元不是位址，是
Ghidra 分析時誤建的參考。它們不影響涵蓋率。

| 函式 | 指令 | 指向 | 數值的實際意義 |
|---|---|---|---|
| `fd2_wait_n_bios_ticks` | 0x17AD6 `ADD EAX,0x10000` | 0x10000 | BIOS 計時（0x46C 的 16 位元值）倒轉時補上 65536 |
| `fd2_tick_summon_spell_setup_pre_animation_8slot` | 0x26178 `MOVSD` | 0x10000 | 從 0x523E1 複製的資料值 0x10000（0x523E1 沒有 fixup） |
| `fd2_load_save_and_init_engine` | 0x103BE `PUSH 0x32a00` | 0x32A00 | `fwrite` 的筆數，207360 byte = `FD2.TMP` 的大小 |
| `fd2_load_portrait_to_cache` | 0x110A3 `PUSH 0x32a00` | 0x32A00 | `malloc` 的大小（同上） |
| `fd2_restore_portrait_cache_from_tmp` | 0x29136 `PUSH 0x32a00` | 0x32A00 | `malloc` 的大小（同上） |
| `fd2_restore_portrait_cache_from_tmp` | 0x29149 `PUSH 0x32a00` | 0x32A00 | `fread` 的筆數（同上） |
| `fd2_play_final_chapter_30_ending` | 0x2C449 `PUSH 0x36b00` | 0x36B00 | `malloc` 的大小，224000 byte |
| `fd2_play_final_chapter_30_ending` | 0x2C45A `PUSH 0x36b00` | 0x36B00 | `memset` 的長度（同上） |

`fd2_ail_set_alloc_fnptr`（0x3615E）與 `fd2_ail_set_free_fnptr`（0x3616E）指向 `malloc`／`free` 的
參考也沒有直接的 fixup，但指令的 fixup 存的是全域指標 0x52758／0x5275C，Ghidra 是順著指標內容建出
這兩筆參考，不是誤建。

## 夾在資料之間的 CRT 函式

下列 CRT 函式位在資料或對齊填充之間，沒有一般的直接呼叫，身分由對應的 Watcom lib obj 逐 byte 確認
（obj 中的 fixup 欄位除外）。對照表見 `../crt/lookup_9.5a.json`。

| 位址 | 函式 | 來源 obj | 說明 |
|---|---|---|---|
| 0x3CBCC | `__init_387_emulator` | EMU387 `386inite.obj` | 5 byte thunk，`JMP __sys_init_387_emulator`；XI 初始化表 0x539C4 指向它（`../crt/symbol_inventory.md`） |
| 0x3CBD1 | `__fini_387_emulator` | EMU387 `386inite.obj` | 5 byte thunk，`JMP __sys_fini_387_emulator`；YI 結束表 0x539E2 指向它 |
| 0x49D74 | `__int7_pl3` | EMU387 `emu387.obj` | 7 號中斷處理程式（以 `IRETD` 返回），[0x52832] ≥ 3 時由 `__sys_init_387_emulator` 安裝 |
| 0x4D7BC | `__ModF` | CLIB3S `amodf.obj` | 把 double 拆成整數與小數部分；FD2.LE 中沒有呼叫者，因同模組的 `__ZBuf2F` 被用到而連結進來 |
