# params_save_save
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位只有兩個必要候選，都是值 4 的立即數，各自屬於已有的定義，不新增任何 struct、enum 或常數。

- `fd2_battle_reset_tile_transient_state` 0x4DC10 `ADD EDI,0x4`（I:0004dc10:1）：EDI 在 0x4DC02 載入參數 1（tile map 起點），0x4DC07／0x4DC09 從 header +0、+2 讀寬度與高度，接著 0x4DC10 把 EDI 加 4，迴圈 0x4DC15-0x4DC2D 以 [EDI+1]～[EDI+3] 存取每格。這個 4 是 header 之後格陣列的起點，也就是 `src/include/battle.h` 既有 `battle_tile_map` 的 `tiles` 欄位位移（`ASSERT_OFFSET(battle_tile_map, tiles, 0x04)`），寫成 `offsetof(battle_tile_map, tiles)`，與 object2_00053a4d 等單位對同一個版面的寫法一致。迴圈內每格前進的 0x4DC2A `ADD EDI,0x4`（I:0004dc2a:1）不是本單位的候選，由 rest_save_save 處理。
- `fd2_save_compute_checksum` 0x4DBC6 `SUB ECX,0x4`（I:0004dbc6:1）：ECX 在 0x4DBC3 載入參數 2（含檢查碼的總長度），扣 4 後當 LODSB／LOOP 的次數，使加總不含尾端 uint32 檢查碼本身。這個 4 是檢查碼欄位的 byte 數，與 base_save_file 已審核通過的 `SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4` 中的 4 是同一個數；base_save_file 沒有為它另取名稱。本單位也保留字面值 4：預設 build 的函式本體是 `#pragma aux` 內嵌組語字串 `"sub ecx,4"`，字串中不能用 C 的常數或 `sizeof`，portable C 版 `size - 4` 與它逐條對應，函式標頭註解已說明「扣掉放檢查碼的最後 4 byte」；只改 portable C 版會讓兩個版本寫法不一致，另取名稱也沒有第二個使用處。

## 型別、長度、邊界與依據

- `battle_tile_map.tiles` 位移 4：header 是兩個 16 位元欄位（0x4DC07 讀 +0、0x4DC09 讀 +2），格從 +4 開始（0x4DC10、0x4DC15）；既有斷言 `ASSERT_OFFSET(battle_tile_map, tiles, 0x04)` 已涵蓋，不新增斷言。可攜 C 版的 `map` 是 `uint8 *`，`map + offsetof(battle_tile_map, tiles)` 與 `map + 4` 是同一個編譯期常數；預設建置的組語版照原版寫 `add edi,4`。
- 檢查碼長度 4：檢查碼是 uint32（呼叫者 0x3013B 寫入、0x100B5 比對緩衝區 +0x59C7 的 dword），0x4DBC6 從總長度扣掉它的 4 byte。

## 後續事項

1. base_save_file「## 交出的事項」第 4 項（I:0004dbc6:1，0x4DBC6 `SUB ECX,0x4`）：核對 0x4DBC3-0x4DBD0，ECX = 參數 2 − 4 當 LOOP 次數，4 確實是尾端 uint32 檢查碼欄位的 byte 數，與 `SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4` 的 4 同義。結論：本單位與 base_save_file 一樣不另取名稱，保留字面值 4（理由見「## 設計」）。

## 重大翻案

無

## 交出的事項

無

## 套用

src/ 修改只把一個字面值換成既有欄位的位移，不新增定義，FD2.EXE 應逐 byte 不變。行號是 HEAD 的行號，以引號中的原文定位。

1. `src/save/save.c` `fd2_battle_reset_tile_transient_state`：第 249 行 `    pTile = pTile + 4;`（位於 `tile_count = ...` 那一行之後、`do {` 之前的那一行；迴圈內第 255 行縮排較深的 `        pTile = pTile + 4;` 不改，那是 rest_save_save 的紀錄）→ `    pTile = pTile + offsetof(battle_tile_map, tiles);`。`battle_tile_map` 由 `fd2.h` 引入的 `battle.h` 宣告，`offsetof` 由 `common.h` 引入的 `<stddef.h>` 提供，不需要新增 include。
2. 不改的地方：`fd2_save_compute_checksum` 的 `"sub ecx,4"` 與 portable C 版的 `size - 4`（保留字面）；兩個函式標頭註解中的 4。
3. tests/ 沒有用到這個字面值，不需要改。FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；使 FD2.EXE 改變時，還原並回報，不自行改寫。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:?+0x0[]+0x0[]+0x0[]+0x0[] | 0x4 | 1 | offsetof(battle_tile_map, tiles) | 0004dc02, 0004dc07, 0004dc09, 0004dc10, 0004dc15 | tile map header 之後格陣列的起點 |
| param:fd2_save_compute_checksum#1 | 0x4 | 1 | 4 | 0004dbc3, 0004dbc6, 0004dbd0 | 尾端 uint32 檢查碼的 byte 數；本體是內嵌組語，保留字面，與 SAVE_FILE_CHECKSUM_OFFSET 的 4 一致 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004dbc6:1 | 4 | 尾端 uint32 檢查碼的 byte 數；本體是內嵌組語，保留字面，與 SAVE_FILE_CHECKSUM_OFFSET 的 4 一致 |
| I:0004dc10:1 | offsetof(battle_tile_map, tiles) | tile map header 之後格陣列的起點 |
