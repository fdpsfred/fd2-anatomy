# fd2_tick_summon_spell_minor_animation_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000275d6-000275db | src/anim/anisummn.c:94-98 | 行為相同 | `PUSH 0x18`、`CALL 0x36CD7`（__CHK）的堆疊探測。沒有框架、不保存暫存器，cdecl 五個堆疊參數以入口 +4～+0x14 讀取，呼叫者以 `ADD ESP,0x14` 清除（`watcom_abi.md`）；入口 +4 的 `caster_unit_id` 全函式沒有讀取，src/ 以 `(void)` 標明。重建版全函式 82 條指令與原版逐條相同（`fndiff.py` differing 0），以下各段的指令、分支方向與暫存器都相同 |
| 000275e0-000275e7 | src/anim/anisummn.c:96, 100 | 原本不同、已由行為修正 commit「src: 行為修正——fd2_tick_summon_spell_minor_animation_state 的階段參數只讀低 byte」修正 | `MOVZX EAX,byte ptr [ESP+0x14]` 只讀入口 +0x14 的低 byte，值留在 EAX 供後面每個比較使用；`TEST`／`JNZ`：不是 `CAST_PHASE_OPEN_BEGIN` 就跳到 0x275FD。src/ 原本以整個 dword 比較，高位不為 0 時結果不同；現在 `phase` 是 `uint8` 參數 |
| 000275e9-000275fc | src/anim/anisummn.c:101-103, 106 | 行為相同 | byte 寫入：`data_fd2_battle_summon_minor_anim_alternating_blit_toggle`（0x540FB）= 0、`data_fd2_battle_summon_minor_anim_state5_frame_counter`（0x540FA）= 1，回傳 0x14。0x275F7 的 `MOV EAX,0x14`／`RET` 與 `CAST_PHASE_CLOSE_BEGIN`（0x2760B 跳回來）共用，那條路徑不經過兩個寫入 |
| 000275fd-00027607 | src/anim/anisummn.c:105 | 行為相同 | `CMP EAX,3`／`JNZ`：`CAST_PHASE_HIT_BEGIN` 時回傳 0x3C，不讀寫任何狀態（畫格計數不重設） |
| 00027608-0002760b | src/anim/anisummn.c:106 | 行為相同 | `CMP EAX,6`／`JZ` 0x275F7：`CAST_PHASE_CLOSE_BEGIN` 時回傳 0x14 |
| 0002760d-00027615 | src/anim/anisummn.c:108 | 行為相同 | `CMP EAX,1`／`JZ` 0x27617、`CMP EAX,7`／`JNZ` 0x27648：`CAST_PHASE_OPEN_BACK` 或 `CAST_PHASE_CLOSE_BACK` 才進入隔次繪製 |
| 00027617-0002763b | src/anim/anisummn.c:109-116 | 行為相同 | `CMP byte ptr [0x540FB],0`／`JNZ` 0x2763E：翻轉旗標是 0 才繪製，src/ 寫成 `!…` 得到記憶體比較。由右而左推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、`dst_stride`（入口 +0x10）、`dst_origin`（入口 +0xC）、以 `MOVZX` 重讀的旗標（此時必為 0，即精靈 0）、`sprite_sheet`（入口 +8），呼叫 0x2935B（fd2_blit_indexed_sprite，cdecl 五個 dword），`ADD ESP,0x14` |
| 0002763e-00027647 | src/anim/anisummn.c:117-118 | 行為相同 | `XOR byte ptr [0x540FB],1`：不論有沒有繪製都翻轉，回傳 0 |
| 00027648-00027667 | src/anim/anisummn.c:121-125 | 行為相同 | `CMP EAX,4`／`JNZ` 0x27668：`CAST_PHASE_HIT_BACK` 時推入 −1、`dst_stride`、`dst_origin`、0、`sprite_sheet` 呼叫 0x2935B，每次都畫精靈 0，回傳 0 |
| 00027668-0002766b | src/anim/anisummn.c:127, 145 | 行為相同 | `CMP EAX,5`／`JNZ` 0x276E9：不是 `CAST_PHASE_HIT_FRONT`（即 2、8 與 9 以上）就回傳 0 |
| 00027671-00027695 | src/anim/anisummn.c:128-130 | 行為相同 | 推入 −1、`dst_stride`、`dst_origin` 後，`MOVZX EDX,byte ptr [0x540FA]`、`MOV EAX,EDX`、`SAR EDX,0x1F`、`SUB`、`SAR EAX,1` 是提升成 int 後的有號除以 2（被除數 0～255，修正項為 0），結果當精靈索引推入，再推入 `sprite_sheet`，呼叫 0x2935B，`ADD ESP,0x14` |
| 00027698-000276b3 | src/anim/anisummn.c:131-133 | 行為相同 | 畫格計數（推進前）以 `MOVZX` 讀進 EAX，`CMP EAX,6`／`JNZ` 0x276B5：等於 6 時推入 1、1、`[0x5411F]`（`data_fd2_audio_summon_spell_sfx_bank_buf_ptr`）呼叫 0x25A96（fd2_play_sfx_with_handle，cdecl 三個 dword），跳到 0x276C9 共用清除 |
| 000276b5-000276c9 | src/anim/anisummn.c:134-137 | 行為相同 | `CMP EAX,0x24`／`JNZ` 0x276CC：等於 0x24 時推入 1、2、`[0x5411F]` 呼叫 0x25B45（fd2_play_sfx_sample_from_bank，cdecl 三個 dword），`ADD ESP,0xC` |
| 000276cc-000276e8 | src/anim/anisummn.c:138-142 | 行為相同 | `INC byte ptr [0x540FA]`（uint8，沒有上限，255 之後回到 0），以 `MOVZX` 重讀，`CMP EAX,0x2C`／`JGE`、`CMP EAX,0x10`／`JLE` 跳到 0x276E9：推進後的計數 0x11～0x2B 時回傳 1。運算元是 0～255，有號與無號比較結果相同 |
| 000276e9-000276eb | src/anim/anisummn.c:145-146 | 行為相同 | `XOR EAX,EAX`／`RET`：其餘情況回傳 0 |
