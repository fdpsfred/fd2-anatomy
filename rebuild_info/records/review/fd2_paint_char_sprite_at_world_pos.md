# fd2_paint_char_sprite_at_world_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000127e0-000127ee | src/gfx/rndscene.c:267-280 | 行為相同 | 入口 `PUSH 0x28`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,8` 配置兩個區域槽（[ESP+4] 是 `walk_phase`，[ESP] 是 `flags`），其餘區域變數都在暫存器。cdecl、一個堆疊參數，沒有回傳值（呼叫者不讀 EAX）。重建版的探測量、保存的暫存器與框架相同；整個函式只有三處差別：0x1281E 到 0x12828 的加法暫存器對調，結尾是自己的一份（原版跳到 0x10B46），以及因此而來的提早返回目標 |
| 000127f1-000127ff | src/gfx/rndscene.c:284 | 行為相同 | `MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]`：讀 BIOS tick 的低 word 並有號擴展，與 0x53A08 `data_fd2_graphics_char_sprite_paint_jitter_tick_latch`（int32）比較，相等就 `JZ 0x12815`。src/ 的 `(int16)BIOS_TICK_WORD` 與 int32 全域比較，同為 `MOVSX` 加 `CMP` |
| 00012801-00012801 | src/gfx/rndscene.c:285 | 行為相同 | `XOR byte ptr [0x53A04],1`：0x53A04 `data_fd2_graphics_char_sprite_shake_jitter_bit` 是 uint32，`^= 1` 由編譯器縮成對最低 byte 的 XOR；重建版同一條指令 |
| 00012808-00012810 | src/gfx/rndscene.c:286 | 原本不同、已由行為修正 commit 修正 | 原版在這裡第二次讀 0x46C 的 word（`MOVSX`），存進 0x53A08；兩次讀取之間 tick 若改變，存下的是第二次的值。src/ 原本只讀一次並存回第一次的值，已由「fd2_paint_char_sprite_at_world_pos 行為修正」commit 改成讀兩次。`BIOS_TICK_WORD` 是 volatile 讀取，重建版同為兩次 `MOVSX` |
| 00012815-00012828 | src/gfx/rndscene.c:290 | 行為相同 | [ESP+0x1C] 是第 1 個參數（入口 +4）；×4、加回、×16 得 `char_idx` × 0x50（`sizeof(runtime_char)`），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr`。原版 `ADD EDX,EAX`、`SHL EDX,4`、`MOV EAX,[0x53A45]`，重建版 EAX 與 EDX 對調，條數與和相同；結果都在 EAX |
| 0001282a-00012845 | src/gfx/rndscene.c:291-296 | 行為相同 | 在視窗判斷之前依 +0～+5 的順序讀出 `pos_x`（EBP）、`pos_y`（EBX）、`sprite_slot`（EDI）、`facing`（ESI）、`walk_phase`（存 [ESP+4]）、`flags`（存 [ESP]），六個都是 `MOVZX` 零擴展的 uint8 欄位。重建版的順序、暫存器與框架位置相同 |
| 00012848-00012889 | src/gfx/rndscene.c:298-305 | 行為相同 | 四個有號比較：`pos_x` < 0x53AA9 − 1（`DEC`、`JL`）、`pos_x` > 0x53AA9 + 0x51A87（`JG`）、`pos_y` < 0x53AAD − 1（`JL`）、`pos_y` > 0x53AAD + 0x51A8B + 1（`INC`、`JG`），任一成立就跳到 0x10B46 返回，不改變其他狀態。src/ 把右邊轉成 int32 後比較，重建版四個都是有號跳躍；邊界值本身（原點 − 1、原點 + 寬、原點 + 高 + 1）都不返回 |
| 0001288f-000128b2 | src/gfx/rndscene.c:307-315 | 行為相同 | `TEST ESI,ESI`、`CMP ESI,1`、`CMP ESI,2` 依面向把每一相位的位移放進 ECX：0 是 0x720（4 列 × 0x1C8）、1 是 −4、2 是 −0x720、其他值是 4。src/ 的 `FACING_DOWN`、`FACING_LEFT`、`FACING_UP`、`else` 順序相同；−0x720 寫成 `-(A * B)`，值相同 |
| 000128b7-000128dc | src/gfx/rndscene.c:317-318 | 行為相同 | `pos_y` 減 0x53AAD 後以 ×4 +1、×4 −1、×64、×9 分解成 ×0x2AC0（24 × 0x1C8），加上 `pos_x` 減 0x53AA9 後 `IMUL 0x18`。都是 32 位元加減乘，負的差值（視窗外一格）得負的位移。src/ 的 `* TILE_SIZE * WORK_AREA_PITCH` 合成同一個乘數，重建版的指令相同 |
| 000128de-000128e5 | src/gfx/rndscene.c:319 | 行為相同 | [ESP+4]（`walk_phase`）`IMUL` ECX 後加圖塊位移，結果在 EBX（`blit_offset`） |
| 000128e7-000128ef | src/gfx/rndscene.c:321-323 | 行為相同 | `MOVZX` 讀 +0x26（`status_turns[STATUS_PARALYSIS]`），不是 0 時 `ADD EBX,dword ptr [0x53A04]`，把 0 或 1 加進位移。全域是 uint32，重建版同為一條 dword 加法，沒有零擴展 |
| 000128f5-00012904 | src/gfx/rndscene.c:325-329 | 行為相同 | `CMP dword ptr [ESP+4],0`：`walk_phase` 為 0 時取 0x53C0B `data_fd2_graphics_chapter_ambient_palette_anim_idx`，否則取 0x53C07 `data_fd2_graphics_chapter_walk_anim_alt_palette_idx`，都讀 dword 到 EDX（`frame`） |
| 0001290a-0001290f | src/gfx/rndscene.c:330-332 | 行為相同 | `CMP EDX,3`、`JNZ`：計數 3 換成畫格 1，相等比較，沒有號性問題。src/ 的 `CHAR_SPRITE_FRAMES_PER_FACING` 是 3 |
| 00012914-0001291c | src/gfx/rndscene.c:333-335 | 行為相同 | 再讀一次 +0x26（`MOVZX`），不是 0 時 `XOR EDX,EDX`，麻痺的單位固定用畫格 0。src/ 同樣再讀一次欄位，而不是沿用前一次的結果 |
| 0001291e-00012935 | src/gfx/rndscene.c:341-344 | 行為相同 | EDI × 0xC（`sprite_slot` × 4 個面向 × 3 畫格）＋ ESI × 3（×4 減 1）＋ EDX，當作 0x53A61 `data_fd2_portrait_sprite_cache` 開頭位移表的 dword 索引，讀出的位移加回快取起點。src/ 的索引累加在 `frame`，讀 `(int32 *)` 表後加起點，重建版的指令與暫存器相同 |
| 00012937-0001293f | src/gfx/rndscene.c:346-347 | 行為相同 | `ADD EBX,0x75D8`（`WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH`）、`TEST EBX,EBX`、`JL 0x10B46`：位移是負的就不畫，0 仍要畫。`blit_offset` 是 int32，重建版同為 `JL` |
| 00012945-0001295f | src/gfx/rndscene.c:351-353 | 行為相同 | `TEST byte ptr [ESP],0x80`（`CHARFLAG_ACTED`）為 0 時由右到左推入 0x1C8、工作區指標（0x53A49）加位移、來源位址，呼叫 0x4DEDA `fd2_tile_blit_24x24_passthrough`（cdecl 三個參數），再跳到共用的 `ADD ESP,0xC`。src/ 的參數順序與值相同 |
| 00012961-00012970 | src/gfx/rndscene.c:354-357 | 行為相同 | 旗標成立時以同樣的三個參數呼叫 0x4DE56 `fd2_tile_blit_24x24_dimmed_grayscale` |
| 00012975-00012978 | src/gfx/rndscene.c:358-359 | 行為相同 | 兩個分支共用的 `ADD ESP,0xC` 清掉三個參數，`JMP 0x10B46` 進入別的函式的結尾（`ADD ESP,8`、還原 EBP、EDI、ESI、EBX、`RET`）。重建版的結尾是自己的同一組指令，少這一條 `JMP`（`tests/timing/shared_epilogue.tsv`） |
