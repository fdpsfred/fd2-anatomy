# param_fd2_display_dialog_scene_1
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_display_dialog_scene`（0x15F84）的第 2 個參數 `page_idx` 是文字頁編號：0x15FB5 讀第 2 個參數、0x15FB9 `MOVSX EAX,word ptr [ESI+EAX*2]` 以它索引第 1 個參數（某個 FDTXT.DAT entry 載入後的基底）開頭的 int16 位移表。本單位 283 筆候選全部是以立即數傳入的頁編號，依呼叫時推入的基底分成三類，各自處理：

1. **entry 0（`data_fd2_all_game_text_ptr`，0x53A7D）的固定頁：具名。** 每一筆都在呼叫前推入 [0x53A7D]（見「決定」各列的依據；經 JMP 進入共用尾段的 0x1A150、0x19143、0x19206、0x1949A、0x19453、0x19470、0x302EF 也落在 `PUSH dword ptr [0x00053a7d]`：0x1A173、0x19166、0x19229、0x194BC、0x303FA）。頁內容逐頁讀 assets/text/global_text.md（由 tools/decoders/fdtxt_dialog_decoder.py 解 FDTXT.DAT entry 0 得到的頁文字；字模對中文字的表 assets/text/glyph_table.md 本身沒有重新核對），內容都能用一句話說出，依 src_conventions.md「文字 ID」寫成依內容命名的常數，加進 consts_fdtxt_page.md 定下的 `enum game_text_page`（src/include/dialog.h），名稱 `GAME_TEXT_<內容>`。另外認領 object2_00053a81 退回、不在本單位候選中的 I:0001b580:1：勝敗條件頁的基底 0x255（見「後續事項」）。
2. **entry 31（第 30 章通關後的結局文字）的固定頁：具名。** `fd2_play_final_chapter_30_ending` 在 0x2C435 `PUSH 0x1E`、0x2C437 `CALL 0x1088D` 載入 entry 31（0x108AB-0x108B0 把參數加 1 當 entry 編號、0x108C4 存進 0x53A79），之後 0x2C480、0x2C850、0x2C8A6、0x2C8F7 四處以 0x53A79 為基底傳固定頁。這四頁加進 `enum ending_text_page`，名稱 `ENDING_TEXT_<內容>`。這四筆中 0xA、0xB 兩筆在第 1 階段被併進「章節對話段落」的組，於「個別決定」另外處理。
3. **各章自己的 entry（`data_fd2_current_chapter_text_ptr`，0x53A79）的頁：保留字面。** 其餘 215 筆中扣掉上述兩筆的 213 筆（值 0x0–0x11），每一筆的下一條指令（或 JMP 進入的共用尾段的第一條指令 0x231DF、0x24302、0x3312D、0x33206、0x3430D、0x3452F、0x34C0F、0x34FB7、0x35A20）都是 `PUSH dword ptr [0x00053a79]`，逐筆讀過。entry 是 `fd2_load_chapter_battle_data` 依章號加 1 載入的那一章的劇情文字（0x108AB-0x108C4），頁 n 是那一章劇情腳本的第 n 段對話：同一個數字在每一章是不同的對話，一段對話是一整場多頁的劇情，沒有能代表它的短名稱，而且幾乎每頁只在自己那一章的劇情函式裡用一次，函式名已經寫明章號與場合。依「文字 ID」的「說不出內容時保留數字」保留字面，「取自哪一個 entry」的說明以一段 header 註解寫在 src/include/dialog.h 的兩個列舉之前（見「套用」），不逐處加註解。第 1 章序章的兩個 entry（32、33）同樣由 0x53A79 推入（0x3237A 起、0x3257E 起），也保留字面。

`fd2_display_dialog_scene` 的參數 `page_idx` 依 consts_fdtxt_page.md 不加 `/* enum ... */`：它同時接受 entry 0、entry 31 與各章 entry 的頁。

新增的常數（值、名稱、頁內容、asm 位址）：

| 常數 | 值 | 頁內容（FDTXT entry 0，十進位頁號） | 使用處 |
| --- | --- | --- | --- |
| `GAME_TEXT_BATTLE_SAVE_PROMPT` | 0x19A | 410「要記錄戰況嗎？」 | 0x19F3B、0x2CC4A |
| `GAME_TEXT_BATTLE_SAVED` | 0x19B | 411「戰況已被記錄了！」 | 0x1A150 |
| `GAME_TEXT_CANCELLED` | 0x19C | 412「是嗎？那麼就不要了」 | 0x17186、0x19544、0x1A16E |
| `GAME_TEXT_BATTLE_LOAD_PROMPT` | 0x19D | 413「要讀取戰況嗎？」 | 0x1A1CB |
| `GAME_TEXT_PLEASE_WAIT` | 0x19E | 414「那麼請稍等！」 | 0x1A220 |
| `GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT` | 0x19F | 415「要離開戰場嗎？」 | 0x1A27C、0x2FDDA |
| `GAME_TEXT_LEAVE_BATTLEFIELD_REPLY` | 0x1A0 | 416「那麼請休息吧！」 | 0x1A2D1、0x2FE28 |
| `GAME_TEXT_MARCH_PROMPT` | 0x1A1 | 417「決定要行軍嗎？」 | 0x1702A |
| `GAME_TEXT_MARCH_REPLY` | 0x1A2 | 418「那麼全軍發進吧！」 | 0x1707F |
| `GAME_TEXT_END_TURN_PROMPT` | 0x1A3 | 419「要結束本回合的行動嗎？」 | 0x171F1 |
| `GAME_TEXT_END_TURN_REPLY` | 0x1A4 | 420「好的，」換頁「就結束本回合的行動吧！」 | 0x17246 |
| `GAME_TEXT_CHEST_OPEN_PROMPT` | 0x1A5 | 421「發現寶箱，要打開嗎？」 | 0x19143 |
| `GAME_TEXT_CHEST_ITEM_FOUND` | 0x1A6 | 422「打開寶箱，發現〈內嵌頁〉！」 | 0x19206、0x355DC |
| `GAME_TEXT_BAG_FULL_SWAP_PROMPT` | 0x1A7 | 423「道具滿了，要交換嗎？」 | 0x192B9 |
| `GAME_TEXT_ITEM_PUT_BACK` | 0x1A8 | 424「那麼就把〈內嵌頁〉放回去吧！」 | 0x193EE |
| `GAME_TEXT_ITEM_SWAPPED` | 0x1A9 | 425「拿起〈內嵌頁 A〉，把〈內嵌頁 B〉放了回去！」 | 0x19397 |
| `GAME_TEXT_CHEST_GOLD_FOUND` | 0x1AA | 426「打開寶箱，」換頁「發現〈數字〉元！」 | 0x1949A |
| `GAME_TEXT_CHEST_EMPTY` | 0x1AB | 427「打開寶箱，可惜是空的！」 | 0x19453 |
| `GAME_TEXT_TREASURE_DIG_PROMPT` | 0x1AC | 428「發現寶藏，要挖掘嗎？」 | 0x19161 |
| `GAME_TEXT_TREASURE_ITEM_FOUND` | 0x1AD | 429「挖掘寶藏，得到〈內嵌頁〉！」 | 0x19224 |
| `GAME_TEXT_TREASURE_GOLD_FOUND` | 0x1AE | 430「挖掘寶藏，」換頁「發現〈數字〉元！」 | 0x194B7 |
| `GAME_TEXT_TREASURE_EMPTY` | 0x1AF | 431「挖掘寶藏，可惜是空的！」 | 0x19470 |
| `GAME_TEXT_DROP_ITEM_GOT` | 0x1B0 | 432「從敵人身上，」換頁「得到〈內嵌頁〉！」 | 0x1ACB7 |
| `GAME_TEXT_BAG_FULL_DISCARD_PROMPT` | 0x1B1 | 433「道具滿了，要丟棄嗎？」 | 0x1AA9D |
| `GAME_TEXT_ITEM_DISCARDED` | 0x1B2 | 434「那麼就放棄〈內嵌頁〉吧！」 | 0x1AB4D |
| `GAME_TEXT_DROP_GOLD_GOT` | 0x1B3 | 435「從敵人身上，」換頁「得到〈數字〉元！」 | 0x1ABCC |
| `GAME_TEXT_BATTLE_SAVE_CORRUPTED` | 0x1B4 | 436「戰況記錄被破壞了，」換頁「放棄讀取！」 | 0x100DE |
| `GAME_TEXT_SHOP_WELCOME` | 0x1B8 | 440「歡迎光臨，需要什麼嗎？」 | 0x2E46C、0x2E56D |
| `GAME_TEXT_RECORD_LOADED` | 0x1DE | 478「記錄讀取完畢！」 | 0x303F5 |
| `GAME_TEXT_LOAD_NOT_IN_SHOP` | 0x1DF | 479「本章不能由商店內讀取！」 | 0x302EF |
| `GAME_TEXT_BAG_FULL` | 0x1E0 | 480「道具滿了！」 | 0x35567 |
| `GAME_TEXT_POISON_DAMAGE` | 0x1E7 | 487「毒性發作，」換頁「HP減少〈數字〉點！」 | 0x1A915 |
| `GAME_TEXT_EXP_GAINED` | 0x1E8 | 488「得到經驗〈數字〉點！」 | 0x1E34C |
| `GAME_TEXT_LEVEL_UP` | 0x1E9 | 489「等級上升了！！」 | 0x1E43B |
| `GAME_TEXT_SHOP_BUY_GREETING` | 0x1F5 | 501「呃，買東西嗎？」 | 0x2E465 |
| `GAME_TEXT_SHOP_ANYTHING_ELSE` | 0x1F7 | 503「還要什麼嗎？」 | 0x2E566 |
| `GAME_TEXT_NOT_ENOUGH_GOLD` | 0x1F8 | 504「錢不夠！」 | 0x30F5D |
| `GAME_TEXT_GIVE_TO_WHOM` | 0x1FE | 510「要給誰呢？」 | 0x2FAA8 |
| `GAME_TEXT_GIVER_HAS_NOTHING` | 0x1FF | 511「〈內嵌頁〉沒東西了！」 | 0x2F969 |
| `GAME_TEXT_GIVE_WHOSE_ITEM` | 0x200 | 512「誰的東西呢？」 | 0x2F9C0 |
| `GAME_TEXT_ENTER_BATTLEFIELD_PROMPT` | 0x201 | 513「要進入戰場嗎？」 | 0x2D0F2 |
| `GAME_TEXT_NO_SAVE_RECORD` | 0x202 | 514「〈無儲存記錄〉」 | 0x304B5 |
| `GAME_TEXT_SAVE_SLOT_NUMBER` | 0x225 | 549「〈數字〉）」 | 0x30482 |
| `GAME_TEXT_ASK_BUSINESS` | 0x249 | 585「有什麼事嗎？」 | 0x2FD14、0x30832 |
| `GAME_TEXT_ASK_MORE_BUSINESS` | 0x24A | 586「還有事嗎？」 | 0x2FE83、0x308F9 |
| `GAME_TEXT_SPELL_LEARNED` | 0x24B | 587「學會了〈內嵌頁〉！」 | 0x1E3C9 |
| `GAME_TEXT_NO_ONE_TO_REVIVE` | 0x24C | 588「隊伍中沒有須要復活的！」 | 0x30E0A |
| `GAME_TEXT_REVIVE_WHOM` | 0x24D | 589「誰要復活呢？」 | 0x30E60 |
| `GAME_TEXT_REVIVE_COST_CONFIRM` | 0x24E | 590「〈內嵌頁〉復活」換頁「要〈數字〉元，好嗎？」 | 0x30F0C |
| `GAME_TEXT_NO_ONE_TO_PROMOTE` | 0x24F | 591「隊伍中沒有可以轉職的！」 | 0x313D3 |
| `GAME_TEXT_PROMOTE_WHOM` | 0x250 | 592「誰要轉職呢？」 | 0x31429 |
| `GAME_TEXT_PROMOTE_CONFIRM` | 0x252 | 594「〈內嵌頁〉要轉職嗎？」 | 0x314D0 |
| `GAME_TEXT_JOB_CHANGED` | 0x253 | 595「職業轉成〈內嵌頁〉！」 | 0x3166B |
| `GAME_TEXT_MOVE_INCREASED` | 0x254 | 596「移動力增加〈數字〉點！」 | 0x3173C |
| `GAME_TEXT_VICTORY_CONDITION_BASE` | 0x255 | 597 起每章兩頁：勝利條件（597「敵全滅」）、敗北條件（598「索爾死亡」）；勝利條件頁 = 章號 × 2 + 基底，敗北條件頁再加 1 | 0x1B580 |
| `GAME_TEXT_CHAR_MUST_DEPLOY` | 0x291 | 657「本章〈內嵌頁〉必須出場！」 | 0x31E37 |
| `GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM` | 0x292 | 658「確定要進入戰場嗎？」 | 0x31D5D |
| `GAME_TEXT_RECORD_SAVED` | 0x294 | 660「記錄儲存完畢！」 | 0x301B1 |
| `ENDING_TEXT_NAME_LABEL` | 0x0A | entry 31 頁 10「姓名﹕」 | 0x2C850 |
| `ENDING_TEXT_JOB_LABEL` | 0x0B | entry 31 頁 11「職業﹕」 | 0x2C8A6 |
| `ENDING_TEXT_FAREWELL_NARRATION` | 0x2C | entry 31 頁 44「在亞克斯王國宮廷中……離別的時刻終於來到了……」 | 0x2C480 |
| `ENDING_TEXT_FINAL_CODA` | 0x2D | entry 31 頁 45「但她相信，三千年也好，三萬年也好……」 | 0x2C8F7 |

命名的分辨：「戰況」（戰場中存讀，頁 410–436）與「記錄」（章節之間的存檔畫面，頁 478、660）在遊戲文字中是兩組不同的用語，常數分別用 `BATTLE_SAVE`／`BATTLE_SAVED`／`BATTLE_LOAD` 與 `RECORD_SAVED`／`RECORD_LOADED`；`ENTER_BATTLEFIELD_PROMPT`（513「要進入戰場嗎？」）與 `ENTER_BATTLEFIELD_CONFIRM`（658「確定要進入戰場嗎？」）是兩頁不同的文字。`GAME_TEXT_CHEST_ITEM_FOUND` 也用在第 26 章拾取道具的事件（0x355DC），內容仍是「打開寶箱，發現〈內嵌頁〉！」，常數依內容命名。

## 型別、長度、邊界與依據

- 兩個列舉都沒有被任何儲存註明，不影響版面；Ghidra 端的大小由腳本取放得下的最小大小（consts_fdtxt_page.md 已定）。新成員中最大的值 0x294 仍放得進 2 byte。
- 編碼：entry 0 的頁與 entry 31 的 0x2C、0xA、0xB 都是 `PUSH imm`（例如 0x19F3B `PUSH 0x19a`、0x2C480 `PUSH 0x2c`）或 `MOV ESI,imm32`（0x2E465、0x2E46C、0x2E566、0x2E56D）後推入，常數的號性不影響這兩種指令；0x2D 是 0x2C8F7 `MOV BL,0x2d` 的 8 bit 立即數，之後 0x2C912 `MOVZX EAX,BL` 零擴展，src/ 維持 8 bit 變數的寫法。0x255 是 0x1B578-0x1B580 `MOV EDI,[0x53C03]`、`ADD EDI,EDI`、`ADD EDI,0x255` 的 32 bit 加法，0x1B59D 推入當第 2 個參數，0x1B5DD `INC EDI` 後 0x1B5DE 推入敗北條件頁；第 17 章（章號 0x10）沒有角色 0x12 時 0x1B5C3 `SUB EDI,2` 改用前一章的敗北條件頁。沒有任何比較，不涉及 enum 常數在有號比較時的轉型。
- 邊界：程式不檢查頁編號範圍；不定義頁數或上下界常數（沒有 asm 依據）。

## 後續事項

followups.tsv 沒有線索。別的單位交給本單位的事項：

- rebuild_info/records/data/consts_fdtxt_page.md「交出的事項」的 param_fd2_display_dialog_scene_1 一項：I:000310e5:0（0x310E5 `PUSH 0x251`）已由該紀錄認領為 `GAME_TEXT_PROMOTE_INTO`，不在本單位候選中，本紀錄不再處理。該項點名的 0x3166B 頁 0x253 讀過 asm（0x3166B `PUSH 0x253`、0x31670 推入 [0x53A7D]），內容是「職業轉成〈內嵌頁〉！」，命名 `GAME_TEXT_JOB_CHANGED`；0x2C8A6 的頁 0xB（0x2C8A8 推入 [0x53A79]，entry 31）命名 `ENDING_TEXT_JOB_LABEL`；0x2C8F7 的頁 0x2D 讀過 0x2C7CF-0x2C7E6 與 0x2C8E7-0x2C8F7：最後一張角色卡（迴圈計數 [ESP+0x14] 為 0）顯示 0x1B8 個 tick、其他卡 0xDC 個 tick，tick 數 EDI 到 0xDC 以後（0x2C8E7 `CMP EDI,0xdc`、0x2C8ED `JGE`）以頁 0x2D 取代角色結局段落，所以只有最後一張卡的後半會顯示它，命名 `ENDING_TEXT_FINAL_CODA`。0xA、0x2C 兩頁同樣命名（見「設計」表）。
- rebuild_info/records/data/object2_00053a81.md（尚未 commit）退回本單位的 12 筆：I:00019206:0、I:00019224:0、I:00019397:0、I:000193ee:0、I:0001949a:0、I:000194b7:0、I:0001e34c:0、I:0001e3c9:0、I:0003166b:0、I:0003173c:0、I:00031e37:0、I:000355dc:0 都已在本單位候選中，依「決定」各列具名；I:0001b580:1（0x1B580 `ADD EDI,0x255`）不在本單位候選中，讀過 0x1B578-0x1B5E5：章號 × 2 + 0x255 是 entry 0 勝利條件頁、再加 1 是敗北條件頁（頁 597「敵全滅」、598「索爾死亡」…），在「個別決定」認領為 `GAME_TEXT_VICTORY_CONDITION_BASE`。
- 其他已 commit 的設計紀錄的「交出的事項」沒有點名本單位或本單位候選位址的其他項目。

## 重大翻案

- 第 1 階段紀錄與 src/gfx/rndstat.c 的註解把部隊狀態總覽中以「章號 × 2 + 0x255」與再加 1 取出的兩頁當成章節標題與副標，實際上是這一章的勝利條件與敗北條件（頁 597 起「敵全滅」「索爾死亡」…，0x1B578-0x1B5E5）；第 17 章沒有密蒂時減 2 改顯示前一章的敗北條件頁。
- 第 1 階段紀錄把 0x2C850 的頁 0xA 與 0x2C8A6 的頁 0xB 歸為「章節文字中的對話段落」，實際上它們是結局文字（entry 31，0x2C435-0x2C437 載入）中角色卡的「姓名﹕」「職業﹕」兩個欄位標籤。

## 交出的事項

- **object2_00052539**（src/table/dlgtab.c 的 `data_fd2_dialog_shop_*` 表，0x5265F-0x52736）：表中的 int16 值是 entry 0 的頁編號（例如 `data_fd2_dialog_shop_no_money_dialog_text_id_table` 的 0x01F8 是「錢不夠！」，與本紀錄的 `GAME_TEXT_NOT_ENOUGH_GOLD` 同一頁）。表的初始值寫不寫成 `enum game_text_page` 的常數由該表的擁有者決定；本單位沒有讀那些表的 asm。
- **章節標題頁與場景副標頁的基底**（src/gfx/rndmenu.c fd2_render_save_slot_grid 的 `chapter_id + 0x202`（0x30515）與 `chapter_id + 0x226`（0x30545），不在本單位候選中）：0x202 與本紀錄的 `GAME_TEXT_NO_SAVE_RECORD`（0x304B5，章節位元組為 0xFF 時）是同一頁。擁有這兩筆的單位具名時另取 `_BASE` 常數（同一個值可以有兩個常數，例如 consts_fdtxt_page.md 的種族與職業名稱表共用頁 0x96），不要改用 `GAME_TEXT_NO_SAVE_RECORD`。
- **第 36 張（逐函式改寫）**：src/gfx/rndmenu.c fd2_render_save_slot_grid 標頭註解把頁 0x202 寫成「"EMPTY" sprite」、頁 0x225 寫成「"Slot N" header」，頁 0x202 是文字「〈無儲存記錄〉」、頁 0x225 是「〈數字〉）」；改寫該函式時改成常數名與正確的說明（0x30482、0x304B5）。

## 套用

只把字面值換成常數名並改正一段註解；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。

### 1. src/include/dialog.h

這一項是逐行修改，不是整塊替換：套用時列舉中已有的成員一律保留（現在是原有四個成員；其他單位先套用時加進來的成員也保留，目前已知的是 object2_00053f42 的 `GAME_TEXT_TOWN_SIGN_BASE = 0x1EF`，它依值排在 `GAME_TEXT_LEVEL_UP`（0x1E9）與 `GAME_TEXT_SHOP_BUY_GREETING`（0x1F5）之間；本單位先套用時，它由 object2_00053f42 的套用者照該紀錄插入同一個位置）。

(a) 把 `enum game_text_page` 前面的註解（現在是 `/* Page numbers of FDTXT.DAT entry 0, ...` 起、到 `... page = id + base. */` 止的三行）換成：

```c
/* Page numbers of FDTXT.DAT entry 0, the game-wide text bank at
 * data_fd2_all_game_text_ptr (page_idx of fd2_display_dialog_scene).
 * A *_BASE constant is the first page of a table: page = id + base.
 * Pages of a chapter's own entry (data_fd2_current_chapter_text_ptr, loaded by
 * fd2_load_chapter_battle_data as entry chapter_id + 1) stay literal at the
 * call: each chapter numbers its dialog scenes 0, 1, 2 ... in its own entry. */
```

(b) 在 `enum game_text_page { ... };` 內插入下面 58 行，每一行原文照抄。插入位置一律依值由小到大：每一行放在列舉中值比它小的成員中最後一個之後（例如 `GAME_TEXT_BATTLE_SAVE_PROMPT` 到 `GAME_TEXT_LEVEL_UP` 接在 `GAME_TEXT_ITEM_NAME_BASE = 0xB5` 之後；`GAME_TEXT_SHOP_BUY_GREETING` 到 `GAME_TEXT_PROMOTE_WHOM` 接在 `GAME_TEXT_LEVEL_UP` 之後，若 `GAME_TEXT_TOWN_SIGN_BASE` 已在列舉中，就接在它之後；`GAME_TEXT_PROMOTE_CONFIRM` 起的 7 行接在既有的 `GAME_TEXT_PROMOTE_INTO = 0x251` 之後）。本單位的成員之間沒有相同的值，也沒有與既有成員相同的值。

```c
    GAME_TEXT_BATTLE_SAVE_PROMPT       = 0x19A,  /* "save the battle?" prompt */
    GAME_TEXT_BATTLE_SAVED             = 0x19B,  /* "the battle has been saved" */
    GAME_TEXT_CANCELLED                = 0x19C,  /* "is that so? then never mind": a declined yes/no prompt */
    GAME_TEXT_BATTLE_LOAD_PROMPT       = 0x19D,  /* "load the battle?" prompt */
    GAME_TEXT_PLEASE_WAIT              = 0x19E,  /* "then please wait" */
    GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT = 0x19F,  /* "leave the battlefield?" prompt */
    GAME_TEXT_LEAVE_BATTLEFIELD_REPLY  = 0x1A0,  /* "then please rest": reply to leaving the battlefield */
    GAME_TEXT_MARCH_PROMPT             = 0x1A1,  /* "march out?" prompt */
    GAME_TEXT_MARCH_REPLY              = 0x1A2,  /* "then all troops, advance": reply to marching out */
    GAME_TEXT_END_TURN_PROMPT          = 0x1A3,  /* "end this turn?" prompt */
    GAME_TEXT_END_TURN_REPLY           = 0x1A4,  /* "all right, this turn ends": reply to ending the turn */
    GAME_TEXT_CHEST_OPEN_PROMPT        = 0x1A5,  /* "found a chest, open it?" prompt */
    GAME_TEXT_CHEST_ITEM_FOUND         = 0x1A6,  /* "opened the chest and found <embedded page>" */
    GAME_TEXT_BAG_FULL_SWAP_PROMPT     = 0x1A7,  /* "items are full, swap?" prompt */
    GAME_TEXT_ITEM_PUT_BACK            = 0x1A8,  /* "then put <embedded page> back" */
    GAME_TEXT_ITEM_SWAPPED             = 0x1A9,  /* "picked up <page A> and put <page B> back" */
    GAME_TEXT_CHEST_GOLD_FOUND         = 0x1AA,  /* "opened the chest and found <number> gold" */
    GAME_TEXT_CHEST_EMPTY              = 0x1AB,  /* "opened the chest, but it is empty" */
    GAME_TEXT_TREASURE_DIG_PROMPT      = 0x1AC,  /* "found a treasure, dig it up?" prompt */
    GAME_TEXT_TREASURE_ITEM_FOUND      = 0x1AD,  /* "dug up the treasure and got <embedded page>" */
    GAME_TEXT_TREASURE_GOLD_FOUND      = 0x1AE,  /* "dug up the treasure and found <number> gold" */
    GAME_TEXT_TREASURE_EMPTY           = 0x1AF,  /* "dug up the treasure, but it is empty" */
    GAME_TEXT_DROP_ITEM_GOT            = 0x1B0,  /* "got <embedded page> from the enemy" */
    GAME_TEXT_BAG_FULL_DISCARD_PROMPT  = 0x1B1,  /* "items are full, discard?" prompt */
    GAME_TEXT_ITEM_DISCARDED           = 0x1B2,  /* "then give up <embedded page>" */
    GAME_TEXT_DROP_GOLD_GOT            = 0x1B3,  /* "got <number> gold from the enemy" */
    GAME_TEXT_BATTLE_SAVE_CORRUPTED    = 0x1B4,  /* "the battle save is corrupted, loading abandoned" */
    GAME_TEXT_SHOP_WELCOME             = 0x1B8,  /* "welcome, what do you need?" shop greeting */
    GAME_TEXT_RECORD_LOADED            = 0x1DE,  /* "the record has been loaded" */
    GAME_TEXT_LOAD_NOT_IN_SHOP         = 0x1DF,  /* "this chapter cannot be loaded from the shop" */
    GAME_TEXT_BAG_FULL                 = 0x1E0,  /* "items are full" */
    GAME_TEXT_POISON_DAMAGE            = 0x1E7,  /* "poison takes effect, HP down by <number>" */
    GAME_TEXT_EXP_GAINED               = 0x1E8,  /* "gained <number> experience" */
    GAME_TEXT_LEVEL_UP                 = 0x1E9,  /* "level up" */
    GAME_TEXT_SHOP_BUY_GREETING        = 0x1F5,  /* "uh, buying something?" shop greeting */
    GAME_TEXT_SHOP_ANYTHING_ELSE       = 0x1F7,  /* "anything else?" shop prompt */
    GAME_TEXT_NOT_ENOUGH_GOLD          = 0x1F8,  /* "not enough money" */
    GAME_TEXT_GIVE_TO_WHOM             = 0x1FE,  /* "give it to whom?" prompt */
    GAME_TEXT_GIVER_HAS_NOTHING        = 0x1FF,  /* "<embedded page> has nothing left" */
    GAME_TEXT_GIVE_WHOSE_ITEM          = 0x200,  /* "whose item?" prompt */
    GAME_TEXT_ENTER_BATTLEFIELD_PROMPT = 0x201,  /* "enter the battlefield?" prompt */
    GAME_TEXT_NO_SAVE_RECORD           = 0x202,  /* "<no saved record>": label of an empty save slot */
    GAME_TEXT_SAVE_SLOT_NUMBER         = 0x225,  /* "<number>)": save slot number label */
    GAME_TEXT_ASK_BUSINESS             = 0x249,  /* "what can I do for you?" greeting */
    GAME_TEXT_ASK_MORE_BUSINESS        = 0x24A,  /* "anything else?" greeting after a menu action */
    GAME_TEXT_SPELL_LEARNED            = 0x24B,  /* "learned <embedded page>" */
    GAME_TEXT_NO_ONE_TO_REVIVE         = 0x24C,  /* "no one in the party needs reviving" */
    GAME_TEXT_REVIVE_WHOM              = 0x24D,  /* "who is to be revived?" prompt */
    GAME_TEXT_REVIVE_COST_CONFIRM      = 0x24E,  /* "reviving <embedded page> costs <number> gold, all right?" */
    GAME_TEXT_NO_ONE_TO_PROMOTE        = 0x24F,  /* "no one in the party can be promoted" */
    GAME_TEXT_PROMOTE_WHOM             = 0x250,  /* "who is to be promoted?" prompt */
    GAME_TEXT_PROMOTE_CONFIRM          = 0x252,  /* "promote <embedded page>?" prompt */
    GAME_TEXT_JOB_CHANGED              = 0x253,  /* "the job changed to <embedded page>" */
    GAME_TEXT_MOVE_INCREASED           = 0x254,  /* "movement increased by <number>" */
    GAME_TEXT_VICTORY_CONDITION_BASE   = 0x255,  /* victory condition page = chapter_id * 2 + base; the defeat condition is the next page */
    GAME_TEXT_CHAR_MUST_DEPLOY         = 0x291,  /* "<embedded page> must deploy in this chapter" */
    GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM = 0x292, /* "really enter the battlefield?" prompt */
    GAME_TEXT_RECORD_SAVED             = 0x294   /* "the record has been saved" */
```

(c) 插入後的逗號：列舉最後一個成員（插入後是 `GAME_TEXT_RECORD_SAVED`）不加逗號，其餘每個成員都加逗號；所以既有的 `GAME_TEXT_PROMOTE_INTO   = 0x251  /* ...` 在 `0x251` 後補一個逗號。既有成員行的其餘文字（名稱、值、註解）不動。

(d) 對齊：插入完成後，把列舉中每一行的名稱後補空白，讓所有成員的 `=` 落在同一欄（以最長的 `GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM` 加一格為準），值與逗號之後補空白讓 `/*` 落在同一欄。這是純排版，只改空白。

(e) `enum ending_text_page` 同樣逐行插入、保留套用時已有的全部成員（現在只有 `ENDING_TEXT_CHAR_EPILOGUE_BASE = 0x0C`；已 commit 與未 commit 的設計紀錄中沒有其他單位加成員到這個列舉）。前兩行插在 `ENDING_TEXT_CHAR_EPILOGUE_BASE` 之前，後兩行插在它之後；逗號與對齊照 (c)、(d) 的規則（最後一個成員 `ENDING_TEXT_FINAL_CODA` 不加逗號，`ENDING_TEXT_CHAR_EPILOGUE_BASE` 的 `0x0C` 後補逗號）。現有的列舉內容不變時，結果就是下面的區塊：

```c
enum ending_text_page {
    ENDING_TEXT_NAME_LABEL         = 0x0A,  /* "name:" label of a character card */
    ENDING_TEXT_JOB_LABEL          = 0x0B,  /* "job:" label of a character card */
    ENDING_TEXT_CHAR_EPILOGUE_BASE = 0x0C,  /* a character's epilogue page = char_id + base */
    ENDING_TEXT_FAREWELL_NARRATION = 0x2C,  /* opening narration: the farewell after the victory banquet */
    ENDING_TEXT_FINAL_CODA         = 0x2D   /* replaces the epilogue in the second half of the last card */
};
```

### 2. 呼叫處的字面值換成常數名（只改程式碼，不改註解，除非下面另外寫明）

- src/field/chtrans.c：第 422 行 `0x19a` → `GAME_TEXT_BATTLE_SAVE_PROMPT`；第 501 行 `0x201` → `GAME_TEXT_ENTER_BATTLEFIELD_PROMPT`。
- src/ui_menu/menufld.c：第 63 行 `dialog_text_id = 0x1ac;` → `GAME_TEXT_TREASURE_DIG_PROMPT`；第 65 行 `0x1a5` → `GAME_TEXT_CHEST_OPEN_PROMPT`；第 75 行 `0x19c` → `GAME_TEXT_CANCELLED`；第 95 行 `0x1ad` → `GAME_TEXT_TREASURE_ITEM_FOUND`；第 97 行 `0x1a6` → `GAME_TEXT_CHEST_ITEM_FOUND`；第 109 行 `0x1a7` → `GAME_TEXT_BAG_FULL_SWAP_PROMPT`；第 132 行 `0x1a9` → `GAME_TEXT_ITEM_SWAPPED`；第 143、146 行 `0x1a8` → `GAME_TEXT_ITEM_PUT_BACK`；第 174 行 `0x1af` → `GAME_TEXT_TREASURE_EMPTY`；第 176 行 `0x1ab` → `GAME_TEXT_CHEST_EMPTY`；第 180 行 `0x1ae` → `GAME_TEXT_TREASURE_GOLD_FOUND`；第 182 行 `0x1aa` → `GAME_TEXT_CHEST_GOLD_FOUND`；第 296 行 `0x19A` → `GAME_TEXT_BATTLE_SAVE_PROMPT`；第 303、372 行 `result_text_id = 0x19C;` → `GAME_TEXT_CANCELLED`；第 351 行 `0x19B` → `GAME_TEXT_BATTLE_SAVED`；第 356 行 `0x19D` → `GAME_TEXT_BATTLE_LOAD_PROMPT`；第 363 行 `0x19E` → `GAME_TEXT_PLEASE_WAIT`；第 376 行 `0x19F` → `GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT`；第 383 行 `0x1A0` → `GAME_TEXT_LEAVE_BATTLEFIELD_REPLY`；第 393 行 `0x19C` → `GAME_TEXT_CANCELLED`。
- src/ui_menu/menu.c：第 87 行 `0x1a1` → `GAME_TEXT_MARCH_PROMPT`；第 94 行 `0x1a2` → `GAME_TEXT_MARCH_REPLY`；第 138 行 `0x1a3` → `GAME_TEXT_END_TURN_PROMPT`；第 145 行 `0x1a4` → `GAME_TEXT_END_TURN_REPLY`；第 156 行 `0x19c` → `GAME_TEXT_CANCELLED`。
- src/ui_menu/chintro.c：第 158 行 `greeting_idx = 0x1f5;` → `GAME_TEXT_SHOP_BUY_GREETING`；第 160、196 行 `greeting_idx = 0x1b8;` → `GAME_TEXT_SHOP_WELCOME`；第 194 行 `0x1f7` → `GAME_TEXT_SHOP_ANYTHING_ELSE`；第 303、467 行 `0x249` → `GAME_TEXT_ASK_BUSINESS`；第 327 行 `0x19f` → `GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT`；第 333 行 `0x1a0` → `GAME_TEXT_LEAVE_BATTLEFIELD_REPLY`；第 343、493 行 `0x24a` → `GAME_TEXT_ASK_MORE_BUSINESS`。
- src/field/chevt2.c：第 552 行 `0x1E0` → `GAME_TEXT_BAG_FULL`；第 564 行 `0x1A6` → `GAME_TEXT_CHEST_ITEM_FOUND`。
- src/battle/btl_turn.c：第 57 行 `0x1E7` → `GAME_TEXT_POISON_DAMAGE`；第 721 行 `0x1B0` → `GAME_TEXT_DROP_ITEM_GOT`；第 733 行 `0x1B1` → `GAME_TEXT_BAG_FULL_DISCARD_PROMPT`；第 761 行 `0x1B2` → `GAME_TEXT_ITEM_DISCARDED`；第 778 行 `0x1B3` → `GAME_TEXT_DROP_GOLD_GOT`；第 939 行 `0x1E8` → `GAME_TEXT_EXP_GAINED`；第 948 行 `0x1E9` → `GAME_TEXT_LEVEL_UP`；第 972 行 `0x24B` → `GAME_TEXT_SPELL_LEARNED`。
- src/life/main.c：第 345 行 `0x1B4` → `GAME_TEXT_BATTLE_SAVE_CORRUPTED`。
- src/save/save.c：第 340 行 `0x294` → `GAME_TEXT_RECORD_SAVED`；第 447 行 `text_id = 0x1de;` → `GAME_TEXT_RECORD_LOADED`；第 451 行 `text_id = 0x1df;` → `GAME_TEXT_LOAD_NOT_IN_SHOP`。
- src/ui_menu/promote.c：第 369 行 `0x253` → `GAME_TEXT_JOB_CHANGED`；第 392 行 `0x254` → `GAME_TEXT_MOVE_INCREASED`；第 560 行 `0x24f` → `GAME_TEXT_NO_ONE_TO_PROMOTE`；第 570 行 `0x250` → `GAME_TEXT_PROMOTE_WHOM`；第 592 行 `0x252` → `GAME_TEXT_PROMOTE_CONFIRM`；第 955 行 `0x292` → `GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM`；第 987 行 `0x24c` → `GAME_TEXT_NO_ONE_TO_REVIVE`；第 997 行 `0x24d` → `GAME_TEXT_REVIVE_WHOM`；第 1021 行 `0x24e` → `GAME_TEXT_REVIVE_COST_CONFIRM`；第 1048 行 `0x1f8` → `GAME_TEXT_NOT_ENOUGH_GOLD`。
- src/ui_menu/shop.c：第 714 行 `0x200` → `GAME_TEXT_GIVE_WHOSE_ITEM`；第 747 行 `0x1ff` → `GAME_TEXT_GIVER_HAS_NOTHING`；第 770 行 `0x1fe` → `GAME_TEXT_GIVE_TO_WHOM`。
- src/gfx/rndmenu.c（fd2_render_save_slot_grid）：第 677 行 `0x225` → `GAME_TEXT_SAVE_SLOT_NUMBER`；第 683 行 `tail_page = 0x202;` → `tail_page = GAME_TEXT_NO_SAVE_RECORD;`。第 686 行的 `chapter_id + 0x202` 與第 689 行的 `chapter_id + 0x226` 不屬於本紀錄，不動。
- src/util/misc.c：第 209 行 `0x291` → `GAME_TEXT_CHAR_MUST_DEPLOY`。
- src/gfx/rndstat.c（fd2_render_party_status_overview_content）：第 992 行 `text_id = data_fd2_chapter_current_chapter_id * 2 + 0x255;` → `text_id = data_fd2_chapter_current_chapter_id * 2 + GAME_TEXT_VICTORY_CONDITION_BASE;`；同函式標頭註解第 934–943 行改寫成：

  ```
   *   +0x50 + stride*0x3D   victory condition text via fd2_display_dialog_scene,
   *                         page = current_chapter_id * 2 + GAME_TEXT_VICTORY_CONDITION_BASE
   *   +0x50 + stride*0x74   defeat condition text, page = victory page + 1
   *
   * Mitti exception: if current_chapter_id == 0x10 (chapter 17) and the
   * party does NOT contain char_id 0x12 (Mitti not recruited), the page
   * is shifted by -2 before the +1, so the defeat condition of the previous
   * chapter is shown. The binary reuses one register (EDI) for the victory
   * page, the optional -2, and the +1 for the defeat page; this is mirrored
   * here by mutating text_id in place.
  ```

  第 991 行的註解 `/* chapter title + subtitle dialog sprites */` 改成 `/* victory and defeat condition texts */`。
- src/anim/aniend.c（fd2_play_final_chapter_30_ending）：第 787 行 `0x2C` → `ENDING_TEXT_FAREWELL_NARRATION`；第 910 行 `10` → `ENDING_TEXT_NAME_LABEL`；第 917 行 `0xB` → `ENDING_TEXT_JOB_LABEL`；第 927 行 `i = 0x2D;` → `i = ENDING_TEXT_FINAL_CODA;`。同函式標頭註解第 716 行的「the chapter-30 opening text (page 0x2C)」改成「the farewell narration (ENDING_TEXT_FAREWELL_NARRATION)」。

### 3. 其他

- 各章 entry 的頁編號（值 0x0–0x11 的 213 筆）保留字面，src/ 不動。
- src/table/dlgtab.c、src/table/chtab.c 表中的數字不屬於本紀錄（見「交出的事項」），不動。
- tests/ 沒有引用這些字面值的原始碼，不需修改。
- 建置後 FD2.EXE 應與套用前逐 byte 相同；若任何一處的編碼有變，回報 blocked，不自行改寫法。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#1 | 0x0 | 22 | 0 | 000108ab-000108c4, 00015fb9, 0003237a, 0003237c | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x1 | 22 | 1 | 000108ab-000108c4, 00015fb9, 000323c3, 000323c5 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x2 | 23 | 2 | 000108ab-000108c4, 00015fb9, 0002080d, 0002080f | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x3 | 23 | 3 | 000108ab-000108c4, 00015fb9, 0002351d, 0002351f, 0003491d, 00034c0f | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| param:fd2_display_dialog_scene#1 | 0x4 | 18 | 4 | 000108ab-000108c4, 00015fb9, 000231dd, 000231df | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x5 | 14 | 5 | 000108ab-000108c4, 00015fb9, 000233aa, 000233ac | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x6 | 15 | 6 | 000108ab-000108c4, 00015fb9, 00022f8a, 00022f8c | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x7 | 13 | 7 | 000108ab-000108c4, 00015fb9, 00020c54, 00020c56 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x8 | 12 | 8 | 000108ab-000108c4, 00015fb9, 00023011, 00023013 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x9 | 11 | 9 | 000108ab-000108c4, 00015fb9, 00020bda, 00020bdc | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0xa | 12 | 0xA | 000108ab-000108c4, 00015fb9, 000207c5, 000207c7 | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| param:fd2_display_dialog_scene#1 | 0xb | 10 | 0xB | 000108ab-000108c4, 00015fb9, 00023f9a, 00023f9c | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| param:fd2_display_dialog_scene#1 | 0xc | 4 | 0xC | 000108ab-000108c4, 00015fb9, 00023fd5, 00023fd7 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0xd | 4 | 0xD | 000108ab-000108c4, 00015fb9, 000240dd, 000240df | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0xe | 4 | 0xE | 000108ab-000108c4, 00015fb9, 00024036, 00024038 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0xf | 4 | 0xF | 000108ab-000108c4, 00015fb9, 00024071, 00024073 | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x10 | 3 | 0x10 | 000108ab-000108c4, 00015fb9, 000240ac, 000240ae | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x11 | 1 | 0x11 | 000108ab-000108c4, 00015fb9, 00024afd, 00024aff | 各章 entry（0x53A79）的頁，保留字面 |
| param:fd2_display_dialog_scene#1 | 0x2c | 1 | ENDING_TEXT_FAREWELL_NARRATION | 0002c435-0002c437, 0002c480, 0002c482 | entry 31 頁 44，開場的離別旁白 |
| param:fd2_display_dialog_scene#1 | 0x2d | 1 | ENDING_TEXT_FINAL_CODA | 0002c7cf-0002c7e6, 0002c8e7-0002c8f7, 0002c912-0002c91c | entry 31 頁 45，最後一張角色卡 tick 到 0xDC 後取代角色結局段落 |
| param:fd2_display_dialog_scene#1 | 0x19a | 2 | GAME_TEXT_BATTLE_SAVE_PROMPT | 00019f3b, 00019f40, 0002cc4a, 0002cc4f | 「要記錄戰況嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x19b | 1 | GAME_TEXT_BATTLE_SAVED | 0001a150, 0001a155, 0001a173 | 「戰況已被記錄了！」 |
| param:fd2_display_dialog_scene#1 | 0x19c | 3 | GAME_TEXT_CANCELLED | 00017186, 0001718b, 00019544, 00019549, 0001a16e, 0001a173 | 「是嗎？那麼就不要了」 |
| param:fd2_display_dialog_scene#1 | 0x19d | 1 | GAME_TEXT_BATTLE_LOAD_PROMPT | 0001a1cb, 0001a1d0 | 「要讀取戰況嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x19e | 1 | GAME_TEXT_PLEASE_WAIT | 0001a220, 0001a225 | 「那麼請稍等！」 |
| param:fd2_display_dialog_scene#1 | 0x19f | 2 | GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT | 0001a27c, 0001a281, 0002fdda, 0002fddf | 「要離開戰場嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1a0 | 2 | GAME_TEXT_LEAVE_BATTLEFIELD_REPLY | 0001a2d1, 0001a2d6, 0002fe28, 0002fe2d | 「那麼請休息吧！」 |
| param:fd2_display_dialog_scene#1 | 0x1a1 | 1 | GAME_TEXT_MARCH_PROMPT | 0001702a, 0001702f | 「決定要行軍嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1a2 | 1 | GAME_TEXT_MARCH_REPLY | 0001707f, 00017084 | 「那麼全軍發進吧！」 |
| param:fd2_display_dialog_scene#1 | 0x1a3 | 1 | GAME_TEXT_END_TURN_PROMPT | 000171f1, 000171f6 | 「要結束本回合的行動嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1a4 | 1 | GAME_TEXT_END_TURN_REPLY | 00017246, 0001724b | 「好的，」「就結束本回合的行動吧！」 |
| param:fd2_display_dialog_scene#1 | 0x1a5 | 1 | GAME_TEXT_CHEST_OPEN_PROMPT | 00019143, 00019148, 00019166 | 「發現寶箱，要打開嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1a6 | 2 | GAME_TEXT_CHEST_ITEM_FOUND | 00019206, 0001920b, 00019229, 000355dc, 000355e1 | 「打開寶箱，發現〈內嵌頁〉！」；第 26 章拾取事件（0x355DC）用同一頁 |
| param:fd2_display_dialog_scene#1 | 0x1a7 | 1 | GAME_TEXT_BAG_FULL_SWAP_PROMPT | 000192b9, 000192be | 「道具滿了，要交換嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1a8 | 1 | GAME_TEXT_ITEM_PUT_BACK | 000193ee, 000193f3 | 「那麼就把〈內嵌頁〉放回去吧！」 |
| param:fd2_display_dialog_scene#1 | 0x1a9 | 1 | GAME_TEXT_ITEM_SWAPPED | 00019397, 0001939c | 「拿起〈A〉，把〈B〉放了回去！」 |
| param:fd2_display_dialog_scene#1 | 0x1aa | 1 | GAME_TEXT_CHEST_GOLD_FOUND | 0001949a, 0001949f, 000194bc | 「打開寶箱，發現〈數字〉元！」 |
| param:fd2_display_dialog_scene#1 | 0x1ab | 1 | GAME_TEXT_CHEST_EMPTY | 00019453, 00019458, 000194bc | 「打開寶箱，可惜是空的！」 |
| param:fd2_display_dialog_scene#1 | 0x1ac | 1 | GAME_TEXT_TREASURE_DIG_PROMPT | 00019161, 00019166 | 「發現寶藏，要挖掘嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1ad | 1 | GAME_TEXT_TREASURE_ITEM_FOUND | 00019224, 00019229 | 「挖掘寶藏，得到〈內嵌頁〉！」 |
| param:fd2_display_dialog_scene#1 | 0x1ae | 1 | GAME_TEXT_TREASURE_GOLD_FOUND | 000194b7, 000194bc | 「挖掘寶藏，發現〈數字〉元！」 |
| param:fd2_display_dialog_scene#1 | 0x1af | 1 | GAME_TEXT_TREASURE_EMPTY | 00019470, 00019475, 000194bc | 「挖掘寶藏，可惜是空的！」 |
| param:fd2_display_dialog_scene#1 | 0x1b0 | 1 | GAME_TEXT_DROP_ITEM_GOT | 0001acb7, 0001acbc | 「從敵人身上，得到〈內嵌頁〉！」 |
| param:fd2_display_dialog_scene#1 | 0x1b1 | 1 | GAME_TEXT_BAG_FULL_DISCARD_PROMPT | 0001aa9d, 0001aaa2 | 「道具滿了，要丟棄嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x1b2 | 1 | GAME_TEXT_ITEM_DISCARDED | 0001ab4d, 0001ab52 | 「那麼就放棄〈內嵌頁〉吧！」 |
| param:fd2_display_dialog_scene#1 | 0x1b3 | 1 | GAME_TEXT_DROP_GOLD_GOT | 0001abcc, 0001abd1 | 「從敵人身上，得到〈數字〉元！」 |
| param:fd2_display_dialog_scene#1 | 0x1b4 | 1 | GAME_TEXT_BATTLE_SAVE_CORRUPTED | 000100de, 000100e3 | 「戰況記錄被破壞了，放棄讀取！」 |
| param:fd2_display_dialog_scene#1 | 0x1b8 | 2 | GAME_TEXT_SHOP_WELCOME | 0002e46c, 0002e488-0002e48f, 0002e56d, 0002e589-0002e590 | 「歡迎光臨，需要什麼嗎？」；MOV ESI 後推入 |
| param:fd2_display_dialog_scene#1 | 0x1de | 1 | GAME_TEXT_RECORD_LOADED | 000303f5, 000303fa | 「記錄讀取完畢！」 |
| param:fd2_display_dialog_scene#1 | 0x1df | 1 | GAME_TEXT_LOAD_NOT_IN_SHOP | 000302ef, 000302f4, 000303fa | 「本章不能由商店內讀取！」 |
| param:fd2_display_dialog_scene#1 | 0x1e0 | 1 | GAME_TEXT_BAG_FULL | 00035567, 0003556c | 「道具滿了！」 |
| param:fd2_display_dialog_scene#1 | 0x1e7 | 1 | GAME_TEXT_POISON_DAMAGE | 0001a915, 0001a91a | 「毒性發作，HP減少〈數字〉點！」 |
| param:fd2_display_dialog_scene#1 | 0x1e8 | 1 | GAME_TEXT_EXP_GAINED | 0001e34c, 0001e351 | 「得到經驗〈數字〉點！」 |
| param:fd2_display_dialog_scene#1 | 0x1e9 | 1 | GAME_TEXT_LEVEL_UP | 0001e43b, 0001e443 | 「等級上升了！！」 |
| param:fd2_display_dialog_scene#1 | 0x1f5 | 1 | GAME_TEXT_SHOP_BUY_GREETING | 0002e45c-0002e465, 0002e488-0002e48f | 「呃，買東西嗎？」；MOV ESI 後推入 |
| param:fd2_display_dialog_scene#1 | 0x1f7 | 1 | GAME_TEXT_SHOP_ANYTHING_ELSE | 0002e55d-0002e566, 0002e589-0002e590 | 「還要什麼嗎？」；MOV ESI 後推入 |
| param:fd2_display_dialog_scene#1 | 0x1f8 | 1 | GAME_TEXT_NOT_ENOUGH_GOLD | 00030f5d, 00030f62 | 「錢不夠！」 |
| param:fd2_display_dialog_scene#1 | 0x1fe | 1 | GAME_TEXT_GIVE_TO_WHOM | 0002faa8, 0002faad | 「要給誰呢？」 |
| param:fd2_display_dialog_scene#1 | 0x1ff | 1 | GAME_TEXT_GIVER_HAS_NOTHING | 0002f969, 0002f96e | 「〈內嵌頁〉沒東西了！」 |
| param:fd2_display_dialog_scene#1 | 0x200 | 1 | GAME_TEXT_GIVE_WHOSE_ITEM | 0002f9c0, 0002f9c5 | 「誰的東西呢？」 |
| param:fd2_display_dialog_scene#1 | 0x201 | 1 | GAME_TEXT_ENTER_BATTLEFIELD_PROMPT | 0002d0f2, 0002d0f7 | 「要進入戰場嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x202 | 1 | GAME_TEXT_NO_SAVE_RECORD | 00030495-000304a1, 000304b5, 000304ba | 「〈無儲存記錄〉」；存檔格的章節位元組為 0xFF 時 |
| param:fd2_display_dialog_scene#1 | 0x225 | 1 | GAME_TEXT_SAVE_SLOT_NUMBER | 00030454-00030457, 00030482, 00030487 | 「〈數字〉）」；數字是 0x30457 存進 0x53AE1 的存檔格編號加 1 |
| param:fd2_display_dialog_scene#1 | 0x249 | 2 | GAME_TEXT_ASK_BUSINESS | 0002fd14, 0002fd19, 00030832, 00030837 | 「有什麼事嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x24a | 2 | GAME_TEXT_ASK_MORE_BUSINESS | 0002fe83, 0002fe88, 000308f9, 000308fe | 「還有事嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x24b | 1 | GAME_TEXT_SPELL_LEARNED | 0001e3c9, 0001e3ce | 「學會了〈內嵌頁〉！」 |
| param:fd2_display_dialog_scene#1 | 0x24c | 1 | GAME_TEXT_NO_ONE_TO_REVIVE | 00030e0a, 00030e0f | 「隊伍中沒有須要復活的！」 |
| param:fd2_display_dialog_scene#1 | 0x24d | 1 | GAME_TEXT_REVIVE_WHOM | 00030e60, 00030e65 | 「誰要復活呢？」 |
| param:fd2_display_dialog_scene#1 | 0x24e | 1 | GAME_TEXT_REVIVE_COST_CONFIRM | 00030f0c, 00030f11 | 「〈內嵌頁〉復活，要〈數字〉元，好嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x24f | 1 | GAME_TEXT_NO_ONE_TO_PROMOTE | 000313d3, 000313d8 | 「隊伍中沒有可以轉職的！」 |
| param:fd2_display_dialog_scene#1 | 0x250 | 1 | GAME_TEXT_PROMOTE_WHOM | 00031429, 0003142e | 「誰要轉職呢？」 |
| param:fd2_display_dialog_scene#1 | 0x252 | 1 | GAME_TEXT_PROMOTE_CONFIRM | 000314d0, 000314d5 | 「〈內嵌頁〉要轉職嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x253 | 1 | GAME_TEXT_JOB_CHANGED | 0003166b, 00031670 | 「職業轉成〈內嵌頁〉！」 |
| param:fd2_display_dialog_scene#1 | 0x254 | 1 | GAME_TEXT_MOVE_INCREASED | 0003173c, 00031741 | 「移動力增加〈數字〉點！」 |
| param:fd2_display_dialog_scene#1 | 0x291 | 1 | GAME_TEXT_CHAR_MUST_DEPLOY | 00031e37, 00031e3c | 「本章〈內嵌頁〉必須出場！」 |
| param:fd2_display_dialog_scene#1 | 0x292 | 1 | GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM | 00031d5d, 00031d62 | 「確定要進入戰場嗎？」 |
| param:fd2_display_dialog_scene#1 | 0x294 | 1 | GAME_TEXT_RECORD_SAVED | 000301b1, 000301b6 | 「記錄儲存完畢！」 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002c850:0 | ENDING_TEXT_NAME_LABEL | 結局文字（entry 31，0x2C435-0x2C437 載入）頁 10「姓名﹕」；0x2C852 推入 [0x53A79] |
| I:0002c8a6:0 | ENDING_TEXT_JOB_LABEL | 結局文字（entry 31）頁 11「職業﹕」；0x2C8A8 推入 [0x53A79] |
| I:0001b580:1 | GAME_TEXT_VICTORY_CONDITION_BASE | 不在本單位候選中（object2_00053a81 退回）；0x1B578-0x1B580 章號 × 2 + 0x255、0x1B59D 推入、0x1B59E 推入 [0x53A7D]：勝利條件頁的基底，0x1B5DD 加 1 是敗北條件頁 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100de:0 | GAME_TEXT_BATTLE_SAVE_CORRUPTED | 「戰況記錄被破壞了，放棄讀取！」 |
| I:0001702a:0 | GAME_TEXT_MARCH_PROMPT | 「決定要行軍嗎？」 |
| I:0001707f:0 | GAME_TEXT_MARCH_REPLY | 「那麼全軍發進吧！」 |
| I:00017186:0 | GAME_TEXT_CANCELLED | 「是嗎？那麼就不要了」 |
| I:000171f1:0 | GAME_TEXT_END_TURN_PROMPT | 「要結束本回合的行動嗎？」 |
| I:00017246:0 | GAME_TEXT_END_TURN_REPLY | 「好的，」「就結束本回合的行動吧！」 |
| I:00019143:0 | GAME_TEXT_CHEST_OPEN_PROMPT | 「發現寶箱，要打開嗎？」 |
| I:00019161:0 | GAME_TEXT_TREASURE_DIG_PROMPT | 「發現寶藏，要挖掘嗎？」 |
| I:00019206:0 | GAME_TEXT_CHEST_ITEM_FOUND | 「打開寶箱，發現〈內嵌頁〉！」；第 26 章拾取事件（0x355DC）用同一頁 |
| I:00019224:0 | GAME_TEXT_TREASURE_ITEM_FOUND | 「挖掘寶藏，得到〈內嵌頁〉！」 |
| I:000192b9:0 | GAME_TEXT_BAG_FULL_SWAP_PROMPT | 「道具滿了，要交換嗎？」 |
| I:00019397:0 | GAME_TEXT_ITEM_SWAPPED | 「拿起〈A〉，把〈B〉放了回去！」 |
| I:000193ee:0 | GAME_TEXT_ITEM_PUT_BACK | 「那麼就把〈內嵌頁〉放回去吧！」 |
| I:00019453:0 | GAME_TEXT_CHEST_EMPTY | 「打開寶箱，可惜是空的！」 |
| I:00019470:0 | GAME_TEXT_TREASURE_EMPTY | 「挖掘寶藏，可惜是空的！」 |
| I:0001949a:0 | GAME_TEXT_CHEST_GOLD_FOUND | 「打開寶箱，發現〈數字〉元！」 |
| I:000194b7:0 | GAME_TEXT_TREASURE_GOLD_FOUND | 「挖掘寶藏，發現〈數字〉元！」 |
| I:00019544:0 | GAME_TEXT_CANCELLED | 「是嗎？那麼就不要了」 |
| I:00019f3b:0 | GAME_TEXT_BATTLE_SAVE_PROMPT | 「要記錄戰況嗎？」 |
| I:0001a150:0 | GAME_TEXT_BATTLE_SAVED | 「戰況已被記錄了！」 |
| I:0001a16e:0 | GAME_TEXT_CANCELLED | 「是嗎？那麼就不要了」 |
| I:0001a1cb:0 | GAME_TEXT_BATTLE_LOAD_PROMPT | 「要讀取戰況嗎？」 |
| I:0001a220:0 | GAME_TEXT_PLEASE_WAIT | 「那麼請稍等！」 |
| I:0001a27c:0 | GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT | 「要離開戰場嗎？」 |
| I:0001a2d1:0 | GAME_TEXT_LEAVE_BATTLEFIELD_REPLY | 「那麼請休息吧！」 |
| I:0001a915:0 | GAME_TEXT_POISON_DAMAGE | 「毒性發作，HP減少〈數字〉點！」 |
| I:0001aa9d:0 | GAME_TEXT_BAG_FULL_DISCARD_PROMPT | 「道具滿了，要丟棄嗎？」 |
| I:0001ab4d:0 | GAME_TEXT_ITEM_DISCARDED | 「那麼就放棄〈內嵌頁〉吧！」 |
| I:0001abcc:0 | GAME_TEXT_DROP_GOLD_GOT | 「從敵人身上，得到〈數字〉元！」 |
| I:0001acb7:0 | GAME_TEXT_DROP_ITEM_GOT | 「從敵人身上，得到〈內嵌頁〉！」 |
| I:0001b580:1 | GAME_TEXT_VICTORY_CONDITION_BASE | 不在本單位候選中（object2_00053a81 退回）；0x1B578-0x1B580 章號 × 2 + 0x255、0x1B59D 推入、0x1B59E 推入 [0x53A7D]：勝利條件頁的基底，0x1B5DD 加 1 是敗北條件頁 |
| I:0001e34c:0 | GAME_TEXT_EXP_GAINED | 「得到經驗〈數字〉點！」 |
| I:0001e3c9:0 | GAME_TEXT_SPELL_LEARNED | 「學會了〈內嵌頁〉！」 |
| I:0001e43b:0 | GAME_TEXT_LEVEL_UP | 「等級上升了！！」 |
| I:000207c5:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:0002080d:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000208b4:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000209ba:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00020bda:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00020c54:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00022f17:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00022f8a:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00022fc0:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023011:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023059:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000230c7:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00023150:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002319d:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000231dd:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002326b:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000232e1:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023377:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000233aa:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002351d:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00023558:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002371f:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002375a:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000237b1:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:0002384a:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:0002387b:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000238c0:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023961:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002399c:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00023ad4:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023b0f:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00023b38:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023bb6:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023c23:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023c7e:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023caf:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023d58:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023d93:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023dce:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00023e09:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00023e5f:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00023f9a:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00023fd5:0 | 0xC | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024036:0 | 0xE | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024071:0 | 0xF | 各章 entry（0x53A79）的頁，保留字面 |
| I:000240ac:0 | 0x10 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000240dd:0 | 0xD | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002417a:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024243:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002427e:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000242b9:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000242e5:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00024300:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024531:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024562:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002459f:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000247e2:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024812:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002485b:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:000248a0:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:000248d5:0 | 0xC | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024919:0 | 0xD | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002494f:0 | 0xE | 各章 entry（0x53A79）的頁，保留字面 |
| I:000249a1:0 | 0xF | 各章 entry（0x53A79）的頁，保留字面 |
| I:000249ed:0 | 0x10 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024afd:0 | 0x11 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024c44:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024ca5:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00024e13:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024e5a:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024f76:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00024ff7:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00025032:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00025160:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000251ae:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000251e9:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00025230:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00025263:0 | 0xC | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002535f:0 | 0xD | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002539a:0 | 0xE | 各章 entry（0x53A79）的頁，保留字面 |
| I:000253d5:0 | 0xF | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002543e:0 | 0x10 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00025485:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000254ae:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:000254f3:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00025554:0 | 0xC | 各章 entry（0x53A79）的頁，保留字面 |
| I:000255bd:0 | 0xD | 各章 entry（0x53A79）的頁，保留字面 |
| I:00025626:0 | 0xE | 各章 entry（0x53A79）的頁，保留字面 |
| I:000256cf:0 | 0xF | 各章 entry（0x53A79）的頁，保留字面 |
| I:000257d3:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002580e:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00025919:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00025960:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0002c480:0 | ENDING_TEXT_FAREWELL_NARRATION | entry 31 頁 44，開場的離別旁白 |
| I:0002c850:0 | ENDING_TEXT_NAME_LABEL | 結局文字（entry 31，0x2C435-0x2C437 載入）頁 10「姓名﹕」；0x2C852 推入 [0x53A79] |
| I:0002c8a6:0 | ENDING_TEXT_JOB_LABEL | 結局文字（entry 31）頁 11「職業﹕」；0x2C8A8 推入 [0x53A79] |
| I:0002c8f7:1 | ENDING_TEXT_FINAL_CODA | entry 31 頁 45，最後一張角色卡 tick 到 0xDC 後取代角色結局段落 |
| I:0002cc4a:0 | GAME_TEXT_BATTLE_SAVE_PROMPT | 「要記錄戰況嗎？」 |
| I:0002d0f2:0 | GAME_TEXT_ENTER_BATTLEFIELD_PROMPT | 「要進入戰場嗎？」 |
| I:0002e465:1 | GAME_TEXT_SHOP_BUY_GREETING | 「呃，買東西嗎？」；MOV ESI 後推入 |
| I:0002e46c:1 | GAME_TEXT_SHOP_WELCOME | 「歡迎光臨，需要什麼嗎？」；MOV ESI 後推入 |
| I:0002e566:1 | GAME_TEXT_SHOP_ANYTHING_ELSE | 「還要什麼嗎？」；MOV ESI 後推入 |
| I:0002e56d:1 | GAME_TEXT_SHOP_WELCOME | 「歡迎光臨，需要什麼嗎？」；MOV ESI 後推入 |
| I:0002f969:0 | GAME_TEXT_GIVER_HAS_NOTHING | 「〈內嵌頁〉沒東西了！」 |
| I:0002f9c0:0 | GAME_TEXT_GIVE_WHOSE_ITEM | 「誰的東西呢？」 |
| I:0002faa8:0 | GAME_TEXT_GIVE_TO_WHOM | 「要給誰呢？」 |
| I:0002fd14:0 | GAME_TEXT_ASK_BUSINESS | 「有什麼事嗎？」 |
| I:0002fdda:0 | GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT | 「要離開戰場嗎？」 |
| I:0002fe28:0 | GAME_TEXT_LEAVE_BATTLEFIELD_REPLY | 「那麼請休息吧！」 |
| I:0002fe83:0 | GAME_TEXT_ASK_MORE_BUSINESS | 「還有事嗎？」 |
| I:000301b1:0 | GAME_TEXT_RECORD_SAVED | 「記錄儲存完畢！」 |
| I:000302ef:0 | GAME_TEXT_LOAD_NOT_IN_SHOP | 「本章不能由商店內讀取！」 |
| I:000303f5:0 | GAME_TEXT_RECORD_LOADED | 「記錄讀取完畢！」 |
| I:00030482:0 | GAME_TEXT_SAVE_SLOT_NUMBER | 「〈數字〉）」；數字是 0x30457 存進 0x53AE1 的存檔格編號加 1 |
| I:000304b5:0 | GAME_TEXT_NO_SAVE_RECORD | 「〈無儲存記錄〉」；存檔格的章節位元組為 0xFF 時 |
| I:00030832:0 | GAME_TEXT_ASK_BUSINESS | 「有什麼事嗎？」 |
| I:000308f9:0 | GAME_TEXT_ASK_MORE_BUSINESS | 「還有事嗎？」 |
| I:00030e0a:0 | GAME_TEXT_NO_ONE_TO_REVIVE | 「隊伍中沒有須要復活的！」 |
| I:00030e60:0 | GAME_TEXT_REVIVE_WHOM | 「誰要復活呢？」 |
| I:00030f0c:0 | GAME_TEXT_REVIVE_COST_CONFIRM | 「〈內嵌頁〉復活，要〈數字〉元，好嗎？」 |
| I:00030f5d:0 | GAME_TEXT_NOT_ENOUGH_GOLD | 「錢不夠！」 |
| I:000313d3:0 | GAME_TEXT_NO_ONE_TO_PROMOTE | 「隊伍中沒有可以轉職的！」 |
| I:00031429:0 | GAME_TEXT_PROMOTE_WHOM | 「誰要轉職呢？」 |
| I:000314d0:0 | GAME_TEXT_PROMOTE_CONFIRM | 「〈內嵌頁〉要轉職嗎？」 |
| I:0003166b:0 | GAME_TEXT_JOB_CHANGED | 「職業轉成〈內嵌頁〉！」 |
| I:0003173c:0 | GAME_TEXT_MOVE_INCREASED | 「移動力增加〈數字〉點！」 |
| I:00031d5d:0 | GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM | 「確定要進入戰場嗎？」 |
| I:00031e37:0 | GAME_TEXT_CHAR_MUST_DEPLOY | 「本章〈內嵌頁〉必須出場！」 |
| I:0003237a:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000323c3:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032445:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032480:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:000324bb:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000324f6:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003257e:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000325b9:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000325f4:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003263b:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00032676:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000326bb:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000326f6:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032731:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003276c:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000327a7:0 | 9 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032866:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000328e4:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003294a:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032d5e:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032db3:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032e1c:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032e85:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00032ecb:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032f33:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032f6e:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00032fab:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00032fee:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033042:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003306f:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000330e4:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003312b:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003318f:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033204:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033255:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000332cf:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003330a:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003338d:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000333de:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033464:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033600:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033647:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033759:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033796:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000337c7:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000337f8:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:000338aa:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000338ea:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000339bc:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033a8f:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033aea:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033b2d:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033b63:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00033b8a:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033be9:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033c43:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033c96:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033d75:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033e00:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033e35:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033e78:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033eed:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00033f19:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034240:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:0003429e:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:0003430b:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034373:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000343db:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034411:0 | 7 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034489:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003452d:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034590:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000345d0:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00034627:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:000346c1:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000346f7:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003474d:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003479c:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:000347d2:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034808:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034873:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000348c7:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003491d:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00034981:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034a5d:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034b07:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034b38:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00034c0d:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034c3f:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034ced:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034dc6:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034e21:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00034e76:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034eb2:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034f23:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00034f6d:0 | 0xA | 各章 entry（0x53A79）的頁，保留字面（src/ 現有的 10 或 0xA 寫法不改）；成員 I:0002c850:0 是結局文字的頁，見「個別決定」 |
| I:00034fb5:0 | 0xB | 各章 entry（0x53A79）的頁，保留字面；成員 I:0002c8a6:0 是結局文字的頁，見「個別決定」 |
| I:00035020:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00035058:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003508a:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000350f7:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000351b5:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:0003525a:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000352db:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00035342:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:0003541f:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000354c8:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035567:0 | GAME_TEXT_BAG_FULL | 「道具滿了！」 |
| I:000355dc:0 | GAME_TEXT_CHEST_ITEM_FOUND | 「打開寶箱，發現〈內嵌頁〉！」；第 26 章拾取事件（0x355DC）用同一頁 |
| I:00035721:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035771:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:0003580f:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000359e9:0 | 3 | 各章 entry（0x53A79）的頁，保留字面；0x3491D 經 0x3491F JMP 到 0x34C0F 推入 [0x53A79]，同義 |
| I:00035a1e:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035a69:0 | 4 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035a9e:0 | 6 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035b34:0 | 5 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035b97:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035cdf:0 | 0 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035d1f:0 | 1 | 各章 entry（0x53A79）的頁，保留字面 |
| I:00035dbc:0 | 2 | 各章 entry（0x53A79）的頁，保留字面 |
| I:000360a9:0 | 8 | 各章 entry（0x53A79）的頁，保留字面 |
