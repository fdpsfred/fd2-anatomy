# fd2_chapter_event_handler_34__ch23_portrait_cutscene

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000352e2-000352e7 | src/field/chevt2.c:220-223 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與落入的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有保存暫存器、沒有區域變數，沒有回傳值 |
| 000352ec-00035302 | src/field/chevt2.c:224-227 | 行為相同 | `MOV AL,[0x53BEF]` 只讀 `data_fd2_battle_turn_counter` 的低 byte，`SUB AL,0xe`、`ADD AL,AL` 都是 8 位元運算（回合小於 0xE 時在 byte 內繞回，例如 13 得 0xFE），`MOVZX EAX,AL` 零擴展後當第 3 個參數（出場群組值）推入；src/ 的 `(uint8)` 讀取、以 int 運算後再 `(uint8)` 截斷，低 8 位元相同、零擴展相同。接著依 cdecl 由右到左推入 0xB、2，`CALL 0x35822`（fd2_cinematic_chapter_portrait_dump_with_white_flash，cdecl）後 `ADD ESP,0xc` 清除三個參數；沒有回傳值可用 |
| 00035305-00035316 | src/field/chevt2.c:228-231 | 行為相同 | 0x35305 重新讀 `data_fd2_battle_turn_counter` 的低 byte（src/ 同樣在第一次呼叫之後再讀一次，不沿用第一次的結果），8 位元 `SUB AL,0xe`、`ADD AL,AL`、`INC AL` 後 `MOVZX`，得到與第一次配對的群組值 + 1（byte 內繞回），推入後再推 0xB、0x1A。本體在 0x35316 結束、沒有自己的 CALL，直接落入 0x35318 的 `CALL 0x35822`、`ADD ESP,0xc`、`RET`：這是與 fd2_chapter_event_handler_3f__ch27_portrait_cutscene 共用的尾段，不是獨立函式，src/ 沒有它的定義（那三條指令歸片段 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash 的紀錄）。ESP 與參數位置和直接呼叫完全相同，`RET` 回到本函式的呼叫者，與 src/ 直接呼叫 fd2_cinematic_chapter_portrait_dump_with_white_flash 後返回相同；全函式沒有全域寫入、迴圈與亂數抽取 |
