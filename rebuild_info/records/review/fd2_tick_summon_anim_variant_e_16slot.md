# fd2_tick_summon_anim_variant_e_16slot

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000274b0-000274c1 | src/anim/anisummn.c:409-412, 416-417 | 行為相同 | `PUSH 0x38`、`CALL 0x36CD7`（__CHK）的堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x10` 配置 16 byte 框架，正好是 `sprite_base` 的副本。cdecl 五個堆疊參數在入口 +4～+0x14（框架內 +0x24～+0x34），呼叫者以 `ADD ESP,0x14` 清除（`watcom_abi.md`）。`MOV EBP,[ESP+0x30]` 把入口 +0x10 的 `dst_stride` 整個函式留在 EBP。重建版探測量、保存的暫存器、框架大小相同，EBP 同樣放 `dst_stride`：`phase` 宣告成 `uint8` 才得到這個配置（`uint32` 加 `(uint8)` 轉型時 EBP 改放 `dst_origin`）。入口 +4 的 `caster_unit_id` 全函式沒有讀取，src/ 以 `(void)` 標明 |
| 000274c5-000274d1 | src/anim/anisummn.c:413-415 | 行為相同 | `MOV ECX,0x4`、`MOV EDI,ESP`、`MOV ESI,0x52539`、`REP MOVSD`：0x52539 起 16 byte 複製到框架 [ESP]～[ESP+0xF]，每個階段都在比對階段之前執行。src/ 是帶初值的區域陣列 `sprite_base`（`SUMMON_VARIANT_E_SLOT_COUNT` 個 uint8），重建版是同樣四條，ESI 的 fixup 指向 anisummn.c 的 `_DATA` 中的初值，16 byte 逐值與原版 0x52539 相同（00 08 18 10 08 00 18 10 重複兩次）；副本只讀，位址沒有傳出 |
| 000274d3-000274dc | src/anim/anisummn.c:420, 422 | 行為相同 | `XOR ESI,ESI` 是 `done_flag = 0`，`done_flag` 整個函式留在 ESI。`MOVZX EAX,byte ptr [ESP+0x34]` 只讀入口 +0x14 的低 byte，`TEST`／`JNZ`：不是 `CAST_PHASE_OPEN_BEGIN` 就跳到 0x274FF。src/ 的 `phase` 是 `uint8` 參數，重建版同樣是 MOVZX byte、比較值留在 EAX 供後面的比較使用；呼叫者推入 0～8 的 dword，高位不影響結果 |
| 000274de-000274fa | src/anim/anisummn.c:423-427 | 行為相同 | `slot = 0`（EBX），跳到 0x274F0 的測試；本體 `MOV EDX,EBX`、`NEG`、`ADD EDX,EDX` 算 −2×slot，寫 `data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot]`（0x540BA，倍率 4）。`CMP EBX,0x10`／`JL` 是 `slot < SUMMON_VARIANT_E_SLOT_COUNT` 的有號比較，正好 16 次。EAX = 3 跳到 0x275CE 收尾返回。src/ 寫成 `-slot * 2`，重建版同樣是 NEG 再 ADD |
| 000274ff-00027518 | src/anim/anisummn.c:429-430 | 行為相同 | `CMP EAX,3`／`JNZ`：`CAST_PHASE_HIT_BEGIN` 時 EAX = 0x22 跳到收尾；`CMP EAX,6`／`JNZ`：`CAST_PHASE_CLOSE_BEGIN` 時 EAX = 2 跳到收尾。相等比較，不讀寫任何狀態。重建版相同 |
| 0002751d-00027533 | src/anim/anisummn.c:431-432 | 行為相同 | `CMP EAX,2`／`JZ` 0x2752B、`CMP EAX,5`／`JNZ` 0x275CC：`CAST_PHASE_OPEN_FRONT` 或 `CAST_PHASE_HIT_FRONT` 才進入迴圈，其他值（1、4、7、8 與 9 以上）回傳 0。`slot = 0`（EBX）跳到 0x27530；`INC EBX` 在 0x2752F；`CMP EBX,0x10`／`JGE` 0x275C8：`slot < SUMMON_VARIANT_E_SLOT_COUNT` 有號比較，正好 16 次。重建版相同 |
| 00027539-0002754e | src/anim/anisummn.c:433-435 | 行為相同 | EAX = slot×4（`SHL 2`），`CMP dword [EAX+0x540BA],0`／`JL`、`CMP …,8`／`JGE`（有號）：畫格計數 0～7（`SUMMON_VARIANT_E_FRAME_COUNT`）才繪製，不符就跳到 0x27571 的音效判斷；負值表示這個槽還沒開始。每次都從全域重讀。重建版相同 |
| 00027550-0002756e | src/anim/anisummn.c:436-440 | 行為相同 | 由右而左推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、EBP（`dst_stride`）、入口 +0xC 的 `dst_origin`（`[ESP+0x34]`），`MOVZX EDX,byte [ESP+EBX+0xC]` 讀副本第 slot 項（三次推入後 +0xC 回到 [ESP]）、加重讀的畫格計數當精靈索引推入，再推入口 +8 的 `sprite_sheet`（`[ESP+0x38]`），呼叫 0x2935B（fd2_blit_indexed_sprite，cdecl 五個 dword），`ADD ESP,0x14`。精靈索引是 0、8、16、24 加 0～7。重建版逐條相同，推入順序與 EBP 的用途也相同 |
| 00027571-0002758a | src/anim/anisummn.c:442-444 | 行為相同 | 畫格計數重讀，`CMP …,0`／`JNZ`：等於 0（槽的第一格，含沒有繪製的情況）時推入 1、1、`[0x5411F]`（`data_fd2_audio_summon_spell_sfx_bank_buf_ptr`）呼叫 0x25A96（fd2_play_sfx_with_handle，cdecl 三個 dword），`ADD ESP,0xC`。判斷用的是推進前的畫格計數。重建版相同 |
| 0002758d-000275a6 | src/anim/anisummn.c:445-447 | 行為相同 | 畫格計數重讀，`CMP …,4`／`JNZ`：等於 4 時推入 1、2、`[0x5411F]` 呼叫 0x25B45（fd2_play_sfx_sample_from_bank），`ADD ESP,0xC`。重建版相同 |
| 000275a9-000275c3 | src/anim/anisummn.c:448-450 | 行為相同 | `INC dword [EBX*4+0x540BA]` 推進畫格計數（不論有沒有繪製，沒有重設），重讀 `CMP …,4`／`JNZ` 回到 0x2752F；等於 4 時 ESI（`done_flag`）= 1 再回到 0x2752F。重建版相同 |
| 000275c8-000275d5 | src/anim/anisummn.c:452, 455-456 | 行為相同 | 迴圈結束 `MOV EAX,ESI` 回傳 `done_flag`；0x275CC 其他階段 `XOR EAX,EAX` 回傳 0；0x275CE 共用收尾 `ADD ESP,0x10`、`POP` EBP、EDI、ESI、EBX、`RET`（不帶 byte 數，cdecl）。重建版相同 |
