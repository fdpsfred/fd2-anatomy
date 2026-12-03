# 81: 重新檢查全部手寫組語函式：是否誤判，以及它們在 C 這一邊的宣告

Status: resolved
Blocked by: (none)

## What to build

[第 79 張](79-original-compiler-verification.md)有兩項與手寫組語函式有關的發現（`rebuild_info/original_compiler.md`）：

- 原版的編譯器是 C++ 編譯器 WPP386，不是先前假設的 WCC386。「手寫組語函式」的判定（`rebuild_info/equivalence/rules.md`、`GLOSSARY.md`、ADR 0001）有一部分依據是「wcc386 從可攜 C 產不出這種指令」，這個依據沒有對 WPP386 驗證過。
- `fd2_update_palette_cycle_anim`、`fd2_rle_blit_sprite` 在 C 這一邊宣告成 `cdecl`（或等效的 `#pragma aux … modify [eax ebx ecx edx]`）時，34 個呼叫者中 29 個更接近原版、2 個變成完全相同。

使用者決定兩件事都做，對象是原版全部沒有堆疊探測開頭的遊戲函式（第 79 張的工具算出 100 個；清單在執行時由 `tools/compiler_id/cid.py` 的 `Original` 取得），逐一處理、不抽樣：

1. **是否誤判成手寫組語**：對每一個函式，判斷它是不是其實由 WPP386 編譯（例如以 `-s` 或 `#pragma off (check_stack)` 編譯的 C、或含內嵌組語的 C 函式）。已有的事實：原版帶堆疊探測的函式中 `LODS`／`STOS`／`LOOP` 是 0 條；WPP386 與 WCC386 以重建版旗標編譯 src/ 的可攜 C 也都是 0 條；`GLOSSARY.md` 記載的指令編碼（`MOV` 編成 `8B`、`ADD` 編成 `03` 只出現在沒有堆疊探測的函式）是另一條依據，要對 WPP386 的輸出驗證它是否仍然成立。做法由本票決定（例如把 src/ 的可攜 C 版以 WPP386 加 `-s` 編譯後與原版比距離、檢查指令編碼、檢查暫存器保存的方式），結果逐函式記錄：仍是手寫組語、其實是編譯器的輸出、或無法分辨，各附依據。
2. **C 這一邊的宣告**：對每一個確認是手寫組語、且被 C 函式呼叫的函式，以 `tools/compiler_id/asmdecl.py` 的做法實測哪一種宣告讓呼叫者最接近原版，逐函式記錄；確認之後把宣告改進 src/，照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」驗證並更新 baseline。
3. 第 1 項判定為編譯器輸出的函式，後續怎麼處理（改回可攜 C、調整第 63 張的單位）在本票提出做法並交使用者決定。

與[第 80 張](80-build-with-wpp386.md)的關係：第 2 項改 src/ 的宣告會改變呼叫者的機器碼，兩張票的先後由開工時決定並記在兩張票的 `Blocked by`。

## Acceptance criteria

- [x] 每一個沒有堆疊探測的遊戲函式都有判定（手寫組語／編譯器輸出／無法分辨）與依據，沒有抽樣
- [x] 「編譯器產不出」的每一條依據都已對 WPP386 驗證或改寫
- [x] 每一個被 C 呼叫的手寫組語函式都有宣告實驗的結果；確認的宣告已改進 src/ 並通過驗證關卡
- [x] `rebuild_info/equivalence/rules.md`、`GLOSSARY.md`、ADR 0001、`rebuild_info/original_compiler.md` 與判斷者紀錄已依結果更新
- [x] 判定改變的函式，後續的處理已由使用者決定並有去處

依據：[第 79 張](79-original-compiler-verification.md) Comments 的使用者決定、`rebuild_info/original_compiler.md`。

## Comments

- 與第 80 張的先後：本票先做（宣告與編譯器是哪一個無關，兩個編譯器的反應相同；第 80 張改用 WPP386 時本來就要重新產生全部的驗證結果），第 80 張已標成 `Blocked by: 81`。
- 第 1 項的結果（工具 `tools/compiler_id/noprobe.py`，判定紀錄 `tools/compiler_id/data/no_probe.tsv`，結論 `rebuild_info/original_compiler.md`「沒有堆疊探測的函式」）：100 個函式逐一讀過 asm，沒有無法分辨的。
  - 手寫組語 68 個：與第 1 階段的判定相同，沒有任何一個被推翻。依據逐函式寫在紀錄中：422 條有兩種編碼的暫存器間指令用的是編譯器不用的那一種（只有 4 條 8 位元 `CMP` 例外），60 個函式有編譯器沒有的指令形式，67 個的可攜 C 版以 `-s` 配各種最佳化編譯都與原版不同（唯一相同的是只有一條 `RET` 的 `fd2_noop_ret_pad`）。兩類證據都沒有的 4 個依介面與位置判定。
  - 編譯器合併結尾或相同本體留下的片段 23 個、關掉堆疊探測編譯的函式 8 個（`fd2_ail_set_alloc_fnptr`、`fd2_ail_set_free_fnptr` 與 6 個 `fd2_dpmi_*`）：與第 1 階段的「否」相同。
  - `fd2_delay_ms` 是 CRT 的 `delay` 進入點，不是遊戲原始碼編譯出來的函式（第 1 階段寫的是「編譯器產生的尾端呼叫」）。
- 「編譯器產不出」各條依據對 WPP386 與 WCC386 的驗證（原版帶探測的 541 個函式、src/ 在 16 組選項下的兩個編譯器、小型測試 43 組選項）：
  - `LODS`／`STOS`／`LOOP`／`PUSHAD`／`ROL`／`RCL`：成立，兩個編譯器在任何一組選項下都沒有。
  - `GLOSSARY.md` 的「`MOV` 一律編成 `89`、`ADD` 一律編成 `01`」：`ADD` 成立；`MOV` 要加條件——`-ot` 下編譯器以 `MOV EAX,EAX`（`8B C0`）當填充、`memcpy` 展開有 `MOV CL,AL`（`8A`），另外有號數除以 2 的次方用 `2B`／`1B` 的 `SUB`／`SBB`。已改寫成「只有三段固定的指令片段例外」。內嵌組譯器也用編譯器那一種編碼，所以手寫組語函式不是以 `#pragma aux` 的組語字串寫的。
  - 第 1 階段個別紀錄中不成立的說法已更正：8 位元的 `MUL AH` 與 `OUT` 編譯器都會產生，4 份函式層級判斷把它們從「編譯器產不出」的清單移出（判定不變）；16 位元的 `SUB AX,[記憶體]`、`DEC WORD [記憶體]`、`CLC` 編譯器也會產生，新的判定紀錄不以它們為依據。
- 第 2 項的結果（`noprobe.py live`、`asmdecl.py --each`）：被 C 呼叫的手寫組語函式是 43 個。原版 382 個呼叫點沒有任何一個把值留在 `EBX` 跨越呼叫（呼叫一般函式是 22%）；逐函式的建置實驗 WCC386 下 33 個變近、9 個不變、1 個變遠 4 條指令，`#pragma aux (cdecl)` 與 `modify [eax ebx ecx edx]` 在每個函式都等效。逐函式的數字與決定記在 `tools/compiler_id/data/asm_decl.tsv`（33 個是自己的建置實驗變近，10 個自己的證據分不出來、依同一個組語模組一致歸類）。43 個的原型都加了 `#pragma aux <函式> modify [eax ebx ecx edx];`（42 行新增，`fd2_save_compute_checksum` 原本就有）。加上之後 src/ 以 WCC386 編譯與原版完全相同的函式從 133 個變成 143 個，距離總和 27004 → 24378。
- 驗證（直接在主線 checkout，`base` 是 `26981e16`）：
  - 建置與組語逐條比對通過；機器碼比對：151 個函式不同，資料與 LE 標頭沒有不同。
  - 靜態 review 點名 `failures 0`。
  - 整局差分：挑出 11 個案例，221 個檢查點全部一致。151 個函式中 94 個的改變區塊全部被執行、40 個部分、16 個沒有被任何案例進入（`fd2_animate_spell_overlay_blink`、`fd2_blit_24x24_tile_to_battle_grid_position`、`fd2_blit_palette_remap_with_sprite_mask`、`fd2_chapter_event_handler_03__ch1_dialog_with_state`、`fd2_chapter_event_handler_04__ch1_hawate_berserk`、`fd2_chapter_event_handler_07__ch13_dialog_with_state`、`fd2_chapter_event_handler_3a__ch26_pickup`、`fd2_composite_chars_with_spell_effect_overlay`、`fd2_display_cinematic_image_with_fade`、`fd2_execute_special_attack_skill`、`fd2_play_chapter_21_hidden_stage_unlock_cinematic`、`fd2_play_figani_char_intro_animation`、`fd2_play_final_chapter_30_ending`、`fd2_play_game_ending_cinematic`、`fd2_show_portrait_dialog_with_input`、`fd2_tile_blit_24x24_with_tint_offset`）；另一個是不屬於遊戲函式的 `___begtext`。沒有被執行到的區塊只有靜態 review。
  - golden 5 個場景都通過（含傷害公式 oracle）；單元測試依範圍判定不必跑。
  - 第 2 層：受影響的計算類函式 21 個，其中有規格的 2 個（`fd2_ai_score_item_use`、`fd2_compute_equipped_stats_with_item_preview`）通過；其餘 19 個還沒有規格（第 3 階段逐函式改寫時才寫），沒有可以重跑的既有證據。
  - 輸入輸出差分：6 份規格的 C 版全部與原版相同。C 版依新的宣告不再保存 `EBX`，`tools/func_io/` 的比對規則改成「原型以 `modify` 列出的暫存器在 C 版不比，組語版照樣全部比對」（附測試）。
  - 時序計數：受影響的時序敏感函式 50 個，有規格的 3 個（`animate_chapter_intro_dialog_wings`、`animate_dialog_page_advance_collapse`、`close_settings_dialog_with_slide`）與原版不相等。這三個函式與它們呼叫的繪圖函式都還沒有在第 3 階段改寫，改動前就不相等：同一份規格中沒有受這次改動影響的 `fd2_restore_dialog_area_from_buffer` 也是 2848 對 2920。這不是本票造成的退步，由第 63、64 張處理。
  - baseline 已更新成這次的建置。Ghidra 沒有改動。
- 第 3 項：沒有任何函式的判定從手寫組語變成編譯器輸出，第 63 張的 68 個函式與單位不必調整。另有兩件判定以外的發現，做法已由使用者決定（見最後一則）：
  1. `fd2_delay_ms` 其實是 CRT 的 `delay`。src/ 現在把它寫成一個呼叫 `delay` 的遊戲函式，重建版因此多一層帶堆疊探測的包裝；原版的 184 個呼叫點是直接呼叫 CRT。建議：Ghidra 改名為 `delay`、src/ 的呼叫改成直接呼叫 `delay` 並刪掉包裝（會改變機器碼，要走完整關卡）。
  2. `fd2_ail_set_alloc_fnptr`、`fd2_ail_set_free_fnptr` 與 6 個 `fd2_dpmi_*` 位在音效程式庫的記憶體支援函式之間（前後是 `AIL_internal_*`），呼叫者幾乎都是程式庫的函式，是關掉堆疊探測編譯的 `cdecl` 函式；推論是隨程式庫提供的支援單元，不是遊戲原始碼（執行檔中沒有符號可以核對）。建議：`util/dpmi.c` 的 6 個函式加上同樣的 `modify [eax ebx ecx edx]` 宣告（試驗中 `fd2_dpmi_lock_region` 的距離 13 → 2、`fd2_dpmi_unlock_region` 10 → 0）；是否把這 8 個函式從 `fd2_` 改成程式庫的名稱另行決定。
- 使用者的決定（結果已交使用者看過）：
  - `fd2_delay_ms` 是 CRT 的 `delay`：開新票移除 src/ 的包裝並改名，[第 82 張](82-delay-ms-is-crt-delay.md)。
  - `fd2_dpmi_*`：開新票只加 `modify [eax ebx ecx edx]` 宣告、不改名，[第 83 張](83-dpmi-cdecl-declaration.md)。
