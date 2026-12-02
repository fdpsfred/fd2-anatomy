# 78: 手寫組語：共用暫存器狀態的函式併成一個處理單位

Status: resolved
Blocked by: (none)

## What to build

`rebuild_info/equivalence/rules.md`「手寫組語函式」與 ADR 0001 規定，在暫存器中共用狀態的一組手寫組語函式只能整組改成組語。第 3 階段的單位卻沿用第 1 階段的分法（`tools/rewrite_run/plan.py` 讀 `Classify-Unit` 的單位），這樣的一組會被拆成好幾個單位，任何一個先做都過不了組語逐條比對與逐次呼叫計數：被呼叫者改成組語後，還是 C 的呼叫者無法以暫存器傳入、收回狀態；反過來先改呼叫者也一樣。

已知的一組（第 35 張試跑時由改寫者發現，asm 已核對）：`fd2_decode_dialog_pixel_byte`（0x4E916）以 AH／AL 收進並傳回狀態、以 ESI 為串流游標並以 `LODSB` 推進；三個呼叫者 `fd2_blit_sprite_with_decoded_pixels`（0x4E85B）、`fd2_dialog_sprite_blit_normal`（0x4E8AF）、`fd2_dialog_sprite_blit_mirrored`（0x4E8E1）只在列迴圈外清一次 AX（例如 0x4E8FA 的 `XOR AX,AX`），整張圖解碼期間把 AX 與 ESI 留在暫存器中反覆 `CALL 0x4E916`。四者在計畫中是第 63 張的四個單位（第 126、211、212、213 個）。

1. 判斷者依 asm 逐一檢查第 63 張的每個單位（不抽樣）：它與它的 callee、caller 之間有沒有不經堆疊、而經暫存器（含旗標與字串指令的游標）傳遞的狀態。是就寫下這一組的成員與依據（位址、暫存器）。結論寫進判斷者紀錄（位置與格式由本票決定，寫進 `rebuild_info/records/_index.md`），不以名稱或腳本推定。
2. `plan.py` 讀這份紀錄，把同一組的單位併成一個單位（成員、`deps`、層級與工作包一併合併），測試以紀錄中的每一組驗證；第 1 階段的分法以外只有這一種併法。
3. `fd2_decode_dialog_pixel_byte` 在第 35 張試跑中只合併了英文標頭（快速通道）；併組後由該組的單位依第 63 張做完整流程。

## Acceptance criteria

- [x] 第 63 張每個單位都有「是否與他人共用暫存器狀態」的判斷與 asm 依據
- [x] 判斷者紀錄的位置與格式寫進 `rebuild_info/records/_index.md`
- [x] `plan.py` 依紀錄併組，`tools/rewrite_run/_index.md` 與測試同步；上面那一組成為一個單位
- [x] 第 63 張的第 2 步（分族）以併組後的單位進行

依據：[第 35 張](35-phase3-pilot-one-function.md) Comments、[spec](../spec.md)。

## Comments

- 判斷者紀錄是 `rebuild_info/records/register_state/functions.tsv`（格式與判準在 `rebuild_info/records/_index.md`「register_state/functions.tsv」）：第 63 張原本 58 個單位的 68 個成員各一列，逐一讀過本體的每條指令與它和每個手寫組語呼叫者、被呼叫者相接的指令。
- 結果是七組 30 個函式，其餘 38 個不共用：ANI 解碼 11 個（第 1 階段已是一個單位）；對話像素解碼 4 個（本票起因的那一組）；洪水填充 3 個（`fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step`）；尋路 6 個（`fd2_pathfind_to_destination`、`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path`）；畫面區塊還原 2 個（`fd2_restore_screen_block_from_buffer`、`fd2_restore_block_loop`）；畫面區塊存回 2 個（`fd2_save_screen_block_to_buffer`、`fd2_save_block_loop`）；帶列距的 blit 2 個（`fd2_blit_sprite_with_stride_setup`、`fd2_blit_sprite_with_stride_loop`）。
- 併組後單位共 504 個（原 517 個）：第 63 張 45 個（原 58 個）、第 36 張 395 個、第 64 張 64 個。本票起因的那一組是單位 `fd2_blit_sprite_with_decoded_pixels`（4 個成員）；試跑時單獨完成的 `fd2_decode_dialog_pixel_byte` 不再是單位，由這個單位重做。
- `fd2_read_bios_midnight_tick` 判為不共用，雖然呼叫者 `fd2_update_palette_cycle_anim` 是手寫組語：它不讀任何傳入的暫存器、只以 AX 傳回一個值，呼叫者也沒有留在暫存器中跨越呼叫的值。`fd2_pathfind_count_unique_directions` 同樣只以 AL 傳回一個值，但呼叫者把 CL、EBX、DL、DH 留在暫存器中跨越呼叫，所以算進尋路那一組。第 63 張的成員只呼叫第 63 張的成員，沒有手寫組語函式呼叫編譯出的函式的情形。
- `plan.py` 另外擋下一種情形：已合併的第 63 張單位還有手寫組語成員不是組語版時停下（之後新增一組、名稱與先前較小的單位相同時，不會被當成已完成而跳過）。
- 交給第 63 張：`fd2_pathfind_neighbor_step_with_tiebreak` 的 0x4E34D、0x4E39C 跳進 `fd2_flood_fill_neighbor_step` 的尾段 0x4E1A4（`STC`／`RET`）。這是共用的程式碼尾段而不是暫存器狀態，兩者分屬尋路與洪水填充兩個單位；尋路那個單位寫組語版時，這兩處要依組語逐條比對的版面差異規則處理。
