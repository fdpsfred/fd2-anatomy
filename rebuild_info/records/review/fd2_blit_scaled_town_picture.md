# fd2_blit_scaled_town_picture

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002fb9f-0002fbac | src/gfx/blittile.c:285-295 | 行為相同 | 原版 `PUSH 0x28`／`CALL __CHK`、推入 EBX、EDI、EBP，`SUB ESP,0xc` 配置三個 dword：[ESP] 是左上角來源 x（`left_src_x`）、[ESP+4] 是列計數（`out_row`）、[ESP+8] 是本列的來源 y（`src_y`）。四個參數在入口 +4、+8、+0xC、+0x10，呼叫者清除，與 `watcom_abi.md` 的 `-3s` 相符；原型沒有改。整個函式 73 條指令在重建版與原版逐條相同（`tools/compiler_id/fndiff.py`）。 |
| 0002fbaf-0002fbc1 | src/gfx/blittile.c:297 | 行為相同 | 原版以 `SHL 2`、`ADD`、`SHL 5` 算步長 × 0xA0，由入口 +4 的 `src_cx` 減去，結果放 EBX；src/ 的 `scale_fp_step * (SCREEN_WIDTH / 2)`，320 / 2 = 0xA0，乘與減取低 32 bit，結果存入 int32。 |
| 0002fbc3-0002fbce | src/gfx/blittile.c:298 | 行為相同 | 原版 `IMUL EAX,[步長],0x64`，由入口 +8 的 `src_cy` 減去後存 [ESP+8]；src/ 的 `SCREEN_HEIGHT / 2` 是 200 / 2 = 0x64。 |
| 0002fbd2-0002fbd2 | src/gfx/blittile.c:299 | 行為相同 | 原版在算完 y 之後才把 EBX 的左上角來源 x 存進 [ESP]，每列開始時讀回；src/ 先算在 `src_x`，再指定給 `left_src_x`。直接算進 `left_src_x` 時這條存入排在算 y 之前、y 改用 EBX，所以照這個寫法。 |
| 0002fbd5-0002fbe8 | src/gfx/blittile.c:300-301 | 行為相同 | 原版讀 `data_fd2_graphics_work_area_ptr`（0x53A49）到 EDI，依序推入 0xFA00、0、EDI，呼叫 memset（0x375C0），`ADD ESP,0xc`；src/ 的 `memset(out_row_ptr, 0, SCREEN_SIZE)`，`SCREEN_SIZE` 是 320 × 200 = 0xFA00，清的是從工作區開頭起的整個畫面。 |
| 0002fbeb-0002fbf3 | src/gfx/blittile.c:305 | 行為相同 | 原版把列計數設 0 後跳到 0x2FC07 的條件。 |
| 0002fbf5-0002fc03 | src/gfx/blittile.c:306 | 行為相同 | 每列的遞增：來源 y 加步長、EDI 加 0x140（`SCREEN_PITCH`）、列計數加 1，src/ 的 for 遞增式依同樣的順序寫。跳過的列（`continue`）與畫完的列都經過這裡，遞增排在條件之前是本體有 `continue` 的 for 的排列。 |
| 0002fc07-0002fc0f | src/gfx/blittile.c:305 | 行為相同 | 原版 `CMP [列計數],0xc8`／`JGE` 離開；src/ 的 `out_row < SCREEN_HEIGHT` 是 int32 的有號比較，迴圈跑 200 次。 |
| 0002fc15-0002fc2d | src/gfx/blittile.c:308 | 行為相同 | 原版在檢查範圍之前先算列位移：`SAR 0x1f`／`SHL 7`／`SBB`／`SAR 7` 是有號除以 0x80、向零取整，再以 `SHL 2`、`ADD`、`SHL 6` 乘 0x140。src/ 的 `src_y` 是 int32，`src_y / SCALED_BLIT_FP_PIXEL * SCREEN_PITCH` 先除後乘；src_y 為負時算出的值不會被使用，只影響指令數。 |
| 0002fc30-0002fc3f | src/gfx/blittile.c:309-311 | 行為相同 | 原版來源 y 小於 0（`JL`）或達 0x6400（`JGE`）時跳到 0x2FBF5，整列保持底色；src/ 的兩個條件是同樣的有號比較，`SCALED_BLIT_FP_SCREEN_HEIGHT` 是 200 × 0x80 = 0x6400。 |
| 0002fc41-0002fc41 | src/gfx/blittile.c:312 | 行為相同 | 每列的來源 x 從存下的左上角來源 x 開始，放 EBX。 |
| 0002fc44-0002fc48 | src/gfx/blittile.c:313 | 行為相同 | 原版 EBP = 入口 +0xC 的 `src_bitmap` + 列位移；src/ 把位址轉成 `uint8 *` 再加，以 byte 為單位。 |
| 0002fc4a-0002fc4c | src/gfx/blittile.c:314 | 行為相同 | 欄計數（ECX）設 0 後跳到 0x2FC53 的條件。 |
| 0002fc4e-0002fc52 | src/gfx/blittile.c:315 | 行為相同 | 每欄的遞增：來源 x 加步長、欄計數加 1；跳過的欄（`continue`）與畫完的欄都經過這裡。 |
| 0002fc53-0002fc59 | src/gfx/blittile.c:314 | 行為相同 | 原版 `CMP ECX,0x140`／`JGE` 結束一列；src/ 的 `out_col < SCREEN_WIDTH` 是 int32 的有號比較，每列 320 次。 |
| 0002fc5b-0002fc65 | src/gfx/blittile.c:316-318 | 行為相同 | 原版來源 x 小於 0（`TEST`／`JL`）或達 0xA000（`JGE`）時跳到 0x2FC4E，這一欄保持底色；src/ 是同樣的有號比較，`SCALED_BLIT_FP_SCREEN_WIDTH` 是 320 × 0x80 = 0xA000。 |
| 0002fc67-0002fc7c | src/gfx/blittile.c:319 | 行為相同 | 原版以同樣的四條有號除法把來源 x 除以 0x80，由 [EAX+EBP] 讀一個 byte、寫到 [ECX+EDI]，再跳到 0x2FC4E；src/ 的 `out_row_ptr[out_col] = src_row[src_x / SCALED_BLIT_FP_PIXEL]`，兩個指標都是 `uint8 *`。 |
| 0002fc7e-0002fc84 | src/gfx/blittile.c:322 | 行為相同 | 還原框架與 EBP、EDI、EBX 後 `RET`，沒有回傳值。 |
