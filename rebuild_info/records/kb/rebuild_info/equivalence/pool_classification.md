# rebuild_info/equivalence/pool_classification.md

判斷者：agent
commit：0b6ff9c86

## L3-5 3:cd190162b34c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個 pool，由 `categorise()` 依名稱決定，不合規則就拋 `ValueError` | repo tools/program_analysis/build_call_graph.py:83-96；run 以 `categorise()` 分類 Ghidra 全部 1411 個函式，每個都得到 pool | 修改 | 原寫依「前綴 + lookup 命中 + 清單」；細節移到 crt 一節，補上不合規則時的行為 |
| `main` 沒有前綴，也屬於 fd2 | repo tools/program_analysis/build_call_graph.py:88-89；src src/life/main.c:55-55 main | 保留 | |

## L7-8 2:5b441b70b8d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式在三段連續範圍，CRT 與 AIL 互相交錯 | ghidra 0x10010 fd2_load_save_and_init_engine；ghidra 0x36AE7 fd2_ani_decoder_chunk_palette_fill_byte；ghidra 0x4DB84 fd2_get_password_answer_entry；repo rebuild_info/link/le_layout.md；run 依位址排列全部函式並標上 pool，遊戲函式是三段，CRT 分成六段、夾在 AIL 之間 | 修改 | 原寫四個 pool 全部互相交錯；遊戲函式沒有與別的 pool 交錯 |
| 還沒命名的函式看呼叫者、被呼叫者與 byte 內容 | repo tools/program_analysis/build_call_graph.py:83-96 | 保留 | |

## L12-17 6:1d7b3d6fe723

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| ail 的名稱含 `DLLLOAD.C` 模組 | repo tools/program_analysis/build_call_graph.py:76-85；repo tools/ail_extract/src_pool.py:14-21；ghidra 0x36107 DLL_read | 修改 | 原來只寫 `AIL_*`，漏掉 `DLLLOAD.C` 模組；又把 AIL3DIG、AIL3MDI 當成程式庫名稱，那是驅動程式檔的識別字串 |
| crt 的名稱與所屬程式庫 | repo tools/program_analysis/build_call_graph.py:90-95；repo rebuild_info/crt/lookup_9.5a.json；run 統計 lookup 204 筆的 `source_libs`，只有 CLIB3S、MATH387、EMU387 這幾個程式庫（3 筆同時也在 MATH3R、MATH3S） | 修改 | 原來列了 GRAPH，沒有任何函式來自它；補上 `crt_*`、`L_*`、`IF@*`、`__*` 前綴 |
| fd2 是遊戲函式與 `main` | repo tools/program_analysis/build_call_graph.py:88-89；src src/life/main.c:55-55 main | 保留 | |
| binary_artifact 是編譯器的對齊填充，不會執行 | run 列出 94 個 `binary_artifact_*` 的 byte 與引用，全是填充指令，沒有任何引用 | 保留 | |

## L19-27 7:7402b1abd15e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出一個 pool 的指令，結果要再挑開頭 | run `mcp__ghidra__search_functions(name_pattern="AIL_", limit=1000)`，有結果，但也列出 `fd2_score_item_candidate_tail_15983`；run `mcp__ghidra__search_functions(name_pattern="fd2_", limit=1000)`，列出 fd2_ 函式；run `mcp__ghidra__search_functions(name_pattern="binary_artifact_", limit=1000)`，94 筆 | 修改 | 原寫 `search_functions_enhanced(..., regex=true)` 的 total，實跑回 0 |
| crt 是其餘的函式 | repo tools/program_analysis/build_call_graph.py:83-96 | 保留 | |

## L31-33 3:c7cb972bc140

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清單、命名與模組見 inventory.md | repo rebuild_info/ail/inventory.md | 改成連結 | 原來列舉 mixer、sequencer 等內容，正本已有 |
| 暫存器的保存規則見 calling_convention.md | repo rebuild_info/ail/calling_convention.md | 改成連結 | 原來是純文字路徑 |
| `DLLLOAD.C` 由 src/ 編譯，其餘由 ailv3.lib 連結 | repo tools/program_analysis/build_call_graph.py:99-108；src src/ail/dllload.c:76-86 DLL_read；repo libs/ailv3/ailv3.lib | 修改 | 原來沒有寫 |

## L37-45 8:d436c801f288

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有函式來自 GRAPH.LIB | repo rebuild_info/crt/lookup_9.5a.json；run 統計 lookup 204 筆的 `source_libs`，沒有 GRAPH | 修改 | 原寫程式庫包含 GRAPH |
| 有對應目的檔的沿用 Watcom 名稱，沒有公開名稱的取 `L$1_*` | repo rebuild_info/crt/lookup_9.5a.json；ghidra 0x36D26 _nmalloc；ghidra 0x377C3 | 保留 | |
| `crt_*` 是 static 常式，`L_*` 是取得常數表位址的片段 | ghidra 0x36EBC crt_fopen_into_stream；ghidra 0x4DA53 L_CmpBigInt_pow10_table_getip_call；repo rebuild_info/crt/symbol_inventory.md | 修改 | 原來漏掉這一類 |
| `crt_equivalent_*` 也是程式庫的內容，重建版多出的四份沒有引用 | ext Watcom 9.5a CLIB3S.LIB 的 exit、crwdata 模組，MATH387S.LIB 的 __mtherr、matherr 模組；src src/crt/crt.c:41-44；run 重建版的連結 map 中這四個模組都在，三個 `crt_equivalent_*` 標成沒有引用，`crt_equivalent_matherr_default_return_zero` 標成只在本模組內被引用；src src/crt/crt.c:161-178 | 修改 | 原寫 byte 不符合任何 lib obj、必須重寫；目的檔的 byte 與原版相同。四份之間有一處引用：0x4D340 那一份跳到 0x4D8EA 那一份 |

## L47-52 6:6364a9a7fa85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式對應的模組與符號 | ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x3D26E crt_equivalent_fpe_default_handler；ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero；ext Watcom 9.5a 目的檔：exit 的 __null_int23_exit 是 C3，crwdata 的 _TEXT 是 C3，__mtherr 是 E9 加位移，matherr 是 55 89 E5 31 C0 5D C3 | 修改 | 新增的表；原來沒有寫它們是哪些模組 |

## L54-57 3:4ca0db983e8c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 也查 lookup 名稱，何時要加進 lookup | repo tools/program_analysis/build_call_graph.py:67-73,90-95 | 修改 | 工具內另一份清單 `PUBLIC_CRT_SYMBOLS` 已取消，只查 lookup |
| 函式細節與三角函數共用常式的歸屬見 symbol_inventory.md | repo rebuild_info/crt/symbol_inventory.md；ghidra 0x4C630 crt_emu387_int7_trig_worker_4c630 | 改成連結 | 原來是純文字路徑 |

## L61-62 2:4a150c101688

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 包括 C、手寫組語與沒有呼叫者的函式 | ghidra 0x4DB84 fd2_get_password_answer_entry；ghidra 0x360D8 fd2_chapter_event_handler_55__unref_sentinel | 修改 | 原來列舉存檔、法術等功能，程式行為的正本在 program_info，刪掉 |
| `fd2_noop_stub_*` 是合併結尾的片段 | ghidra 0x10B43 fd2_noop_stub_b43；ghidra 0x10C49 fd2_noop_stub_c49；ghidra 0x11011 fd2_noop_stub_1011；ghidra 0x11452 fd2_noop_stub_1452；ghidra 0x13994 fd2_noop_stub_13994 | 修改 | 原寫 shared-epilogue 或 tail-JMP stub；五個都是調整堆疊、還原暫存器再 RET，沒有 JMP |
| `main` 保留原名 | src src/life/main.c:55-55 main | 保留 | |

## L64-65 2:4e91adf9c904

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `_cstart_`、`__CMain` 屬 crt，由程式庫連結 | ghidra 0x3C964 _cstart_；ghidra 0x45D4B __CMain；repo rebuild_info/crt/lookup_9.5a.json | 保留 | |
| 流程見 overview.md | repo program_info/overview.md | 改成連結 | 原來重複列出呼叫鏈 |

## L71-73 3:4f38b16a49ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 AIL 的兩段有這種填充，範圍見 inventory.md | repo rebuild_info/ail/inventory.md；run 兩段範圍內的 107 個函式進入點全部對齊到 16 byte，94 個填充都在其中 | 改成連結 | 原寫 Watcom 9.5a 為了 hot function 對齊；其實是這兩段的每一個函式 |
| 沒有引用、不會落入、少數分成幾個函式 | run 檢查 94 個填充的引用與前一條指令：沒有任何引用，前一條不會落入（四個前面是同一段填充），94 個合成 90 段；ghidra 0x40162 binary_artifact_align_nop_40162 | 修改 | 補上分成幾個函式的情形 |

## L75-84 9:f52c311e6fee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每 6 byte 一組，EAX 與 EDX 的編碼交替，長度 1 到 15 | run 依這張表產生 90 段填充的 byte，與 FD2.LE 全部相同 | 修改 | 原來只列幾種編碼，漏掉 `8D 44 20 00`、`8D 54 22 00`、`8D 52 00`，也沒有寫組合的規則 |

## L86-87 2:478a77134411

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器內有這張編碼表 | ext Watcom 9.5a 的 WCC386.EXE 檔案位移 0x96198 起、WPP386.EXE 檔案位移 0xC7164 起，依次是長度 6、EAX 的六種編碼、長度 6、EDX 的六種編碼 | 修改 | 原來只說是編譯器插入，沒有依據 |
| `ailv3.lib` 保留這些 byte | run 在 `libs/ailv3/ailv3.lib` 搜尋 `8D 80 00 00 00 00 8D 92 00 00 00 00 90`，找到 11 處 | 修改 | 原寫重新編譯與連結時自動重生；填充在 AIL 的目的檔裡，由程式庫帶著 |

## L91-96 5:d92044f9f324

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結器依下一個區段的對齊補 `00`，不屬於任何 pool | ghidra 0x36CCF data_align_36ccf；ghidra 0x375B7 data_align_375b7；ghidra 0x45E35 align_fill_45e35；ext Watcom 9.5a 目的檔的區段對齊：memset 與 __stos 是 16 byte，sqrt387 與 emu387 是 4 byte | 修改 | 原寫通常對齊到 16 byte；多數模組要求的是 4 byte。原寫 `00` 不能反組譯，刪掉 |
| 另有三個 `align_fill_*` | ghidra 0x45E35 align_fill_45e35；ghidra 0x4CBCF align_fill_4cbcf；ghidra 0x4D461 align_fill_4d461 | 修改 | 原來沒有寫 |
| 列出 `data_align_*` 的指令 | run `mcp__ghidra__list_globals(name_substring="data_align_")`，34 筆 | 保留 | |

## L98-105 6:c82d0273d325

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩段編譯器填充 | ghidra 0x40354 data_align_40354_lea_nop_pad_12b；ghidra 0x41558 data_align_41558_lea_nop_pad_8b | 修改 | 原來把所有 `data_align_*` 說成連結器補的 `00` |
| `emu387` 模組內的填充 | ghidra 0x49D95 data_align_49d95 | 修改 | 同上 |
| `__int7` 本體內的 NOP | ghidra 0x4B99C data_align_nop3_within_int7_at_4b99c；ghidra 0x4C2F5 data_align_nop1_within_int7_at_4c2f5；ghidra 0x4C569 data_align_nop1_within_int7_at_4c569；ghidra 0x4C84B data_align_nop1_within_int7_at_4c84b | 保留 | |
| 0x535FE 的填充推論在模組組譯時就有 | ghidra 0x3E76C AIL_internal_timer_isr_master；ghidra 0x3E772 AIL_internal_timer_isr_master；ghidra 0x3E77E AIL_internal_timer_isr_master；ghidra 0x535FE data_align_535fe；run 查 0x535FC 與 0x53600 的引用，全部在 0x3E73E～0x3E863 之內 | 修改 | 原來被算進連結器補的 `00`；標明是推論 |

## L107-107 1:5f7c6916175f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不屬於函式的每一段見 code_coverage.md | repo rebuild_info/link/code_coverage.md | 改成連結 | 原來重複寫標籤分布的範圍，又說每個 byte 都歸屬於函式或填充是由 `tools/coverage/` 檢查的不變式；那個工具不檢查這一點 |

## L111-112 2:297c5dba1c5a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 256 段 stub 的位置與編碼 | ghidra 0x465F8-0x468F7 | 修改 | 原來沒有寫位置與 `INT 3` 的例外（`CC 90 C3`） |
| 屬於 `crt_dointr_invoke` 的本體與 `int386xa` 模組 | ghidra 0x465C5 crt_dointr_invoke；ext Watcom 9.5a CLIB3S.LIB 的 int386xa 模組，984 byte；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原寫在 `_DoINTR_` 的 893 byte 本體內；`_DoINTR_` 在 Ghidra 的本體是 74 byte |

## L114-115 2:c18e6663fe74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `int386` 到 stub 的路徑 | ghidra 0x36D98 int386；ghidra 0x3D726 int386x；ghidra 0x46520 __int386x_；ghidra 0x46557 crt_int386x_invoke | 修改 | 原寫用 `_DoINTR_` 切回 real mode 觸發；程式只是在保護模式執行 `INT N`，遊戲走的也不是 `_DoINTR_` |
| `_DoINTR_` 沒有呼叫者 | ghidra 0x4657B _DoINTR_；run 查 0x4657B 的引用，沒有 | 修改 | 同上 |
