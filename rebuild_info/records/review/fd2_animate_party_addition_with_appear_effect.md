# fd2_animate_party_addition_with_appear_effect

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00032999-000329a7 | src/anim/aniui.c:647-659 | 行為相同 | 入口 `PUSH 0x3C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x10` 配置四個堆疊區域變數：[ESP] 音效庫、+4 閃光精靈表、+8 場景備份、+0xC 畫格編號。唯一的參數在入口 +4，cdecl，沒有回傳值（返回時 EAX 是 `free` 留下的值）。重建版與原版同為 249 條指令，正規化後逐條相同 |
| 000329aa-000329cf | src/anim/aniui.c:661-664 | 行為相同 | 兩次呼叫 fd2_load_dat_resource（0x111BA，cdecl 三個參數）：檔名 0x51A4D、舊緩衝區 0、編號 0x5F（`FDOTHER_PARTY_JOIN_SFX_BANK`）與 9（`FDOTHER_PARTY_JOIN_FLASH_SPRITES`），回傳值存 [ESP] 與 [ESP+4] |
| 000329d3-000329f5 | src/anim/aniui.c:665-666 | 行為相同 | `malloc`（0x36D16）配置 0x25680（`WORK_AREA_SIZE`）byte，回傳值不檢查；`memmove`（0x373C4）把 0x53A49 `data_fd2_graphics_work_area_ptr` 指的工作區存進備份 |
| 000329f8-00032a07 | src/anim/aniui.c:668-669 | 行為相同 | 先把 0x53BEB `data_fd2_battle_runtime_char_count` 存進 EDI，再把參數 [ESP+0x24] 原樣推入呼叫 fd2_load_chapter_portraits_and_dump_tmp（0x10B4E）；該函式在 0x10BE4-0x10BE8 拿它與出場紀錄的 `spawn_group` 比較，所以參數名是 `spawn_group` |
| 00032a0a-00032a12 | src/anim/aniui.c:671 | 行為相同 | 畫格編號設 0，`JMP` 到 0x32BB5 的測試 |
| 00032a17-00032a1e | src/anim/aniui.c:679 | 行為相同 | 新單位迴圈的遞增與測試：`CMP ESI,[0x53BEB]`、`JGE` 離開，有號，人數每次重讀 |
| 00032a24-00032a6c | src/anim/aniui.c:680-690 | 行為相同 | ESI × 0x50 加 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 得到元素位址，`MOVZX` 讀 +0 `pos_x`、+1 `pos_y`；四個有號比較依序是欄小於原點欄減 1（`JL`）、欄大於原點欄加 0x51A87 的寬（`JG`）、列小於原點列（`JL`）、列大於原點列加 0x51A8B 的高加 1（`JG`），任一成立就跳回遞增。不測試死亡位元 |
| 00032a6e-00032aa9 | src/anim/aniui.c:691-697 | 行為相同 | （欄 − 原點欄 − 1）× 0x18 加工作區起點加 0x8088（`WORK_AREA_VIEW_OFFSET`），加（列 − 原點列）× 0x2AC0（移位分解；`TILE_SIZE * WORK_AREA_PITCH`），減 0xAB0（6 列）。運算元的次序照原版的暫存器寫 |
| 00032aae-00032abd | src/anim/aniui.c:698-699 | 行為相同 | 推入列距 0x1C8、本畫格精靈 EBP、目的位址，呼叫 fd2_blit_sprite_with_decoded_pixels（0x4E85B），跳回遞增 |
| 00032ac2-00032aeb | src/anim/aniui.c:700-705 | 行為相同 | fd2_blit_rectangle（0x11EB0，六個參數）：目的 0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）、列距 0x140、來源工作區加 0x8088、列距 0x1C8、寬 0x138、高 0xC0 |
| 00032aee-00032b0d | src/anim/aniui.c:707-708 | 行為相同 | 畫格 6：以備份還原工作區，蓋掉這一格畫上的閃光精靈；不等於 6 時跳到 0x32C07 |
| 00032b10-00032b39 | src/anim/aniui.c:709-713 | 行為相同 | ESI 從 0 到 EDI（有號 `JGE` 離開）：`TEST byte [元素+5],1`（`flags` 與 `CHARFLAG_DEAD`）不為 0 時跳過，否則呼叫 fd2_paint_char_sprite_at_world_pos（0x127E0） |
| 00032b3b-00032b45 | src/anim/aniui.c:714-716 | 行為相同 | 0x53A49 減 0xE40（8 列）：讀進 EAX、減、寫回三條指令，src/ 因此寫成指定而不是 `-=` |
| 00032b4a-00032b75 | src/anim/aniui.c:717-721 | 行為相同 | ESI 不重設，從 EDI 接著到目前的人數，判斷與呼叫同上一個迴圈；新單位因此畫高 8 列 |
| 00032b77-00032b86 | src/anim/aniui.c:722-723 | 行為相同 | 0x53A49 加回 0xE40，呼叫 fd2_redraw_terrain_tiles_under_chars（0x129EC）。0x32B81 起的結尾由畫格 7 共用（編譯器合併相同的結尾） |
| 00032b8b-00032b9f | src/anim/aniui.c:724 | 行為相同 | 工作區存回備份。畫格 7 經 0x32CAB、畫格 8 經 0x32CE8 進入同一段；src/ 三個分支各寫一次 |
| 00032ba2-00032bae | src/anim/aniui.c:753-754 | 行為相同 | 每個畫格都執行：fd2_clear_keyboard_buffer（0x4E031）、fd2_wait_n_bios_ticks(1)（0x17AA9） |
| 00032bb1-00032bba | src/anim/aniui.c:671 | 行為相同 | 畫格編號加 1；`CMP [ESP+0xC],0xC`、`JGE`：有號，12 格後跳到 0x32CED |
| 00032bc0-00032bd4 | src/anim/aniui.c:672-674 | 行為相同 | 畫格 1：fd2_play_sfx_with_handle(音效庫, 0, 1)（0x25A96） |
| 00032bd7-00032beb | src/anim/aniui.c:675 | 行為相同 | 每格先以備份還原工作區 |
| 00032bee-00032bfd | src/anim/aniui.c:677-678 | 行為相同 | 精靈表起點加上 +6 起第（畫格編號）個 32 位元位移，結果在 EBP |
| 00032c00-00032c02 | src/anim/aniui.c:679 | 行為相同 | ESI 從 EDI 開始，跳到 0x32A18 的測試 |
| 00032c07-00032c37 | src/anim/aniui.c:725-729 | 行為相同 | 畫格 7：fd2_composite_battle_tile_map（0x11EEE，六個參數）：工作區加 0x8088、列距 0x1C8、0xD 欄（`BATTLE_VIEW_COLS`）、8 列（`BATTLE_VIEW_ROWS`）、0x53AA9 與 0x53AAD 的視窗原點 |
| 00032c3a-00032c63 | src/anim/aniui.c:730-734 | 行為相同 | 與畫格 6 相同的原有單位迴圈 |
| 00032c65-00032c6f | src/anim/aniui.c:735 | 行為相同 | 0x53A49 減 0x8E8（5 列） |
| 00032c74-00032c9f | src/anim/aniui.c:736-740 | 行為相同 | 與畫格 6 相同的新單位迴圈，畫高 5 列 |
| 00032ca1-00032cab | src/anim/aniui.c:741-743 | 行為相同 | 加回 0x8E8 後跳到 0x32B81：寫回指標、重畫地形、存回備份 |
| 00032cb0-00032ce8 | src/anim/aniui.c:744-751 | 行為相同 | 畫格 8：同樣的參數合成圖塊，呼叫 fd2_composite_all_chars_overlay（0x127A9），跳到 0x32B8B 存回備份；其他畫格直接到 0x32BA2 |
| 00032ced-00032d17 | src/anim/aniui.c:757-760 | 行為相同 | 依序 `free`（0x37416）精靈表、備份、音效庫，還原堆疊與暫存器後 `RET` |
