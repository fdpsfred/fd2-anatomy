# tools/compiler_id/usage.md

判斷者：agent
commit：611ec9ae1

## L3-12 7:89889d70e2f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯在 DOSBox-X（-silent）內，經 dosbox_slots 排隊，主機不執行 Watcom | repo tools/compiler_id/compile.py:86-123 | 保留 | |
| 預設是正式建置的 9.5a，其他版本裝在旁邊的三個資料夾 | repo tools/compiler_id/compile.py:39-40,59-69；run `ls` Watcom 的上層資料夾，有 WATCOM_9.5、9.5a、9.5b、9.5c | 修改 | 原來沒有說其他版本要裝在哪裡 |
| 函式清單、__CHK、標籤取自快照，機器碼取自 FD2.LE，不需要開 Ghidra | repo tools/compiler_id/cid.py:128-145,263-275 | 修改 | 補上不需要開 Ghidra |
| 建置與 tag 的指令沒有資料就報錯 | repo tools/compiler_id/fpmodel.py:57-61；repo tools/compiler_id/compile.py:182-191；repo tools/compiler_id/fndiff.py:35-36 | 保留 | |
| 輸出在 workspace/compiler_id/，會編譯的指令不能同時跑 | repo tools/compiler_id/cid.py:21；repo tools/compiler_id/compile.py:130-138；repo tools/compiler_id/quirks.py:57-62；repo tools/compiler_id/driver.py:29-35；repo tools/compiler_id/test_compiler_id.py:1110-1115 | 修改 | 原來沒有提醒：編譯前會刪掉同一個 tag 上次的目的檔，測試也用同樣的資料夾 |

## L14-29 12:cc67604e2468

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tag 三個字元的意思；`B` 只有 `BAS` | repo tools/compiler_id/compile.py:38-51,72-83,200-219 | 修改 | 原來寫在一段文字裡，改成表格；補上 `B` 沒有其他版本與選項組，`--compilers` 也不收 `B` |
| 選項組的編號是 OPTSETS 的索引，共 24 組，16 以後都定義 FD2_PORTABLE_C | repo tools/compiler_id/compile.py:55-66,220-227；run 列出 OPTSETS，24 組，含 -DFD2_PORTABLE_C 的是 16～24 | 保留 | |
| 個別檔案的旗標在每一種編譯都加上 | repo tools/compiler_id/compile.py:148-172；repo tools/fd2_build/build_fd2.py:148-154 | 保留 | |

## L31-47 13:0ab45248c17b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼；某個檔編不過時 compile.py 仍是 0 | repo tools/compiler_id/compile.py:126-145,198-235；run `python tools/compiler_id/compile.py src --versions 0ABC`，KAS 的 CHEND2 與 QAS 的 DLLLOAD 編不過，exit 0；run `compile.py src --compilers X`、`survey.py XYZ BAS`、`fndiff.py nope`，都是 exit 1；run `noprobe.py live zzz`，exit 2 | 修改 | 原來沒有寫；只看結束碼會以為全部編過。旗標錯由 argparse 以 2 結束，不認得的 tag、字母與函式名由程式自己以 1 結束 |
| 五個 compile.py 指令產生的 tag | repo tools/compiler_id/compile.py:8-22,198-235；run `python tools/compiler_id/compile.py status`，exit 0；run `python tools/compiler_id/compile.py build`，64 個檔、exit 0，status 列出 BAS 64 個目的檔、0 個錯誤 | 保留 | |
| 四個版本約 12 分鐘，兩個編譯器每組選項約 3 分鐘 | run `python tools/compiler_id/compile.py src --versions 0ABC`，四個版本是 186、199、161、139 秒，共 687 秒、exit 0；run `python tools/compiler_id/compile.py options --compilers KP --sets 1,15,16,17`，每組 166、165、176、174 秒、exit 0 | 修改 | 原寫每組約 2 分鐘 |
| --compilers 預設 KQ、--sets 指定選項組 | repo tools/compiler_id/compile.py:200-207；run `python tools/compiler_id/compile.py options --compilers KP --sets 1,15,16,17`，只編譯這 4 組，每組 128 個、exit 0 | 修改 | 補上 --sets |
| wppcheck.py 的旗標、加編的情形、略過的檔與結束碼 | repo tools/compiler_id/wppcheck.py:27-42,65-84,111-118；repo tools/fd2_build/build_fd2.py:106-107；run `python tools/compiler_id/wppcheck.py`，84 次編譯、有訊息的 0 個、exit 0 | 修改 | 精簡；拿掉「去掉記憶體模型選項」，因為正式建置的旗標本來就沒有這種選項 |

## L49-71 21:e3f91d8563bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fndiff.py 的指令與旗標；不比較跳躍目的地與 fixup | repo tools/compiler_id/fndiff.py:1-26,92-116；run `python tools/compiler_id/fndiff.py` 不加、加 --all、加 --original，各 exit 0 | 保留 | |
| signedness.py 可以只給函式名 | repo tools/compiler_id/signedness.py:70-80 | 保留 | |
| survey.py 的五種用法與輸出檔 | repo tools/compiler_id/survey.py:240-276；run 文件上的五個 survey.py 指令（只把輸出改到別的資料夾），都是 exit 0；run `python tools/compiler_id/survey.py KAS QAS --by-file` 與 `python tools/compiler_id/survey.py KAS QAS --against K0S`，印出逐檔的表與 KAS、K0S 不同的函式，寫出 survey_KAS_QAS.tsv，exit 0 | 保留 | |
| diffcat.py 的三個指令與旗標 | repo tools/compiler_id/diffcat.py:64-211；run `diffcat.py hunks KAS QAS --min 3`、`count KAS QAS`、`sides KAS QAS`，都是 exit 0 | 修改 | 補上 --top |
| explain.py 的用法與 --rollcall 的結束碼 | repo tools/compiler_id/explain.py:50-79；run `explain.py KAS QAS --nearer a --tally`，exit 0；run `explain.py KAS QAS --nearer a --rollcall`，與紀錄不一致而 exit 1 | 修改 | 補上 --tally、--width 與結束碼 |
| units.py 的兩個指令 | repo tools/compiler_id/units.py:104-154；run `python tools/compiler_id/units.py clusters`，10 段、exit 0；run `python tools/compiler_id/units.py probe rsrc/rsrc.c spell/spellcin.c fd2_play_rising_pre_cast_effect`，單獨 85 條、合成 79 條、exit 0 | 保留 | |

## L73-98 22:8e320b00babd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| micro.py 在 36 組選項下編譯，旗標的意思 | repo tools/compiler_id/micro.py:25-33,102-116；run 列出 MATRIX，36 組；run `python tools/compiler_id/micro.py loops`，列出每個偵測器在 36 組中命中幾組、exit 0；run `python tools/compiler_id/micro.py arith --show`，印出兩個編譯器的指令、exit 0 | 修改 | 補上 --detectors 與 --no-build |
| datalay.py 的三個指令 | repo tools/compiler_id/datalay.py:1-20,181-193；run `datalay.py strings KAS QAS`、`consts KAS QAS`，都是 exit 0；run `python tools/compiler_id/datalay.py micro`，36 組選項下 DUP.TXT 在 WCC386 都是 1 份、在 WPP386 都是 3 份、exit 0 | 保留 | |
| `fixwidth` 由 `test_compiler_id.py` 編譯，用在 `omf_386.md` | repo tools/compiler_id/micro/fixwidth.c；repo tools/compiler_id/test_compiler_id.py；run `python tools/compiler_id/test_compiler_id.py -k fixup_widths_of_near`，near 位址的欄位 4 bytes、far 6 bytes，exit 0 | 修改 | 新增的小型測試檔 |
| 其他小型測試檔由哪支程式編譯、用在哪份文件 | repo tools/compiler_id/test_compiler_id.py；repo tools/compiler_id/quirks.py；repo tools/compiler_id/fpmodel.py:42；repo tools/compiler_id/memmodel.py:39；repo tools/compiler_id/noprobe.py:386；repo rebuild_info/original_compiler.md:120,568-569；repo rebuild_info/equivalence/rules.md:75,196；repo rebuild_info/equivalence/watcom_abi.md:203；repo rebuild_info/src_conventions.md:156；repo rebuild_info/build_test/toolchain_quirks.md:7-14 | 修改 | 原來逐份描述內容，改成對應表；內容在檔案開頭的註解 |
| anonst、auxearly 是 WPP386 編不過，mixdecl 是 WCC386，dimneg 兩個都編不過 | repo tools/compiler_id/test_compiler_id.py；repo tools/compiler_id/micro/anonst.c:1-3；repo tools/compiler_id/micro/auxearly.c:1-3；repo tools/compiler_id/micro/mixdecl.c:1-2；repo tools/compiler_id/micro/dimneg.c:1-2 | 修改 | 原來散在各列與測試的說明中 |

## L100-118 17:d63706d0744a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| noprobe.py 各指令的用途與輸出，--micro 讀 `noprobe.py micro` 的結果 | repo tools/compiler_id/noprobe.py:1-41,501-700；run `noprobe.py` 的 list、dump、live、live ebx、forms BAS P15 P16 P17 --micro、dir、dist、rollcall，都是 exit 0；run `python tools/compiler_id/noprobe.py micro`，43 組選項、兩個編譯器共 82 格讀得到，WPP386 含 -d2 或 -d3 的 4 格有 omf.py 不讀的紀錄 0xC3，exit 0；run 之後執行 `python tools/compiler_id/noprobe.py forms BAS P15 P16 P17 --micro`，exit 0 | 修改 | 只留用途；判定的方法在程式的 docstring，結果在 original_compiler.md |
| asmdecl.py 的三個指令、--no-build 與指定函式 | repo tools/compiler_id/asmdecl.py:1-27,177-182,293-315；run `python tools/compiler_id/asmdecl.py --rollcall`，failures 0、exit 0；run 呼叫 asmdecl.default_targets，68 個手寫組語函式中有 43 個 | 修改 | 原寫 --each 對每個手寫組語函式各做一次；實際只做被帶堆疊探測的函式呼叫的那些 |
| 指定函式時五種宣告各建置一次 | repo tools/compiler_id/asmdecl.py:9-15,40,65-92,311-326；run test_compiler_id.py 的 test_asmdecl_edits_a_function_with_a_portable_twin，修正前失敗、修正後通過；run `python tools/compiler_id/asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite`，五批各 128 個，印出 14 個與 20 個呼叫者在兩個編譯器、五種宣告下的距離，587 秒、exit 0 | 保留 | |
| --each 現在會停在 field/chend2.c | repo tools/compiler_id/asmdecl.py:204-211；run `python tools/compiler_id/asmdecl.py --each`，在 field/chend2.c(916) 的 E1058 停下、exit 1 | 修改 | 原來只寫在「判讀時要知道的事」 |
| 兩個 rollcall 有問題時以 1 結束 | repo tools/compiler_id/noprobe.py:657-665；repo tools/compiler_id/asmdecl.py:302-307 | 修改 | 原來沒有寫結束碼 |

## L120-136 15:43564b84b63b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| dllload.py 的旗標與結束碼 | repo tools/compiler_id/dllload.py:7-26,91-120；run `python tools/compiler_id/dllload.py`，18 個函式的距離都是 0、exit 0 | 保留 | |
| memmodel.py 的三個指令 | repo tools/compiler_id/memmodel.py:1-31,263-268；run `python tools/compiler_id/memmodel.py orig`，564 個函式、載入 ES 的 0 個、exit 0；run `python tools/compiler_id/memmodel.py micro`，不加 -m 與 -mf 的目的檔相同、-ms 才載入 ES、exit 0；run `python tools/compiler_id/memmodel.py matrix`，36 組選項逐組列出載入 ES 的函式數、exit 0 | 保留 | |
| fpmodel.py 的兩個指令 | repo tools/compiler_id/fpmodel.py:140-166；run `python tools/compiler_id/fpmodel.py options`，exit 0；run `python tools/compiler_id/fpmodel.py order`，147 個模組與 map 次序相同、exit 0 | 保留 | |
| quirks.py、driver.py 的用途 | repo tools/compiler_id/quirks.py:1-31；repo tools/compiler_id/driver.py:1-10；run `python tools/compiler_id/quirks.py`，exit 0；run `python tools/compiler_id/driver.py --versions 0ABC`，四個版本都是 .c 執行 C 編譯器，.cpp、.cc、.cxx 執行 C++ 編譯器，exit 0 | 保留 | |
| strings_scan.py、traces.py 的指令與旗標 | repo tools/compiler_id/strings_scan.py:45-59；repo tools/compiler_id/traces.py:156-165；run `strings_scan.py` 與 `traces.py` 的 runtime、init、tables、repeats，都是 exit 0 | 保留 | |

## L138-151 13:261a1a6d8f7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比較兩個編譯器用 K、Q，看重建版用 BAS；C 開頭的不能用來比較整份 src/ 的函式 | repo tools/compiler_id/omf.py:343-395,504-600；repo tools/compiler_id/compile.py:41-48；run 以 cid.object_functions 讀既有的 CAS 建置，64 個目的檔中 16 個被拒絕：omf.functions 拒絕 3 個（ANISPELL、CHEVT1、CHEVT2），omf.pieces 拒絕 13 個；run `python tools/compiler_id/datalay.py strings CAS PAS`，exit 0 | 修改 | 原寫「只有不含 const 資料與帶初值區域陣列的檔讀得了」；有些含這種資料的檔仍讀得了。沒有符號的資料以取位址的方式引用時由 omf.functions 拒絕，有符號的 const 資料會被當成函式、由 omf.pieces 拒絕。只讀資料的 datalay.py 不受影響 |
| field/chend2.c 在區塊中間宣告變數，WCC386 編不過；各工具遇到它的反應 | src src/field/chend2.c:912-916 fd2_chapter_27_end；repo tools/compiler_id/micro/mixdecl.c:1-2；repo tools/compiler_id/survey.py:268-269；repo tools/compiler_id/asmdecl.py:208-211；repo tools/compiler_id/noprobe.py:480-491；run `python tools/compiler_id/survey.py KAS QAS --by-file`，KAS 編不過的檔列出 field/chend2.c；run `python tools/compiler_id/noprobe.py forms KAS`，「KAS: field/chend2.c did not compile」、exit 1；run `python tools/compiler_id/asmdecl.py --each`，在 chend2.c(916) 停下、exit 1；run `python tools/compiler_id/asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite`，最後的 did not compile 列出 WCC386 的 field/chend2.c、exit 0 | 修改 | 補上 asmdecl.py 指定函式時不會停 |
| ail/dllload.c 以 WPP386 編不過，哪些工具略過它 | repo tools/compiler_id/compile.py:159-163；repo tools/compiler_id/asmdecl.py:206-209；repo tools/compiler_id/noprobe.py:486-488；run `compile.py status`，P 與 Q 的建置都列出 DLLLOAD 有錯誤；run `python tools/compiler_id/survey.py KAS QAS --by-file`，QAS 編不過的檔列出 ail/dllload.c；run `python tools/compiler_id/asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite`，最後的 did not compile 列出 WPP386 的 ail/dllload.c、exit 0 | 修改 | 補上 asmdecl.py 指定函式時的反應 |
| anidec.c、blitspr.c、table.c 以 9.5 的兩個編譯器都編不過，9.5a 到 9.5c 都可以 | run `python tools/compiler_id/compile.py src --versions 0ABC` 之後 `python tools/compiler_id/compile.py status`，K0S、Q0S 列出 ANIDEC、BLITSPR、TABLE，K 與 Q 的 A、B、C 三個版本沒有；run 讀 K0S 與 Q0S 的編譯訊息，三個檔都是組譯錯誤「Invalid indirect memory operand」 | 修改 | 原來沒有寫 |
| 以 c7ec6828 的 worktree 比較整份 src/ | commit c7ec6828；repo tools/compiler_id/cid.py:128-136；repo rebuild_info/original_compiler.md:3-5 | 保留 | |
| 距離隨 src/ 改變，nearer_wcc.tsv 是寫下時的紀錄 | repo tools/compiler_id/explain.py:67-79；run `explain.py KAS QAS --nearer a --rollcall`，目前偏向 WCC386 的有 14 個，紀錄有 60 個，列出沒有紀錄的 1 個與不再偏向的函式 | 保留 | |
| asm_decl.tsv 的距離量自 26981e16，17 個檔、42 處 | commit 26981e16；commit 4455108f；run 讀 4455108f 的 cpp_fixes.json，17 個檔、count 合計 42；repo tools/compiler_id/data/asm_decl.tsv:4 | 保留 | |
| 沒有堆疊探測的函式距離沒有意義，彙總分開列 | repo tools/compiler_id/survey.py:89-111；repo tools/compiler_id/data/no_probe.tsv:1-4 | 保留 | |
| 函式的範圍；接進另一個函式入口的只算到入口 | repo tools/compiler_id/cid.py:150-172；ghidra 0x205B4-0x205BD fd2_check_battle_end_default_handler；ghidra 0x1F81E-0x1F881 fd2_load_and_fade_in_cinematic_image | 修改 | 精簡；跳躍表與填充的細節在 omf.py 的 docstring |
| 偵測器的「哪一邊」是觀察，micro.py 才回答產不產生得出 | repo tools/compiler_id/signatures.py:3-7；repo tools/compiler_id/micro.py:1-8 | 修改 | 原寫「在任何寫法與選項下」；micro.py 只測它的測試檔與 36 組選項 |
| live 把 CALL 當成只寫入 EAX，高半部的讀取會誤報 | repo tools/compiler_id/noprobe.py:180-203；run `noprobe.py live ebx`，唯一標出的是 0x21D0D 的高半部讀取 | 保留 | |

## L153-160 6:5d5cc2857227

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| -k Unit 也包含 JumpsAndUnits | run 以 unittest 的 loader 列出 -k 各名稱選到的測試：Unit 選到 Unit 46 項與 JumpsAndUnits 5 項 | 修改 | 原來沒有說明 -k 是比對名稱的一部分 |
| 只有 Dosbox 需要 DOSBox-X；LinkOrder 沒有建置就略過 | repo tools/compiler_id/test_compiler_id.py:1082-1115；repo tools/compiler_id/test_compiler_id.py:51-1080 | 保留 | |
| 需要 DOSBox-X 的測試以 detached.py 在獨立的行程執行 | repo tools/rewrite_run/detached.py:1-23；repo tools/compiler_id/test_compiler_id.py:1107-1115 | 修改 | 原寫「依專案規定」，沒有指出規定在哪裡、怎麼執行；改成連到工具的說明 |
| 全部跑十幾分鐘 | run `python tools/compiler_id/test_compiler_id.py`，82 項全部通過、沒有略過的，762 秒、exit 0；run 先前的完整執行，1010 秒 | 修改 | 原寫「數分鐘」 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| tools/compiler_id/data/cpp_fixes.json | 只存在於 commit 4455108f，正文寫明要從那個 commit 取出；現在的資料夾沒有這個檔 |
