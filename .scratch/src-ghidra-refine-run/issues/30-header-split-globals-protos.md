# 30: header 拆分：拆出 globals 與 protos

Status: resolved
Blocked by: 29

## What to build

依子系統拆分全域與原型 header，做法同實作票 29（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[29：header 拆分：拆出 types 與 consts](29-header-split-types-consts.md)

## Acceptance criteria

- [x] 每個全域與函式屬於哪個子系統由判斷者決定
- [x] 舊 header 改成只 include 新檔
- [x] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。

## Comments

- 第 29 張交接：新 header 都在 `src/include/`：共用 header `common.h`、每個子系統一份 `<子系統資料夾名>.h`（目前只有 `table.h`、`gfx.h` 有內容，其餘只有 include guard 與 `#include "common.h"`），總 header `fd2.h` include 全部。`types.h`、`consts.h` 已改成只 include 新檔；本張把全域與原型搬進同一批子系統 header。`tools/ghidra_align/test_ghidra_align.py` 仍直接改寫 `include/globals.h`、`include/protos.h` 的內容來做測試（`edit_src("include/globals.h", …)` 等），搬移後要改成全域與原型所在的新檔。
- 第 29 張交接（`phase1_followups.tsv` 第 325 則，已依 asm 核對）：`data_fd2_battle_spell_bit_mask_lookup_table`（0x52024）在 `src/spell/spellsel.c` 是 `static const` 陣列、不在任何 header；全程式只有 `fd2_grant_spell_to_char` 的 0x1D7B2（取位址）與 0x1D7B7（讀）引用它。本張決定它是否要宣告在 `spell.h`（決定會影響第 32 張的 `named_const` `target` 能否以反引號引用它）。
- 完成：`globals.h`、`protos.h` 的 1032 個單位（宣告連同其註解、pragma、#ifdef 區塊、#include）依判斷紀錄 [`header_split_decisions.tsv`](../header_split_decisions.tsv)（每列 `unit header group basis`）搬進 15 個子系統 header，兩個舊檔只 include 收到宣告的新檔；搬移工具是 `tools/header_split/hsplit.py`（`evidence` 產證據、`apply` 依紀錄搬移、`check` 逐字核對）。判斷者的歸屬規則已寫進 `rebuild_info/src_conventions.md`「header 組織」：
  - 函式原型（640 個）：放在定義所在資料夾的 header。證據顯示每個原型都只有一個定義模組；逐筆看過，沒有需要例外的。
  - 全域（388 個）：依意義與讀寫它的子系統決定，不看定義位置（許多未初始化全域為了資料版面定義在 `life/main.c`，資料表定義在 `src/table/`）。分派表跟著所分派的函式（章節與事件處理表 → `field.h`、法術處理表 → `spell.h`、召喚與 ANI 解碼分派表 → `anim.h`）；只有 `src/table` 存取函式使用的資料表 → `table.h`；`data_fd2_battle_runtime_char_array_ptr` 等 10 個以上子系統讀取的全域也放在其概念所屬的子系統（戰鬥單位陣列 → `battle.h`、章節編號 → `field.h`、遊戲文字 → `dialog.h`），共用 header 不放全域與原型。每筆的依據寫在紀錄的 basis 欄；依據文字逐筆對照證據的使用者分布核對過（寫「只有某子系統使用」的都確實如此，歸屬子系統本身沒有使用的 13 筆都在依據中寫明理由：分派表、資源檔名、AIL driver handle 等）。核對時發現 `data_fd2_resource_portrait_sheet_ptr` 在 src/rsrc 沒有任何使用（life 載入、spell／anim／gfx 繪製），改放 `gfx.h`。
  - 其他：`<i86.h>` → `input.h`（`union REGS`）；`ailv3.h` → `audio.h`；replay 掛鉤區塊與 `main` 的說明 → `life.h`；兩個舊檔的檔頭說明刪除。舊檔的段落標題不搬，標題中有實質說明的（章節 8／10 沒有朝向表、轉場表的類別說明、商店對話表的索引、回合數寫入存檔的位置等）改寫成一般註解留在宣告上方。
- 清理：`fd2_show_status_effect_overlay`、`fd2_render_recruitment_party_screen`、`fd2_render_chapter_dialog_borders` 三個原型在 src/ 沒有定義也沒有使用者，Ghidra 也沒有這些函式，連同 `tests/testglob.c` 的空殼刪除；`src/include/crtcomp.h` 沒有檔案 include、內容與權威原型矛盾（其中兩則說明已在 `rebuild_info/crt/`），刪除；`tools/src_refine/dedup_protos.py`（protos.h 內去重的一次性工具，工作早已完成、拆分後目標檔不再有原型）刪除。
- `tests/testglob.c`：以前只 include `globals.h`，看不到原型；拆分後全域與原型同檔，假函式的簽章就被檢查。15 個遊戲函式假版改成真原型的參數與回傳型別（指標參數存進整數紀錄處加轉型），16 個 AIL 假函式改成 `ailv3.h` 的 `__cdecl` 與 handle 型別。
- 工具：`tools/wgd/snapshot.py`、`tools/fd2_diff/extract_state.py`、`tools/fd2_play/gen_battle_saves.py`、`tools/wgd/townmenu.py` 與四支 `tools/src_ghidra_refine/proto_*.py` 改成讀 `src/include/` 全部 header；以 HEAD 的 globals.h 與新 header 比較，`snapshot.declarations()` 190 筆、385 筆位址查詢全部相同。`test_asm_align.py`、`test_ghidra_align.py` 改成編輯全域與原型現在所在的 header。知識庫、tests 與 tools 說明、Ghidra 中 `fd2_save_compute_checksum` 的 plate 裡指向舊 header 的說明都改成新位置，快照已重新匯出。
- 新知識（已寫進 `rebuild_info/equivalence/rules.md`「相鄰性不變式」與 `verification.md`）：只調整 header 中 extern 宣告的順序、不改名稱與定義，同一模組內未初始化全域的擺放就會改變；本次 9 個模組中的 78 個全域在各自模組內換位。關卡表因此改成「只改符號名稱，或只搬移、重排 header 中的宣告」走 eqcheck。
- 關卡分級：搬移宣告不改名稱也不改定義，但會讓同一模組內未初始化全域換位，與改名造成的 COMDEF 重定位是同一種 binary 效果，所以 `rebuild_info/verification.md` 的關卡表把「只搬移、重排 header 中的宣告」併入 eqcheck 那一級。行為不受換位影響的證據：`tools/oob_index_audit` 掃描 src/ 的全域陣列索引，越界 0 筆；對全域取址後轉型讀寫的只有沒有移動的 `data_fd2_graphics_sprite_blit_scaler_loop_state` 陣列內部與 `union REGS` 內的位元組；移動的全域中被取址傳參的只有 `data_fd2_battle_summon_spell_anim_phase_byte`、`..._sprite_anim_tick_counter`，`fd2_tick_sprite_animation_step` 只讀寫指標指向的那一個 byte。
- 驗證：`hsplit.py check` 對拆分前版本：1031 筆宣告敘述與前置處理指令逐字保留、無重複，差異只有刻意刪除的 3 個原型；eqcheck `PASS[RELOC]`（FD2.EXE 336669 byte，只有 COMDEF 重定位）；組語逐條比對關卡在正式與 replay 建置都通過；`build_test.py` 29/29；`run_all.py` 5/5（golden 不變）；`test_asm_align.py` 53、`test_wgd.py` 23、`test_townmenu.py` 13、`test_ghidra_align.py` 130 項全過；英文檢查在 `src/include/` 沒有待處理項目。baseline 已更新。test_townmenu 第一次執行時 ch07 有一個檢查點只在一邊靜置，原因是同時在前景開了 DOSBox-X（該檢查點 8 張快照都在同一個 BIOS tick，模擬器停頓）；沒有其他 DOSBox-X 時重跑 20 個檢查點全部判定且一致。
- `phase1_followups.tsv` 第 325 則的 header 歸屬已決定並交第 32 張（見該張 Comments）；刪舊 header 時要一併處理的 tests、試做腳本與舊 workflow 提示交第 31 張（見該張 Comments）。
