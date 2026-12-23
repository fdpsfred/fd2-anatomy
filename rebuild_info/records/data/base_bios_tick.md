# base_bios_tick
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

基礎詞彙：BIOS 資料區的計時器 tick 計數。它在真實模式位址 0040:006C，DOS/4G 的平面模式下就是線性位址 0x46C，BIOS 的計時器中斷每秒約把它加 18.2 次。遊戲直接讀這個位址，用來決定動畫要不要前進一格、等待幾個 tick，以及取亂數種子。

本單位只有一個名稱，沿用 src/ 已有的巨集，不新增任何宣告：

| 名稱 | 定義（`src/include/common.h`） | 意義 |
| --- | --- | --- |
| BIOS_TICK_WORD | `(*(volatile uint16 *)0x46CuL)`；以 FD2_REPLAY 建置時是 `((uint16)fd2_replay_tick())` | tick 計數的低 16 bit word。每寫一次就是對 0x46C 做一次 16 bit 讀取 |

裁決的幾處：

- **只留 BIOS_TICK_WORD，刪掉 BIOS_TICK_COUNT。** src/ 另有以 32 bit 讀同一位址的巨集 `BIOS_TICK_COUNT`（`(*(volatile uint32 *)0x46CuL)`），只用在兩處，兩處都立刻轉成 uint16。原版程式載入位址 0x46C 的指令共 49 條（以位元組樣式 `6C 04 00 00` 搜尋整個程式碼區，命中 49 處，正好是本單位的 49 筆立即數紀錄），每一條的下一條指令都只讀 16 bit，沒有任何一處讀 32 bit：
  - `MOVSX EAX,word ptr [EAX]` 32 處（例如 0x1298C、0x17ABC、0x32030）、`MOVSX ESI,word ptr [EAX]` 2 處（0x12DE1、0x18C65）、`MOVSX EAX,word ptr [EBX]` 1 處（0x1B2FB）、`MOVSX ESI,word ptr [ESI]` 1 處（0x1E5D6）；
  - `MOV AX,word ptr [EAX]` 6 處（0x11AC6、0x11AEC、0x16C92、0x178C4、0x2CDD4、0x2D888）、`MOV AX,word ptr [EDX]` 4 處（0x16D0A、0x16D9F、0x2D906、0x2D993）、`MOV BX,word ptr [EBX]` 1 處（0x2CDC3）、`MOV BX,word ptr [EAX]` 1 處（0x2CE0D）；
  - `LODSW` 1 處（0x4DFC8）。

  `BIOS_TICK_COUNT` 的兩個使用處對應的原版指令也是 16 bit 讀取：`fd2_read_bios_midnight_tick` 是 0x4DFC3 `MOV ESI,0x46c`、0x4DFC8 `LODSW`；`fd2_wait_n_bios_ticks` 迴圈內是 0x17AC4 `MOV EAX,0x46c`、0x17AC9 `MOVSX EAX,word ptr [EAX]`。所以 32 bit 的讀法沒有 asm 依據，兩處都改寫成 BIOS_TICK_WORD，巨集 `BIOS_TICK_COUNT` 刪除。
- **不另取位址常數。** 49 筆立即數的值是位址 0x46C 本身，但 src/ 不單獨寫這個位址：位址包在巨集裡，重播建置（FD2_REPLAY）才能把每一次讀取換成虛擬時鐘 `fd2_replay_tick()`。遊戲程式若直接拿位址常數去讀，重播建置就換不掉那一次讀取。因此 49 筆立即數與緊接著的 49 筆記憶體讀取，寫法都是 BIOS_TICK_WORD（一次「載入位址加讀取」對應 src/ 的一個 BIOS_TICK_WORD）。
- **型別維持 uint16。** 讀出的 word 多數以有號方式使用（MOVSX 或 CWDE 延伸後與 32 bit 的上次 tick 相減、比較），但 0x4DFC8 的 `LODSW` 之前先以 0x4DFC1 `XOR EAX,EAX` 把 EAX 清成 0，讀到的值零延伸後當回傳值；0x11AC6、0x11AEC 讀到的 AX 由下一條指令（0x11AC9、0x11AEF）原樣存進 16 bit 的全域。號性是每個使用處的事，不是這個位址的事：巨集維持無號的 word，使用處照現在的寫法以 `(int16)` 轉型表達有號延伸。把巨集改成 int16 不會讓任何一處更貼近 asm，還要逐處重寫轉型，所以不改。
- **巨集留在 `common.h`。** 讀取處分布在 src/input/、src/gfx/、src/dialog/、src/field/、src/ui_menu/、src/life/、src/anim/ 七個子系統，是跨子系統共用的硬體位址，放共用 header。它是帶解參考的運算式，不是整數常數，所以是 `#define` 而不是 enum 常數；Ghidra 沒有對應的型別或標籤（0x46C 在所有記憶體區塊之外，最低的區塊從 0x10000 起）。
- `fd2_play_class_promotion_cinematic` 的 0x2A46D、0x2A472：讀到的 tick 沒有被使用。0x2A475 的 `JZ` 看的是 0x2A46A `ADD ESP,0xc` 留下的旗標（`MOV`、`MOVSX` 不改旗標），之後 EAX 在 0x2A483 被覆寫。這筆立即數的意義仍是 tick 計數的位址，與同組其他成員相同，留在本組。src/ 寫成 `(int)(int16)BIOS_TICK_WORD != last_tick`，`last_tick` 是沒有指定初值的區域變數：WPP386 刪掉這種比較的 `CMP`、留下讀取與 `JZ`，編出的指令與原版逐條相同。
- `fd2_wait_input_with_recruitment_repaint` 的 0x3202B、0x3203B：第 1 階段的說明比其他成員短（沒寫「線性」），asm 是 `MOV EAX,0x46c` 接 `MOVSX EAX,word ptr [EAX]`（0x32030、0x32040），前者與 0x54127 比較、後者存進 0x54127，與其他成員同義。

## 型別、長度、邊界與依據

- 位址：0x46C，載入暫存器後當指標（0x12987 `MOV EAX,0x46c`、0x16D05 `MOV EDX,0x46c`、0x2CDBE `MOV EBX,0x46c`、0x1E5D1 與 0x4DFC3 `MOV ESI,0x46c`）。
- 寬度：16 bit。49 次讀取全部是 word（見「設計」的清單）；BIOS 的計數本身是 32 bit，但程式從不讀高 16 bit。
- 讀寫：只讀。49 處都是讀取，沒有任何指令寫入 0x46C。
- 號性：儲存型別 uint16；使用處的延伸方式見「設計」。有號延伸後的差值小於 0 代表 word 回繞或午夜歸零，各個等待函式都把它當成「時間到了」處理（例如 0x129A8-0x129AA `TEST EAX,EAX`、`JGE`；0x17AD2-0x17AD6 差值為負時加 0x10000）。
- `volatile`：這個位置由計時器中斷修改，忙等迴圈每一輪都要重新讀取（0x17AC4-0x17ADD 的迴圈跳回 0x17AC4，重新載入位址並讀取）。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他紀錄「交出的事項」中交給本單位的：

1. rest_gfx_palette：退回 M:0001298c:R、M:0001299f:R、M:000129ca:R（`fd2_tick_chapter_palette_animation` 讀 0x46C 的 word 並有號擴展）。結論：確認屬於本單位。0x12987、0x1299A、0x129C5 都是 `MOV EAX,0x46c`，下一條 0x1298C、0x1299F、0x129CA 都是 `MOVSX EAX,word ptr [EAX]`；前兩次減去 0x53C0F 的上次 tick（0x1298F、0x129A2），第三次存進 0x53C0F（0x129CD）。三筆都認領，寫法 BIOS_TICK_WORD。
2. 同一種紀錄不只這三筆：49 處載入位址的指令後面各有一筆讀取紀錄（類別 `global`，說明都是「BIOS 資料區 0x46C 計時器 tick 計數的低 16 bit word」）。其餘 46 筆不在本單位的候選中，但存取的對象就是本單位的 tick 計數，逐筆讀過後一併在「個別決定」認領，免得它們散在十多個「其餘」單位再逐一退回。

## 重大翻案

- src/ 有一個把 BIOS tick 計數當成 32 位元整數讀取的巨集 `BIOS_TICK_COUNT`，但原版遊戲從來不讀 32 位元：全部 49 處都只讀低 16 位元（0x4DFC8、0x17AC9，以及「設計」列出的其餘各處）。這個巨集刪除，統一用 `BIOS_TICK_WORD`。

## 交出的事項

- 逐函式改寫（第 36 張）：`src/life/main.c` 第 115 行 `(uint32)(int32)*(int16 *)0x46C` 還寫著字面位址（asm 0x25D83 `MOV EAX,0x46c`、0x25D88 `MOVSX EAX,word ptr [EAX]`、0x25D8B 存進 0x53C0F），應改成 `(uint32)(int32)(int16)BIOS_TICK_WORD`。本單位的套用清單不改它：重播建置下這會多一次虛擬時鐘的讀取，之後每個由 tick 決定的動畫相位都跟著移動，`tests/play/golden/` 的畫面要重新確認，不是「FD2.EXE 不變」的關卡看得到的。同檔第 788、793 行註解中的 `*(int16*)0x46C` 屆時一併改寫。
- 逐函式改寫（第 36 張）：`.scratch/src-ghidra-refine-run/phase1_followups.tsv` 第 13 則（`fd2_read_bios_midnight_tick` 可以考慮改用 BIOS_TICK_WORD）已由本單位的套用清單完成，那一則可以結案。
- 逐函式改寫（第 36 張）：`fd2_play_class_promotion_cinematic` 的 src/ 沒有 0x2A46D-0x2A472 那次沒有作用的 tick 讀取。讀取 0x46C 沒有副作用，正式建置的行為相同；是否要以 `(void)BIOS_TICK_WORD` 之類的寫法重現，由改寫者依該函式的關卡決定。
- 工具與知識庫：`tools/timing/test_timing.py` 第 458 行的說明與第 466 行的條件、`tools/src_refine/data/src_info.json` 中 `fd2_read_bios_midnight_tick`、`fd2_wait_n_bios_ticks` 的描述還提到 `BIOS_TICK_COUNT`；套用後這個名稱不存在（第 466 行的條件仍然成立，只是多了一個永遠不符合的名稱），知識庫翻新或下次整理工具時刪掉。

## 套用

src/ 修改只換巨集名稱與刪掉沒有使用者的巨集，FD2.EXE 應逐 byte 不變：Watcom 9.5a 對 `(uint16)BIOS_TICK_COUNT` 產生的本來就是 16 bit 讀取（`tests/OUT/obj/INPUT.OBJ` 中這兩處都是 `B8 6C 04 00 00`、`66 8B 00`，即 `MOV EAX,0x46c`、`MOV AX,[EAX]`）。`apply.py gate` 的結果不是 identical 時，把第 1～3 項全部還原並回報 blocked，不自行改寫。行號以本紀錄寫成時的 src/ 為準。

1. `src/input/input.c` 第 42 行（`fd2_read_bios_midnight_tick` 的本體）：

   `    return (uint16)BIOS_TICK_COUNT;` 改成 `    return BIOS_TICK_WORD;`

2. `src/input/input.c` 第 88 行（`fd2_wait_n_bios_ticks` 的迴圈內）：

   `            ((uint16)BIOS_TICK_COUNT` 改成 `            (BIOS_TICK_WORD`

   下一行 `           - (uint16)data_fd2_engine_wait_n_bios_ticks_last_seen);` 不動。

3. `src/include/common.h`：
   - 刪除 `#define BIOS_TICK_COUNT  (fd2_replay_tick())` 那一行（`#ifdef FD2_REPLAY` 區段內）。
   - 刪除 `#define BIOS_TICK_COUNT  (*(volatile uint32 *)0x46CuL)` 那一行（`#else` 區段內）。
   - 在 `#define BIOS_KBD_TAIL   (*(volatile uint16 *)0x41CuL)` 那一行之後、`#ifdef FD2_REPLAY` 之前插入下面的註解（不空行）：

```c
/* BIOS_TICK_WORD: low word of the BIOS timer tick count at linear 0x46C
 * (BDA 0040:006C, incremented about 18.2 times per second by the timer
 * interrupt). Each use is one 16-bit read. The game never reads the high
 * word; uses that need the signed value cast the result to int16. */
```

4. 不改的地方：`src/life/main.c` 第 115 行的 `*(int16 *)0x46C`（見「交出的事項」）；註解中的 0x46C；`tests/play/replay.c` 的 `fd2_replay_tick`（仍由 BIOS_TICK_WORD 使用）。
5. tests/ 沒有使用 `BIOS_TICK_COUNT`，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 沒有要套用的項目：本單位沒有型別、沒有全域、沒有標籤項目。

### 手動

無：本單位沒有 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| word ptr [EAX] | 0x46c | 41 | BIOS_TICK_WORD | 00012987, 0001298c, 00017ac4, 00017ac9, 00016c8d, 00016c92, 00012ddc, 00012de1, 0002a46d, 0002a472, 0003202b, 00032030 | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| word ptr [EDX] | 0x46c | 4 | BIOS_TICK_WORD | 00016d05, 00016d0a, 00016d9a, 00016d9f | tick 計數的位址載入 EDX，下一條 MOV AX,[EDX] 以 word 讀取 |
| word ptr [EBX] | 0x46c | 2 | BIOS_TICK_WORD | 0001b2f6, 0001b2fb, 0002cdbe, 0002cdc3 | tick 計數的位址載入 EBX，下一條指令以 word 讀取 |
| word ptr [ESI] | 0x46c | 1 | BIOS_TICK_WORD | 0001e5d1, 0001e5d6 | tick 計數的位址載入 ESI，下一條 MOVSX ESI,word ptr [ESI] 以 word 讀取 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004dfc3:1 | BIOS_TICK_WORD | 沒有用途資訊的 1 筆：0x4DFC3 `MOV ESI,0x46c` 接 0x4DFC8 `LODSW`，讀的是同一個 word；src/ 原本寫成 BIOS_TICK_COUNT，套用時改成 BIOS_TICK_WORD |
| M:00011ac6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，下一條把 AX 存進 16 bit 全域 |
| M:00011aec:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，下一條把 AX 存進 16 bit 全域 |
| M:00011f04:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00011f1b:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00011f59:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00011f83:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:000120a4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:000120be:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00012114:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00012127:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00012150:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:000127f6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0001280d:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0001298c:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| M:0001299f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| M:000129ca:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| M:00012dcb:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00012de1:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [EAX] |
| M:0001346f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0001347f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00016c92:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，之後以 MOVSX 讀回（0x16D0E） |
| M:00016d0a:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] 接 CWDE |
| M:00016d9f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX]，之後以 MOVSX 讀回（0x16D0E） |
| M:000178c4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] 接 CWDE |
| M:000178f5:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00017abc:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00017ac9:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00017ae4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00018bbe:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00018c65:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [EAX] |
| M:00019b1e:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00019b4e:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0001b2fb:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EBX] |
| M:0001e5d6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [ESI] |
| M:0001e5ea:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0001e5f8:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:000201de:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:000202db:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00025d88:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；main 寫成 `(uint32)(int32)(int16)BIOS_TICK_WORD`，存進 0x53C0F（0x25D8B） |
| M:0002a472:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；讀到的值沒有被使用，src/ 寫成與沒有指定初值的 `last_tick` 比較 |
| M:0002cdc3:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV BX,[EBX] |
| M:0002cdd4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] |
| M:0002ce0d:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV BX,[EAX] |
| M:0002d888:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] |
| M:0002d906:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] 接 CWDE |
| M:0002d993:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] |
| M:00032030:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:00032040:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| M:0004dfc8:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：LODSW（EAX 先清成 0，零延伸的 word 當回傳值） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011ac1:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011ac6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，下一條把 AX 存進 16 bit 全域 |
| I:00011ae7:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011aec:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，下一條把 AX 存進 16 bit 全域 |
| I:00011eff:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011f04:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00011f16:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011f1b:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00011f54:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011f59:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00011f7e:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00011f83:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001209f:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000120a4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:000120b9:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000120be:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001210f:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00012114:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00012122:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00012127:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001214b:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00012150:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:000127f1:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000127f6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00012808:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001280d:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00012987:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001298c:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| I:0001299a:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001299f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| I:000129c5:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000129ca:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；rest_gfx_palette 退回給本單位 |
| I:00012dc6:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00012dcb:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00012ddc:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00012de1:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [EAX] |
| I:0001346a:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001346f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001347a:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001347f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00016c8d:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00016c92:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX]，之後以 MOVSX 讀回（0x16D0E） |
| I:00016d05:1 | BIOS_TICK_WORD | tick 計數的位址載入 EDX，下一條 MOV AX,[EDX] 以 word 讀取 |
| M:00016d0a:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] 接 CWDE |
| I:00016d9a:1 | BIOS_TICK_WORD | tick 計數的位址載入 EDX，下一條 MOV AX,[EDX] 以 word 讀取 |
| M:00016d9f:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX]，之後以 MOVSX 讀回（0x16D0E） |
| I:000178bf:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000178c4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] 接 CWDE |
| I:000178f0:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000178f5:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00017ab7:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00017abc:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00017ac4:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00017ac9:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00017adf:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00017ae4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00018bb9:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00018bbe:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00018c60:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00018c65:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [EAX] |
| I:00019b19:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00019b1e:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00019b49:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00019b4e:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001b2f6:1 | BIOS_TICK_WORD | tick 計數的位址載入 EBX，下一條指令以 word 讀取 |
| M:0001b2fb:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EBX] |
| I:0001e5d1:1 | BIOS_TICK_WORD | tick 計數的位址載入 ESI，下一條 MOVSX ESI,word ptr [ESI] 以 word 讀取 |
| M:0001e5d6:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX ESI,word ptr [ESI] |
| I:0001e5e5:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001e5ea:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0001e5f3:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0001e5f8:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:000201d9:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000201de:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:000202d6:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:000202db:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:00025d83:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00025d88:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；main 寫成 `(uint32)(int32)(int16)BIOS_TICK_WORD`，存進 0x53C0F（0x25D8B） |
| I:0002a46d:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0002a472:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX]；讀到的值沒有被使用，src/ 寫成與沒有指定初值的 `last_tick` 比較 |
| I:0002cdbe:1 | BIOS_TICK_WORD | tick 計數的位址載入 EBX，下一條指令以 word 讀取 |
| M:0002cdc3:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV BX,[EBX] |
| I:0002cdcf:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0002cdd4:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] |
| I:0002ce08:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0002ce0d:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV BX,[EAX] |
| I:0002d883:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:0002d888:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EAX] |
| I:0002d901:1 | BIOS_TICK_WORD | tick 計數的位址載入 EDX，下一條 MOV AX,[EDX] 以 word 讀取 |
| M:0002d906:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] 接 CWDE |
| I:0002d98e:1 | BIOS_TICK_WORD | tick 計數的位址載入 EDX，下一條 MOV AX,[EDX] 以 word 讀取 |
| M:0002d993:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOV AX,[EDX] |
| I:0003202b:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00032030:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0003203b:1 | BIOS_TICK_WORD | tick 計數的位址載入 EAX，下一條指令以 word 讀取（MOVSX 34 處、MOV AX 6 處、MOV BX 1 處） |
| M:00032040:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：MOVSX EAX,word ptr [EAX] |
| I:0004dfc3:1 | BIOS_TICK_WORD | 沒有用途資訊的 1 筆：0x4DFC3 `MOV ESI,0x46c` 接 0x4DFC8 `LODSW`，讀的是同一個 word；src/ 原本寫成 BIOS_TICK_COUNT，套用時改成 BIOS_TICK_WORD |
| M:0004dfc8:R | BIOS_TICK_WORD | 讀 BIOS 資料區 0x46C 的 tick 計數 word：LODSW（EAX 先清成 0，零延伸的 word 當回傳值） |
