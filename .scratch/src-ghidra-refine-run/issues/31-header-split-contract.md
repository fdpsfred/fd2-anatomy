# 31: header 拆分：收尾

Status: resolved
Blocked by: 30

## What to build

各 `.c` 改成只 include 總 header，刪除舊的四個 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[30：header 拆分：拆出 globals 與 protos](30-header-split-globals-protos.md)

## Acceptance criteria

- [x] 沒有任何檔案再 include 舊 header，舊 header 已刪除
- [x] 每個 struct 已加位移與大小的編譯期斷言，能編譯
- [x] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。

## Comments

- 第 26 張交接：寫法規則在 `rebuild_info/src_conventions.md`。斷言的寫法（陣列大小形式 `char a[offsetof(s, f) == 6 ? 1 : -1];`）只實測過「條件成立時能編譯、不產生程式碼」，還沒實測「條件不成立時 9.5a 會編譯失敗」；本張加斷言時要故意寫一個錯的位移與一個錯的大小，以正式旗標編譯確認兩者都失敗，再把 `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」與 `rebuild_info/src_conventions.md`「struct 版面」中「條件不成立時是否編譯失敗尚未實測」改成實測結果。
- 第 30 張交接：全域與原型都已搬進子系統 header，`globals.h`、`protos.h`、`types.h`、`consts.h` 都只 include 新檔；`src/include/crtcomp.h`（沒有任何檔案 include、內容與權威原型矛盾）已刪除。刪舊 header 時要一併處理：(1) `tests/` 的 `testglob.c`、`battle/btlrng.c`、`play/capture.c`、`play/replay.c`、`save/savecsum.c`、`table/table.c` 仍 include 舊 header；(2) `tools/src_ghidra_refine/proto_asmalign_build.py` 產生的 src 複本寫入 `#include "types.h"`…`"protos.h"`；(3) 已完成階段的 workflow 腳本 `tools/code_emit/coland.wf.js`、`emit_review.wf.js`、`tools/data_emit/data_emit.wf.js`、`tools/src_refine/src_refine.wf.js` 的提示仍要 agent 改 globals.h／protos.h，要改寫成子系統 header 或在 _index 註明不再執行。另外：子系統 header 的全域與原型同在一檔，所以 include 任何一個子系統 header 就會看到該子系統的原型（`audio.h` 也帶進 `ailv3.h`）；`tests/testglob.c` 的假函式已改成與真原型、`ailv3.h` 一致，之後新增假函式也必須與原型一致。調整宣告順序會讓同一模組內未初始化全域換位（關卡是 eqcheck `PASS[RELOC]`，見 `rebuild_info/verification.md` 關卡表）。
- 完成：src/ 64 個 `.c` 與 tests 的 6 個 `.c`、`tests/include/menufix.h` 原本 include 舊 header 的那幾行換成一行 `#include "fd2.h"`；`types.h`、`consts.h`、`globals.h`、`protos.h` 已刪除。src/ 註解中指向舊 header 的 10 處改成宣告現在所在的子系統 header（`chtrans.c` 那段原本寫「first defined here」，其中兩張表其實定義在 `src/table/chtab3.c`，一併改正）。試做腳本：`proto_asmalign_build.py` 產生的 src 複本改寫 `#include "fd2.h"`；`proto_asmalign_probe.py`、`_auxsyntax_probe.py`、`_tailmerge_probe.py` 的探測案例只用基本整數型別，改 include `common.h`。四支已完成階段的 workflow 腳本不改提示，在 `tools/code_emit/`、`data_emit/`、`src_refine/` 的 _index 註明不再執行、提示中的舊 header 已刪除。
- 斷言：`common.h` include `<stddef.h>`，定義 `ASSERT_OFFSET(型別, 欄位, 位移)`、`ASSERT_SIZE(型別, 大小)`，展開成陣列大小形式的 `typedef`。不用規則原本舉例的檔案範圍 `char a[...];`：那是暫定定義，放在 header 會在每個模組各配置 1 byte 全域。7 個 struct（`runtime_char`、`glyph_blit_state`、`item_effect`、`spell_effect`、`enemy_data`、`character_base`、`character_growth`）共 87 個欄位都加了位移斷言、7 個大小斷言；數值逐欄對照原版版面：前兩個與 `spell_effect` 對照 Ghidra 的 struct（`get_struct_layout`），其餘四個 Ghidra 沒有型別，對照 `assets/tables/` 的表格文件，全部與 header 註解一致。
- 實測（`tools/header_split/assert_probe.py`，正式旗標）：header 不改時能編譯、`.obj` 沒有任何段落；把 `src/include/` 複本中 `ASSERT_OFFSET(runtime_char, hp_current, …)` 改成實際位移 + 1、`ASSERT_SIZE(runtime_char, …)` 改成實際大小 + 1，兩者都以 `E1020: Dimension cannot be 0 or negative` 失敗、不產生 `.obj`。`watcom_abi.md`、`src_conventions.md` 的「尚未實測」已改成實測結果與正式寫法。
- tests：改 include `fd2.h` 後 `testglob.c` 多看到 `save.h`、`crt.h` 的原型，`fd2_save_current_state_to_slot(int slot)` 假函式與真原型 `(uint32 prompt_flag)` 衝突（E1071）。真函式在 `src/save/save.c`，tests 也連結 `save.obj`，這個假函式本來就被 wlink 以 W1027「redefinition ignored」忽略，已刪除；連結的 W1027 從 81 筆變 80 筆，其餘是 `tests/_index.md` 記載的已知退役 stub。
- 換位：include 順序改變使 10 個模組內 80 個未初始化全域換位（map 比對，詳見 `baseline_hash.txt` 註記）。越界索引稽核 0 筆；換位的全域中對本身取址的只有兩個 summon byte（第 30 張已核對）與 `&data_fd2_battle_combat_speech_bubble_pos_pairs[2]`，被呼叫端 `fd2_compute_combat_bubble_screen_pos` 只寫這個 4 元素陣列的 [2]、[3]。
- 能否逐 byte 不變（審查提出）：把 `fd2.h` 排成舊 include 鏈的順序（common、table、gfx、anim…util、crt、save；64 個模組都以 `types.h` 開頭，所以舊鏈順序一致），同時拿掉斷言與 `<stddef.h>`，FD2.EXE 與舊 baseline 逐 byte 相同；但只要加回斷言（不靠 `<stddef.h>`，直接寫 offsetof 的展開式）就有 52 個全域換位，再實測只在 `common.h` 多一個無關的 typedef 就有 11 個換位。所以 Watcom 擺放未初始化全域也受翻譯單元中的識別字影響，header 新增任何詞彙都不可能逐 byte 不變；因此維持字母序 `fd2.h` 與標準 `offsetof`（最後的建置雜湊與上述完整驗證時相同）。結論已寫進 `rebuild_info/equivalence/rules.md`「相鄰性不變式」，`verification.md` 關卡表的 eqcheck 一級加上「在 header 新增不配置儲存的宣告」。
- 審查另外指出：`item_effect` 只能對照表格文件（Ghidra 沒有型別），已用 Ghidra 讀原版 0x602AC 起的兩筆核對：第 0 筆 +20 是價格 50、+22 是 0x05，第 1 筆從 +23 開始、價格 250，與斷言一致。`tools/src_refine/data/rename_explain.md` 指向舊 header 的說明一併改正。
- 驗證：建置 64 個模組 0 警告；eqcheck `PASS[RELOC]`（FD2.EXE 336669 byte）；組語逐條比對關卡在正式與 replay 建置都通過；`build_test.py` 29/29；`run_all.py` 5/5（golden 不變）；`test_wgd.py` 23、`test_townmenu.py` 13、`test_asm_align.py` 53、`test_ghidra_align.py` 130 項全過；`ghidra_align.py` 的報告在改動前後完全相同（3709 筆，只正規化行號；最上層的 `ASSERT_OFFSET(...);` 被它當成名稱不是 `fd2_` 的原型，不進入比對）；`wgd/snapshot.py`、`fd2_diff/extract_state.py` 讀 header 的結果前後相同（190 筆宣告、386 個名稱的位址）；英文檢查在 `src/include/` 沒有待處理項目。baseline 已更新。
- 交第 32 張（見該張 Comments）：拆 struct、改欄位時同步改斷言。
