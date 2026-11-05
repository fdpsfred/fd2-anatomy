# 19: 組語逐條比對：已知限制之二（控制流）

Status: resolved
Blocked by: 17

## What to build

從根本修好規劃票 21 第 5 節列的其餘限制（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)

## Acceptance criteria

- [x] 不會返回的 `CALL` 與 `INT3`／`HLT`／遠跳躍能正確結束路徑
- [x] 原版那一邊的尾段合併能正確比對
- [x] 跳回入口不再要求兩邊同名
- [x] 每項各附測試案例
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments
- 第 17 張交接：正式工具是 `tools/asm_align/asm_align.py`，控制流在 `successors()` 與 `walk()`；尾段合併兩邊對稱的邏輯已在 `walk()`，原版那一邊沒有實例。新測試加在 `test_asm_align.py`；修好後更新 `tools/asm_align/_index.md`「已知限制」。
- 第 18 張交接：原版一邊的走訪範圍現在是 Ghidra 本體的每個區段（`orig_bodies()`）。可用的真實實例：原版 `fd2_load_and_fade_in_cinematic_image` 結尾（0x1f87f 的 `ADD ESP,0xC`）沒有 `RET`，直接落進下一個函式 `fd2_play_palette_fade_to_black` 的入口 0x1f882，再跳進自己本體位址較低的那段迴圈；測試 `OriginalBodies` 已有「原版對原版自己走訪」的做法（`walk_self`），可沿用來做原版那一邊尾段合併與落入別的函式入口的案例。
- 完成：`successors()` 對 `INT3`、`HLT`、`UD2`、遠跳躍（capstone `LJMP`，`EA`）回傳 `end`、結束路徑；遠的間接跳躍（`FF /5`）capstone 認成 `JMP`，原本就以間接跳躍結束。`INT n`（`CD`）照常往下走（`INT 21h`／`4Ch` 是否返回取決於 AH，不是 bytes）。不會返回的函式是判斷者名單 `tests/asm_align/noreturn.tsv`（`func`、`reason`，格式錯整檔拒絕；列的函式不在 map 或原版時點名報 `NORETURN-MISSING`）；`CALL` 兩邊目標同名且在名單上時兩邊一起結束。不取 Ghidra 的 no-return 屬性：那是分析器推得、沒有人對 asm 確認過的，標錯會讓 `CALL` 之後的差異被略過（review 指出）。名單目前是空的（沒有組語版呼叫不會返回的函式）；測試名單 `tools/asm_align/testdata/noreturn_crt.tsv` 列 `__exit`（跳到 `__exit_with_msg` 結尾 `MOV AH,4Ch; INT 21h`），原版 `_exit` 的 `CALL __exit` 之後直接是 `__open_flags` 的入口。
- 跳躍規則：只有尾呼叫（兩邊目標都在走訪函式自己的範圍之外，且任一邊是函式入口）要求兩邊同名；跳回自己範圍內的分支只由配對決定。判斷與走訪順序無關。「一邊跳出到別的函式入口、另一邊留在自己範圍內」也只由配對決定：只看分支本身，原版落進下一個函式入口再跳回那裡的版面與一邊的尾呼叫分不開，而留在範圍內那一邊的程式碼會被逐條走訪比對。原版沒有跳回自己入口的函式（對自己入口的只有遞迴 `CALL`），這部分以手工小映像測。
- 原版那一邊的尾段合併：`walk()` 原有的對稱邏輯不需改；以兩個實例測：合併版當原版、組語版當重建版（預期值由兩份判斷者紀錄推出），以及原版 `fd2_play_palette_fade_to_black` 結尾 `JMP` 到位於 0x1f51e 的迴圈條件判斷、重建側由原版做出並把迴圈放回自己範圍內；把原版一邊的合併分支拿掉時兩個測試都失敗。
- 報告每個函式多一欄 `noreturn-calls`。`tools/asm_align/_index.md` 的「已知限制」整段刪除，走訪規則與測試清單已更新。
