# tools/asm_align/_index.md

判斷者：agent
commit：c4349225f

## L3-5 2:b4274ab4545e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 關卡比對組語版的指令序列，版面差異要與例外紀錄吻合 | repo tools/asm_align/asm_align.py:496-615,780-851；run `python tools/asm_align/asm_align.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，68 個函式 fail=0、exit 0 | 修改 | 原把組語版定義成「整個本體內嵌組語」；`fd2_noop_ret_pad` 是空函式、沒有內嵌組語，改寫成「src/ 中的組語版函式」 |
| 兩支建置腳本連結成功後執行，不通過就是建置失敗 | repo tools/fd2_build/build_fd2.py:419-428；repo tools/fd2_play/build_replay.py:244-253 | 修改 | 原寫「每次建置都跑」；有些建置不跑，另列一節 |
| 名單與例外是判斷者的紀錄，工具只比對與點名；寫法依據在 ADR | repo tests/asm_align/_index.md；repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md；repo tools/asm_align/asm_align.py:750-767 | 保留 | |

## L7-15 9:35d1d6185180

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `asm_align.py`：`build_gate()`、`asm_functions()` 的用途，其他工具也用 `Image` 與 `rebuild_side()` | repo tools/asm_align/asm_align.py:120-149,221-273,685-687,854-871；repo tools/ail_extract/verify_lib.py:60；repo tools/func_io/test_func_io.py:479 | 修改 | 補上其他工具也使用的兩個介面；改動它們會影響別的工具 |
| `rules.md` 是比對規則 | run 從本文件移出「兩邊」與「判定」兩節寫成同資料夾的 `rules.md`，逐句重新核對 | 修改 | 原來規則全寫在索引；索引只留用途與指引 |
| `OrigBodies.java` 唯讀讀出本體區段 | repo tools/asm_align/OrigBodies.java:1-58；repo tools/asm_align/asm_align.py:303-341 | 保留 | |
| 三份測試資料各對應哪種建置 | repo tools/asm_align/testdata/flow_exceptions_asm.tsv；repo tools/asm_align/testdata/flow_exceptions_merge.tsv；repo tools/asm_align/testdata/noreturn_crt.tsv；run 以 `--records tools/asm_align/testdata/flow_exceptions_asm.tsv` 對試做的 `asm` 建置跑關卡，68 個函式 fail=0 | 修改 | 刪去每份紀錄逐筆記了什麼，那些寫在檔案的 `reason` 欄 |

## L19-26 7:560f689c376d

commit：7c71ae04d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用法行的旗標與預設值 | repo tools/asm_align/asm_align.py:99-104,877-889；run 本節的命令以各旗標實跑：`--records`、`--noreturn`、`--tag`、`--ghidra` 都生效 | 修改 | 原來用法行少 `--noreturn`、`--ghidra`、`--program`，也沒有寫 `--tag` 的預設值 |
| 報告位置與建置腳本的 tag | repo tools/asm_align/asm_align.py:848-853,865-867 | 修改 | 原寫 tag 是「路徑」；實際是把路徑以 `_` 連接 |
| 結束碼 0、1、2 | repo tools/asm_align/asm_align.py:890-895；run 目前建置 exit 0，例外紀錄不合的 exit 1，理由空白的不會返回名單 exit 2，`--ghidra http://127.0.0.1:1` exit 2 | 保留 | |
| 輸入無法判定時結束碼是 2、不寫報告；包括檔案不存在、EXE 不是 LE 檔 | repo tools/asm_align/asm_align.py:783-797,848-853,890-895；run `python tools/asm_align/test_asm_align.py` 的 CommandLine 兩項通過：EXE 不存在、EXE 不是 LE 檔、map 不存在都印 cannot judge、exit 2；run `--records nofile.tsv`，cannot judge，沒有產生報告 | 修改 | 原來檔案不存在時是未處理的例外、結束碼 1，工具已修正 |

## L30-33 3:d561e84d4346

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版的檔案與從 Ghidra 讀的內容 | repo tools/asm_align/asm_align.py:276-341；repo tools/program_analysis/data_audit/parse_le_fixup.py:69 | 保留 | 細節移到 `rules.md` |
| 沒有要走訪的函式時不需要 Ghidra | repo tools/asm_align/asm_align.py:796-801 | 保留 | |
| 重建版需要 EXE、map、`obj/`；兩支建置腳本都加 `option map` 與 `option statics` | repo tools/asm_align/asm_align.py:221-226；repo tools/fd2_build/build_fd2.py:219-220；repo tools/fd2_play/build_replay.py:115-116 | 保留 | |

## L37-46 9:20a81209e7c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `gate` 參數的三種值與 `--no-gate` | repo tools/asm_align/asm_align.py:854-871；repo tools/fd2_build/build_fd2.py:342-359,444-448；repo tools/fd2_play/build_replay.py:184-189 | 修改 | 補上命令列的 `--no-gate` |
| 涵蓋率版編譯可攜 C 版、`-ep` 多一個 `CALL __PRO`，一律不跑 | repo tools/fd2_play/build_replay.py:175-181,249 | 修改 | 原寫涵蓋率版的組語版也多一個 `CALL __PRO`、都在第一條指令之後不同；現在的涵蓋率版帶 `-DFD2_PORTABLE_C`，裡面沒有組語版 |
| 可攜 C 版（`c` 邊）不跑 | repo tools/timing/timing.py:102-115；repo tools/func_io/func_io.py:836 | 保留 | |
| 區塊涵蓋率版不跑，改比對 `_TEXT` | repo tools/wgd/blockcov.py:490-535,553-582 | 修改 | 刪去 fixup 怎麼比的步驟；「與正式建置比對」改成與不插樁的建置，它是另外建置的同一份 src/ |
| 試做建置的 src 複本不跑，由測試以自己的紀錄跑 | repo tools/src_ghidra_refine/proto_asmalign_build.py:325,351-355,442-452；repo tools/asm_align/test_asm_align.py:109-164；run 以正式紀錄對試做的 `asm` 建置跑關卡：`pixels_decode_rle` 有一筆未記錄、一筆過期，沒有點名問題；run `python tools/asm_align/test_asm_align.py` 的 test_variants_without_gate 驗證同一件事，通過 | 修改 | 原寫理由是「另外包裝的組語版不在名單」；`wrapped_edits()` 現在是空的（要包裝的函式 src/ 都已有組語版），不通過的原因是那個函式搬到獨立的原始檔 |
| 從 commit 重建的主線建置不跑 | repo tools/shared_cache/shared_cache.py:273-300；repo tools/fd2_build/build_fd2.py:350-353 | 修改 | 原來沒有列 |
| 只供工具或測試取用的建置 | repo tools/asm_align/test_asm_align.py:162；repo tools/code_compare/test_code_compare.py:108,136,607,698,1203；repo tools/dosbox_slots/test_dosbox_slots.py:481-484,533-535；repo tools/key_timing/test_key_timing.py:116 | 修改 | 原寫「目前有三處」卻列了四項，也漏了這些與 `test_asm_align.py` 自己的 static 建置；改成表格、不寫處數 |

## L50-60 10:f594adc68ced

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 報告的四種行首、每個函式最多列 8 筆序列不同，以及 Ghidra 沒有單一同名函式時的寫法 | repo tools/asm_align/asm_align.py:303-341,804-839 | 修改 | 原來只寫四種行首，好像每一筆都會列出；補上 8 筆的上限，以及不屬於這四種的失敗 |
| 序列不同、未記錄、過期時各怎麼處理 | repo tools/asm_align/asm_align.py:813-845；repo tests/asm_align/_index.md；run 少了對應紀錄時報 `UNRECORDED` 與 `STALE`、exit 1 | 修改 | 補上過期紀錄的處理，原來只說明另外三種 |
| 點名的五種問題 | repo tools/asm_align/asm_align.py:750-767,793-804 | 修改 | 原來名稱散在「判定」與「測試」兩節，集中在這裡 |

## L64-68 4:ac30fe48bdd6

commit：7c71ae04d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 DOSBox-X、Watcom 與 Ghidra；每次清空測試資料夾、從目前的 src/ 重建 | repo tools/asm_align/test_asm_align.py:1-21,63-65,118-173 | 修改 | 刪去「55 項」與逐項的測試內容；補上會清空的資料夾 |
| 測試的指令 | run `python tools/asm_align/test_asm_align.py`，Ran 57 tests、OK、exit 0（522 秒），其中正式建置與 replay 建置的關卡都是 68 個函式 fail=0，少了名單的建置報 68 個點名問題而失敗 | 保留 | |
| 測試涵蓋的情形寫在檔案開頭與各測試的 docstring | repo tools/asm_align/test_asm_align.py:1-34,191-1295 | 修改 | 原來在索引逐項重述 |
| 試做建置的目錄與另外兩支測試共用，一次只有一支使用，其他的等它結束 | repo tools/src_ghidra_refine/proto_asmalign_build.py；repo tools/timing/test_timing.py；repo tools/func_io/test_func_io.py；repo tools/asm_align/test_asm_align.py；run `test_proto_asmalign_build.py`，3 項通過：占用時另一個行程的建置會等待，占用者結束後才開始，三支測試都在清空自己的資料夾之前先占用 | 修改 | 原寫不要同時跑兩份；現在由建置目錄的鎖排隊 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試建置哪些版本、每一類測試驗收什麼、注入哪些錯誤 | repo tools/asm_align/test_asm_align.py:1-40,185-1257 | 刪除 | 索引不寫測試內容，docstring 已有。原文也有過時處：static 版的第二個全域現在是 `data_fd2_graphics_blit_row_count`；C 版與 replay 版寫的 17 個函式，現在是名單上的全部 68 個 |
| C 編譯器替 static 寫整個宣告的例子 | repo tools/fd2_build/wlink_map.py:1-40 | 刪除 | 正本是 `tools/fd2_build/_index.md` 的 `wlink_map.py` 一列，`rules.md` 改成連結 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| fd2_build_exe | 關卡報告的資料夾名稱（正式建置的 tag），不是程式中的名稱 |
| fd2_play_exe | 關卡報告的資料夾名稱（replay 建置的 tag），不是程式中的名稱 |
