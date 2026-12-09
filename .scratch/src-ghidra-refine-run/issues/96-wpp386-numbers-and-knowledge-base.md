# 96: 改用 WPP386（十一）：重跑逐函式比較，知識庫、ADR 與 src/ 註解同步

Status: resolved
Blocked by: 95

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 6 項與第 5 項第 5 步。

1. `tools/compiler_id/survey.py` 等在改用後重跑，數字更新到 `rebuild_info/original_compiler.md`；「重建版以 WCC386 建置」、「重建版用 `-ms`」、`dllload.c`「重建版對這個檔也用 `-ms`」等段落改寫成現況；`data/nearer_wcc.tsv` 等隨 src/ 變動的紀錄依工具的點名處理。
2. 逐檔讀過再改、只寫結論：`link/wlink_settings.md`、`link/le_layout.md`、`link/omf_386.md`、`link/_index.md`、`quickstart.md`、`verification.md`、`build_test/playtest_bugs.md`、`equivalence/rules.md`、`crt/fid_match.md`、`rebuild_info/_index.md`、`GLOSSARY.md`、ADR 0001、src/ 註解中寫 wcc386 的檔、`build_fd2.py` 與 `build_replay.py` 的註解、相關工具的 `_index.md`。寫到 `CONST2` 的段落改成 WPP386 的資料排列（規劃 T11）。
3. `rg -i wcc386` 在 src/、知識庫與工具的 `_index.md` 剩下的每一處都是刻意保留的（`dllload.c`、兩個編譯器的比較、歷史證據），逐處確認。

`build_test/toolchain_quirks.md` 與第 3 階段的提示在第 97 張。

## Acceptance criteria

- [x] `original_compiler.md` 的數字來自改用後的重跑，`tools/compiler_id/` 的測試與點名通過
- [x] 上列每個檔已同步，沒有「重建版以 WCC386 建置」之類過時的說法
- [x] [第 80 張](80-build-with-wpp386.md)的驗收條件逐項確認（本票與第 97 張完成後把它設為 resolved）

## Comments

- 第 89 張已經改掉的部分（不必重做）：`original_compiler.md`「記憶體模型」的資料擺放表（WPP386 在 flat 下把不是陣列的 `const` 物件放進 `_TEXT`）與「沒有分辨力的項目」的第一點、`DLLLOAD.C` 一節「重建版對這個檔…」那一句；`src_conventions.md` 的 enum 轉型規定；`build_fd2.py` 的註解。「重建版用 `-ms`」那一段與 `link/wlink_settings.md` 的旗標表、`-m` 的說明也已改成現況（`wlink_settings.md` 的節標題「wcc386 編譯旗標」沒有動）。`original_compiler.md` 中描述量測方式的句子（「重建版以 WCC386 建置」、建置旗標含 `-ms`）與數字是換編譯器前量的，留給本票重量後改寫。`rebuild_info/records/data/` 有二十多份資料物件紀錄引用已刪除的規定標題「enum 常數用在有號比較時要轉型」並寫「9.5a 把沒有負值成員的 enum 常數當成無號」（那是 WCC386 的行為，WPP386 沒有，見 `src_conventions.md` 現在的條文）；逐份改寫留給本票。本票改寫時要與[第 98 張](98-wpp386-const-objects-in-code-segment.md)的結論一致。
- 第 93 張交接：`fd2_blit_animated_tile_at_pos` 已改寫成原版的 16 位元遮罩（`MOV AX`／`AND AH,3`／`MOVZX`），`tools/compiler_id/data/nearer_wcc.tsv` 中它的 `mask_literal` 那一列寫的成因已不存在；重跑逐函式比較時以 `explain.py --nearer a --rollcall` 點名，依結果更新或刪除這一列。

## Answer

- **對照建置改用 small 模型**：重建版的旗標現在是 flat 模型，WCC386 在 flat 模型下把 `const` 資料與區域陣列的初值放在 `_TEXT` 開頭並以位址引用，`tools/compiler_id/` 的 `omf.functions` 不接受這種目的檔。`compile.py` 新增兩個編譯器字母 `K`／`Q`（WCC386／WPP386 另加 `-ms`，`--compilers KQ`），整份 src/ 比較兩個編譯器一律用它們；重建版自己對原版的距離用 `BAS`（照建置的方式）。`asmdecl.py` 改用 `K`／`Q`，`asmdecl.py` 與 `noprobe.py` 略過 WPP386 編不過的 vendor 檔 `ail/dllload.c`。
- **重跑的數字**（`original_compiler.md`）：重建版實際的建置 168 個函式與原版相同、距離總和 20733。兩個編譯器的對照（都加 `-ms`）：WCC386 144／24186、WPP386 166／20743，偏向 WCC386 的 61 個、偏向 WPP386 的 229 個。迴圈、位元組比較、差異段分類、堆疊探測數值、四個版本、9 組選項、沒有堆疊探測的函式對可攜 C 的距離（3294）都已更新；字串常數的份數與依位址的分布不變。
- **成因紀錄**：`data/nearer_wcc.tsv` 移除 10 個不再偏向 WCC386 的函式、新增 9 個（逐一讀過差異段），另有 7 個保留的函式因為 src/ 改過而重讀並改寫備註；`explain.py KAS QAS --nearer a --rollcall` 通過。`asmdecl.py --rollcall`、`noprobe.py rollcall` 通過，`dllload.py` 18 個函式距離全為 0。
- **宣告實驗**：`data/asm_decl.tsv` 的距離欄是寫下決定時的實驗（在沒有宣告的 src/ 上逐一加上），保留不動；文件補上在現在的 src/ 上逐一拿掉宣告的結果，並註明兩個實驗的條件。
- **以 WPP386 實測後改寫的編譯器行為**（都收成 `micro/` 的小型測試，由 `test_compiler_id.py` 的 `Dosbox` 測試固定）：
  - `math.h` 的 intrinsic：只有 WCC386 把 `sqrt`／`sin`／`cos` 編成 `IF@D*` 的呼叫，WPP386 定不定義 `__NO_MATH_OPS` 都呼叫具名函式（`mathi.c`、`mathn.c`）。
  - 未初始化全域：兩個編譯器都定義在 `_BSS`，沒有 communal 變數；WPP386 依定義的先後排列、不受前面的宣告影響，WCC386 不照定義的先後而且隨宣告改變（`bss.c`、`bssdecl.c`）。知識庫中「COMDEF tentative、wlink 依名排序」的說法全部改掉（`rules.md`、`verification.md`、`playtest_bugs.md`、`workflow.md`、`tools/src_refine/_index.md`、`tools/header_split/_index.md`）。另外實測：把 `battle.h` 每一段連續的 extern 宣告反序、並在 `common.h` 多加一個 typedef 後，64 個目的檔的區段內容、符號與 fixup 全部不變。
  - 字串常數：`rules.md` E-2、E-3 原本寫「`.obj` 內會合併」，與原版（WPP386 每用一次存一份）相反，已改寫。
- **原版資料區的區段排列**（`link/le_layout.md`）：依 WPP386 的資料擺放與紀錄改寫。`CONST` 0x50004～0x51907、`CONST2` 0x51908～0x51A0B（只有 CRT 的表，由重建版 map 中同一套 CRT 的 `CONST2` 對照得出）、`_DATA` 與 XI／YI 0x51A0C～0x539EB、`_BSS` 0x539EC～0x546AF（`_cstart_` 在 0x3CB52 起清零的範圍；原本寫成從 0x54000 起）。
- **資料物件紀錄**：73 份改寫，「9.5a 把沒有負值成員的 enum 常數當成無號」與對稱的「有負值成員當成有號」都改成現況（src/ 的 `(int)` 還在，不影響指令）；`inventory_slot.md` 中道具分類比較的指令形式以現行目的檔重新核對（已是原版的 `MOVZX`／`CMP r32`，只剩 `0x7f <` 那一處不同，仍交給第 36 張）。`data_rollcall.py` 0 failures。
- **驗證**：src/ 只改註解，`build_fd2.py` 建置通過、`hash_check.py` 與 baseline 逐 byte 相同；`test_compiler_id.py` 56 項、`test_build_fd2.py` 16 項通過。Ghidra 沒有改動。
- **刻意保留的 wcc386**：`ail/dllload.c` 的編譯器、兩個編譯器的比較、playtest 紀錄中當時的根因、`tools/ail_extract/` 與 `tools/snd_kbd_diag/` 自己的測試建置。`build_test/toolchain_quirks.md`、`equivalence/watcom_abi.md`「型別版面與常數的 codegen」、`tools/header_split/` 與 `tools/src_ghidra_refine/` 的試做腳本留給第 97 張（已記在該票 Comments）。
- 第 80 張的驗收條件：前四項由第 86～95 張與本票完成，第五項（知識庫同步）還差第 97 張的 `toolchain_quirks.md`，所以第 80 張維持開啟，由第 97 張完成後設為 resolved。

