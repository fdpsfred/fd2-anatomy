# 58：0x5208A 戰場總覽隊伍基底色表改成 fd2_open_tactical_overview_zoom 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_ui_tactical_overview_team_colors_table`（0x5208A，`const int32[3]`），改成 `fd2_open_tactical_overview_zoom`（`src/ui_menu/menufld.c`）中帶初值的區域陣列：

```c
int tile_pixels = TACTICAL_OVERVIEW_TILE_PIXELS;
int32 team_colors[3] = { 0x20, 0x50, 0x48 };   /* 依隊伍：TEAM_ENEMY、TEAM_NPC、TEAM_PLAYER */
```

1. 刪除 `src/include/ui_menu.h` 的 extern 宣告，以及 `src/table/uitab.c` 的定義與註解區塊；原處改成同檔 0x51EF5、0x51F05 那種一行說明。
2. `ui_menu.h` 中 `enum tactical_overview_color` 的說明註解改成指向本函式的區域陣列 `team_colors`。
3. Ghidra 0x5208A 的標籤是否保留由審核者決定。
4. `rebuild_info/records/data/object2_0005202c.md` 改成本結論。
5. 授權本單位在 worktree 一併做 header、src/ 與紀錄的改動。

## 理由與 asm 位址（提出者）

- 0x20020 `MOV EDI,ESP`、0x20022 `MOV ESI,0x5208A`、0x20027-0x20029 三條 MOVSD：函式開頭把 12 byte 整段複製到框架。之後只讀副本：0x20250 讀 `runtime_char.team`，0x20254 `MOV EDX,[ESP+EDX*4+4]`，0x20258 加上色彩相位。
- 這是 `src_conventions.md`「唯讀資料的 `const` 與擺放」中寫成帶初值區域陣列的情形；全域只有本函式讀取，src/ 與 tests/ 沒有其他使用處。
- worktree 實測：`tile_pixels` 的初值寫在陣列之前時，0x2001B-0x20029 與原版逐條相同，整個函式的指令數等於原版（292）。
- 先例：第 10～13、16～19、22、24、27、33～36、39、40 則。

## 相關的 key

- `classify/fd2_open_tactical_overview_zoom.tsv`：M:00020027:R、M:00020028:R、M:00020029:R 的 `target`。
- `data/object2_0005202c.md`（審核者補：也有 `data/rest_ui_menu_menufld.md` 第 30 行）。

## 提出者

單位 fd2_open_tactical_overview_zoom 的改寫者。worktree 的改寫 commit a0596685f。

## 狀態

通過（全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_open_tactical_overview_zoom`（0x2000A-0x203BC）與接收色號的 `fd2_fill_screen_rect_with_byte`（0x1F6EF-0x1F73E）的全部指令，以及 0x5208A 起每個 byte 的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x2000A-0x20018 | 堆疊探測、保存 EBX、ESI、EDI、EBP，`SUB ESP,0x3C` |
| 0x2001B | `MOV EBP,4`（每格像素數），在複製之前 |
| 0x20020-0x20029 | `MOV EDI,ESP`／`MOV ESI,0x5208A`／MOVSD×3：12 byte 到 [ESP]～[ESP+0xB]，在第一個遊戲函式呼叫（0x2004B）之前 |
| 0x200F4、0x20103 | [ESP+0xC] 是傳給 0x12E38 的圖塊資訊，緊接在副本之後，不與它重疊 |
| 0x2024F-0x2025C | 推入一個參數後 `MOVZX EDX,[EAX+6]`（`runtime_char.team`）、`MOV EDX,[ESP+EDX*4+4]`，即副本的第 team 項；加上相位（[ESP+0x3C]，即框架 +0x38）後推入，是 0x1F6EF 的第 3 個參數 |
| 0x1F701、0x1F721-0x1F724 | 0x1F6EF 的第 3 個參數是填入畫面的值，所以陣列元素是調色盤索引的基底 |

- 引用：0x5208A～0x52095 只有 0x20022（DATA）、0x20027、0x20028、0x20029（READ），都是上述的複製；0x52096 起的引用屬於 0x21548。
- read_memory 0x5208A 起 12 byte 是 dword 0x20、0x50、0x48，與提議的初值相同；下一個 dword 0x80 是地震法術的初值（第 24 則）。

判斷：

- 表只有開頭一次整段複製，之後只以變數索引讀副本；副本沒有再被寫入，位址也沒有傳出。符合 `src_conventions.md` 寫成帶初值區域陣列的情形。全域是重建時為了放資料而造的，不保留。
- 型別維持 `int32`：三條 MOVSD 與 0x20254 的 dword 讀取決定元素是 4 byte，只有搬移與加法，沒有號性證據。
- 維度寫字面值 3：asm 沒有等於這個項數的立即數（複製是三條 MOVSD，沒有次數），也沒有以 `sizeof(<全域>)` 認領的常數，所以不需要新增具名常數。初值是表的內容，保留字面值，註解寫出三項依序是 enemy、NPC、player（`TEAM_ENEMY` 0、`TEAM_NPC` 1、`TEAM_PLAYER` 2）。
- `tile_pixels` 的初值寫在陣列之前，與 0x2001B 在 0x20020 之前的順序相符。
- **Ghidra 標籤保留現名與型別**，比照第 12、22、24 則：這 12 byte 在原版資料區確實佔有位置，標籤留作錨點，處置寫「對應」。0x5208A 的資料註解寫的三項數值與隊伍都與 asm 相符，不改。
- 逐筆歸類的寫法（區域陣列的名稱不用反引號）：M:00020027:R、M:00020028:R、M:00020029:R 的 `target` 依序是「0x5208A（Ghidra 標籤）起 int32[3] 的第 0／1／2 項，區域陣列 team_colors 的初值：隊伍 0／1／2 的調色盤基底色」。類別 `array_elem`、`basis` 與 `note` 不變。寫入端（`:W`）描述的是框架副本，不必改。
- 提出者的指令比對是 worktree 的結果，審核者沒有重做，由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

主線的函式還在讀這個全域，單獨刪除 extern 會讓建置失敗，而且刪除定義會改到 code 與 data。所以審核者在主線只寫這份請求紀錄，沒有改 src/、資料物件紀錄與 Ghidra；沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_open_tactical_overview_zoom 的改寫者在 worktree 做，走完整路徑的關卡（行號以主線現在的內容為準）：

1. `src/ui_menu/menufld.c`：區域陣列 team_colors 與它前面的 tile_pixels 初值（commit a0596685f 已做），不再引用全域。
2. `src/include/ui_menu.h`：刪除第 331 行的 extern；第 297、298 行的註解改成「Unit squares take their base from the local array team_colors of fd2_open_tactical_overview_zoom.」。
3. `src/table/uitab.c`：刪除第 26～42 行的註解區塊與定義，原處留一段「0x5208A-0x52095 (12 bytes) is the initial value of fd2_open_tactical_overview_zoom's local array team_colors.」。
4. `rebuild_info/records/data/object2_0005202c.md`：
   - 第 8 行：src/ 的全域由 24 個改成 23 個（兩處），區域陣列的初值由四組改成五組、「四者」改成「五者」，補上 0x5208A（本則）；維持現名的由 23 個改成 22 個。「28 張」不變。
   - 第 44 行：開頭改成「`fd2_open_tactical_overview_zoom` 的區域陣列 `team_colors` 的初值（0x5208A，`int32[3]`，src/ 沒有對應的全域）」，其餘說明照舊。
   - 第 53 行：從「全域型別」表移除。
   - 第 144 行：處置改「對應」，src/ 寫法欄填「`fd2_open_tactical_overview_zoom` 的區域陣列 `team_colors` 的初值」。
   - 第 206～208 行的 `ref:` 列不動。「紀錄對應」沒有本函式的 key，不用改。
5. `rebuild_info/records/data/rest_ui_menu_menufld.md` 第 30 行：隊伍色基底後的括號由全域名稱改成「`fd2_open_tactical_overview_zoom` 的區域陣列 team_colors，初值在 0x5208A」，數值與位址照舊。
6. `rebuild_info/records/classify/fd2_open_tactical_overview_zoom.tsv`：三筆的 `target` 依上面的寫法改。
7. 改完後跑 `rollcall.py --overlap --transcribed` 與資料物件的點名，再走關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`rest_ui_menu_menufld.md` 第 102 行是已執行的套用步驟原文；`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄。知識庫沒有引用這個全域名。函式的 Ghidra plate 由單位合併後的對齊依 src/ 標頭更新。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；唯一的使用者就是提出者的單位。
