# tools/timing/exceptions.md

判斷者：agent
commit：268fe462c

## L3-3 1:e5aa3ba5ad73

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數必須完全相等，只有三種差別可以由紀錄排除 | repo tools/timing/timing.py:840-846,995-1019；repo tools/timing/CallCount.java:303-306 | 保留 | |

## L5-5 1:0aa5961b0436

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格要指名函式，沒有指名的每一條都計數 | repo tools/timing/timing.py:840-846；repo tools/timing/CallCount.java:303-306 | 保留 | |
| 可以是被追蹤的函式自己或它呼叫到的函式 | repo tools/timing/timing.py:590-635；repo tools/timing/CallCount.java:253-306 | 保留 | 標記依指令位址套用，不看函式有沒有列在 `track` |

## L6-6 1:7f4607c757b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 核對哪一邊、不符就拒絕 | repo tools/timing/timing.py:590-635,686-712,744-778；run 以唯讀腳本對計時快照的原版與重建版逐列呼叫三個核對函式，紀錄中的每一列都核對通過，`jmp`、`orig` 列在重建版沒有標記 | 修改 | 原寫「每一列先對這一邊的程式碼核對」；另一邊沒有那條指令，工具直接略過、不核對，只有 `fall` 列在原版也核對 |
| 指名的函式沒有任何一列時拒絕 | repo tools/timing/timing.py:600-603,692-694,753-755 | 保留 | |
| 照常執行但不計數，次數另外回報，扣掉之後仍須相等 | repo tools/timing/CallCount.java:304-307；repo tools/timing/timing.py:995-1019,1049,1130-1132 | 保留 | |

## L7-7 1:ffba22b5818d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有一列從未執行到就不通過 | repo tools/timing/timing.py:1095-1105 | 修改 | 原寫「指名的列」；規格指名的是函式，它的每一列都要執行到 |
| 用 `--chapters` 只跑部分快照時也可能如此 | repo tools/timing/timing.py:1095-1105,1192-1196 | 修改 | 新增；次數只加總這次跑的快照 |

## L8-8 1:f4223f4082f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從入口沿直接控制流程走到下一個函式入口為止，跳躍表、入口之前與其他區段的指令到不了 | repo tools/timing/timing.py:563-587,604-607,675-683 | 修改 | 補上從函式入口開始；走訪只收入口到下一個入口之間、不經間接跳躍就到得了的指令 |

## L10-10 1:bab6975beea7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tab 分隔、檔尾換行、`judge` 不能是 `script`、`note` 不能空白 | repo tools/timing/timing.py:529-560,642-672；repo tests/timing/shared_epilogue.tsv；repo tests/timing/register_move.tsv | 保留 | |

## L14-14 1:e76b9a8e065f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版的編譯單位比 src/ 的檔案大得多 | ghidra 0x1D518 fd2_stop_and_free_spell_sfx_bank；repo tests/timing/shared_epilogue.tsv；repo rebuild_info/original_compiler.md:504-507 | 修改 | 原寫「原版把整個遊戲的 C 程式當成一個編譯單位編譯」；這只是推論，能確定的是函式會跳進在 src/ 分屬不同檔的函式的結尾 |
| 以 `JMP` 進入另一個函式的結尾，或不帶 `RET` 接上下一個函式 | ghidra 0x1D518 fd2_stop_and_free_spell_sfx_bank；ghidra 0x1F87F-0x1F881 fd2_load_and_fade_in_cinematic_image | 保留 | |
| 不在同一個檔時差一條 `JMP` | run 以唯讀腳本走訪計時快照兩邊的程式碼，除 `fall` 那一列外，每個函式原版以紀錄的 `JMP` 結束，重建版以 `RET` 結束，只有 fd2_alloc_and_blit_indexed_sprite_chunk 的重建版以跳到同檔函式的 `JMP` 結束 | 修改 | 原寫「重建版只能有自己的結尾」；有一個函式的重建版與同檔的另一個函式合併 |

## L16-19 3:4d313972ce2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的欄位與位址格式、規格寫法 | repo tools/timing/timing.py:373-376,525-560；repo tests/timing/shared_epilogue.tsv | 修改 | 補上 `fall` 的 `target` 是函式名稱 |
| `jmp` 列的意思 | repo tools/timing/timing.py:612-618；ghidra 0x1D518 fd2_stop_and_free_spell_sfx_bank | 修改 | 原寫「重建版是自己的結尾」；有一個函式的重建版以另一條 `JMP` 結束 |
| `fall` 列的意思，重建版正好一條 `JMP target` | repo tools/timing/timing.py:619-634；ghidra 0x1F87F-0x1F881 fd2_load_and_fade_in_cinematic_image；run 以唯讀腳本走訪重建版，最後兩條是 `ADD ESP,0xC` 與跳到 fd2_play_palette_fade_to_black 的 `JMP` | 保留 | |

## L23-23 1:4ce63ae60535

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一句 C 差一條 `MOV`，例如 `R = A + T` | ghidra 0x1635C-0x16361 fd2_display_dialog_scene；ghidra 0x16900-0x16905 fd2_assemble_dialog_frame_layered；repo tests/timing/register_move.tsv | 保留 | |
| 也可能是一邊先把值複製到另一個暫存器 | ghidra 0x1C5C1 fd2_animate_spell_impact_per_target；repo tests/timing/register_move.tsv | 修改 | 新增；紀錄中的這一列不是 `R = A + T` 的形式 |
| 成因見 `original_compiler.md` | repo rebuild_info/original_compiler.md:538-558 | 保留 | 改成可以點的連結 |

## L25-27 3:dbb705d01b6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先試寫法、確認沒有自然的寫法才記錄 | repo rebuild_info/verification.md:387-393；repo rebuild_info/original_compiler.md:558-560 | 保留 | 改成連結 |
| `register_move.tsv` 的欄位、`side`、`at` 的寫法，只有 `MOV` 可以記 | repo tools/timing/timing.py:377-380,638-672,686-712；repo tests/timing/register_move.tsv | 保留 | |
| 函式改寫後 `build` 列可能對不上而被拒絕 | repo tools/timing/timing.py:703-710 | 保留 | |

## L31-31 1:5edca2c8706c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器把相同的最後一段換成跳進另一個函式的 `JMP`，組語版多執行這一條 | run 以唯讀腳本走訪重建版的 fd2_ani_decoder_chunk_pixels_decode_rle，5 條指令、以跳進另一個函式本體的 `JMP` 結束，原版沒有這條；repo tests/asm_align/flow_exceptions.tsv；repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 修改 | 原寫「在一邊多執行」；多的是組語版，不是原版。合併的條件改指向 ADR |

## L33-33 1:c5d249777a01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄是關卡的 `tailmerge` 列，不另外記，`func` 是帶有 `JMP` 的函式 | repo tools/timing/timing.py:381-384,715-741；repo tests/asm_align/flow_exceptions.tsv | 保留 | 欄位說明改成連結 |
| `rebuild` 列套用在原版以外的每一邊，`orig` 列套用在原版 | repo tools/timing/timing.py:757-759 | 保留 | |

## L35-35 1:bd9fc3b11259

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 核對位置、長度與目標 | repo tools/timing/timing.py:767-777 | 保留 | |
| 紀錄過期時建置的關卡也會失敗 | repo tools/asm_align/asm_align.py:840-846；repo tools/fd2_build/build_fd2.py:430 | 修改 | 補明是正式建置的組語逐條比對關卡；不跑關卡的建置不會檢查 |
