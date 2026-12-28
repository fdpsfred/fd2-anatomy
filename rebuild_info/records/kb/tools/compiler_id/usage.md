# tools/compiler_id/usage.md

判斷者：agent
commit：bee356386

## L3-12 7:89889d70e2f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯在 DOSBox-X（-silent）內，經 dosbox_slots 排隊，主機不執行 Watcom | repo tools/compiler_id/compile.py:86-123 | 保留 | |
| 預設是正式建置的 9.5a，其他版本裝在旁邊的三個資料夾 | repo tools/compiler_id/compile.py:39-40,59-69；run `ls` Watcom 的上層資料夾，有 WATCOM_9.5、9.5a、9.5b、9.5c | 修改 | 原來沒有說其他版本要裝在哪裡 |
| 函式清單、__CHK、標籤取自快照，機器碼取自 FD2.LE，不需要開 Ghidra | repo tools/compiler_id/cid.py:128-145,263-275 | 修改 | 補上不需要開 Ghidra |
| 建置與 tag 的指令沒有資料就報錯 | repo tools/compiler_id/fpmodel.py:57-61；repo tools/compiler_id/compile.py:182-191；repo tools/compiler_id/fndiff.py:35-36 | 保留 | |
| 輸出在 workspace/compiler_id/，會編譯的指令不能同時跑 | repo tools/compiler_id/cid.py:21；repo tools/compiler_id/compile.py:130-138；repo tools/compiler_id/quirks.py:57-62；repo tools/compiler_id/driver.py:29-35；repo tools/compiler_id/test_compiler_id.py:1056-1061 | 修改 | 原來沒有提醒：編譯前會刪掉同一個 tag 上次的目的檔，測試也用同樣的資料夾 |

## L14-29 12:c82db47c1b43

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tag 三個字元的意思 | repo tools/compiler_id/compile.py:38-51,72-83 | 修改 | 原來寫在一段文字裡，改成表格 |
| 選項組的編號是 OPTSETS 的索引，共 24 組，16 以後都定義 FD2_PORTABLE_C | repo tools/compiler_id/compile.py:55-66,220-227；run 列出 OPTSETS，24 組，含 -DFD2_PORTABLE_C 的是 16～24 | 保留 | |
| 個別檔案的旗標在每一種編譯都加上 | repo tools/compiler_id/compile.py:148-172；repo tools/fd2_build/build_fd2.py:147-153 | 保留 | |

## L31-47 13:daee17af0cd4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼；某個檔編不過時 compile.py 仍是 0 | repo tools/compiler_id/compile.py:126-145,198-235 | 修改 | 原來沒有寫；只看結束碼會以為全部編過 |
| 五個 compile.py 指令產生的 tag | repo tools/compiler_id/compile.py:8-22,198-235；run `python tools/compiler_id/compile.py status`，exit 0 | 保留 | |
| 四個版本約 12 分鐘，每組選項約 2 分鐘 | run 先前的編譯紀錄：四個版本是 161、213、218、149 秒，選項組每組 118～167 秒 | 保留 | |
| --compilers 預設 KQ、--sets 指定選項組 | repo tools/compiler_id/compile.py:200-207 | 修改 | 補上 --sets |
| wppcheck.py 的旗標、加編的情形、略過的檔與結束碼 | repo tools/compiler_id/wppcheck.py:27-42,65-84,111-118；repo tools/fd2_build/build_fd2.py:105-106 | 修改 | 精簡；拿掉「去掉記憶體模型選項」，因為正式建置的旗標本來就沒有這種選項 |

## L49-71 21:e3f91d8563bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fndiff.py 的指令與旗標；不比較跳躍目的地與 fixup | repo tools/compiler_id/fndiff.py:1-26,92-116；run `python tools/compiler_id/fndiff.py` 不加、加 --all、加 --original，各 exit 0 | 保留 | |
| signedness.py 可以只給函式名 | repo tools/compiler_id/signedness.py:70-80 | 保留 | |
| survey.py 的五種用法與輸出檔 | repo tools/compiler_id/survey.py:240-276；run 文件上的五個 survey.py 指令（只把輸出改到別的資料夾），都是 exit 0 | 保留 | |
| diffcat.py 的三個指令與旗標 | repo tools/compiler_id/diffcat.py:64-211；run `diffcat.py hunks KAS QAS --min 3`、`count KAS QAS`、`sides KAS QAS`，都是 exit 0 | 修改 | 補上 --top |
| explain.py 的用法與 --rollcall 的結束碼 | repo tools/compiler_id/explain.py:50-79；run `explain.py KAS QAS --nearer a --tally`，exit 0；run `explain.py KAS QAS --nearer a --rollcall`，與紀錄差 3 個函式而 exit 1 | 修改 | 補上 --tally、--width 與結束碼 |
| units.py 的兩個指令 | repo tools/compiler_id/units.py:104-154；run `python tools/compiler_id/units.py clusters`，10 段、exit 0；run `python tools/compiler_id/units.py probe rsrc/rsrc.c spell/spellcin.c fd2_play_rising_pre_cast_effect`，單獨 85 條、合成 79 條、exit 0 | 保留 | |

## L73-98 22:8e320b00babd

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| micro.py 在 36 組選項下編譯，旗標的意思 | repo tools/compiler_id/micro.py:25-33,102-116；run 列出 MATRIX，36 組 | 修改 | 補上 --detectors 與 --no-build |
| datalay.py 的三個指令 | repo tools/compiler_id/datalay.py:1-20,181-193；run `datalay.py strings KAS QAS`、`consts KAS QAS`，都是 exit 0 | 保留 | |
| `fixwidth` 由 `test_compiler_id.py` 編譯，用在 `omf_386.md` | repo tools/compiler_id/micro/fixwidth.c；repo tools/compiler_id/test_compiler_id.py；run `python tools/compiler_id/test_compiler_id.py -k fixup_widths_of_near`，near 位址的欄位 4 bytes、far 6 bytes，exit 0 | 修改 | 新增的小型測試檔 |
| 其他小型測試檔由哪支程式編譯、用在哪份文件 | repo tools/compiler_id/test_compiler_id.py；repo tools/compiler_id/quirks.py；repo tools/compiler_id/fpmodel.py:42；repo tools/compiler_id/memmodel.py:39；repo tools/compiler_id/noprobe.py:386；repo rebuild_info/original_compiler.md:120,568-569；repo rebuild_info/equivalence/rules.md:75,195；repo rebuild_info/equivalence/watcom_abi.md:202；repo rebuild_info/src_conventions.md:156；repo rebuild_info/build_test/toolchain_quirks.md:7-14 | 修改 | 原來逐份描述內容，改成對應表；內容在檔案開頭的註解 |
| anonst、auxearly 是 WPP386 編不過，mixdecl 是 WCC386，dimneg 兩個都編不過 | repo tools/compiler_id/test_compiler_id.py；repo tools/compiler_id/micro/anonst.c:1-3；repo tools/compiler_id/micro/auxearly.c:1-3；repo tools/compiler_id/micro/mixdecl.c:1-2；repo tools/compiler_id/micro/dimneg.c:1-2 | 修改 | 原來散在各列與測試的說明中 |

## L100-118 17:d0aa76dcbaf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| noprobe.py 各指令的用途與輸出 | repo tools/compiler_id/noprobe.py:1-41,501-700；run `noprobe.py` 的 list、dump、live、live ebx、forms BAS P15 P16 P17 --micro、dir、dist、rollcall，都是 exit 0 | 修改 | 只留用途；判定的方法在程式的 docstring，結果在 original_compiler.md |
| asmdecl.py 的三個指令、--no-build 與指定函式 | repo tools/compiler_id/asmdecl.py:1-28,185-190,301-323；run `python tools/compiler_id/asmdecl.py --rollcall`，failures 0、exit 0 | 保留 | |
| 兩個 rollcall 有問題時以 1 結束 | repo tools/compiler_id/noprobe.py:657-665；repo tools/compiler_id/asmdecl.py:310-315 | 修改 | 原來沒有寫結束碼 |

## L120-136 15:43564b84b63b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| dllload.py 的旗標與結束碼 | repo tools/compiler_id/dllload.py:7-26,91-120 | 保留 | |
| memmodel.py 的三個指令 | repo tools/compiler_id/memmodel.py:1-31,263-268；run `python tools/compiler_id/memmodel.py orig`，564 個函式、載入 ES 的 0 個、exit 0 | 保留 | |
| fpmodel.py 的兩個指令 | repo tools/compiler_id/fpmodel.py:140-166；run `python tools/compiler_id/fpmodel.py options`，exit 0；run `python tools/compiler_id/fpmodel.py order`，147 個模組與 map 次序相同、exit 0 | 保留 | |
| quirks.py、driver.py 的用途 | repo tools/compiler_id/quirks.py:1-31；repo tools/compiler_id/driver.py:1-10 | 保留 | |
| strings_scan.py、traces.py 的指令與旗標 | repo tools/compiler_id/strings_scan.py:45-59；repo tools/compiler_id/traces.py:156-165；run `strings_scan.py` 與 `traces.py` 的 runtime、init、tables、repeats，都是 exit 0 | 保留 | |

## L138-150 12:236964cdbea6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比較兩個編譯器用 K、Q，看重建版用 BAS；C 開頭的不能讀整份 src/ | repo tools/compiler_id/omf.py:338-390；repo tools/compiler_id/compile.py:41-48；run 以 omf.functions 讀既有的 CAS 建置，64 個目的檔中 3 個（ANISPELL、CHEVT1、CHEVT2）被拒絕，KAS 與 BAS 沒有 | 修改 | 原寫「只有不含 const 資料與帶初值區域陣列的檔讀得了」；實際只有以取位址的方式引用那段資料時才拒絕 |
| field/chend2.c 在區塊中間宣告變數，WCC386 編不過；各工具遇到它的反應 | src src/field/chend2.c:912-916 fd2_chapter_27_end；repo tools/compiler_id/micro/mixdecl.c:1-2；repo tools/compiler_id/survey.py:268-269；repo tools/compiler_id/asmdecl.py:216-219；repo tools/compiler_id/noprobe.py:480-491 | 保留 | |
| ail/dllload.c 以 WPP386 編不過，哪些工具略過它 | repo tools/compiler_id/compile.py:159-163；repo tools/compiler_id/asmdecl.py:214-217；repo tools/compiler_id/noprobe.py:486-488；run `compile.py status`，P 與 Q 的建置都列出 DLLLOAD 有錯誤 | 保留 | |
| 以 c7ec6828 的 worktree 比較整份 src/ | commit c7ec6828；repo tools/compiler_id/cid.py:128-136；repo rebuild_info/original_compiler.md:3-5 | 保留 | |
| 距離隨 src/ 改變，nearer_wcc.tsv 是寫下時的紀錄 | repo tools/compiler_id/explain.py:67-79；run `explain.py KAS QAS --nearer a --rollcall`，列出 3 個不再偏向的函式 | 保留 | |
| asm_decl.tsv 的距離量自 26981e16，17 個檔、42 處 | commit 26981e16；commit 4455108f；run 讀 4455108f 的 cpp_fixes.json，17 個檔、count 合計 42；repo tools/compiler_id/data/asm_decl.tsv:4 | 保留 | |
| 沒有堆疊探測的函式距離沒有意義，彙總分開列 | repo tools/compiler_id/survey.py:89-111；repo tools/compiler_id/data/no_probe.tsv:1-4 | 保留 | |
| 函式的範圍；接進另一個函式入口的只算到入口 | repo tools/compiler_id/cid.py:150-172；ghidra 0x205B4-0x205BD fd2_check_battle_end_default_handler；ghidra 0x1F81E-0x1F881 fd2_load_and_fade_in_cinematic_image | 修改 | 精簡；跳躍表與填充的細節在 omf.py 的 docstring |
| 偵測器的「哪一邊」是觀察，micro.py 才回答產不產生得出 | repo tools/compiler_id/signatures.py:3-7；repo tools/compiler_id/micro.py:1-8 | 修改 | 原寫「在任何寫法與選項下」；micro.py 只測它的測試檔與 36 組選項 |
| live 把 CALL 當成只寫入 EAX，高半部的讀取會誤報 | repo tools/compiler_id/noprobe.py:180-203；run `noprobe.py live ebx`，唯一標出的是 0x21D0D 的高半部讀取 | 保留 | |

## L152-159 6:ae8a82024e65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| -k Unit 也包含 JumpsAndUnits | run 以 unittest 的 loader 列出 -k 各名稱選到的測試：Unit 選到 Unit 43 項與 JumpsAndUnits 5 項 | 修改 | 原來沒有說明 -k 是比對名稱的一部分 |
| 只有 Dosbox 需要 DOSBox-X；LinkOrder 沒有建置就略過 | repo tools/compiler_id/test_compiler_id.py:1028-1061；repo tools/compiler_id/test_compiler_id.py:51-1026 | 保留 | |
| 全部跑十幾分鐘 | run 先前的完整執行，1010 秒 | 修改 | 原寫「數分鐘」 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| tools/compiler_id/data/cpp_fixes.json | 只存在於 commit 4455108f，正文寫明要從那個 commit 取出；現在的資料夾沒有這個檔 |
