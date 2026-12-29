# rebuild_info/equivalence/watcom_abi.md

判斷者：agent
commit：57c44b3fd

## L3-3 1:b9fb94458af9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式是 WPP386 的輸出；編譯器與選項見正本 | repo rebuild_info/original_compiler.md | 改成連結 | 原寫「編譯時偏向 `-3s`，或以函式級指定 `__cdecl`」，是給寫程式的建議而不是 FD2.LE 的事實；編譯器與選項的正本是 original_compiler.md |
| 呼叫慣例的名稱是 Ghidra 的名稱 | run 搜尋 WCC386.EXE、WPP386.EXE 的字串：有 `__cdecl`、`__pascal`、`__stdcall`、`__syscall`，沒有 `__watcall` | 修改 | 新增。原來把 `__watcall` 當成 Watcom 9.5a 的關鍵字 |

## L7-12 5:21a550837c01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器以 `-3r`／`-3s`、`-4r`／`-4s`、`-5r`／`-5s` 選擇暫存器或堆疊傳參數 | run 搜尋 WCC386.EXE、WPP386.EXE 的說明字串，六個選項都有 register／stack calling conventions | 修改 | 原寫「預設是 register」，找不到證據，不寫 |
| 遊戲函式以 `-3s` 編譯，在 Ghidra 都是 `__cdecl` | run 統計 Ghidra 全部函式的慣例：`fd2_` 函式與 `main` 都是 `__cdecl`；repo tools/fd2_build/build_fd2.py | 保留 | |
| 手寫組語函式也標成 `__cdecl`，有些以暫存器傳遞 | ghidra 0x36CBC；ghidra 0x4DCD5 fd2_tile_blit_24x24_remap | 保留 | |
| CRT 公開函式是 `__cdecl`，部分內部輔助函式是 `__watcall` | ghidra 0x3D270 __MemAllocator；ghidra 0x4D3CA __set_errno；ghidra 0x4D93C __CmpBigInt；ghidra 0x4D9E1 __Bin2String；run 逐一看標成 `__watcall` 的 CRT 函式與呼叫端：參數在 CALL 前放進 EAX、EDX、EBX | 修改 | 原來以位址範圍（0x4b400-0x4dfff 是浮點輔助函式、全為 watcall 加 `RET N`）推定，實際沒有任何 `__watcall` 函式以 `RET n` 返回 |
| 音效程式庫的 API 與 `_inner` 是 `__cdecl`；混音函式以自訂暫存器傳參數 | ghidra 0x47A38 AIL_internal_mix_finalize_00；ghidra 0x48676 AIL_internal_mix_loop_00；run 統計 110 個 `_inner` 函式全部是 `__cdecl`；run 列出 132 個混音函式的 custom storage：ESI、EDI、ECX、EBX、EDX | 修改 | 原寫 `_inner` 是 `__watcall`，不符 |

## L14-19 6:22152cc2ae92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__cdecl`：參數全在堆疊、由右到左、第一個在 `[ESP+4]`、呼叫者清除 | run 比對全部直接呼叫：推入的個數、`ADD ESP,n` 與被呼叫者的參數個數；ghidra 0x1541F fd2_execute_ai_offensive_spell | 保留 | |
| `__watcall`：依序 EAX、EDX、EBX，最多三個，沒有堆疊參數，以 `RET` 返回 | run 列出全部 `__watcall` 函式的返回指令、開頭與呼叫端；ghidra 0x4D79D；ghidra 0x36D53 | 修改 | 原寫第四個放 ECX、其餘放堆疊並由被呼叫者以 `RET N` 清除。FD2.LE 沒有這樣的函式可以佐證 |
| `__stdcall` 由被呼叫者清除，只有 `__CHK` 與 `__GRO` | ghidra 0x36CD7 __CHK；ghidra 0x36CE7 __GRO | 修改 | 原來漏了 `__GRO` |
| 整數與指標的回傳值在 EAX | ghidra 0x3D270 __MemAllocator；ghidra 0x15983 | 保留 | |

## L21-21 1:4f42a2227426

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一般函式保存 EBX、ESI、EDI、EBP，在堆疊探測之後先 `PUSH` | run 掃描 539 個以 `PUSH n`、`CALL __CHK` 開頭的函式：寫入這四個暫存器的都先保存，沒有例外 | 保留 | |
| 可以改動 EAX、ECX、EDX | run 同一次掃描：沒有函式在開頭保存 EAX、ECX、EDX | 保留 | |
| Ghidra 的 `__cdecl` 假設這四個暫存器不變 | ext Ghidra 安裝資料夾的 x86watcom.cspec，`__cdecl` 的 unaffected 清單是 EBP、ESI、EDI、EBX | 修改 | 新增，說明反編譯結果的限制 |

## L23-23 1:c9bf57bae88f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 `cdecl` 或等效的 `#pragma aux` 宣告的函式可改動 EBX，三個例子直接覆寫 | ghidra 0x3628B VMM_lock_range；ghidra 0x362F8 VMM_unlock_range；ghidra 0x3631F VMM_lock；repo rebuild_info/original_compiler.md | 修改 | 原來只寫 `cdecl`；兩種寫法的編譯結果相同，分不出原始碼用哪一種 |
| 這類函式是 43 個手寫組語與 `DLLLOAD.C` 的 18 個，src/ 以 `modify [eax ebx ecx edx]` 表達 | run 統計 src/ 中這個 `modify` 清單的宣告，61 個不同名稱；repo rebuild_info/original_compiler.md | 改成連結 | 原來在本檔另寫一份證據，正本是 original_compiler.md。43 個手寫組語函式的宣告是由呼叫點推論的，正文註明 |
| 音效程式庫的公開函式多數改動 EBX 而不還原 | ghidra 0x37EF1 AIL_set_USE16_ISR；ghidra 0x37F05-0x37F11 AIL_internal_log_decrement_nesting；repo rebuild_info/ail/calling_convention.md | 修改 | 新增並連到正本。原來只列 `DLLLOAD.C` 與手寫組語，會讓人以為 `AIL_` 函式保存 EBX |

## L27-27 1:8eb1525f1a18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可變參數函式一律 `__cdecl`，由呼叫者清除 | ghidra 0x36DC1 printf；run 列出 Ghidra 中含 `...` 的函式：printf、sprintf、fprintf、open | 保留 | |

## L31-51 20:8d0847f1bcbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳 double 的 C 入口是 `__cdecl`，結果在 EDX:EAX，沒有隱藏指標 | ghidra 0x3C6FC sqrt；ghidra 0x4D14C strtod；ghidra 0x4DB0A frexp；run 逐一看表中 17 個函式的返回指令與結尾，都是不帶數字的 `RET` | 保留 | |
| `sqrt` 等以 `FSTP`、`POP EAX`、`POP EDX` 結尾，其餘以 `MOV` 載入 | ghidra 0x3C6FC sqrt；ghidra 0x4D4DE log2；ghidra 0x4D53C _Scale10V | 修改 | 原寫全部都以 `FSTP` 加兩個 `POP` 結尾 |
| 17 個位址與簽章 | ghidra 0x3C885 cos；ghidra 0x3C898 sin；ghidra 0x3C914 tan；ghidra 0x45CC3 __math87_err；ghidra 0x49660 __math1err；ghidra 0x4968A __math2err；ghidra 0x4CCEE _matherr；ghidra 0x4D450 fabs；ghidra 0x4D4B8 log；ghidra 0x4D4CB log10；ghidra 0x4D4DE log2；ghidra 0x4D8F1 __log87_err；ghidra 0x4DB64 modf | 修改 | 補上漏列的 `log2` |

## L53-55 2:86066643f6a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__cnvs2d` 把 `strtod` 的結果存進 `*out` | ghidra 0x498B3 __cnvs2d | 保留 | |
| `IF@` 入口在 ST(0) 收參數與回傳 | ghidra 0x3C7B6；ghidra 0x4D464 | 保留 | |
| Ghidra 的 `__cdecl` 對 double 回傳會加一個回傳指標參數並後移其他參數，所以用 custom storage | run 以唯讀的 Ghidra 腳本讀 `__cdecl` 對 double 回傳值的儲存配置：`Stack[0x4]` 是回傳指標，int 參數移到 `Stack[0x8]`，double 參數移到 `Stack[0xc]` | 修改 | 原寫所有參數都多 4，對 double 參數不成立 |

## L59-66 6:57c3a6d079df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有關掉堆疊檢查的函式開頭都有探測，不論有沒有區域變數；只有遊戲函式有 | run 掃描全部 `CALL __CHK`，541 處都在遊戲函式；ghidra 0x205B4 fd2_check_battle_end_default_handler | 修改 | 原寫「Watcom CRT 在每個有 stack frame 的函式插入」。插入的是編譯器，沒有框架的函式也有 |
| framesize 比保存的暫存器加區域變數多 4 byte 以上 | run 對 539 個函式計算 framesize 與實際用量的差，4 到 48 byte | 修改 | 原寫 framesize 就是框架大小 |

## L68-75 7:bb53e7541799

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__CHK` 的四條指令 | ghidra 0x36CD7-0x36CE4 __CHK | 保留 | |

## L77-79 2:c5fa72da1e57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__STK` 先比下限，不夠時才比 SS，相同才溢位 | ghidra 0x36CEA-0x36D11；ghidra 0x52814 data_crt_stk_check_stack_limit；ghidra 0x52794 data_crt_stk_check_saved_ss | 修改 | 原來的比較順序與運算元寫錯 |
| 沒有溢位時不改動四個暫存器，`__STK` 只寫 EAX | ghidra 0x36CD7 __CHK；ghidra 0x36CEA __STK | 保留 | |
| 探測之後才是保存暫存器與配置區域變數 | ghidra 0x205BE-0x205C8；run 掃描 539 個函式的開頭 | 保留 | |

## L83-97 13:b883edb9205e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tools/frame/` 以 raw p-code 推算，不用 Ghidra 的框架資訊 | repo tools/frame/frame.py | 保留 | |
| 4377 個運算元；深度 4219 相同、158 未知 | run `python tools/frame/frame.py`，exit 0，全部檢查通過 | 保留 | |
| 510 筆不同或缺值，成因 189、32、131、146、12 | run `python tools/frame/frame.py`，exit 0 | 修改 | 原寫 527 筆並有「17 筆過時」一項；那些已經補回，現在是 0 |
| 0x1DDC9 存的是 −152，實際 −140 | ghidra 0x1DDC9；run `python tools/frame/frame.py`，exit 0 | 保留 | |

## L98-102 5:142d06437198

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 個沒有 RET 的函式分析結果是未知，已設成 0；只剩 `fd2_chapter_30_end` | commit 1cfc9cfda；ghidra 0x10010 fd2_load_save_and_init_engine；ghidra 0x25757 fd2_chapter_30_end；run 統計 Ghidra 中清除量未知的遊戲函式，只有 1 個 | 修改 | 原寫「本體沒有 RET 的 9 個函式」；本體沒有 RET 的遊戲函式有兩百多個，9 個指的是曾存成未知的 |
| 清除量不為 0 的 callee 只有 `__CHK`，其餘兩邊相同 | run `python tools/frame/frame.py`，exit 0：直接呼叫的清除量兩邊全部一致；ghidra 0x36CD7 __CHK | 保留 | |

## L103-114 12:650ec853f239

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 34 個間接呼叫經 7 張表，3 個沒有比例，清除量 0 | run `python tools/frame/frame.py`，exit 0；ghidra 0x2B0B9；ghidra 0x2B166；ghidra 0x36CBC | 保留 | |
| 候選目標由 fixup 段取得，唯一例外 `fd2_chapter_30_end` | run `python tools/frame/frame.py`，exit 0；repo tools/frame/frame.py | 保留 | |
| `exit`／`_exit` 的 4 個間接呼叫有 3 個候選 | ghidra 0x527D8-0x527E3；run `python tools/frame/frame.py`，exit 0 | 保留 | |
| 遊戲函式中只有 0x25F10 的間接呼叫存了參考，指向 `fd2_chapter_01_init`；全段 88 個位址、85 個函式 | ghidra 0x25F10 fd2_main_menu_dispatcher；ghidra 0x3231B fd2_chapter_01_init；run `python tools/frame/frame.py`，exit 0；run `python tools/coverage/coverage.py`，exit 0：遊戲函式的 34 個間接呼叫中 33 個沒有目標 | 修改 | 原寫「部分間接 `CALL`」，實際只有一處 |

## L115-128 14:c4958114324c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不少手寫組語函式把 EBP 換成別的值，其中 5 個 blit 函式之後還有以 EBP 為基底的運算元 | ghidra 0x4DCD5 fd2_tile_blit_24x24_remap；ghidra 0x4DD61；ghidra 0x4E454；ghidra 0x4E5BC；ghidra 0x4EA67 fd2_blit_glyph_1bpp_with_outline；ghidra 0x4E088 fd2_init_movement_range_floodfill；ghidra 0x4E20E fd2_pathfind_to_destination；run 反組譯帶 `MOV EBP,ESP` 的遊戲函式，之後又改寫 EBP 的有 19 個；run `python tools/frame/frame.py`，exit 0：`ebp-not-stack` 的 12 筆在 5 個函式 | 修改 | 原寫只有 5 個函式更換 EBP；5 個是更換後還有這種運算元的。又原寫 5 個都以 `MOV EBP,[EBP+0x14]` 更換，實際是 3 個，另一個是 `[EBP+0x1c]`，一個是清成 0 |
| 13 個片段帶著框架被進入，內部沒有堆疊運算元；`fd2_delay_400ms` 不在其中 | run `python tools/frame/frame.py`，exit 0：進入 0x353CC 時 ESP 是 0；ghidra 0x34BE7 fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x353CC fd2_delay_400ms | 修改 | 清單加了 `fd2_delay_400ms`，所以註明除它以外 |
| 322 條邊（52、270），中段目標 118；兩個例子的次數 | run `python tools/frame/frame.py`，exit 0；ghidra 0x10B46；ghidra 0x1317D | 修改 | 原寫 324（53、271）與 119 |
| 只有 0x10056 被以不同 ESP 進入，它呼叫 `printf` 後以 1 結束 | ghidra 0x10056-0x10060 fd2_load_save_and_init_engine；run `python tools/frame/frame.py`，exit 0 | 保留 | |
| 0x22BBE 從片段看是 0，從進入者看是 −20 | ghidra 0x15983；ghidra 0x22BBE；run `python tools/frame/frame.py`，exit 0 | 保留 | |

## L129-133 5:bf67d94376e5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三處都是 `PUSH` 後 `JMP`，`exit` 從進入時的 `[ESP]` 讀狀態碼，用 custom storage | ghidra 0x10060；ghidra 0x215F6；ghidra 0x45D95 __CMain；ghidra 0x36DE4-0x36DF3 exit | 保留 | |

## L137-145 8:dcb0277a07eb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 要逐一看函式與呼叫端 | run 統計各位址範圍的慣例，同一範圍內混有不同慣例 | 修改 | 取代原來依位址範圍列出的分布 |
| `__cdecl`、`__watcall`、`__stdcall` 的判定 | ghidra 0x36CD7 __CHK；ghidra 0x4D3CA __set_errno；run 列出全部以 `RET n` 結束的指令，只有 `__CHK`、`__GRO` 與 `__int7` 內部的一處 | 修改 | 原來有「`RET N` 加暫存器參數是 `__watcall`」的規則，FD2.LE 沒有這種函式 |
| 只有一條 `JMP` 的函式與目標相同 | ghidra 0x375B2 delay；ghidra 0x3DCCD __delay | 保留 | |
| 中斷處理程式以 `IRETD` 返回 | ghidra 0x49D74-0x49D94 __int7_pl3；ghidra 0x49D98-0x49DB3 __int7 | 保留 | |

## L147-151 4:7f6e34792b48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| EBX 沒保存就被覆寫不代表是參數 | ghidra 0x3628B VMM_lock_range | 保留 | |
| 參數個數以推入的個數為準，兩個例外 | ghidra 0x134C8；ghidra 0x134BD；ghidra 0x35635；ghidra 0x12263 fd2_tick_tile_event_animations；run 比對全部直接呼叫後的 `ADD ESP`，208 處清除不緊接，8 處緊接的是區域變數 | 修改 | 原來的規則是「參數個數等於各呼叫端 `ADD ESP` 的最大值除以 4」，遇到這兩種情形會算錯 |
| 被呼叫者可能不讀參數 | ghidra 0x205B4 fd2_check_battle_end_default_handler | 保留 | |

## L155-167 11:5c2692eb6bee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩張無參數章節表與呼叫點 | ghidra 0x25E3A main；ghidra 0x25E23 main；ghidra 0x25F10 fd2_main_menu_dispatcher；ghidra 0x260F5 fd2_main_menu_dispatcher；ghidra 0x51D71 data_fd2_chapter_init_handler_table；ghidra 0x51DE9 data_fd2_chapter_end_handler_table | 保留 | |
| 0x51B19 的 5 處呼叫 | ghidra 0x1197B fd2_game_main_loop；ghidra 0x1A94D；ghidra 0x1D8A0；ghidra 0x1D96C；ghidra 0x1D9FC；ghidra 0x51B19 data_fd2_chapter_post_action_handler_table | 保留 | |
| 0x51B91 的 8 處呼叫 | ghidra 0x1199C fd2_game_main_loop；ghidra 0x1712D；ghidra 0x19511；ghidra 0x1A85A；ghidra 0x1AC1A；ghidra 0x1D890；ghidra 0x1D95C；ghidra 0x1D9EC；ghidra 0x51B91 data_fd2_chapter_event_handler_table | 修改 | 原來只列 3 處 |
| 0x51D01 傳 3 個參數 | ghidra 0x1541F fd2_execute_ai_offensive_spell；ghidra 0x1D479 fd2_spell_selection_menu_main；ghidra 0x51D01 data_fd2_battle_spell_handler_table | 修改 | 參數名稱改成現在的名稱 |
| 0x523B9 傳 5 個參數，14 處呼叫 | ghidra 0x2B0B9；ghidra 0x2B166；ghidra 0x523B9 data_fd2_battle_spell_cast_cinematic_phase_handler_table；run 掃描引用這張表的 CALL：10 處與 4 處，都推 5 個參數、`ADD ESP,0x14` | 修改 | 新增，原來漏了這張表 |
| 0x5276A 的函式是手寫組語，資料指標在 ESI | ghidra 0x36CBC；ghidra 0x36B8A-0x36BB1；ghidra 0x36C13-0x36C2B；ghidra 0x5276A data_fd2_animation_ani_decoder_frame_dispatch_table | 修改 | 新增，原來漏了這張表 |

## L171-177 6:fe32e18772e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 片段以落入或跳躍進入，用進入者的框架 | run 列出每個片段的前一條指令與全部跳入點 | 保留 | |
| 26 個 `JMP` 有 `CALL_RETURN`，有些跳到真正的函式 | run 列出全部有 flow override 的指令；ghidra 0x10060；ghidra 0x35893 | 修改 | 原來寫成只有跳到片段的才有 |
| 還原時把內容寫回進入者的結尾，堆疊清理由編譯器產生 | repo rebuild_info/records/ghidra/no_src.tsv | 修改 | 原來有兩段重複的寫法建議，合成一段 |

## L179-194 16:5ff90297fe6f

commit：3166529773721ffcc2e08a1db357dd04be9258b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x10b43 | ghidra 0x10B43 fd2_noop_stub_b43；run 列出跳到 0x10B46 的指令 | 修改 | 原寫區域變數 0xC byte；其中 4 byte 是最後一個呼叫的參數 |
| 0x10c49 | ghidra 0x10C49 fd2_noop_stub_c49 | 修改 | 兩個進入者有 4 byte 區域變數，兩個沒有 |
| 0x11011、0x11452、0x114fb、0x13994 | ghidra 0x11011 fd2_noop_stub_1011；ghidra 0x11452 fd2_noop_stub_1452；ghidra 0x114FB fd2_set_runtime_char_evade；ghidra 0x13994 fd2_noop_stub_13994；run 列出每個片段的跳入點與落入者 | 修改 | 補上落入的進入者，並區分條件跳躍與 `JMP` |
| 0x15983、0x17ee8 | ghidra 0x15983 fd2_score_item_candidate_tail_15983；ghidra 0x17EE8 fd2_wrapper_clear_keyboard_buffer；ghidra 0x17EC8 | 修改 | 0x17ec8 是條件跳躍，原寫順序落入 |
| 0x21190、0x22bb7 | ghidra 0x21190 fd2_composite_then_animate_floating_damage；ghidra 0x22BB7 fd2_composite_battle_frame_zero；run 列出跳到 0x22BBE 的指令：12 個函式 22 處 | 修改 | 區分條件跳躍與 `JMP` |
| 0x35318、0x35c15 | ghidra 0x35318 fd2_wrap_cinematic_place_spawn_group_with_white_flash；ghidra 0x35C15 fd2_set_battle_anim_phase_to_1；ghidra 0x51A83 data_fd2_battle_cursor_overlay_mode；src src/include/battle.h:39；run 列出兩個片段的跳入點與落入者 | 保留 | |
| 0x353cc | ghidra 0x353CC-0x353D9 fd2_delay_400ms；ghidra 0x353C9；ghidra 0x35893；ghidra 0x34A09；ghidra 0x34BDD；src src/util/misc.c:411；run 列出跳入點與落入者，沒有 `CALL` 或 fixup 指向它 | 修改 | 新增，原來漏了這個共用結尾 |
| 0x37f05 | ghidra 0x37F05 AIL_internal_log_decrement_nesting；ghidra 0x54178 data_ail_log_call_depth；run 列出跳入點：9 個 `JMP`，另由 `AIL_set_USE16_ISR` 落入 | 保留 | |

## L198-198 1:b998574eda21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 byte，三個欄位的位移 | ghidra 0x4C630 crt_emu387_int7_trig_worker_4c630；run 讀 Ghidra 型別 `long_double_80` 的欄位與大小 | 修改 | 原寫是 Watcom C++ 的 `long double`；它是 387 的延伸精度格式 |
| 模擬器的歸屬見正本 | repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 原來在本檔重複說明 |

## L202-202 1:e02d4529d820

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以正式旗標實際編譯兩個編譯器，由 `test_type_layout` 與 `assert_probe.py` 固定 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；run `python tools/header_split/assert_probe.py`，RESULT: PASS，exit 0；repo tools/compiler_id/test_compiler_id.py；repo tools/header_split/assert_probe.py | 保留 | |

## L204-211 8:ff975b89d8b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| enum 的大小隨值域變動，兩個編譯器號性不同，`-ei` 只有 WCC386 有 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；repo tools/compiler_id/micro/layout.c | 修改 | 補上 2 byte 的值域界線（有負值時到 0x7FFF，沒有負值時到 0xFFFF） |
| enum 欄位與 `uint8` 欄位的指令相同，`switch` 是比較指令相同 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；repo tools/compiler_id/micro/layout.c | 修改 | 原寫 `switch` 也逐條相同；測試只比對它的比較指令 |
| enum 常數與字面常數不同的用法有三種，見正本 | repo rebuild_info/src_conventions.md | 修改 | 原寫兩種，正本列三種 |
| bitfield 的配置與讀寫指令 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；repo tools/compiler_id/micro/layout.c | 修改 | 補明 `SETNE` 只有 WPP386 產生 |
| pack(1) 奇數位移欄位直接做 word／dword 存取 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；repo tools/compiler_id/micro/layout.c | 保留 | |
| `offsetof` 是常數；typedef 斷言不產生內容，不成立時編譯失敗；陣列物件佔 1 byte | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；run `python tools/header_split/assert_probe.py`，RESULT: PASS，exit 0：真標頭的 `.obj` 是空的，位移與大小各改錯 1 都是 E035、沒有 `.obj`；repo tools/compiler_id/micro/dimok.c；repo tools/compiler_id/micro/dimneg.c | 保留 | |
| 匿名 union 可用，匿名 struct 只有 WCC386 接受 | run `python tools/compiler_id/test_compiler_id.py Dosbox.test_type_layout`，OK，exit 0；repo tools/compiler_id/micro/anon.c；repo tools/compiler_id/micro/anonst.c | 保留 | |

## L212-212 1:fa4cfed60d58

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `const` 的規定與實測見正本 | repo rebuild_info/src_conventions.md | 改成連結 | 原來重複寫了細節 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 64 位元整數（`long long`）的回傳方式 | run 搜尋 WCC386.EXE、WPP386.EXE 的字串，沒有 `__int64` 或 `long long` | 刪除 | 這個編譯器沒有這個型別 |
| C++ 成員函式的 `this` 放在哪裡 | run 看 Ghidra 全部遊戲函式的原型，沒有 `this` 參數 | 刪除 | 遊戲是 C 風格，用不到 |
| 呼叫慣例依位址範圍的分布與分類工具的 `pinned` 設定 | run 在 tools/ 搜尋，沒有這個工具；ghidra 0x41280 | 刪除 | 分布不符實際，工具不存在 |
| CRT 的 `delay` 以 `INT 0x21` 等中斷的處理 | run `python tools/frame/frame.py`，exit 0，走訪沒有遇到中斷；ghidra 0x375B2 delay | 刪除 | 走訪不會走到這種情形 |
| `__GETDS` 是共用片段 | ghidra 0x3CBC4 __GETDS；ghidra 0x49E15；ghidra 0x49EA0 | 刪除 | 它被兩個 `CALL` 呼叫，是一般函式 |
| 片段的 plate 都有「不可呼叫」的警告 | ghidra 0x22BB7 fd2_composite_battle_frame_zero；ghidra 0x34BE7 fd2_spawn_group_1_and_show_dialog_page_1 | 刪除 | 只有一部分有 |
| 「寫程式碼時的速查」一節 | ghidra 0x36CD7 __CHK | 刪除 | 與判斷規則重複 |
