# fd2_tick_walk_step_footstep_sfx

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002c9ec-0002c9f8 | src/anim/aniui.c:38-45 | 行為相同 | `PUSH 0x3C`、`CALL __CHK` 是編譯器的堆疊探測；保存 ESI、EDI 後 `SUB ESP,0x24`：29 byte 的 `cadence_class_by_job` 對齊成 32，加上 [ESP+0x20] 的 `period`，重建版的框架、探測數值與保存的暫存器相同。第 1 個堆疊參數 `walking_char_idx`（入口 +4）；cdecl、呼叫者清除，沒有回傳值，與 anim.h 的原型相符 |
| 0002c9fb-0002ca09 | src/anim/aniui.c:40-43 | 行為相同 | `MOV ECX,7`、`MOV EDI,ESP`、`MOV ESI,0x52618`、`REP MOVSD`、`MOVSB`：資料區 29 byte 複製到框架 [ESP]～[ESP+0x1C]，在第一個呼叫之前。src/ 是帶 29 個初值的區域陣列 `uint8 cadence_class_by_job[29]`（詞彙補充請求第 13 則），重建版以同樣的五條指令複製本檔資料段中的初值；初值與 0x52618 起 29 byte 逐 byte 相同（`01 01 02 01 00 00 01 01 01 01 02 01 00 00 03 01 01 01 03 01 00 00 01 01 01 01 01 01 01`）。[ESP+0x1D]～[ESP+0x1F] 兩邊都沒有讀寫 |
| 0002ca0a-0002ca18 | src/anim/aniui.c:51 | 行為相同 | 推入 [ESP+0x30]（`walking_char_idx`）呼叫 `fd2_check_char_is_flying`（0x1F183），`ADD ESP,4`；`TEST EAX,EAX`、`JZ`：回傳 0 走 else 支，非 0 走飛行分支 |
| 0002ca1a-0002ca3e | src/anim/aniui.c:52-56 | 行為相同 | `MOVZX` 讀 0x540FE `data_fd2_audio_walk_step_sfx_cadence_counter`（uint8 零擴充，值 0～255），`period` = 6（`FOOTSTEP_SFX_PERIOD_FLYING`）存 [ESP+0x20]；`SAR EDX,0x1F` 符號擴充後 `IDIV [ESP+0x20]`：有號除法，與 src/ 的 `int % int` 相同（uint8 提升成 int）；被除數非負，除數非 0。餘數非 0 跳到 0x2CACB 不播放；為 0 推入 1、0xA（`COMMON_SFX_FOOTSTEP_FLYING`）後跳到 0x2CABD 的共用呼叫 |
| 0002ca43-0002ca5c | src/anim/aniui.c:58-59 | 行為相同 | `walking_char_idx` ×5 再 `SHL 4` 得 ×0x50（`runtime_char` 的元素大小），加 [0x53A45] `data_fd2_battle_runtime_char_array_ptr`，`MOVZX` 讀 +0x20 `job_id`；`MOVZX EAX,byte [ESP+EAX-1]` 讀 `cadence_class_by_job[job_id - 1]` 零擴充存進 int 的 `cadence_class`。沒有範圍檢查：`job_id` 為 0 時讀到陣列前 1 byte，兩邊相同 |
| 0002ca61-0002ca85 | src/anim/aniui.c:60-65 | 行為相同 | `TEST EAX,EAX`、`JNZ`：類別等於 `FOOTSTEP_CADENCE_CLASS_0`（0）時 `period` = 6（`FOOTSTEP_SFX_PERIOD_CLASS_0`），0x2CA74 起的共用段以同樣的 `SAR`／`IDIV` 有號取餘數；餘數 0 推入 1、9（`COMMON_SFX_FOOTSTEP`）跳到共用呼叫，否則跳到 0x2CACB |
| 0002ca87-0002ca9b | src/anim/aniui.c:66-71 | 行為相同 | `CMP EAX,1`、`JNZ`：類別等於 `FOOTSTEP_CADENCE_CLASS_1` 時重讀計數器、`period` = 4（`FOOTSTEP_SFX_PERIOD_CLASS_1`），`JMP` 到 0x2CA74 與類別 0 共用除法與推入 9；src/ 兩個分支各自寫判斷與呼叫，編譯器把相同的尾段合併，重建版同樣跳回 0x2CA74 對應處 |
| 0002ca9d-0002cabb | src/anim/aniui.c:72-77 | 行為相同 | 其他類別（表中的 2、3）：`period` = 9（`FOOTSTEP_SFX_PERIOD_OTHER`），有號 `IDIV` 取餘數；餘數 0 推入 1、0xB（`COMMON_SFX_FOOTSTEP_SLOW`）落到共用呼叫，否則跳到 0x2CACB |
| 0002cabd-0002cac8 | src/anim/aniui.c:54-55、63-64、69-70、75-76 | 行為相同 | 四個分支共用：推入 [0x53EEC] `data_fd2_audio_fdother_sfx_bank_buf_ptr` 當第 1 個參數，呼叫 `fd2_play_sfx_with_handle`（0x25A96），`ADD ESP,0xC`；參數順序（音效庫、音效索引、播放次數 1）與呼叫者清除相同，回傳值不用 |
| 0002cacb-0002cad6 | src/anim/aniui.c:80-81 | 行為相同 | `INC byte [0x540FE]`：不論是否播放都把計數器加 1，uint8 在 256 環繞；`ADD ESP,0x24`、還原 EDI、ESI、`RET` |
