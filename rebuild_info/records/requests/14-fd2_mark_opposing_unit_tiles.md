# 14：fd2_paint_threat_overlay_for_team 改名 fd2_mark_opposing_unit_tiles

## 提議寫法

- 函式 `fd2_paint_threat_overlay_for_team`（0x145CD）改成 `fd2_mark_opposing_unit_tiles`，原型不變：`void fd2_mark_opposing_unit_tiles(uint32 team_selector);`。備選名稱 `fd2_mark_opposing_side_unit_tiles`。
- 選擇性：把宣告從 src/include/gfx.h 移到 src/include/battle.h，放在 `fd2_mark_unit_and_adjacent_tiles` 旁邊；定義檔 src/gfx/rndscene.c 不動也可以。

## 理由與 asm 位址（提出者）

- 0x145DE-0x145F2 逐一走過執行期角色陣列（EBX 每次加 0x50，ESI 與 [0x53BEB] 有號比較）；0x145FB `TEST byte ptr [EBX+5],1`／`JNZ` 跳過已死亡的角色（`CHARFLAG_DEAD`）。
- 0x14601-0x14617：參數是 0 時標記 team != `TEAM_ENEMY` 的角色，參數不是 0 時標記 team == `TEAM_ENEMY` 的角色，也就是參數所代表那一方的對立方。
- 0x14619-0x1461B 以角色的 pos_x、pos_y 呼叫 `fd2_mark_unit_and_adjacent_tiles`（0x14625，請求 6），它在所在格設 `BATTLE_TILE_FLAG_UNIT`、四個鄰格設 `BATTLE_TILE_FLAG_UNIT_ADJACENT`；讀取端是路徑搜尋（0x4E39A、0x4E3A2-0x4E3A6、0x4E3B6）。函式沒有畫任何東西，也和威脅範圍、AoE 無關。
- 10 個呼叫點（0x14C0E、0x14CA6、0x14D59、0x14E6D、0x18928、0x189C5、0x14189、0x14329、0x10CA5、0x10CAF）全部在搜尋路徑或決定位置之前。
- 不用 `for_team` 收尾：同檔的 `fd2_mark_char_occupant_tiles_for_team`（0x146D1）的參數方向相反（0 標記 `TEAM_ENEMY`），沿用 `for_team` 容易讓人以為方向相同。第 1 階段後續事項第 46 則、object2_00053a5d.md 與 rest_battle_btl_aitg.md 也指出現名的用詞錯誤。

## 相關的 key

- 函式 fd2_paint_threat_overlay_for_team @ 0x145CD；classify/fd2_paint_threat_overlay_for_team.tsv、functions/fd2_paint_threat_overlay_for_team.md。
- 提到這個名稱的紀錄：object2_00053a5d.md、params_util_pathfnd.md、rest_battle_btl_aisc.md、rest_battle_btl_aitg.md、rest_battle_btl_init.md、rest_gfx_rndscene.md；src/include/battle.h `enum battle_tile_flag` 的區塊註解。
- src 呼叫點：btl_aisc.c、btl_aitg.c、btl_init.c、menu.c。

## 提出者

單位 fd2_paint_threat_overlay_for_team 的改寫者。

## 狀態

通過（改名）；宣告位置調整不採用。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x145CD-0x14623 的全部指令、0x146D1-0x14740 的全部指令，以及 Ghidra 的全部引用（10 處）與其中 0x14C0E、0x18928 的呼叫前後指令。

- 0x145DA 取堆疊參數到 EDI；0x145DE 以 [0x53A45]（執行期角色陣列）為起點，0x145E8 每次加 0x50，0x145EC-0x145F2 與 [0x53BEB]（角色數）有號比較。0x145F4、0x145F7 讀 +0、+1（pos_x、pos_y），0x145FB 跳過 +5 bit0 已設的角色。
- 陣營條件：EDI == 0 時，0x14605-0x1460B 只有 +6（team）不是 0 才跳到 0x14619 呼叫；EDI != 0 時，0x14611-0x14617 只有 team 是 0 才落到 0x14619。`TEAM_ENEMY` = 0（src/include/common.h），所以參數 0 標記非敵方單位、參數非 0 標記敵方單位。
- 0x146D1 的方向：0x14727 ESI == 0 時 0x1472B-0x14731 只處理 team == 0 的角色，ESI != 0 時 0x14738-0x1473E 只處理 team != 0 的角色，與 0x145CD 正好相反。提出者的說法正確。
- 函式內唯一的動作是 0x1461B 呼叫 `fd2_mark_unit_and_adjacent_tiles`，沒有任何繪圖呼叫或畫面寫入；「paint」「threat overlay」都沒有 asm 依據。
- 呼叫點：0x18926 `PUSH 0x1`（玩家下移動指令，標記敵方單位）；0x14C0A 推入呼叫者的參數 [ESP+0x54]，之後 0x14C16 起推入 [0x53A69]、[0x53A51]（tile map）準備路徑搜尋。兩處都是標記擋路單位後立刻做路徑相關的處理，與名稱「標記對立方單位的格子」一致。名稱只描述函式本身的行為，不依賴其他呼叫點的解讀。

結論：

- 採用 `fd2_mark_opposing_unit_tiles`。`opposing` 正確表達「標的是參數那一方的對立方」，`unit_tiles` 與 `fd2_mark_unit_and_adjacent_tiles`、`BATTLE_TILE_FLAG_UNIT` 的用詞一致。
- 宣告位置調整不採用：header 拆分的規則是函式依定義所在資料夾宣告（.scratch/src-ghidra-refine-run/header_split_decisions.tsv 的 basis），battle.h 的宣告依 `/* ---- src/battle/<檔> ---- */` 分段；定義留在 src/gfx/rndscene.c 卻把宣告放進 battle.h 會打破這個規則。要搬就得連定義一起搬到 src/battle/，那是改寫單位的檔案配置決定，不在詞彙請求的範圍內。
- battle.h `enum battle_tile_flag` 的區塊註解「for every living unit of the side it is given」與 asm 不符（標的是對立方），審核者在改 header 時一併改正。
- rndscene.c 中這個函式的標頭註解（threat / AoE overlay 的說法）與 Ghidra plate 由它自己的單位在改寫與 Ghidra 對齊時處理。

套用：名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄、名單、改名紀錄與 Ghidra。

## 意義被推翻而受影響的函式

無。位元 0x40、0x80 與 `fd2_mark_unit_and_adjacent_tiles` 的意義在請求 6 已確立；這次只是函式名稱與 battle.h 一段註解跟上 asm，其他已改寫單位的程式碼與歸類不受影響。
