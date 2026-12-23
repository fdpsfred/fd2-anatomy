# fd2_tick_summon_anim_variant_c_5slot_radial

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00026e39-00026e4e | src/anim/anisummn.c:1401-1408 | 行為相同 | `PUSH 0x6C`、`CALL 0x36CD7`（__CHK）的堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x44`。cdecl 五個堆疊參數在入口 +4～+0x14（框架內 [ESP+0x58]～[ESP+0x68]），呼叫者以 `ADD ESP,0x14` 清除（`watcom_abi.md`）；`dst_pitch` 整個函式留在 EBP。`MOV [ESP+0x30],0x3C8EFA2D` 是 `(float)(3.14159 / 180)` 的位元樣式。重建版與原版同為 309 條、逐條的運算碼與控制流相同，差別只有：`center_x`、`done`、`team` 與 `sin` 的回傳值暫存在哪個堆疊槽，以及 0x26EFB 與 0x2708D 兩處的暫存值放 EDX 而不是 ESI |
| 00026e56-00026e6e | src/anim/anisummn.c:1412-1413 | 行為相同 | `MOV ECX,5`、`REP MOVSD` 從 0x524F8 複製 5 個 int32 到 [ESP]，`MOVSD`、`MOVSB` 從 0x5250C 複製 5 byte 到 [ESP+0x24]：帶初值的區域陣列 `x_offsets`、`row_offsets`，初值與資料區逐值相同（{10,8,3,0,0}）。重建版的初值在 anisummn.c 的資料段，位置不同、內容相同；兩個陣列的位址都沒有傳出 |
| 00026e6f-00026e96 | src/anim/anisummn.c:1414-1423 | 行為相同 | `done`＝0、`center_x`＝0x1E（byte）；入口 +4 的 `caster_idx` 乘 0x50 加 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）讀 +6 的 `team`（byte）存進框架，`TEST AL,AL`／`JNZ`：不是 0（`TEAM_ENEMY`）就跳過。索引不檢查範圍 |
| 00026e98-00026eb2 | src/anim/anisummn.c:1424-1428 | 行為相同 | `center_x`＝0x5A；`i` 從 0 起、`CMP EBX,3`／`JL` 有號，正好 3 次：`x_offsets[i]` 取負（`NEG`）、`row_offsets[i]` 清 0（byte） |
| 00026eb4-00026ee2 | src/anim/anisummn.c:1431-1437 | 原本不同，已由「行為修正——fd2_tick_summon_anim_variant_c_5slot_radial 的階段參數只讀低 byte」commit 修正 | `MOVZX EAX,byte [ESP+0x68]` 只讀第 5 個參數的低 byte，`TEST`／`JNZ` 是 `(uint8)phase == CAST_PHASE_OPEN_BEGIN`；推入 1、2、`[0x5411F]` 呼叫 0x25A96（fd2_play_sfx_with_handle，cdecl 三個 dword），`ADD ESP,0xC`；0x54095、0x54096 寫 0（byte）；回傳 7，跳到結尾 0x270F9。原本 src/ 以整個 dword 比較各階段，高位 byte 不為 0 時結果不同 |
| 00026ee7-00026ef5 | src/anim/anisummn.c:1439-1440 | 行為相同 | 同一個 EAX 與 3 比較；0x54096 `MOVZX`／`TEST`／`JNZ`：旗標不是 0 就直接回傳 0xC |
| 00026ef7-00026f11 | src/anim/anisummn.c:1441-1444 | 行為相同 | 迴圈 `i` 0～4（`CMP EBX,5`／`JL` 有號）：0x5407C[i] 寫 −i（dword）、0x54090[i] 寫 0（byte） |
| 00026f13-00026f23 | src/anim/anisummn.c:1446-1449 | 行為相同 | 迴圈後的 EBX 暫存 0x5405C（`x_coord[2]`），0x54064（`x_coord[4]`）寫進 `x_coord[2]`，舊值寫進 `x_coord[4]`：完整互換；src/ 同樣以 `i` 暫存 |
| 00026f29-00026f4b | src/anim/anisummn.c:1451-1457 | 行為相同 | 0x54078（`y_coord[4]`）寫進 0x54070（`y_coord[2]`），`y_coord[4]` 寫的卻是 0x54095 零擴展的值（此時是半徑），`y_coord[2]` 的舊值沒有保留；src/ 照原版保留。0x54096 寫 1，回傳 0xC |
| 00026f50-00026f6e | src/anim/anisummn.c:1460-1465 | 行為相同 | EAX 與 6 比較；推入 1、3、`[0x5411F]` 呼叫 0x25A96；0x54095 寫 0x2A；跳到 0x26EDD 共用 `MOV EAX,7` 的回傳 |
| 00026f73-00026f85 | src/anim/anisummn.c:1467-1468 | 行為相同 | EAX 依序與 1、2、7、8 比較，都不是就跳到 0x2710F；四個比較都是相等比較 |
| 00026f8b-00026f93 | src/anim/anisummn.c:1469 | 行為相同 | `i` 從 0 起，遞增在 0x26F8F，`CMP EBX,5`／`JGE` 0x270E6 有號，正好 5 次 |
| 00026f99-00026faf | src/anim/anisummn.c:1470 | 行為相同 | `i` 乘 9 再乘 8 得 `i * 72`，`FILD dword`、`FMUL float [ESP+0x30]`、`FSTP double`：以單精度常數相乘後存成 double 的 `angle` |
| 00026fb3-00026ffe | src/anim/anisummn.c:1471-1475 | 行為相同 | 推入 `angle` 呼叫 0x3C885（cos，double 由 EDX:EAX 回傳）；結果載入後乘上 0x54095（`MOVZX` 成 word 再 `FILD word`，0～255 不為負）、加上 `center_x`（同樣的轉換），__CHP（0x377A4）向零捨入、`FISTP dword`，寫進 0x54054[i]。x87 堆疊上的運算次序與 src/ 相同：餘弦乘半徑再加中心 |
| 00027005-0002704c | src/anim/anisummn.c:1476-1479 | 行為相同 | 推入同一個 `angle` 呼叫 0x3C898（sin），乘 0x54095、乘 `[0x5022B]`（1.2，`SUMMON_RADIAL_Y_AMPLITUDE_SCALE`）、加 `[0x50233]`（30.0，`SUMMON_RADIAL_Y_OFFSET`），向零捨入後寫 0x54068[i] |
| 00027053-00027084 | src/anim/anisummn.c:1481-1485 | 行為相同 | `CMP byte [ESP+0x40],0`／`JZ` 0x270B8 分出 `TEAM_ENEMY`；其餘隊伍：階段 1 或 7 且 `i` < 2（`JL`），或階段 2 或 8 且 `i` > 1（`JLE` 離開），否則到迴圈遞增。每次都重讀階段的低 byte；有號比較 |
| 0002708a-000270b3 | src/anim/anisummn.c:1486-1491 | 行為相同 | 由右而左推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、`dst_pitch`、`dst_origin + y_coord[i] * dst_pitch + x_coord[i]`（32 位元，低位與號性無關）、4、`sprite_sheet`，呼叫 0x2935B（fd2_blit_indexed_sprite，cdecl 五個 dword），`ADD ESP,0x14` |
| 000270b8-000270e4 | src/anim/anisummn.c:1492-1500 | 行為相同 | `TEAM_ENEMY`：階段 2 或 8 時五槽都畫，引數相同（加法的次序不同，和相同），跳到 0x270A5 共用推入 4、`sprite_sheet` 與呼叫；重建版同樣合併 |
| 000270e6-000270f0 | src/anim/anisummn.c:1503-1504 | 行為相同 | 迴圈後重讀階段：2 時 0x54095 加 6（byte，超過 255 會繞回，與 uint8 的 `+=` 相同） |
| 000270f7-00027100 | src/anim/anisummn.c:1584-1585 | 行為相同 | `XOR EAX,EAX` 是函式最後的 `return 0`；0x270F9 起是結尾（`ADD ESP,0x44`、四個 `POP`、`RET`）。fd2_tick_summon_spell_setup_pre_animation_8slot 與 fd2_render_summon_aura_sprite_ring 也跳進這裡；重建版中同檔的前者同樣跳進本函式的結尾 |
| 00027101-0002710d | src/anim/anisummn.c:1505-1506 | 行為相同 | 階段 8 時 0x54095 減 6（byte）；其他（1、7）不變，都回傳 0 |
| 0002710f-0002711b | src/anim/anisummn.c:1507-1508 | 行為相同 | EAX 與 4、5 比較，都不是就跳到 0x270F7 回傳 0（9 以上的值不讀寫任何狀態）；`i`＝0，跳到 0x2719A 的測試 |
| 00027120-00027120 | src/anim/anisummn.c:1513-1514 | 行為相同 | 畫格計數為負時 0x54095 寫 4（精靈索引），由 0x271AB 的 `JL` 跳來 |
| 00027127-00027133 | src/anim/anisummn.c:1515-1517 | 行為相同 | 0x54095 `MOVZX` 後與 1 比較，相等時 0x54090[i] 寫 5（`SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE`）；兩個階段、畫不畫這個槽都執行 |
| 0002713a-00027161 | src/anim/anisummn.c:1524-1526 | 行為相同 | 隊伍 0 跳到 0x271C1；其餘：階段 4 且 `i` < 2，或階段 5 且 `i` > 1，有號比較 |
| 00027163-00027196 | src/anim/anisummn.c:1527-1534 | 行為相同 | 推入 −1、`dst_pitch`；ESI＝0x54095 的零擴展，`(row_offsets[ESI] + y_coord[i]) * dst_pitch + dst_origin + x_coord[i] + x_offsets[ESI]`（`row_offsets` MOVZX、`x_offsets` dword；兩次 PUSH 後 [ESP+0x2C]、[ESP+8] 是兩個陣列），再推入 ESI（精靈索引）與 `sprite_sheet` 呼叫 0x2935B。ESI 只有 0～4，不超出陣列 |
| 00027199-000271bc | src/anim/anisummn.c:1508-1512 | 行為相同 | `INC EBX`、`CMP EBX,5`／`JGE` 有號，正好 5 次；`CMP dword [i*4+0x5407C],0`／`JL` 有號，不為負時把計數的低 byte 寫進 0x54095 |
| 000271c1-000271cb | src/anim/anisummn.c:1536-1545 | 行為相同 | `TEAM_ENEMY`：只有階段 5 才畫，五槽都畫，跳到 0x27163 用同一段呼叫；src/ 寫成兩個相同的呼叫，重建版同樣由編譯器合併成一段 |
| 000271cd-000271dd | src/anim/anisummn.c:1548-1549 | 行為相同 | 階段不是 5（即 4）就跳到 0x272AE 回傳 `done`（0）；`i`＝0 |
| 000271df-000271f3 | src/anim/anisummn.c:1568-1570 | 行為相同 | `CMP EBX,5`／`JZ`：`i` 只有 0～4，永遠不成立；推入 1、1、`[0x5411F]` 呼叫 0x25B45（fd2_play_sfx_sample_from_bank），`ADD ESP,0xC`。src/ 保留這個比較 |
| 000271f6-0002720a | src/anim/anisummn.c:1573-1576 | 行為相同 | 0x5407C[i] 加 1（dword），等於 5（`SUMMON_VARIANT_C_FRAME_COUNT`）時歸 0 |
| 00027214-0002721e | src/anim/anisummn.c:1577-1578 | 行為相同 | 重讀計數，等於 2 時 `done`＝1（byte） |
| 00027223-00027236 | src/anim/anisummn.c:1549-1550 | 行為相同 | `INC EBX`、`CMP EBX,5`／`JGE` 有號，正好 5 次；ESI＝0x54090[i] 零擴展，0 就跳過附加效果 |
| 00027238-00027263 | src/anim/anisummn.c:1551-1557 | 行為相同 | 推入 −1、`dst_pitch`、`x_coord[i] + dst_origin + (y_coord[i] - 0x14) * dst_pitch - 0x3C`、ESI（精靈索引 5～9）、`sprite_sheet`，呼叫 0x2935B |
| 00027266-00027278 | src/anim/anisummn.c:1558-1562 | 行為相同 | 0x54090[i] 加 1（byte），`MOVZX` 後等於 0xA（`SUMMON_VARIANT_C_EXTRA_END_SPRITE`）時歸 0 |
| 0002727f-000272a9 | src/anim/anisummn.c:1564-1567 | 行為相同 | 推進前的計數為 0 才播音效：`i` 是 0 或 2 時推入 1、1、`[0x5411F]` 呼叫 0x25A96（fd2_play_sfx_with_handle），跳到 0x271F3 共用 `ADD ESP,0xC`；其餘跳到 0x271DF |
| 000272ae-000272b3 | src/anim/anisummn.c:1581 | 行為相同 | `MOVZX EAX,byte [ESP+0x3C]` 回傳 `done`，跳到結尾 0x270F9。全函式的副作用只有 0x54054～0x54096 的七個全域與三個 callee，沒有亂數抽取 |
