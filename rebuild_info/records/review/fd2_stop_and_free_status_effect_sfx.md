# fd2_stop_and_free_status_effect_sfx

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d4f6-0001d4fb | src/audio/audio.c:136-137 | 行為相同 | `PUSH 0x10`／`CALL __CHK` 是編譯器的堆疊探測序言，重建版相同。沒有參數、沒有區域變數 |
| 0001d500-0001d50f | src/audio/audio.c:138-139 | 行為相同 | 由右到左推入 1、−1（`SFX_STOP`）、`[0x53B13]`（data_fd2_audio_status_effect_sfx_handle_ptr），`CALL 0x25A96`（fd2_play_sfx_with_handle），`ADD ESP,0xC` 由呼叫者清除三個參數（cdecl）；重建版推入順序、值與 fixup 指向的符號相同。callee 先無條件停止樣本 0，再在 0x25AD5 比較第 2 個參數等於 −1 而返回，第 3 個參數不被讀。回傳值不使用 |
| 0001d512-0001d518 | src/audio/audio.c:140-141 | 行為相同 | 再讀一次 `[0x53B13]` 推入，`JMP 0x1A80A` 進入 fd2_maybe_free_speed_mode_sfx_bank 的 `CALL free`／`ADD ESP,4`／`RET` 尾段（編譯器合併相同結尾）；重建版是自己的 `CALL free`／`ADD ESP,4`／`RET`，free 的參數與呼叫者清除相同，之後都沒有寫入該全域。差別只有這一條 `JMP`，屬於重建版的檔案分法（fd2_maybe_free_speed_mode_sfx_bank 在 src/ui_menu/menucfg.c），不是寫法的差別（original_compiler.md「編譯單位」） |
