# 63: 逐函式改寫：手寫組語函式（workflow）

Status: ready-for-agent
Blocked by: 35, 78

## What to build

手寫組語函式改成「預設內嵌組語、加建置巨集才選 C 版」兩份實作（ADR 0001、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md)、[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。第 1 階段判為手寫組語的函式有 68 個（規劃時估約 66 個），已改成內嵌組語的只有 3 個（`tests/asm_align/functions.tsv` 的 `asm` 列）；現有的 `tests/timing/`、`tests/func_io/` 規格各 5 份。單位清單、派工與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具，本票處理種類是「手寫組語」的單位：45 個單位、68 個函式，經暫存器共用狀態的函式已併成一個單位（`rebuild_info/records/register_state/functions.tsv`，[第 78 張](78-asm-register-shared-groups.md)）。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)（它試跑過一個要新寫組語版的函式，並放行全量）

分三步，前一步完成才做下一步：

1. **共同寫法定案**。還沒改寫的 65 個函式各自決定寫法會不一致，所以先由一個判斷者讀過全部手寫組語函式的函式層級判斷與第 35 張試跑的結果，把下列決定寫進 `rebuild_info/src_conventions.md` 與 `rebuild_info/equivalence/rules.md`「手寫組語函式」一節：改寫集合的宣告、長本體的分段與標籤命名、C 版在原版未定義或極端輸入下要不要照原版（例如 ANI 筆數為 0 時跑 2^32 次）、兩份實作共用標頭的寫法、`timing` 與 `func_io` 規格的樣板。
2. **分族**。以併組後的單位進行（同一個單位的函式在同一族，每族先做的是一個單位）。把 68 個函式依 asm 的結構分成幾族：先依原始檔分批，每批一個判斷者讀該批函式的 asm 並寫下結構特徵（迴圈形式、用到的字串指令、暫存器的用法），再由一個判斷者只讀這些特徵分族（例如 ANI 解碼、blit、圖塊、表格讀取、尋路；族由判斷者依證據決定，不由名稱決定），每族挑一個先做完整流程，確認樣板可用，再把該族的注意事項寫進工作包。
3. **全量**。其餘單位以 workflow 進行。已經改成內嵌組語的 3 個函式與第 35 張試跑的那一個，寫法與第 1 步的決定不同時，在這一步依決定重改並重過關卡。

## Acceptance criteria

- [ ] 第 1 步的共同寫法已寫進兩份文件；第 2 步的分族與每族第一個函式的結果記在 Comments
- [ ] 每個手寫組語函式有兩份實作：組語版逐條相同（建置的組語逐條比對關卡，`tests/asm_align/functions.tsv` 有它的 `asm` 列），C 版以真實輸入差分（`tools/func_io/`）；ANI 解碼 11 個函式算一組；兩份共用一份英文標頭，任一份改動兩份都重跑
- [ ] 同時是時序敏感的函式（34 個）做逐次呼叫計數；現有快照呼叫不到的以[第 62 張](62-state-snapshot-capture.md)的工具補拍
- [ ] C 版的邊界行為依第 1 步的決定；個別函式偏離時記下理由
- [ ] 每個函式走完第 35 張確認過的步驟，行為修正與可讀性改寫分開 commit；關卡依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」
- [ ] 第 36 張列的共同條件同樣適用於本票的單位：屬於本票單位的殘留提醒與後續事項都已處理；發現第 1 階段紀錄錯誤時只影響該函式的在可讀性改寫 commit 修正、影響詞彙的走補充請求；原版本身的 bug 照樣保留並標明；playthrough golden 只在行為修正的差分通過後重新凍結；改變的區塊沒有被執行到的函式寫進「只做靜態 review」清單
- [ ] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異
- [ ] 全部完成時，刪掉 `rebuild_info/equivalence/rules.md`「手寫組語函式」一節中「src/ 目前還沒有依這個規則改寫」那段現況描述，並把其後量測可攜 C 的段落改寫成「為什麼不能只用可攜 C」的依據
- [ ] 每批與每個里程碑的 token 與時間記在 Comments；明顯偏高的單位由編排者查 transcript 並寫明原因（不設停下的門檻）

依據：[spec](../spec.md)。

## Comments

- 第 17 張交接：每改一個手寫組語函式，都要在 `tests/asm_align/functions.tsv` 加 `asm` 列，否則建置的點名失敗；版面差異寫進 `tests/asm_align/flow_exceptions.tsv`。ANI RLE 那一對留在 `anim/anidec.c` 時的尾段合併紀錄，寫法可參考 `tools/asm_align/testdata/flow_exceptions_merge.tsv`。
- 第 20 張交接：手寫組語函式 C 版的「以真實輸入差分」用 `tools/func_io/`：每個函式（ANI 解碼一組）寫一份 ` ```funcio ` 規格，參數處理、回傳值位元數、指標欄位由判斷者依 asm 決定，寫法可參考 `tests/func_io/`。兩種計時快照都沒呼叫到的函式，以 `case` 的檔案或快照資料給真實輸入。
- 第 28 張交接（判斷者回報、改寫時依 asm 核對）：`fd2_blit_sprite_raw_with_header` 的迴圈尾是 `DEC DX`／`JNZ` 的後測迴圈，高度 0 時複製 65536 列，`src/gfx/blitspr.c` 的註解寫高度 0 仍畫一列，只有註解要改；它以 `memmove` 對應 0x4E9D8 的 `REP MOVSB`，來源與目的區重疊時原版是由前往後逐 byte 複製，要確認呼叫端不會重疊，否則改成前向複製。`fd2_tile_blit_24x24_with_remap_table`（0x4DD52）的註解與唯一呼叫點 0x12C00 取轉換表的方式不符（見第 36 張 Comments 同一則）。這兩個函式是否屬於本票，以第 61 張的單位種類為準。
- 第 73 張交接：fd2_get_item_effect_entry 的 C 版現在回傳 `const item_effect *`（`&data_fd2_battle_item_effect_table[item_id]`，表在 0x602AD），機器碼少了一條 `INC EAX`；第 73 張只以建置比對與整局差分驗過，它的第 1 層紀錄、組語版逐條比對與逐次呼叫計數在本票做。同一張票把 fd2_get_attack_anim_pattern_for_weapon、fd2_get_cutscene_event_script、fd2_ani_decoder_decode_frame_bytes 讀的三張表宣告成 const（機器碼不變）。
- 第 62 張交接：34 個同時是時序敏感的手寫組語函式中，戰場兩種快照與既有計數規格呼叫得到 16 個、呼叫不到 18 個（清單在第 62 張 Comments，明細 `workspace/state_snap/reach/reach.tsv`）；`fd2_blit_palette_remap_with_sprite_mask` 原版到不了（唯一呼叫者 `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter` 的入口沒有任何參照）。補拍與規格寫法見 `tools/state_snap/_index.md`、`tests/timing/_index.md`。
- 第 35 張交接（開跑方式與流程問題；指令見 `tools/rewrite_run/_index.md`，規則見 `rebuild_info/verification.md`「流程問題與重看」）：分批放量，`limit` 依序 25、50、100；前兩批用 `halt: strict`，之後 `repeat`。workflow 因問題停止派工時，結果的 `stopped`、`problems`、`troubles` 與 `python tools/rewrite_run/problems.py reports` 是線索：確認成立的記進問題帳本（`add`），從根本修正並補測試後記下修正的 commit（`fix`），以 `affected --fix` 列出已合併單位當時所接的主線 commit，由判斷者逐一決定哪些要重看（`revisit`），再重跑 `plan.py` 續跑。停止時標成 `stopped` 的單位由續跑接手。每一批結束都要看過回報，才放下一批。
- 第 35 張交接（普查）：`fd2_flood_fill_neighbor_step`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_blit_sprite_with_stride_loop`、`fd2_blit_sprite_with_stride_setup` 在 Ghidra 沒有參數、以暫存器區域變數表示，src/ 的參數名稱與其中一個區域變數同名，`ghidra_sync.py apply` 會把它們列為 `LEFT`：對齊時由改寫者依 asm 決定那個區域變數是不是以暫存器傳入的參數，手動建立簽章。本票另有 5 個單位的成員完全沒有被整局差分案例進入。
- 第 78 張交接：本票的單位是 45 個。多成員的有七個：ANI 解碼（11 個成員）、`fd2_pathfind_to_destination`（6）、`fd2_blit_sprite_with_decoded_pixels`（4）、`fd2_init_movement_range_floodfill`（3）、`fd2_restore_screen_block_from_buffer`、`fd2_save_screen_block_to_buffer`、`fd2_blit_sprite_with_stride_setup`（各 2）；每個成員為什麼同組（暫存器、旗標與 asm 位址）列在工作包「經暫存器共用的狀態」一節。改寫中發現紀錄漏了一組或多併了時，走流程問題的回報，由判斷者改 `functions.tsv` 後重跑 `plan.py`。`fd2_decode_dialog_pixel_byte` 試跑時只合併了英文標頭，由 `fd2_blit_sprite_with_decoded_pixels` 這個單位做完整流程。`fd2_pathfind_neighbor_step_with_tiebreak` 的 0x4E34D、0x4E39C 跳進 `fd2_flood_fill_neighbor_step` 的尾段 0x4E1A4（`STC`／`RET`），兩者在不同單位，寫組語版時依組語逐條比對的版面差異規則處理。第 35 張普查列的 5 個對齊腳本被拒的函式現在分屬 `fd2_init_movement_range_floodfill`、`fd2_pathfind_to_destination`、`fd2_blit_sprite_with_stride_setup` 三個單位。
- 第 35 張第二輪試跑交接：`fd2_blit_sprite_with_decoded_pixels`（4 個成員）已改成組語版與可攜 C 版並完成兩條佇列，寫法依 ADR 0001 與 `src/save/save.c`，第 1 步定案時把它當成既有的例子一併看。改寫者另外自行決定了兩點，供定案參考：以暫存器傳遞狀態的被呼叫者（`fd2_decode_dialog_pixel_byte`）兩份實作共用同一個 C 原型，組語版忽略堆疊參數，header 加 `modify [eax ecx edx esi]`；C 版的迴圈計數寬度照原版（寬度 0 時跑 2^32 次）。這個單位有一筆行為修正（三個 blit 的欄迴圈改以 32 位元計數，0x4E887、0x4E8D5、0x4E909）。只用補拍快照的計數與輸入輸出差分規格，仍要先 `snap` 一次把建置放進快照目錄（`rebuild_info/verification.md` 完整路徑第 5 點）。每個單位各加一列的四份清單已在 `.gitattributes` 設成兩邊新增的列都保留，不必再把自己的列插在清單中間。
- 第 35 張交接（第三輪試跑，WPP386 建置）：實測、推算與開跑方式在第 35 張 Comments（本票 43 個單位，以每單位平均 2,500 萬 token 估，超過 5,000 萬時停下）。`fd2_init_movement_range_floodfill`（3 個成員）是在 WPP386 建置下走完的範例：行為修正、組語版與可攜 C 版、詞彙補充請求（框架 struct）、計數與輸入輸出差分。時序關卡不分路徑：每個成員都要有 `tests/timing/` 的規格追蹤，否則送件被拒。原版與別的函式共用結尾、或暫存器配置差一條 `MOV` 而寫法無法重現時，依 `tools/timing/_index.md`「與別的函式共用的結尾」「多一條暫存器搬移」記錄後排除。本票的函式改成組語版之後，別的時序敏感規格中為它們設的 stub 可以拿掉。
- 第 36 張結案交接：屬於本票的殘留提醒是第 8、26 列；`ghidra_sync.py apply` 會把成員的提醒列成 `REMINDER`，由對齊者逐則處理。送件新增一項檢查：帶型別前綴的名稱（`pBuf`）會被拒絕，各單位改寫時改掉。
- **使用者決定（2026-12-17）**：取消本票「每單位平均超過 5,000 萬 token 就停下」的規則（與第 36 張 2026-12-15 的決定相同），不因耗用停止續跑。上面第 35 張交接中的門檻不再適用；每批結束時照舊記下耗用（agent 數、token、每單位平均、最高的幾個單位）。
- **第 1 步（共同寫法定案，commit `a59be679`）**：一位判斷者讀過 68 份函式層級判斷、暫存器共用狀態紀錄與已有兩份實作的 10 個函式，五項決定寫進 `rebuild_info/src_conventions.md`「手寫組語函式的兩份實作」（排列、共用標頭的五項內容、區段與標籤的命名、中途與結尾的返回、跳進另一個函式本體的跳躍、區段的 `modify` 與 `value`、經暫存器傳遞的函式的原型）、`rebuild_info/equivalence/rules.md`「手寫組語函式」（只被組語呼叫或沒有呼叫者的函式的宣告、可攜 C 版的邊界行為：對每一種輸入都照原版，計數寬度與 0 次的行為照原版的暫存器，不重現的只有位址數值、進入時的殘值、沒人取用的暫存器殘留三種）、`tests/timing/_index.md`「手寫組語函式的規格」與 `tests/func_io/_index.md`「規格的寫法」（兩種規格的樣板）；ADR 0001 的標籤寫法依現有的組語版更正。已有兩份實作的 10 個函式中與決定不同的只有 `src/save/save.c`：兩個 C 版的區域變數 `pBuf`、`fd2_save_compute_checksum` 區段的 `modify` 多列 EDX，由它們各自的單位在第 3 步改。沒有實測的地方：跳進另一個函式本體的 `db` 跳躍（由 `fd2_pathfind_to_destination` 這個單位第一次實做）、`modify` 列 `ebp`（`fd2_blit_sprite_with_stride_loop` 是第一個）。
- **第 2 步（分族）**：七位判斷者依原始檔分批逐條讀 68 個函式的 asm 寫下結構特徵，一位判斷者只讀這些特徵分成 9 族（單位數／函式數）：`ani_chunk_dispatch`（1／11，分派表間接呼叫、共用 ESI）、`table_lookup`（13／13，一個參數一個 fixup 的直線碼）、`straight_line_state`（5／5，讀寫全域或 BIOS 資料區的直線碼）、`linear_loop`（4／4，單層 `LOOP`）、`rect_blit`（8／14，逐列的矩形複製，含包裝函式加子迴圈）、`rle_cmd_blit`（9／9，同一套 RLE 命令分派的圖塊與精靈）、`global_param_blit`（2／2，參數抄進全域、14 個 fixup）、`vga_port_io`（1／1，唯一有 `OUT`）、`register_recursion`（2／9，暫存器介面的遞迴）。每個單位的族在 `phase3_asm_families.tsv`，每族的注意事項在 `phase3_asm_family_notes.tsv`，`plan.py` 把它們寫進工作包「手寫組語的族」一節（`tools/rewrite_run/_index.md`）；每族第一個單位做完、或改寫者回報新的困難時由編排者加列。分族時回報的兩處紀錄不精確（`fd2_pathfind_recursive_with_direction` 的 CX 還原、`fd2_restore_block_loop` 漏列 EDI）已以 `problems.py report` 留給所屬單位。
- 每族先做的單位（`halt: strict`）：`fd2_ani_decoder_chunk_palette_fill_byte`（ANI 解碼 11 個成員）、`fd2_get_attack_anim_pattern_for_weapon`、`fd2_advance_rng_state`、`fd2_blit_sprite_with_stride_setup`、`fd2_rle_blit_with_palette_remap`、`fd2_blit_glyph_1bpp_with_outline`、`fd2_pathfind_to_destination`。`linear_loop` 已有三個寫成兩份實作的函式，不另外先做；`vga_port_io` 只有一個單位而且呼叫 `fd2_read_bios_midnight_tick`，留到第 3 步、排在它的 callee 之後。
- **每族先做的那一批（workflow `wf_fc9bc43e-98e`，7 個單位、`halt: strict`、同時 4 個）**：因流程問題停下。完成兩條佇列的 1 個（`fd2_rle_blit_with_palette_remap`，合併 `41edfa4e`、對齊 `3a953a5d`，快取以外沒有行為修正，整局差分沒執行到隔點填色的區塊而列為只做靜態 review）；停在 worktree 的 3 個（`fd2_get_attack_anim_pattern_for_weapon`、ANI 解碼、`fd2_pathfind_to_destination`，各有交接筆記）；沒有派出的 3 個（`fd2_advance_rng_state`、`fd2_blit_sprite_with_stride_setup`、`fd2_blit_glyph_1bpp_with_outline`）。耗用（`run_report.py`，token 含快取讀取）：6 個 agent、5,412 萬 token、牆鐘 3,703 秒；每個單位：尋路 3,077 萬／工作 3,356 秒、ANI 解碼 1,015 萬／1,864 秒、`fd2_rle_blit_with_palette_remap` 873 萬／1,681 秒（3 個 agent）、`fd2_get_attack_anim_pattern_for_weapon` 448 萬／707 秒。尋路偏高是 6 個成員、三個要分段的函式與 10 個輸入輸出差分案例，沒有重做的跡象（只看了回報，沒有讀 transcript）。
- 這一批確認的事：第 1 步「跳進另一個函式本體的 `db` 跳躍」經尋路單位實際建置，組語逐條比對通過；ANI 解碼 11 個成員的組語版逐條比對通過、可攜 C 版輸入輸出差分 9 個案例相同。
- 這一批的流程問題（帳本第 63～66 則，都已修正並附測試；已合併的單位都不必重看，理由在帳本）：`tools/func_io` 不能比對回傳指標的函式（規格新增 `returns <函式> pointer`，`85b623dc`）；位址在函式指標表中的處理函式不能在 header 帶 `modify`（改 `rules.md`、`src_conventions.md`，`142c4491`）；`tools/timing` 不認得組語版的尾段合併（規格新增 `tailmerge <函式>`，紀錄沿用 `flow_exceptions.tsv`，`3597c0a8`）；`renames.py` 把檔案路徑的副檔名當成識別字（`ca0c1c80`）。改寫者實測到的兩種組語字串寫法（記憶體運算元要寫寬度、段內往前的無條件 `JMP` 編成 rel32 而要以 `db` 寫）已寫進 `src_conventions.md`（`3615eb53`）。
- 編排者待辦（續跑後）：ANI 解碼單位合併之後，`tools/timing/test_timing.py` 的合併版邊與 `tools/asm_align/test_asm_align.py` 靠試做建置（`proto_asmalign_build.py asm --merge-rle`）包裝 ANI 函式的部分要改用正式建置與真實紀錄，並重跑兩份測試；`tools/func_io` 與 `tools/timing` 的測試共用同一個試做建置目錄、不能同時跑。
