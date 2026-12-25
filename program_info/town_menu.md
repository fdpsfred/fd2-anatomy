# 城鎮與章節之間的選單 (town_menu)

打完一章之後、下一章開戰之前的畫面：城鎮、商店、酒店、教會、轉職、復活、出戰編成，以及戰場也會用到的角色狀態畫面與背包。
戰場的操作與選單見 [ui_menu.md](ui_menu.md)，每一章的初始化與結束處理見 [field.md](field.md)。

訊息的文字見 [global_text.md](../assets/text/global_text.md)，本文件以「第 0x… 頁」指它的頁碼；設施的圖片見
[fdother.md](../resource_info/fdother.md#城鎮)，音樂的曲號見 [fdmus.md](../resource_info/fdmus.md#曲目與用途)，讀鍵見 [input.md](input.md)。

## 主要函式

| 位址 | 名稱 | 檔案 | 用途 |
|---|---|---|---|
| 0x2CAD7 | `fd2_chapter_transition_menu` | `src/field/chtrans.c` | 章節之間的進入點、城鎮選單 |
| 0x2D093 | `fd2_enter_town_facility` | `src/field/chtrans.c` | 進入城鎮選單選中的設施 |
| 0x2CF71 | `fd2_render_town_screen` | `src/gfx/rndmenu.c` | 畫城鎮、招牌與主角 |
| 0x2D7BD | `fd2_town_facility_menu_input_loop` | `src/ui_menu/chintro.c` | 設施的四個選項 |
| 0x2E341 | `fd2_run_town_shop_menu` | `src/ui_menu/chintro.c` | 三家商店 |
| 0x2FC85 | `fd2_run_town_tavern_menu` | `src/ui_menu/chintro.c` | 酒店 |
| 0x3072F | `fd2_run_town_church_menu` | `src/ui_menu/chintro.c` | 教會 |
| 0x2E6B8 | `fd2_party_roster_single_select_loop` | `src/ui_menu/chintro.c` | 隊員名單 |
| 0x2E8CF | `fd2_party_roster_class_select_loop` | `src/ui_menu/chintro.c` | 買裝備時的名單，附裝備後的能力值 |
| 0x2E0BD | `fd2_open_shop_dialog_panel` | `src/ui_menu/shop.c` | 開啟道具清單 |
| 0x2DF6B | `fd2_shop_menu_input_loop` | `src/ui_menu/shop.c` | 操作道具清單 |
| 0x2F0B0 | `fd2_run_buy_item_menu` | `src/ui_menu/shop.c` | 買 |
| 0x2F642 | `fd2_run_sell_item_menu` | `src/ui_menu/shop.c` | 賣 |
| 0x2F883 | `fd2_run_equip_member_menu` | `src/ui_menu/shop.c` | 裝備 |
| 0x2F8EA | `fd2_run_give_item_menu` | `src/ui_menu/shop.c` | 給予 |
| 0x31385 | `fd2_run_class_promotion_menu_main` | `src/ui_menu/promote.c` | 轉職 |
| 0x31793 | `fd2_build_promotion_candidates_with_targets` | `src/ui_menu/promote.c` | 找出能轉職的隊員與轉職後的形態 |
| 0x31602 | `fd2_execute_class_promotion_with_dialog` | `src/ui_menu/promote.c` | 轉職後的成長 |
| 0x30DC3 | `fd2_run_revive_menu_main` | `src/ui_menu/promote.c` | 復活 |
| 0x318AD | `fd2_run_recruitment_or_branch_screen` | `src/ui_menu/promote.c` | 出戰編成 |
| 0x2FFA5 | `fd2_run_status_screen_member_menu` | `src/ui_menu/status.c` | 城鎮的「狀態」：選隊員、看狀態 |
| 0x17AED | `fd2_open_char_status_screen` | `src/ui_menu/status.c` | 一個角色的狀態畫面 |
| 0x17FC0 | `fd2_render_full_char_stat_panel` | `src/gfx/rndstat.c` | 畫狀態畫面的數值 |

## 進入與離開

`fd2_chapter_transition_menu` 有兩個呼叫者：

- `main`（0x25E2A）：打完一章，執行完那一章的結束處理之後。這時 `chapter_id` 已經是下一章。
- `fd2_main_menu_dispatcher`（0x260E5）：在標題選單讀取 slot 存檔之後。

它先釋放戰場的資料，再依隊伍名單從 `FDICON.B24` 重新載入地圖小圖，然後以 `data_fd2_chapter_no_town_flag_table`（0x526B9）決定下一章戰前有沒有城鎮
（0x2CBF7–0x2CBFE）。沒有城鎮的是第 23、24、25、28、29、30 章，見 [chapter_no_town_flag.md](../assets/tables/chapter_no_town_flag.md)。

回傳 0 表示進入戰場，`main` 接著執行該章的初始化並播放音樂；回傳 1 表示玩家在酒店選了離開遊戲。

隊伍名單在這段期間代替戰場上的單位：進入設施或編成畫面時，`data_fd2_battle_runtime_char_array_ptr`（0x53A45）指向隊伍名單，離開後設成 0
（0x2D161–0x2D170、0x2D190–0x2D195、0x2D30A、0x2CCCC–0x2CCDB）。所以本文件的函式都以隊伍名單中的位置指定角色。

### 沒有城鎮的章節

1. 清除畫面，詢問「要記錄戰況嗎？」（第 0x19A 頁）。選「是」就開啟 slot 選擇畫面，可以連續存檔，按 Esc 離開，見 [save.md](save.md#slot-存檔)。
2. 開啟[出戰編成畫面](#出戰編成畫面)，直到玩家確認出戰為止（0x2CCCC–0x2CCE7），然後把畫面變黑，進入戰場。

存檔之後，選單圖集已經釋放，指標 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（0x54147）卻沒有清成 0（0x2CCBE–0x2CCC9）。
`fd2_load_dat_resource` 看到傳入的舊指標不是 0 就先釋放它（0x111CB–0x111D0），所以下次載入圖集時，同一個位址會再釋放一次。
那個位址如果還是空的，第二次釋放沒有作用；如果已經配置給別的資料，那份資料會被提前釋放。
原版實測，第 23 章存檔後戰敗、回標題讀取 slot 時，被釋放的是還在使用的章節文字；第 24、25 章存檔後，
下一次載入圖集時被釋放的可能是戰場背景。這兩種資料在下一場戰鬥開始時都會重新載入，中間沒有人讀取，
實測的畫面與流程都正常。

## 城鎮選單

城鎮的外觀取自該章城鎮資料的 `category`（0–2），它決定用哪一張城鎮圖，以及每個設施在圖上的位置
（`data_fd2_chapter_town_facility_x_table` 與 `data_fd2_chapter_town_facility_y_table`，以 `category` × 6 加游標查）。
各章的資料見 [chapter_town_metadata.md](../assets/tables/chapter_town_metadata.md)。

畫面上，主角的地圖小圖站在游標所在的設施，右下角的招牌顯示設施名稱（第 0x1EF–0x1F4 頁）。游標
`data_fd2_ui_town_menu_cursor`（0x5412B）的值是 `enum town_menu_option`：

| 值 | 設施 | 音樂 |
|---|---|---|
| 0 | 酒店 | 0x0D |
| 1 | 武器店 | 0x0E |
| 2 | 出口 | — |
| 3 | 道具店 | 0x0F |
| 4 | 教會 | 0x0B |
| 5 | 神秘商店，招牌是「？？？」 | 0x0E |

進入城鎮時游標在酒店。操作如下：

- 左鍵讓游標加 1，右鍵減 1，在 0–4 之間循環（0x2CE7A–0x2CED2）。
- Enter 或空白鍵進入設施，數字鍵盤的 Enter 與 Insert 也可以。
- 神秘商店只能用隱藏熱鍵選到：游標停在指定的設施時按熱鍵，游標移到 5，再按 Enter 進入（0x2CEDE–0x2CEF7）。
  各章的熱鍵見 [chapter_town_metadata.md](../assets/tables/chapter_town_metadata.md#神秘商店的隱藏熱鍵)。
- G 鍵換一首音樂（0x2CE4D–0x2CE6D），播放的順序見 [fdmus.md](../resource_info/fdmus.md#曲目與用途)。

進入設施時，城鎮圖以該設施為中心分 10 格放大並變暗；離開時反過來，分 11 格縮小並變亮，回到城鎮選單後播放曲號 0x0A。

選「出口」會詢問「要進入戰場嗎？」（第 0x201 頁）。選「是」之後，隊伍（含主角）超過 16 人才開啟[出戰編成畫面](#出戰編成畫面)，
沒有確認出戰就回到城鎮選單；16 人以下全員出戰，直接進入戰場。程式對第 28 章起另有超過 20 人的條件（0x2D14F–0x2D15F），
但這幾章戰前都沒有城鎮，走不到。

## 城鎮設施

五家設施的流程相同：載入圖集、淡入、老闆說招呼語、顯示四個選項，做完一件事再回到選項。四個選項排成一列，
左右鍵循環移動，Enter 或空白鍵確定，Esc 離開設施；數字鍵盤的 Enter 與 Insert 等於 Enter，Delete 等於 Esc。回到選項時游標停在上次選的那一個。

| 設施 | 圖集（FDOTHER.DAT） | 選項 |
|---|---|---|
| 武器店 | 0x0C | 買、賣、裝備、給予 |
| 道具店 | 0x1D | 買、賣、裝備、給予 |
| 神秘商店 | 0x3F | 買、賣、裝備、給予 |
| 酒店 | 0x0D | 狀態、存檔、讀檔、離開遊戲 |
| 教會 | 0x0E | 狀態、給予、復活、轉職 |

- 老闆的頭像編號取自 `data_fd2_ui_town_menu_speaker_portrait_id_table`（0x52659），以城鎮游標查。
- 商店與教會在畫面上顯示隊伍的金錢，酒店沒有。
- 酒店的存檔與讀檔都由玩家選 slot，見 [save.md](save.md#slot-存檔)。
- 酒店的「離開遊戲」詢問「要離開戰場嗎？」（第 0x19F 頁），選「是」就顯示「那麼請休息吧！」（第 0x1A0 頁），結束遊戲（0x2FE4D）。
- 商店的商品取自該章的城鎮資料，由 `fd2_load_chapter_shop_item_ids`（0x2D392）讀出。

### 選隊員的名單

| 名單 | 排列 | 用途 |
|---|---|---|
| `fd2_party_roster_single_select_loop` | 2 欄 3 列，共 6 人 | 買非裝備的道具、賣、裝備、給予、狀態 |
| `fd2_party_roster_class_select_loop` | 單欄 3 人 | 買裝備；列出裝備前後的能力值 |
| `fd2_revive_member_select_loop`（0x30C22） | 單欄 3 人 | 復活；列出費用 |
| `fd2_promote_member_select_loop`（0x311DC） | 單欄 3 人 | 轉職；列出目前與轉職後的職業 |

兩欄的名單用方向鍵移動，單欄的用上下鍵，到頭尾就停住。Enter 或空白鍵確定，Esc 取消。
選中的位置留在 `data_fd2_ui_menu_cursor_idx`（0x53C57）。

名單與道具清單都從畫面下方分 6 格滑入，由呼叫者以 `fd2_close_intro_dialog_with_slide_out`（0x2D31B）滑出並釋放緩衝區，
做法見 [dialog.md](dialog.md#滑入式對話框)。移動游標時只重畫螢幕，沒有更新滑出用的影像，所以滑出時內容會跳回剛開啟的樣子
（0x2DFD4–0x2DFE7、0x2E7EA–0x2E7F5），見 [known_bugs.md](known_bugs.md)。

右下角的向下箭頭在「捲動位置加上一頁的數量，小於清單總數」時才畫（兩欄的清單在 0x2DAF5–0x2DB03）。清單總數
`data_fd2_ui_menu_list_item_count`（0x5413F）只用來決定箭頭；游標能移動的範圍用的是另外的數字，所以總數不對時只有箭頭畫錯。

## 商店

道具的種類與價格取自道具表的 `type` 與 `price`，見 [item_effect.md](../assets/tables/item_effect.md)。`type` 小於 0x20 的是裝備。
道具清單是 2 欄 3 列，一頁 6 件，操作方式與兩欄的隊員名單相同。

### 買

1. 選商品。
2. 找出可以拿的人：裝備只列職業能裝備的隊員，其他道具是全隊。沒有人能裝備就顯示訊息，回到清單。
3. 詢問要不要買，再檢查錢夠不夠。
4. 選一名隊員。他已經有 8 件道具時顯示「帶不動了！」，回到清單。
5. 把道具加進背包。商品是裝備時，詢問是否立刻裝備。
6. 播放交易動畫並扣錢，回到清單。

三種商店的訊息不完全相同，頁碼見 [global_text.md](../assets/text/global_text.md#直接指定頁碼的訊息)。同一次進店中，商品清單會記住上次的游標與捲動位置（0x5414B、0x5414F）。

買裝備的名單列出攻擊力、防禦力、命中率與迴避率在裝備前後的值。`fd2_compute_equipped_stats_with_item_preview`（0x2EFB7）
以基本能力加上這件商品，再加上目前裝備中的另一類道具：`type` 在 0x14 以下算武器，超過的算防具。
`fd2_pick_stat_compare_color`（0x2EF8F）決定數字的顏色：不變是白色、上升是綠色、下降是黃色。

### 賣

選隊員，再從他的背包選道具，確認後得到價格的四分之三，小數捨去（0x2F7BE–0x2F7D6）。每家店都收購任何道具。賣掉之後重算這名隊員的能力值。

### 裝備

選隊員後開啟 `fd2_equip_unequip_inventory_menu`（0x1BFFE），與戰場的「裝備」是同一個畫面。選一件職業能裝備的道具就換上，可以連續更換，
按 Esc 結束。只能換上別的裝備，不能單獨卸下。

### 給予

商店與教會共用。依序選給予者、道具、受贈者，道具移到受贈者的背包，變成沒有裝備，再重算給予者的能力值。

- 受贈者已經有 8 件道具時顯示「帶不動了！」，道具不會移動，也不能像戰場那樣交換。
- 受贈者可以是給予者本人：道具移到自己的最後一格，原本裝備中的會變成沒有裝備。背包 8 格全滿時，給自己也會顯示「帶不動了！」。

### 原版 bug

都只影響顯示，詳見 [known_bugs.md](known_bugs.md)：

- 買與賣的「帶不動了！」「沒東西可賣！」以 `form_id` + 1 查名字（0x2F385、0x2F6A2），隊員已經轉職時名字是空白。給予用的是 `char_id`，沒有這個問題。
- 選好商品後取消、答「否」或錢不夠時，清單總數仍是可以拿的人數（0x2F244），沒有改回商品數，商品清單的向下箭頭因此可能少畫或多畫。
- 給予時選受贈者的名單，清單總數仍是給予者的道具數（0x2FA52），向下箭頭同樣可能少畫或多畫。

## 轉職

教會的「轉職」。誰能轉職、使用哪件道具、轉成什麼職業，見 [class_promotion.md](../assets/tables/class_promotion.md) 與
[jobs.md](../assets/jobs.md#轉職物品)。

選好隊員並確認後，`fd2_run_class_promotion_menu_main` 依序：

1. 使用道具的轉職扣掉那件道具（0x3150F–0x31538），一般轉職不需要道具。
2. 播放曲號 0x10 與[轉職演出](anim.md#轉職演出)，之後恢復教會的 0x0B。
3. 寫入新的 `job_id` 與 `form_id`，重新載入全隊的地圖小圖。
4. 呼叫 `fd2_execute_class_promotion_with_dialog`：
   - 顯示新的職業（第 0x253 頁）。
   - 力量、耐力、速度、HP 上限與 MP 上限依新形態的成長表各成長一次，逐行顯示。算法見 [battle.md](battle.md#升級與屬性成長)。
   - 新形態有移動力加成時，顯示「移動力增加」（第 0x254 頁），等按鍵後加到 `move_range`。
   - 重算能力值，等級設成 1，經驗值歸零，HP 與 MP 補滿。

凱拉斯也會出現在名單中，確認轉職後遊戲會停在轉職動畫，見 [known_bugs.md](known_bugs.md)。

## 教會復活

`fd2_build_dead_chars_list_for_revive`（0x309FF）找出隊伍中陣亡的隊員。費用是等級乘以職業的復活單價，單價以 `job_id` − 1 查
`data_fd2_ui_per_job_revive_cost_table`（0x5266B），數值見 [jobs.md](../assets/jobs.md)。
扣款的程式把 −1 併入位址，寫成以 0x52669 為起點、用 `job_id` 查（0x30EE1），讀到的是同一筆；名單上的費用（0x30B5A）也用同一個算式，所以兩邊一定相同。

確認付款而且錢夠時，扣錢、把 `flags` 整個清成 0、HP 補滿，播放曲號 0x11 與復活動畫。MP 不會補滿。

之後恢復教會的 0x0B 時指定只播一次（0x31002–0x31006），進入教會與轉職之後都是循環播放，所以播完一遍後就沒有音樂，直到換曲為止。
依 asm 判斷是原版 bug，未能以 runtime 確認，見 [known_bugs.md](known_bugs.md)。

## 出戰編成畫面

`fd2_run_recruitment_or_branch_screen` 讓玩家選出戰的隊員，每列 10 人。主角一定出戰，不列在畫面上；另外要選的人數，
第 27 章以前是 15 人，第 28 章起是 19 人（0x318D7–0x318E0）。畫面同時顯示還要選幾人，以及游標所在隊員的能力值。沒有選中的隊員畫成灰色。

- 左右鍵移動一格，在頭尾循環；上下鍵移動一列，不循環。
- Enter 或空白鍵切換選取，並把游標往右移一格。數字鍵盤的 Enter 與 Insert 等於 Enter。
- 選滿人數就自動結束，不能少選。
- Esc 或 Delete 放棄，函式回傳 0。

選滿後依序：

1. 把選中的隊員排到隊伍名單前面，重新載入地圖小圖。
2. 部分章節檢查必須出場的角色。沒有選他就顯示「必須出場！」（第 0x291 頁），函式回傳 0。
3. 部分章節把特定角色移到主角後面的第 1 格。
4. 詢問「確定要進入戰場嗎？」（第 0x292 頁）。選「是」回傳 1，否則回傳 0。

排列與檢查的函式，以及各章的角色，見 [util.md](util.md#出戰編成畫面的工具)。

回傳 0 時，有城鎮的章節回到城鎮選單，沒有城鎮的章節重新開啟這個畫面。隊伍在第 1 步就已經重新排列，之後才放棄也不會復原。

## 角色狀態畫面

酒店與教會的「狀態」先選隊員，再開啟 `fd2_open_char_status_screen`，看完回到名單，按 Esc 結束。戰場上查看單位也用同一個畫面。
在教會看完一人回到名單時，神父的位置會畫成酒店老闆：程式固定重新載入酒店老闆的頭像（0x2FFE9），離開名單才恢復，見 [known_bugs.md](known_bugs.md)。

狀態畫面有三個面板，滑入的方式見 [anim.md](anim.md#面板滑動)：

- 左上是頭像，以 `form_id` 載入。
- 右上是名字、種族、職業與能力值。
- 下方是背包。角色學會任何法術時，按任意鍵換成法術清單，再按一次才關閉；只看有沒有學會，不看 MP 與封咒（0x1C269）。

`fd2_render_full_char_stat_panel` 畫的內容，欄位見 `src/include/common.h` 的 `runtime_char`：

- **等級、經驗值、移動力**：`level`、`exp`、`move_range`，綠色的 2 位數。
- **HP 與 MP**：量條，以及目前值與上限。
- **攻擊力、防禦力、命中率、迴避率**：平常是綠色，受到對應的強化時是黃色；命中率與迴避率都看速度強化。
- **速度**：基本值 `base_dx`，一定是綠色。
- **標誌與圖示**：敵人與其他陣營的標誌不同；中毒、麻痺、封咒時各顯示一個圖示。

## 背包模型與共用道具原語

每個角色的背包是 `runtime_char` +0x0A 起的 8 格，每格 2 bytes：

| offset | 內容 |
|---|---|
| +0 | 旗標：0x80 是空格，0x40 是裝備中，0 是有道具而沒有裝備 |
| +1 | 道具編號 |

背包永遠緊密排列：有道具的格都在前面，空格都在後面。出場紀錄與角色基本表的初始道具沒有中間空格，加入道具放在第一個空格，
移除道具會把後面的格往前補，存讀檔與進出戰場都是整筆複製。因此選單上的第幾個道具就是第幾格，選單、賣出、給予、AI 評分與尋找道具都直接這樣使用，
不另外檢查空格。

下列函式都在 `src/ui_menu/status.c`，由城鎮與戰場共用：

| 位址 | 名稱 | 作用 |
|---|---|---|
| 0x1B8A6 | `fd2_count_occupied_inventory_slots` | 道具數 |
| 0x1BB8C | `fd2_add_item_to_inventory` | 以沒有裝備的狀態放進第一個空格，回傳 1；已滿回傳 −1 |
| 0x1B8E7 | `fd2_remove_inventory_slot_at` | 移除一格，後面往前補 |
| 0x1C142 | `fd2_equip_item_in_slot` | 裝備一格，並卸下同一類的裝備 |
| 0x1C1C3 | `fd2_check_job_can_equip_item` | 職業能不能裝備，規則見 [job_allowed_items.md](../assets/tables/job_allowed_items.md) |
| 0x1BFFE | `fd2_equip_unequip_inventory_menu` | 裝備的畫面 |
| 0x1B932 | `fd2_inventory_selection_modal_dispatch` | 從背包選一件道具 |
| 0x1B9DE | `fd2_inventory_grid_input_step` | 上面兩個畫面共用的一次按鍵處理 |
| 0x31860 | `fd2_find_inventory_slot_with_item` | 找出指定道具在第幾格，沒有就回傳 −1 |
| 0x1C220 | `fd2_give_item_to_first_player_char` | 給第一個還有空格的我方單位，第 2 與第 21 章結束時使用；全部都滿時道具直接消失 |

- 裝備分成兩類，每類最多裝備一件：道具編號小於 0x80 的是武器，0x80 以上的是防具（0x1C18A–0x1C1B0）。這裡不看 `type`，
  所以編號 0x7B、0x7C、0x7F 的三件防具會算成武器。
- 加入、移除與裝備都不重算能力值，由呼叫者自己呼叫 `fd2_recalculate_combat_stats`（0x1B750）。

## 全域變數

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53C57 | `data_fd2_ui_menu_cursor_idx` | 目前選單或清單的游標，選擇的結果也留在這裡 |
| 0x5412F | `data_fd2_ui_menu_scroll_offset` | 清單的捲動位置 |
| 0x5413F | `data_fd2_ui_menu_list_item_count` | 清單總數，決定向下箭頭 |
| 0x54143 | `data_fd2_ui_menu_candidate_array_ptr` | 單欄名單的隊員清單，指向選單函式堆疊上的陣列 |
| 0x5414B | `data_fd2_ui_menu_saved_cursor_idx` | 買的商品清單上次的游標 |
| 0x5414F | `data_fd2_ui_menu_saved_scroll_offset` | 買的商品清單上次的捲動位置 |
| 0x54147 | `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` | 設施的圖集，離開設施時釋放並清成 0 |
| 0x54133 | `data_fd2_ui_town_menu_anim_step` | 城鎮與設施選單的動畫步，0–3 循環 |
| 0x54137 | `data_fd2_chapter_town_active_metadata_entry_ptr` | 目前這一章的城鎮資料 |
| 0x5413B | `data_fd2_ui_town_menu_sign_panel_buf_ptr` | 城鎮招牌的底圖 |

滑動用的三塊緩衝區見 [dialog.md](dialog.md#滑入式對話框)。
