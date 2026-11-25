# consts_hp_bar_geometry
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一個列舉常數 `enum hp_bar_geometry`，放在 `src/include/gfx.h`（src/gfx/ 子系統；Ghidra 型別放 `/fd2/gfx`），緊接在 `enum composite_area_geometry` 之後。它是戰鬥對戰面板上 HP 條的畫面幾何：HP 條由 `fd2_render_combat_hp_bar_segments`（0x1E739）一欄一欄畫出，每一段是寬 1 像素的精靈，段數就是欄數。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| HP_BAR_FULL_SEGMENTS | 0x46（70） | HP 條滿格時的填滿段數，也是 HP 條最右一欄的欄位索引：填滿段數達到這個值時，填滿部分的右端段畫在第 0x46 欄，不再補空段與右端蓋 |

HP 條的版面（依 `fd2_render_combat_hp_bar_segments` 的 asm；第 3 個參數是填滿段數 n，目的位址是第 0 欄位址加欄位索引，0x1E785、0x1E7A6、0x1E7C2）：

- n > 0：第 0 欄畫左端段（0x1E759-0x1E763），第 1～n−1 欄畫填滿中段（0x1E772-0x1E78A），第 n 欄畫填滿部分的右端段（0x1E78C-0x1E796）。n ≥ 0x46 時到此返回（0x1E79E `CMP EBP,0x46`、0x1E7A1 有號 `JGE`）；n < 0x46 時第 n+1～0x45 欄畫空段（0x1E7A3-0x1E7C0），右端蓋畫在第 0x46 欄（0x1E7A9 `CMP EDX,0x45`、0x1E7AC、0x1E7DF）。所以 n > 0 時 HP 條佔第 0～0x46 欄，n 的有效範圍是 1～0x46，n = 0x46 是滿格。
- n ≤ 0：第 0～0x44 欄畫空段，右端蓋畫在第 0x45 欄（0x1E7C2-0x1E7DD、0x1E7DF）。

本單位的兩筆紀錄是把 HP 換算成 n 的兩處：

- 0x1E8FB（`fd2_animate_combat_hit_with_hp_drain`）：`IMUL EDX,[ESP+0x8],0x46` 後 `IDIV [ESP]`，攻擊前 HP × 0x46 ÷ 最大 HP，商放進 EBX（0x1E908）當扣血動畫的起始段數，0x1E942 推入當 `fd2_render_combat_hp_bar_segments` 的第 3 個引數。HP 等於最大 HP 時得 0x46，正是滿格段數：寫 HP_BAR_FULL_SEGMENTS。
- 0x1E827（`fd2_render_combatant_hp_bar_proportional`）：`IMUL EDX,EDX,0x45` 後 `IDIV ECX`、0x1E831 `INC EAX`，目前 HP × 0x45 ÷ 最大 HP + 1，0x1E832 推入當同一個 callee 的第 3 個引數。HP 是 0 時不呼叫（0x1E823-0x1E825），所以這個式子把 1～最大 HP 對應到 1～0x46：乘數 0x45 是「滿格段數減去保底的那 1 段」，寫 HP_BAR_FULL_SEGMENTS - 1。不另取第二個常數名：0x45 在這裡沒有獨立的意義，它與後面的 +1 合起來才得到滿格 0x46，寫成減 1 的運算式能直接看出這個關係。

兩處的換算式不同是原版的事實（扣血動畫的起點用 ×0x46 不加 1，靜態顯示與扣血動畫的終點用 ×0x45 加 1），src/ 照原版保留兩種算式。

不屬於本單位候選、但與這個常數同義的立即數（0x1E79E 的 0x46，0x1E7A9、0x1E7C5、0x1E930 的 0x45）是其他單位的候選，本單位不認領，建議的寫法見「交出的事項」。

## 型別、長度、邊界與依據

- HP_BAR_FULL_SEGMENTS 是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum hp_bar_geometry */` 註記，不影響任何版面。
- 兩處都是乘法的立即數（0x1E827 `IMUL EDX,EDX,0x45`、0x1E8FB `IMUL EDX,[ESP+0x8],0x46`），不是比較，沒有「enum 常數用在有號比較時要轉型」的問題。被乘數是零擴展的 16 位元 HP（0x1E81B `MOVZX EDX,word ptr [EAX+0x40]`、0x1E8EC `MOVZX EAX,word ptr [EBP+0x40]`），乘積取低 32 位元，乘數的號性不影響產生的指令；之後的除法是有號的（0x1E82C `SAR EDX,0x1f`、0x1E82F `IDIV ECX`；0x1E902、0x1E905），src/ 現有的寫法已把乘積放進有號變數或轉成 int 再除，本設計不改除法那一側。
- 滿格 0x46 的依據：0x1E79E `CMP EBP,0x46`、0x1E7A1 `JGE 0x1e7f1`（填滿段數不小於 0x46 就不補空段與右端蓋）；0x1E7A9 `CMP EDX,0x45`、0x1E7AC `JGE 0x1e7df`（空段畫到第 0x45 欄、右端蓋在第 0x46 欄）。
- 段數的範圍：0x1E827-0x1E831 得 1～0x46（HP 為 0 時在 0x1E825 跳過）；0x1E8FB-0x1E908 得 0～0x46；扣血動畫迴圈從起始段數往下畫到「攻擊後 HP × 0x45 ÷ 最大 HP + 1」（0x1E930-0x1E940，EBX 小於它時離開）。「HP 不超過最大 HP」是遊戲狀態的前提，asm 沒有檢查；HP 超過最大 HP 時段數會超過 0x46，callee 的填滿中段迴圈沒有上限（0x1E788-0x1E78A）。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他紀錄「交出的事項」中沒有交給本單位的項目；runtime_char.md 把本單位的兩筆候選（I:0001e827:2、I:0001e8fb:2）退回到這裡，已在「## 決定」認領。

## 重大翻案

- src/ 註解說 HP 條「最大寬度是 0x45（69）段」，實際上滿格的填滿段數是 0x46（70），HP 條佔第 0～0x46 欄共 71 欄；0x45 只是換算式裡的乘數（之後還要加 1）與空段的最後一欄。依據：0x1E79E-0x1E7A1、0x1E7A9-0x1E7AC、0x1E827-0x1E831（`src/gfx/rndscene.c` 第 797、859、869 行的註解）。

## 交出的事項

- rest_gfx_rndscene、params_gfx_rndscene（持有 `fd2_render_combat_hp_bar_segments` 的紀錄）：0x1E79E `CMP EBP,0x46`（I:0001e79e:1）是滿格段數，建議寫 HP_BAR_FULL_SEGMENTS（src/ 現在寫成 `0x45 < (int32)filled_count`，改成 `(int)HP_BAR_FULL_SEGMENTS <= (int32)filled_count` 之類的寫法時要以關卡確認跳躍仍是有號的 `JGE`）；0x1E7A9 `CMP EDX,0x45`（I:0001e7a9:1）與 0x1E7C5 `CMP EBX,0x45`（I:0001e7c5:1）都等於 HP_BAR_FULL_SEGMENTS - 1：前者是填滿分支最後一個空段的欄位索引（右端蓋在第 0x46 欄），後者是空條分支的空段欄數（右端蓋在第 0x45 欄，0x1E7C2-0x1E7DF）。是否沿用本單位的常數由持有紀錄的單位決定。
- rest_anim_anicombt（持有 `fd2_animate_combat_hit_with_hp_drain` 的紀錄）：0x1E930 `IMUL EDX,EDI,0x45`（I:0001e930:2）與本單位 0x1E827 是同一個換算式（攻擊後 HP × 0x45 ÷ 最大 HP + 1，0x1E930-0x1E93B），建議寫 HP_BAR_FULL_SEGMENTS - 1（`src/anim/anicombt.c` 第 923 行）。
- params_gfx_rndscene（持有 0x1E67A 的紀錄）：`fd2_render_combat_combatant_panels` 0x1E67A 推入的 0x37 是 `fd2_render_combat_hp_bar_segments` 的第 3 個引數（填滿段數 55，小於滿格 0x46）；`src/gfx/rndscene.c` 第 719 行的註解把它寫成「HP-segment bar width」，與 callee 的參數意義（填滿段數，0x1E74F、0x1E788）不符。這個值本單位沒有讀它的呼叫端 asm，意義由持有紀錄的單位決定。
- 逐函式改寫（第 36 張）：`src/gfx/rndscene.c` 第 797 行「Bar max width = 0x45 (69) segments」、第 859 行「0x45 = 69 = max bar width」、第 869 行「0x45 = 69 (max bar width)」與第 785 行「if filled_count > 0x45: return (exceeds max width, no final cap)」的說法要依本紀錄「設計」一節的版面改寫（滿格段數 0x46、HP 條佔第 0～0x46 欄；依據 0x1E79E-0x1E7A1、0x1E7A9-0x1E7AC）；`src/anim/anicombt.c` 第 864、872 行的註解與第 918、923 行的變數名 `bar_pixels`（實際是段數，0x1E908、0x1E942）一併檢查。函式標頭與 Ghidra plate 是同一份文字，本單位不改標頭。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準。

1. `src/include/gfx.h`：在 `enum composite_area_geometry { ... };` 的結尾 `};` 之後、`/* VGA DAC palette: 256 entries, ...` 那行註解之前加入（前後各空一行）：

```c
/* Combat panel HP bar. fd2_render_combat_hp_bar_segments draws the bar as
 * one-pixel-wide segments, one per column. A bar with n filled segments
 * (n > 0) has its fill in columns 0..n and its right end in column
 * HP_BAR_FULL_SEGMENTS; the callers scale current HP against maximum HP so
 * that full HP gives n = HP_BAR_FULL_SEGMENTS. */
enum hp_bar_geometry {
    HP_BAR_FULL_SEGMENTS = 0x46 /* 70: filled segment count of a full bar, index of the bar's last column */
};
```

2. `src/gfx/rndscene.c` `fd2_render_combatant_hp_bar_proportional`（第 890 行）：

   `    hp_scaled = (int32)pchar->hp_current * 0x45;` → `    hp_scaled = (int32)pchar->hp_current * (HP_BAR_FULL_SEGMENTS - 1);`

3. `src/anim/anicombt.c` `fd2_animate_combat_hit_with_hp_drain`（第 918 行）：

   `        bar_numerator = (uint32)defender->hp_current * 0x46;` → `        bar_numerator = (uint32)defender->hp_current * HP_BAR_FULL_SEGMENTS;`

- 其他的 0x45、0x46（`src/gfx/rndscene.c` `fd2_render_combat_hp_bar_segments` 內的比較、`src/anim/anicombt.c` 第 923 行）不屬於本單位，不要改。
- 註解與函式標頭不改（見「交出的事項」）。
- tests/ 不需修改：本設計只新增名稱，沒有改名。

Ghidra 的 enum `hp_bar_geometry`（`/fd2/gfx`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.hp_current | 0x45 | 1 | HP_BAR_FULL_SEGMENTS - 1 | 0001e81b, 0001e823-0001e832, 0001e84c, 0001e79e, 0001e7a1 | 目前 HP × 0x45 ÷ 最大 HP + 1 的乘數：滿格段數減去保底的 1 段，HP 等於最大 HP 時得滿格 0x46 |
| m:f:runtime_char.hp_current | 0x46 | 1 | HP_BAR_FULL_SEGMENTS | 0001e8ec-0001e908, 0001e942, 0001e963, 0001e79e, 0001e7a1 | 攻擊前 HP × 0x46 ÷ 最大 HP 的乘數：HP 條滿格的填滿段數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001e827:2 | HP_BAR_FULL_SEGMENTS - 1 | 目前 HP × 0x45 ÷ 最大 HP + 1 的乘數：滿格段數減去保底的 1 段，HP 等於最大 HP 時得滿格 0x46 |
| I:0001e8fb:2 | HP_BAR_FULL_SEGMENTS | 攻擊前 HP × 0x46 ÷ 最大 HP 的乘數：HP 條滿格的填滿段數 |
