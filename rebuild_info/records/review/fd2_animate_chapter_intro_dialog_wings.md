# fd2_animate_chapter_intro_dialog_wings

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d669-0002d677 | src/anim/aniui.c:347-357 | 行為相同 | `PUSH 0x34`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x14` 配置框架：[ESP] 起 16 byte 是 `option_offset[4]`，[ESP+0x10] 是 `banded_screen`。唯一的參數 `open_or_close` 在入口 +4，函式內一律從堆疊讀（[ESP+0x28]）。整個函式重建版 104 條指令與原版逐條相同（暫存器、立即值、跳躍都相同），改寫前是 103 條、排列與暫存器不同而行為相同 |
| 0002d67a-0002d686 | src/anim/aniui.c:349-352,359-360 | 行為相同 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x526DA`、`REP MOVSD`：把 `data_fd2_ui_chapter_intro_dialog_corner_offset_table_a`（const int32[4]，−39、−13、13、39）整段 16 byte 複製到框架 [ESP]；src/ 以 16 byte 的 struct 指派寫出 |
| 0002d688-0002d695 | src/anim/aniui.c:362 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）呼叫 0x36D16 malloc（cdecl 一個參數，`ADD ESP,4`），回傳值存進 [ESP+0x10] `banded_screen`；兩邊都不檢查失敗 |
| 0002d699-0002d6a9 | src/anim/aniui.c:363 | 行為相同 | 由右往左推入 0xFA00（`SCREEN_SIZE`）、0xA0000（`SCREEN_BASE`）與 malloc 的回傳值，呼叫 0x373C4 memmove：把目前畫面複製到暫存緩衝區，`ADD ESP,0xC` 清除 |
| 0002d6ac-0002d6ae | src/anim/aniui.c:364 | 行為相同 | `XOR ESI,ESI` 令 `i = 0`，`JMP` 到迴圈測試 0x2D6D7 |
| 0002d6b0-0002d6d3 | src/anim/aniui.c:365-367 | 行為相同 | 由右往左推入 0x68（`CHAPTER_INTRO_WING_BAND_WIDTH`）與 0x4A（`CHAPTER_INTRO_WING_BAND_COLOR`）；`LEA EDX,[ESI+0xA9]`、`SHL 2`／`ADD`／`SHL 6` 是 `(i + CHAPTER_INTRO_WING_BAND_TOP) * SCREEN_PITCH`，加 [ESP+0x18]（兩次 PUSH 後即 `banded_screen`）與 0xC9（`CHAPTER_INTRO_WING_BAND_LEFT`）成為第 1 個參數；呼叫 0x375C0 memset，`ADD ESP,0xC` 清除 |
| 0002d6d6-0002d6da | src/anim/aniui.c:364 | 行為相同 | `INC ESI`；`CMP ESI,0x14`／`JL` 是有號比較，跑 `CHAPTER_INTRO_WING_BAND_HEIGHT` = 20 列（第 169～188 列）；src/ 的 `i` 是 int，常數不需要轉型 |
| 0002d6dc-0002d6f0 | src/anim/aniui.c:369 | 行為相同 | 推入 0xFA00、[ESP+0x14]（推入一次後即 `banded_screen`）與 [0x53A49]（`data_fd2_graphics_work_area_ptr` 的值），呼叫 0x373C4 memmove：加了色帶的畫面複製到工作區。第一個畫格又複製一次（0x2D722），兩次都保留 |
| 0002d6f3-0002d6f9 | src/anim/aniui.c:371-373 | 行為相同 | `MOV EBP,[0x53A49]`／`ADD EBP,0xD430`：`option_row_base` 是工作區起點加 `PIXEL_ADDR(0, SCREEN_PITCH, 240, 169)`，迴圈前只算一次 |
| 0002d6ff-0002d701 | src/anim/aniui.c:375 | 行為相同 | `XOR EDI,EDI` 令 `frame = 0`，`JMP` 到測試 0x2D71D |
| 0002d703-0002d718 | src/anim/aniui.c:392 | 行為相同 | 推入 0xFA00、[0x53A49] 與 0xA0000，呼叫 0x373C4 memmove：每個畫格畫完四個精靈後把工作區整塊複製到畫面 |
| 0002d71b-0002d720 | src/anim/aniui.c:375 | 行為相同 | `MOV EDI,EBX` 是 `frame++`（EBX 是 0x2D73E 算好的 `frame + 1`）；`CMP EDI,4`／`JGE 0x2D78C` 是有號比較，畫格 0～3。畫格之間沒有任何等待 |
| 0002d722-0002d736 | src/anim/aniui.c:376 | 行為相同 | 推入 0xFA00、[ESP+0x14]（`banded_screen`）與 [0x53A49]，呼叫 0x373C4 memmove：以加了色帶的畫面重設工作區，擦掉上一格的精靈 |
| 0002d739-0002d744 | src/anim/aniui.c:377,389 | 行為相同 | `XOR ESI,ESI` 令 `i = 0`，之後每次 `INC ESI`；`LEA EBX,[EDI+1]` 是 `frame + 1`（關閉時的除數，也是下一個畫格值）；`CMP ESI,4`／`JGE 0x2D703` 是有號比較，四個選項 |
| 0002d746-0002d74f | src/anim/aniui.c:378-380 | 行為相同 | `LEA EDX,[ESI+ESI+3]` 是 `i * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST`；`MOV EAX,[0x54147]`／`ADD EAX,[EAX+EDX*4+6]`：`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 加上圖集 +6 起第該項的 dword 位移，得精靈位址 `sprite` |
| 0002d753-0002d75d | src/anim/aniui.c:384 | 行為相同 | `MOV EDX,ESI`／`SHL EDX,2` 是 `option_offset[i]` 的 byte 索引，兩個分支共用；`CMP dword [ESP+0x28],0`／`JNZ 0x2D784`：`open_or_close == 0` 時落入打開的分支（相等比較，號性無關） |
| 0002d75f-0002d76a | src/anim/aniui.c:385-386 | 行為相同 | 打開：推入 0x140（`SCREEN_PITCH`，第 3 個參數）與 `sprite`（第 2 個參數），`MOV EBX,4`／`SUB EBX,EDI` 得除數 `4 - frame`（4、3、2、1，不會是 0）。EBX 被改寫，但下一輪 0x2D73E 重算 |
| 0002d76c-0002d782 | src/anim/aniui.c:385-389 | 行為相同 | `MOV EAX,[ESP+EDX+8]`（兩次 PUSH 後即 `option_offset[i]`，以 32 位元讀），`SAR EDX,0x1F`／`IDIV EBX` 有號除法（向 0 截斷），加 EBP（`option_row_base`）推入當第 1 個參數，呼叫 0x4E9E4 fd2_blit_sprite_with_stride_setup（cdecl 三個參數），`ADD ESP,0xC` 清除，`JMP` 回 `i++`。src/ 的兩個分支各寫一次呼叫，編譯器同樣合併成這一段；`option_offset`、`frame` 是有號數，除完才與 uint32 相加，所以是有號除法 |
| 0002d784-0002d78a | src/anim/aniui.c:387-389 | 行為相同 | 關閉：推入 0x140 與 `sprite` 後 `JMP 0x2D76C`，除數是 EBX 中的 `frame + 1`（1、2、3、4） |
| 0002d78c-0002d7a6 | src/anim/aniui.c:395-397 | 行為相同 | `CMP dword [ESP+0x28],0`／`JZ 0x2D7A9`：`open_or_close != 0` 時推入 0xFA00、[ESP+0x14]（`banded_screen`）與 0xA0000，呼叫 0x373C4 memmove，把沒有精靈的畫面送回；打開時跳過，精靈留在畫面上 |
| 0002d7a9-0002d7b2 | src/anim/aniui.c:398 | 行為相同 | 推入 [ESP+0x10]（`banded_screen`）呼叫 0x37416 free，`ADD ESP,4` 清除 |
| 0002d7b5-0002d7bc | src/anim/aniui.c:399 | 行為相同 | `ADD ESP,0x14`、POP EBP／EDI／ESI／EBX、`RET`（不清除參數，cdecl），沒有設定回傳值。fd2_render_promote_members_grid 與 fd2_compute_equipped_stats_with_item_preview 以 JMP 共用這段結尾，那是該函式的事，本函式的執行相同 |
