# 6：fd2_set_tile_overlay_bit_80 改名 fd2_mark_tile_unit_adjacent；它唯一的呼叫者 fd2_mark_aoe_plus_pattern_at 改名 fd2_mark_unit_and_adjacent_tiles

## 提議寫法

- 函式 `fd2_set_tile_overlay_bit_80`（0x146A7）改成 `fd2_mark_tile_unit_adjacent`，原型不變：`void fd2_mark_tile_unit_adjacent(uint32 x, uint32 y);`（src/include/battle.h，定義在 src/battle/btl_aitg.c）。
- 備案：審核者認為不必改時維持原名，改寫者只改標頭註解（拿掉「AoE splash」的說法）。

## 理由與 asm 位址（提出者）

- 函式本體 0x146A7-0x146D0：0x146B1 讀第 2 個堆疊參數 y、0x146B5 乘 `data_fd2_battle_map_width_tiles`（[0x53AC1]）、0x146BC 加第 1 個堆疊參數 x、0x146C0 `SHL EDX,0x2`、0x146C3-0x146CA 加 `data_fd2_battle_tile_map_ptr`（[0x53A51]）再加 6（`offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)`），0x146CD `OR byte ptr [EAX],0x80`。整個函式只做一件事：在一格的 `battle_tile.flags` 設 `BATTLE_TILE_FLAG_UNIT_ADJACENT`。
- 唯一呼叫者 0x14625（fd2_mark_aoe_plus_pattern_at）只對角色所在格的左、上、右、下四個在地圖內的鄰格呼叫它（0x14642、0x14653、0x1466A、0x14681，邊界檢查在 0x14639、0x1464A、0x14661、0x14678），中心格另以 0x146A1 `OR byte ptr [EAX],0x40` 設 `BATTLE_TILE_FLAG_UNIT`。
- 這個位元不是畫面上的 overlay，也不是法術範圍：資料物件紀錄 rest_battle_btl_aitg.md 與 object2_00053a5d.md 記載讀取端在路徑搜尋，0x4E3A2 `TEST AL,0x80`、0x4E3A6 `XOR CL,CL` 讓進入這種格之後剩餘步數歸 0。battle.h 的 `enum battle_tile_flag` 已依此命名為 `BATTLE_TILE_FLAG_UNIT_ADJACENT`。
- 現名的「overlay」在 asm 中沒有依據，「bit_80」是已有正式名稱的位元的中性寫法；第 1 階段後續事項第 46 則也要求重新檢視這個函式的名稱。
- 呼叫者 fd2_mark_aoe_plus_pattern_at 的名稱同樣帶著已被推翻的 AoE 說法，由它自己的單位決定是否提出改名；審核者若要一併處理，提出者沒有意見。

## 相關的 key

- 函式 fd2_set_tile_overlay_bit_80 @ 0x146A7。
- I:000146cd:1（`BATTLE_TILE_FLAG_UNIT_ADJACENT`）、I:000146ca:1、M:000146cd:R、M:000146cd:W（改名後的 classify/fd2_mark_tile_unit_adjacent.tsv）。

## 提出者

單位 fd2_set_tile_overlay_bit_80 的改寫者（第 36 張）。

## 狀態

通過，並把唯一的呼叫者一併改名。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x146A7-0x146D0、0x14625-0x146A6、0x145CD-0x14623 的全部指令，兩個函式的全部引用，以及讀取位元 0x80 的兩段指令（0x4E16E-0x4E1A5、0x4E330-0x4E3B2）。

寫入端：

- 0x146A7-0x146D0：`__CHK` 序言之後，EDX = [ESP+8]（y）× [0x53AC1]（地圖寬）+ [ESP+4]（x），`SHL EDX,0x2`（每格 4 byte），EAX = [0x53A51] + EDX + 6，0x146CD `OR byte ptr [EAX],0x80`，`RET`。沒有邊界檢查、沒有其他寫入。提出者的敘述正確。
- 對 0x146A7 的引用只有四個，全部在 0x14625 的函式內：0x14642（x−1, y；0x14639 `TEST EBX,EBX`／`JZ` 擋掉 x=0）、0x14653（x, y−1；0x1464A 擋掉 y=0）、0x1466A（x+1, y；0x1465B-0x14663 要求 x < 寬−1）、0x14681（x, y+1；0x14672-0x1467A 要求 y < 高−1）。之後 0x14689-0x146A1 對 (x, y) 自己那一格 `OR byte ptr [EAX],0x40`。
- 對 0x14625 的引用只有一個：0x1461B，在 fd2_paint_threat_overlay_for_team（0x145CD）的迴圈中。它走過每個執行期角色（步距 0x50，0x145E8），跳過已死亡的（0x145FB `TEST byte ptr [EBX+0x5],0x1`），依參數選一方（0x14601-0x14617 讀 +6 的陣營），把角色的 +0、+1（所在格的 x、y；0x145F4、0x145F7）推入後呼叫。所以 (x, y) 一定是某個角色所在的格，四個鄰格是與該角色相鄰的格，和法術或範圍攻擊無關。

讀取端：

- 0x4E193-0x4E1A0（fd2_flood_fill_neighbor_step）與 0x4E397-0x4E3A8（fd2_pathfind_neighbor_step_with_tiebreak）：讀該格 +2 的旗標 byte，`TEST AL,0x40`／`JNZ 0x4E1A4`（`STC`／`RET`，不能進入）；`TEST AL,0x80` 成立時 `XOR CL,CL`，把寫回該格殘餘步數（0x4E1A0、0x4E3A8 `MOV byte ptr [EBX],CL`）的值改成 0：進得去，但不能再往外走。這就是 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（「next to a marked unit: entering ends the move」）的意義。全程式沒有把這個位元拿去畫圖的指令依據；清除在 fd2_battle_reset_tile_transient_state（0x4DC1B `AND AH,0x1F`）。

結論：

- 現名的「overlay」沒有 asm 依據，「bit_80」是已有正式名稱的位元的中性寫法。採用 `fd2_mark_tile_unit_adjacent`：函式做的事正好是對一格設 `BATTLE_TILE_FLAG_UNIT_ADJACENT`，名稱與 enum 成員一致。
- 呼叫者 `fd2_mark_aoe_plus_pattern_at` 的「aoe」同樣沒有依據（見上：它標的是一個角色的所在格與四個鄰格），而且它的全部指令與唯一的呼叫點審核者都已讀過，所以一併改成 `fd2_mark_unit_and_adjacent_tiles`，原型不變：`void fd2_mark_unit_and_adjacent_tiles(uint32 x, uint32 y);`。
- `fd2_paint_threat_overlay_for_team`（0x145CD）的名稱不在這次處理：它有 5 個呼叫點，審核者沒有逐一讀過，「threat」是否成立要看那些呼叫點。第 1 階段後續事項第 46 則已要求重新檢視它，由它自己的單位在改寫時決定是否提出請求。

套用：

- 兩個名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（btl_aitg.c、rndscene.c、battle.h）、紀錄（classify/、functions/ 的檔名一併改）、區塊涵蓋名單與 golden 函式名單、改名紀錄，以及 Ghidra 的函式名（0x146A7、0x14625）。
- 兩個函式自己的標頭註解與 Ghidra plate 中「AoE」「overlay」的說法，由各自的單位（fd2_set_tile_overlay_bit_80、fd2_mark_aoe_plus_pattern_at；單位名稱不跟著改）在改寫與 Ghidra 對齊時處理；fd2_paint_threat_overlay_for_team 的註解同樣由它的單位處理。
- 關卡：建置零警告；`hash_check.py` 與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete`、`transcribe.py --complete` 都是 failures 0，`renames.py` exit 0；Ghidra 沒有 error bookmark，快照只有 functions.txt 兩列的函式名不同。

## 意義被推翻而受影響的函式

無。位元 0x40、0x80 的意義（角色所在格、與角色相鄰的格）在 `enum battle_tile_flag` 與資料物件紀錄中早已如此記載，這次只是讓兩個函式名稱跟上；已合併的單位中只有 fd2_init_runtime_char_for_battle 的逐筆歸類提到被改名的函式，它的敘述（「在角色所在格設這個位元」）本來就正確，只換了名稱。
