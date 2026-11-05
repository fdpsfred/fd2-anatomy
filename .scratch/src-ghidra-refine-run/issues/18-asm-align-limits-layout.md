# 18: 組語逐條比對：已知限制之一（本體版面與符號）

Status: resolved
Blocked by: 17

## What to build

從根本修好規劃票 21 第 5 節列的三項限制（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)

## Acceptance criteria

- [x] 本體不連續的函式能正確比對
- [x] 入口不是最低位址的函式能正確比對
- [x] map 沒有的 static 符號能正確對應
- [x] 每項各附測試案例
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments
- 第 17 張交接：正式工具是 `tools/asm_align/asm_align.py`。原版本體不是從入口開始時，`orig_body()` 回傳「not supported」字串，該函式判為失敗（不再整支結束）；map 沒有的 static 符號目前由 `Symbols.name()` 以「鄰近符號＋位移」表示。新測試加在 `test_asm_align.py`，可沿用它的試做建置與注入工具（`file_offset`、`fixup_record_fields`、`InjectedErrors.run_case`）；修好後更新 `tools/asm_align/_index.md`「已知限制」。
- 完成：原版本體改由 `tools/asm_align/OrigBodies.java`（經 `run_ghidra_script`）讀出每個位址區段，HTTP 的 `get_function_by_address` 只給最低與最高位址、會把夾在中間的其他函式算進來，不再使用；`walk()` 的兩邊改收區段清單，`unreached` 逐段找、位移從入口算（入口之前為負）。原版遊戲函式中本體多段的有 `fd2_check_battle_end_condition` 與 `fd2_load_and_fade_in_cinematic_image`（後者入口也不是最低位址），兩者都有堆疊探測，是 C 函式。
- static：兩支建置的連結指令加 `option statics`，map 列出 static 符號（標記 `s`）；FD2.EXE 仍等於 baseline，FD2RP.EXE 加不加逐 byte 相同。map 中同一名稱在兩個位址（不同模組的同名 static）時關卡無法判定，避免 fixup 同名而誤放行；標記不認得的位址行也拒絕。emu、wgd、covread 的 map 讀法不收 `s` 行，行為與以前相同。
- 測試 `test_asm_align.py` 40 項全過：static 版建置（組語版 src 複本把只有 `fd2_rle_blit_sprite` 用到的兩個全域改成 `gfx/blitspr.c` 的 static）有 static 行時通過、拿掉 static 行時只有該函式在讀 static 的指令上失敗；原版 641 個遊戲函式的本體與 HTTP 介面逐一相符；兩個特殊本體原版對自己走訪全部覆蓋、改用單一範圍時正好報出區段空隙、入口之前的 byte 改掉時報負位移；正式建置把它們列成 `asm` 跑完整關卡時，原版那邊的走不到 bytes 都在本體區段內。

