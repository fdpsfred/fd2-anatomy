# 角色成長數值網頁

## 網頁設計

自足單檔（資料／CSS／JS 全內嵌、零外部引用、字型用系統字），`.wrap` 最大 1680px。淺／深主題可切
（`data-theme`），categorical 配色用 dataviz 驗證過的 8 色相 palette（`--s1..--s8`，相鄰色在
protan/deutan 下 CVD ΔE 通過）。三分頁，順序＝**屬性排名**（載入預設）、**成長曲線比較**、**角色明細**。

### 共用折線圖（`lineChart`）

分段生涯軸：左半基礎職 LV、右半進階職 LV，中間「轉職」虛線（`splitAt=40`）。放置依職業階級 tier
（`tierOf`）：可轉職角色基礎職＝base（左，x=lv）；轉職段與「以進階職入隊的不可轉職 LV40 單位」
（莎拉、蘭斯洛特…）＝adv（右，x=40+lv）；蓋亞／渥德＝hero（不分段，1..99）。`+40` 右移只在該視圖同時
有 base 與 adv 時啟用。Y 軸固定用最大成長範圍，切 min/max 只換線、不重縮放。相關函式：
`buildTiered`／`seriesPts`／`placeX`／`viewDomain`／`lineChart`／`renderLegend`／`attachHover`／
`drawSpark`／`drawCompare`。

### 角色明細

左側 sticky roster（`.rostercols` 三欄：可轉職／進階職業／LV99），右側 id card ＋ 每屬性 spark 折線
＋ 各職業段的逐級成長表（每格 min–max）。

### 成長曲線比較

左側 sticky picker（`.buildgroups` 依角色分組，每個「職業組合」一個 chip），右側折線圖。最多同時 8 條、
依序上色，可同時選同角色不同進階職（共用左半、右半分岔）。預設全程最大。「推導依據」區塊在此頁用 JS
搬進右欄以撐高，讓左側 picker 得以 sticky。

### 屬性排名

五欄（＝屬性數量）HP/MP/AP/DP/DX，把所有「角色 × 職業組合」端點依該屬性在各自最高等級的**最終值**排成
左對齊橫條圖（一般 LV40、蓋亞／渥德 LV99；共 47 條／欄，端點粒度＝比較頁的 `buildsOf`）。每欄可獨立切換
最大／最小成長與升／降冪（`RANK_STATE[stat]`）；橫條寬度正規化到該欄目前最大值（依數值大小、非名次）。
每屬性一色，名次＋名字寫在條上靠左、數值靠右，兩者用 `--bar-outline`（隨主題翻色的 8 向實心描邊）在任何
條色上都保持可讀。相關函式：`RANK_BUILDS`／`finalVal`／`rankColumn`／`buildRanking`。

## 資料

網頁只內嵌每名角色的參數（基礎值、加入等級、每個形態的成長範圍），各級數值由網頁的 JavaScript 計算；`gen_growth.py` 以相同公式
算出逐級數值，供測試與比對使用。

- 資料表、位址、常數與轉職規則經 `tools/cut_content/` 從 FD2.LE 與 Ghidra 即時讀取，名稱從 FDTXT.DAT 的名稱表讀出。
- 模板中的 `{{address:<Ghidra 名稱>}}` 會換成該資料的位址，`/*__DATA__*/` 換成內嵌的參數。
- 加入等級有兩種來源，見 [`assets/characters.md`](../../assets/characters.md) 的「由出場紀錄決定的角色」。工具由呼叫順序判斷：加入隊伍之後還會
  執行 `fd2_save_runtime_char_to_template` 而且那一章的戰場上有這名角色時，用出場紀錄的等級，否則用角色基礎表的等級。
- 凱拉斯轉職成聖戰士會使遊戲當掉，所以不列入，見 [`program_info/known_bugs.md`](../../program_info/known_bugs.md) 第 1 項。
- 最大成長是上界減 1，見 [`assets/tables/character_growth.md`](../../assets/tables/character_growth.md)；出場與升級的公式見
  [`program_info/battle.md`](../../program_info/battle.md) 的「出場數值 pipeline」與「升級與屬性成長」；轉職的目標、道具與移動力加成見
  [`assets/tables/class_promotion.md`](../../assets/tables/class_promotion.md)。
- 轉職後的數值以升到等級上限才轉職計算：等級回到 1，立刻得到一次新形態的成長。

## 攻略本的錯誤

`.claude/skills/fd2-knowledge/data/characters_ranks.md` 的人物數值與本工具不同的地方，依 FD2.LE 的資料與組語判定，都是攻略本錯。
測試中逐筆寫明，其餘數值全部相同。

| 角色 | 攻略本 | 正確 | 依據 |
|---|---|---|---|
| 希爾法 | 8 級加入時 AP 198 | 98 | 基礎 AP（0x61FF3）是 50，每級最少加 6；之後各列也都多 100 |
| 謝多 | 7 級加入時 DX 44 | 71 | 基礎 DX（0x6200F）是 50，每級最少加 3；之後各列也都少 27 |
| 巴拿羅西亞 | 5 級加入時 DP 205 | 175 | 基礎 DP（0x6203D）是 130，每級最少加 9；之後各列也都多 30 |
| 米亞斯多德 | 18 級加入 | 21 級 | 18 級是第 12 章出場紀錄的等級；`fd2_chapter_12_end` 先寫回隊伍（0x2388B）才讓他加入（0x23892），所以用基礎表的 21 級 |
| 渥德 | 99 級平均 AP 914 | 914.5 | 捨去了小數 |
| 哈瓦特 | 修改版 40 級戰士 DX 65 | 48 | 他的 DX 成長固定是 1，修改版也不會多加（0x1E546～0x1E558）；轉職後各列也都多 17 |
