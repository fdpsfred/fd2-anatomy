# 35：0x526FA、0x52706、0x52712、0x5271E 的四張商店文字頁表改成 fd2_run_buy_item_menu 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_dialog_shop_buy_for_dialog_text_id_table`（0x526FA）、`data_fd2_dialog_shop_no_money_dialog_text_id_table`（0x52706）、`data_fd2_dialog_shop_no_equip_dialog_text_id_table`（0x52712）、`data_fd2_dialog_shop_auto_equip_dialog_text_id_table`（0x5271E），四者都是 `const int16[6]`。內容改成 `fd2_run_buy_item_menu`（`src/ui_menu/shop.c`）中帶初值的區域陣列 `int16 buy_for_page[6]`、`no_money_page[6]`、`no_equip_page[6]`、`equip_now_page[6]`，初值與現在的全域相同：
   - buy_for：{0x0001, GAME_TEXT_BUY_PRICE_PROMPT, 0x0001, GAME_TEXT_PRICE_CONFIRM, 0x0001, GAME_TEXT_PRICE_CONFIRM}
   - no_money：{0x0001, GAME_TEXT_NOT_ENOUGH_GOLD, 0x0001, GAME_TEXT_NOT_ENOUGH_GOLD_POLITE, 0x0001, GAME_TEXT_NOT_ENOUGH_GOLD_POLITE}
   - no_equip：{0x0001, GAME_TEXT_NO_ONE_CAN_EQUIP, 0x0001, GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP, 0x0001, GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP}
   - equip_now：{0x0001, GAME_TEXT_EQUIP_NOW_PROMPT} 重複三次

   單位 worktree 的 commit f889b2d0 已這樣寫，函式不再引用這四個全域。
   - 刪除 `src/include/ui_menu.h` 第 379-382 行的 extern 宣告。
   - 刪除 `src/table/dlgtab.c` 第 69-180 行（四段區塊註解與定義），原位置留一段短註解；第 44 行附近 inventory_full 表註解中「Sibling tier tables (buy_for/no_money/no_equip/auto_equip @ 0x526FA..)」一句改成指向這些區域陣列。
   - Ghidra 標籤是否保留，由審核者決定。
   - 0x5272A、0x52736 的兩張賣出頁表屬於 `fd2_run_sell_item_menu`，不在本請求內。
2. 紀錄同步修改：`object2_00052539.md` 的張數、設計第 1 部分的表、「宣告方式」、全域型別表、「交出的事項」給第 36 張那一則、Ghidra 標籤表；`classify/fd2_run_buy_item_menu.tsv` 的 12 筆 M:…:R 的 target。

## 理由與 asm 位址（提出者）

- get_xrefs_to：0x526FA 只有 0x2F0C9（DATA）與 0x2F0CE（READ）；0x52706 只有 0x2F0D5、0x2F0DA；0x52712 只有 0x2F0E1、0x2F0E6；0x5271E 只有 0x2F0ED、0x2F0F2，全部在 `fd2_run_buy_item_menu`。
- 0x2F0C5-0x2F0F4 在入口以 `LEA EDI,[ESP+n]`、`MOV ESI,<表>`、三個 MOVSD 把四張表各 12 byte 複製到框架（+0x2C、+0x44、+0x20、+0x38），之後只以 `MOVSX EAX,word [ESP+EAX*2+k]` 讀副本（0x2F184、0x2F282、0x2F2EF、0x2F441），副本的位址沒有傳出。屬於 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」的情形。
- read_memory 0x526FA 起 48 byte 與提議的初值相同。
- worktree 的正式建置（f889b2d0）中，入口的四組 LEA／MOV ESI／3×MOVSD 與原版相同，複製順序依宣告順序；保留全域的話資料區比原版多 48 byte。四張副本在框架中的先後與原版不同，宣告順序與名稱都不影響它，由單位的靜態 review 記錄。
- `program_info/table.md` 第 37 行以全域名稱列出 `data_fd2_dialog_shop_buy_for_dialog_text_id_table`。

## 相關的 key

`rebuild_info/records/classify/fd2_run_buy_item_menu.tsv` 的 M:0002f0ce:R、M:0002f0cf:R、M:0002f0d0:R、M:0002f0da:R、M:0002f0db:R、M:0002f0dc:R、M:0002f0e6:R、M:0002f0e7:R、M:0002f0e8:R、M:0002f0f2:R、M:0002f0f3:R、M:0002f0f4:R；`rebuild_info/records/data/object2_00052539.md`。

## 提出者

單位 fd2_run_buy_item_menu 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_run_buy_item_menu`（0x2F0B0-0x2F4C5）的全部指令，以及四張表的引用與內容。

- get_xrefs_to 0x526FA：0x2F0C9（DATA）、0x2F0CE（READ）；0x52706：0x2F0D5、0x2F0DA；0x52712：0x2F0E1、0x2F0E6；0x5271E：0x2F0ED、0x2F0F2。都在本函式，沒有其他引用。
- read_memory 0x526FA 起 48 byte：`0100f601 0100b701 0100b701 | 0100f801 0100b601 0100b601 | 0100f901 0100b501 0100b501 | 0100fb01 0100fb01 0100fb01`，即 {1,0x1F6,1,0x1B7,1,0x1B7}、{1,0x1F8,1,0x1B6,1,0x1B6}、{1,0x1F9,1,0x1B5,1,0x1B5}、{1,0x1FB,1,0x1FB,1,0x1FB}。`src/include/dialog.h` 中 `GAME_TEXT_BUY_PRICE_PROMPT`=0x1F6、`GAME_TEXT_PRICE_CONFIRM`=0x1B7、`GAME_TEXT_NOT_ENOUGH_GOLD`=0x1F8、`GAME_TEXT_NOT_ENOUGH_GOLD_POLITE`=0x1B6、`GAME_TEXT_NO_ONE_CAN_EQUIP`=0x1F9、`GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP`=0x1B5、`GAME_TEXT_EQUIP_NOW_PROMPT`=0x1FB，與提議的初值（及 f889b2d0 中的寫法）逐項相同。

| 位址 | 內容 |
| --- | --- |
| 0x2F0B0-0x2F0BE | 堆疊探測 `PUSH 0x90`；保存 EBX、ESI、EDI、EBP；`SUB ESP,0x58` |
| 0x2F0C5-0x2F0D0 | `LEA EDI,[ESP+0x2C]`、`MOV ESI,0x526FA`、3×MOVSD：12 byte 複製到框架 +0x2C～+0x37 |
| 0x2F0D1-0x2F0DC | `LEA EDI,[ESP+0x44]`、`MOV ESI,0x52706`、3×MOVSD：框架 +0x44～+0x4F |
| 0x2F0DD-0x2F0E8 | `LEA EDI,[ESP+0x20]`、`MOV ESI,0x52712`、3×MOVSD：框架 +0x20～+0x2B |
| 0x2F0E9-0x2F0F4 | `LEA EDI,[ESP+0x38]`、`MOV ESI,0x5271E`、3×MOVSD：框架 +0x38～+0x43；以上都在第一個呼叫之前 |
| 0x2F184 | 推入 7 個 dword（0x2F168-0x2F17A，0x1C）之後 `MOVSX EAX,word [ESP+EAX*2+0x3C]`：框架 +0x20，讀 no_equip 副本；所在分支是掃描後候選人數 ESI 為 0（0x2F14B） |
| 0x2F282 | 同樣推入 7 個之後 `[ESP+EAX*2+0x48]`：框架 +0x2C，讀 buy_for 副本 |
| 0x2F2EF | 推入 7 個之後 `[ESP+EAX*2+0x60]`：框架 +0x44，讀 no_money 副本；所在分支是金錢 [0x53BF3] 小於價格 [0x53AE1]（0x2F2C6-0x2F2D1） |
| 0x2F441 | 推入 7 個之後 `[ESP+EAX*2+0x54]`：框架 +0x38，讀 equip_now 副本 |

四個讀取點的索引 EAX 都是 `MOV EAX,[0x5412B]`（城鎮選單游標，0～5），元素以 MOVSX word 讀，所以元素型別 `int16`、長度 6（3 個 MOVSD 共 12 byte）。其餘框架存取：+0x00～+0x1F 是候選角色索引 byte 陣列（0x2F139 寫、0x2F35B、0x2F372、0x2F3F7、0x2F465 讀；0x2F24A `MOV EAX,ESP` 把它的位址存進 0x54143、0x2F321 `LEA EAX,[ESP+0x4]` 當參數傳出，兩處都是框架 +0x00，不是副本），+0x50、+0x54 是區域變數；沒有一筆寫入 +0x20～+0x4F，副本的位址除了當 MOVSD 的目的外沒有被取用或傳出。

判斷：

- **刪除四個全域、改成區域陣列初值：通過。** 函式對四張表只有開頭的整段複製，之後只以游標索引讀框架上的副本。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭整段複製到框架、之後只讀副本」的情形，規定寫成帶初值的區域陣列。不帶 `const`，與第 19、25、33、34 則等區域陣列一致。全域是重建時為了放資料而造的，改寫後沒有引用，不保留。
- **初值寫法。** 沿用目前全域的 `enum game_text_page` 常數與 0x0001 字面值（設計第 7 部分已裁決 0x0001 是讀不到的位置填的人物名稱頁，保留字面值），逐項已核對如上。
- **Ghidra 標籤保留。** 這四段在原版是資料區的獨立項目，標籤與型別照舊，資料物件紀錄的處置改「對應」，比照第 12、13、19、24、25、33、34 則。
- 區域陣列名稱 `buy_for_page`、`no_money_page`、`no_equip_page`、`equip_now_page` 是區域變數，由單位的靜態 review 把關，本請求不裁決。四張副本在框架中的先後與原版不同，是變數配置的問題，同樣由單位的靜態 review 與關卡處理。
- 提出者所說的建置結果是 worktree 的結果，審核者沒有重做；由單位自己的完整路徑關卡把關。
- 知識庫：`program_info/table.md` 第 37 行把 `data_fd2_dialog_shop_buy_for_dialog_text_id_table` 列為 `dlgtab.c` 的代表全域，刪除後不再成立；已記入問題帳本（scope kb），由知識庫翻新改正。

**通過。**

## 套用的分工

改到 data（刪除 `_DATA` 的四個全域）與函式的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還以 `memcpy` 從這四個全域複製，先在主線刪除 extern 會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、header、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17、18、19、33、34 則）。

由單位 fd2_run_buy_item_menu 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的：

1. src/：
   - `src/ui_menu/shop.c`：維持 f889b2d0 的四個區域陣列與初值；函式標頭若列有這四個全域，改成說明四個區域陣列的初值在 0x526FA、0x52706、0x52712、0x5271E（各 6 個 int16），開頭整段複製到框架、以城鎮選單游標讀。`dlgtab.c` 四段區塊註解中仍成立而標頭還沒有的內容（各項對應的城鎮選單選項、哪些項讀不到）移到標頭或陣列旁。
   - 刪除 `src/include/ui_menu.h` 第 379-382 行的 extern 宣告。
   - 刪除 `src/table/dlgtab.c` 第 69-180 行的四段定義與區塊註解，原位置留一段短註解（比照第 33、34 則）：`/* 0x526FA-0x52729 (48 bytes) is the initial value of fd2_run_buy_item_menu's local arrays buy_for_page, no_money_page, no_equip_page and equip_now_page. */`
   - `src/table/dlgtab.c` inventory_full 表註解中「Sibling tier tables (buy_for/no_money/no_equip/auto_equip @ 0x526FA..) are accessed *(short *)(base + cursor_state*2), confirming int16 stride.」改成以 `fd2_run_buy_item_menu` 的區域陣列（0x526FA 起的初值）與 `fd2_run_sell_item_menu` 讀的 0x5272A、0x52736 兩表描述，不再寫已刪除的全域名。
2. `rebuild_info/records/data/object2_00052539.md`：
   - 設計第 1 部分表中「0x526FA～0x52736 六張商店文字頁表」一列（審核時第 33 行）拆成兩列：0x526FA～0x5271E「`fd2_run_buy_item_menu` 的區域陣列 `buy_for_page`、`no_money_page`、`no_equip_page`、`equip_now_page` 的初值（請求第 35 則）」，複製 0x2F0C5-0x2F0F4（各 3 個 MOVSD），讀副本 0x2F282、0x2F2EF、0x2F184、0x2F441 MOVSX word；0x5272A、0x52736「兩張賣出文字頁表」，複製 0x2F654-0x2F667，讀副本 0x2F80C、0x2F6DE MOVSX word。
   - 張數：這份紀錄現有的張數彼此不一致（見下方「紀錄中先前的張數錯誤」），依實際數目改寫，連同本請求的四張一起：開頭（審核時第 10 行）「22 張是 src/ 的全域，22 張在 src/ 是區域陣列的初值」改成 18／26，並在列舉中加上「`fd2_run_buy_item_menu` 的四張商店文字頁表（0x526FA～0x5271E，請求第 35 則）」；設計第 1 部分開頭「27 張表（下表）」改成實際的 33 張；「宣告方式」（審核時第 38 行）「5 張寫成全域表……22 張寫成區域陣列初值」改成「7 張寫成全域表……26 張寫成區域陣列初值」，列舉加上這四張（請求第 35 則）；「交出的事項」給第 36 張那則（審核時第 200 行）的「7 張全域表」維持 7（結局名單 3 張、對話框角落位移 2 張、賣出文字頁 2 張），已改成區域陣列初值的列舉加上這四張（請求第 35 則）。若主線在套用前又有其他請求先動了這些數字，就在當時的實際數目上再做同樣的移動（全域減 4、區域陣列加 4）。
   - 「全域型別」表移除 000526fa、00052706、00052712、0005271e 四列（審核時第 148-151 行）。
   - 「Ghidra 標籤」表這四列（審核時第 289-292 行）：處置改「對應」，src/ 寫法欄依序寫「`fd2_run_buy_item_menu` 的區域陣列 `buy_for_page` 的初值」「… `no_money_page` 的初值」「… `no_equip_page` 的初值」「… `equip_now_page` 的初值」。
   - 引用表的 000526fa `ref:0002f0ce` 一列（審核時第 382 行）不變。
3. `rebuild_info/records/classify/fd2_run_buy_item_menu.tsv`：12 筆 M:…:R 的 `target` 改成「資料區 0x526FA（Ghidra 標籤 `data_fd2_dialog_shop_buy_for_dialog_text_id_table`）起的區域陣列 `buy_for_page` 初值第 0、1 項」這種寫法（0x52706 → `no_money_page`、0x52712 → `no_equip_page`、0x5271E → `equip_now_page`；第 2、3 項、第 4、5 項依 +4、+8 dword）；對應的 :W 與 D: 列不變。
4. 單位自己的 `functions/`、`review/` 紀錄若有「src 讀全域表」一類的說法，依改寫後的 src/ 重寫。
5. 改完後跑資料物件與靜態 review 的點名、`transcribe.py --complete --settled`、`renames.py`，再走完整路徑的關卡。若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題，是先前階段的產出紀錄，同第 4、12、13、19、25、33、34 則。

## 紀錄中先前的張數錯誤

`object2_00052539.md` 設計第 1 部分的表實有 33 張（精靈索引基底 1、晃動位移 1、召喚 4、震動位移 2、施法 6、FDOTHER 1、結局名單 3、節奏類別 1、城鎮圖資源 1、對話框角落位移 2、商店文字頁 6、章節事件 5），開頭卻寫「27 張」；其中 src/ 仍以全域表加複製表示的是結局名單 3 張（`src/include/anim.h` 第 413-415 行）、對話框角落位移 2 張、商店文字頁 6 張，共 11 張，「宣告方式」卻寫「5 張」、「交出的事項」寫「7 張」。第 10 行的 22／22 是對的（44 張全域與區域陣列合計）。上面第 2 項已把正確數字列入授權單位一併改正的內容，並記入問題帳本。

## 意義被推翻而受影響的函式

無。表的內容、長度、索引（城鎮選單游標 0～5）與元素的意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_run_buy_item_menu` 是唯一的使用者，就是提出者的單位。
