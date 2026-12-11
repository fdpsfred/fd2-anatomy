# fd2_tick_chapter_palette_animation

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001297d-00012982 | src/gfx/palette.c:240-241 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數、沒有回傳值（`watcom_abi.md`），不保存任何暫存器，只用 EAX |
| 00012987-00012998 | src/gfx/palette.c:245-246 | 原本不同、已由行為修正 commit 修正（「src/gfx/palette.c: 行為修正——fd2_tick_chapter_palette_animation 每次判斷與記錄都重新讀 BIOS tick（0x12987-0x129CD）」） | `MOV EAX,0x46c`、`MOVSX EAX,word ptr [EAX]` 是 `(int)(int16)BIOS_TICK_WORD`：對 BIOS 資料區 0x46C 做一次 16 位元讀取並有號擴展；`SUB EAX,[0x53C0F]` 減去 `data_fd2_graphics_chapter_ambient_palette_anim_tick_latch` 的整個 dword（32 位元減法）；`CMP EAX,4`／`JG` 是有號的「大於 4」，等於 4 時不跳，成立時跳到 0x129AC 的前進區塊，與 `\|\|` 左邊成立就進入本體相同。src/ 原本把這次的差值存進區域變數供兩個判斷共用，修正後這一次讀取只給第一個判斷 |
| 0001299a-000129aa | src/gfx/palette.c:247-248 | 原本不同、已由行為修正 commit 修正（「src/gfx/palette.c: 行為修正——fd2_tick_chapter_palette_animation 每次判斷與記錄都重新讀 BIOS tick（0x12987-0x129CD）」） | 第一個判斷不成立時才執行：再讀一次 0x46C 的 word、有號擴展、再減一次 0x53C0F 的 dword，`TEST EAX,EAX`／`JGE` 在差值不是負數時跳到 0x129D2 略過前進區塊，是負數時落入 0x129AC。src/ 原本沿用第一次讀到的差值，少這一次讀取（計時器中斷在兩次讀取之間改變 tick 時結果不同）；修正後 `\|\|` 右邊自己寫一次 `(int)(int16)BIOS_TICK_WORD - (int)latch < 0`，讀取次數、寬度、有號比較與短路的順序都與原版相同 |
| 000129ac-000129bb | src/gfx/palette.c:249-252 | 行為相同 | `INC dword ptr [0x53C0B]` 把 `data_fd2_graphics_chapter_ambient_palette_anim_idx` 加 1（32 位元讀改寫）；`CMP dword ptr [0x53C0B],4`／`JNZ` 是與 `CHAPTER_PALETTE_ANIM_PHASE_COUNT`（4）的相等比較，相等時 `MOV dword ptr [0x53C0B],0` 歸零，不相等跳到 0x129C5；相等比較不分號性 |
| 000129c5-000129cd | src/gfx/palette.c:253-254 | 行為相同 | 前進路徑上第三次讀 0x46C 的 word（`MOVSX` 有號擴展），整個 dword 存進 `data_fd2_graphics_chapter_ambient_palette_anim_tick_latch`（0x53C0F）；src/ 寫 `(uint32)(int)(int16)BIOS_TICK_WORD`，同為一次 16 位元讀取、有號擴展後的 32 位元寫入 |
| 000129d2-000129e1 | src/gfx/palette.c:256-259 | 行為相同 | 不論有沒有前進都執行：`INC dword ptr [0x53C07]` 把 `data_fd2_graphics_chapter_walk_anim_alt_palette_idx` 加 1，`CMP dword ptr [0x53C07],4`／`JNZ` 與 `CHAPTER_PALETTE_ANIM_PHASE_COUNT` 比相等，相等時 `MOV dword ptr [0x53C07],0` 歸零 |
| 000129eb-000129eb | src/gfx/palette.c:260 | 行為相同 | `RET`：沒有參數要清除、沒有保存的暫存器要還原、沒有回傳值 |
