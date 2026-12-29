# 第 27 章 — 命運的交會點

索爾一行抵達古代人的遺跡，尋找通往黃金城的轉送站。機甲兵接連衝擊悠妮，想把她恢復成牠們的控制中樞，反而讓她找回了失去的記憶。
打倒守軍後，有天空之鑰的隊伍一起前往黃金城，劇情接到第 28 章；沒有的話，悠妮獨自離去，遊戲在這裡結束。

## 加入角色

沒有。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 79 筆，共 80 筆，全部是敵人，也都有機會出場。各出場群組的時機：

- 群組 0：載入戰場時，共 47 名。
- 群組 1、2：第一次有單位走到 y = 39 那一列之後，下一回合敵方行動前，由事件 0x3F 放置，各 6 名。
- 群組 3、4、5：打倒第二個機甲隊長時，由事件 0x40 放置，各 7 名。

表中的 AI 類別 0 會主動找對手攻擊；2 移動後打得到對手才出擊，否則留在原地；3 打不到對手時走向指定的角色，這裡是機甲隊長。
「+ 0x80」表示同伴優先用恢復道具照顧他。見 [battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md)。

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0～7、45～46 | 光束砲座 (0x71) | 15 | 10 | 2 |
| 0 | 8～10 | 機甲隊長 (0x74) | 32 | 3 | 2 + 0x80 |
| 0 | 11～12 | 機甲守衛 (0x73) | 23 | 2 | 3 |
| 0 | 13～14 | 機甲守衛 (0x73) | 23 | 2 | 2 |
| 0 | 15～18、30～33 | 機甲射手 (0x72) | 23 | 8 | 2 |
| 0 | 19～22、34～38 | 機甲突擊兵 (0x70) | 23 | 9 | 2 |
| 0 | 23～29、39～44 | 機甲兵 (0x6F) | 23 | 13 | 2 |
| 1 | 47～48 | 機甲射手 (0x72) | 23 | 2 | 0 |
| 1 | 49～50 | 機甲突擊兵 (0x70) | 23 | 2 | 0 |
| 1 | 51～52 | 機甲兵 (0x6F) | 23 | 2 | 0 |
| 2 | 53～54 | 機甲射手 (0x72) | 23 | 2 | 0 |
| 2 | 55～56 | 機甲突擊兵 (0x70) | 23 | 2 | 0 |
| 2 | 57～58 | 機甲兵 (0x6F) | 23 | 2 | 0 |
| 3 | 59～65 | 機甲突擊兵 (0x70) | 23 | 7 | 0 |
| 4 | 66～67 | 機甲射手 (0x72) | 23 | 2 | 0 |
| 4 | 68～72 | 機甲兵 (0x6F) | 23 | 5 | 0 |
| 5 | 73～74 | 機甲射手 (0x72) | 23 | 2 | 0 |
| 5 | 75～79 | 機甲兵 (0x6F) | 23 | 5 | 0 |

戰場上的單位編號：0～0xF 是出戰的隊員，0 是索爾，1 是悠妮；0x10～0x3E 是群組 0，其中 0x18～0x1A 是三個機甲隊長。
援軍依出場的先後從 0x3F 往後編號。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (14,47) | 寶箱 | 力量藥水 (0xC6) |
| 1 | (15,47) | 寶箱 | 耐力藥水 (0xC7) |
| 2 | (16,47) | 寶箱 | 風精之羽 (0x60) |
| 3 | (14,48) | 寶箱 | 速度藥水 (0xC8) |
| 4 | (15,48) | 寶箱 | 生命之實 (0x5E) |
| 5 | (16,48) | 寶箱 | 魔力水晶 (0x5F) |

六個寶箱排在一起，就在起點上方。群組 3 的援軍也出現在這裡，其中五名的出場位置正好在寶箱上。

敵人身上沒有道具或金錢可以拿。三個機甲隊長（紀錄 8～10）被打倒時觸發事件 0x40。

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 25 筆）：

- **武器店**：龍神劍 (0x0A)、巨神戟 (0x1F)、大地之鎚 (0x2A)、火神弓 (0x68)、龍之杖 (0x3C)、鬥神指環 (0x69)、雷神服 (0x8F)、惡魔鱗甲 (0x9A)、大地鎧甲 (0xA2)、天之袍 (0xAB)、武神護甲 (0xB1)
- **道具店**：神聖之水 (0xC3)、水晶粒 (0xCF)
- **神秘商店**（游標停在酒店時按 Ctrl+F6）：神聖之水 (0xC3)、水晶粒 (0xCF)

這是最後一個城鎮，第 28～30 章戰前都沒有，見 [chapter_no_town_flag.md](../assets/tables/chapter_no_town_flag.md)。

## 特殊機制

- **勝敗條件**：敵人全滅就過關；索爾或悠妮（單位 1）陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
- **打倒三個機甲隊長就能過關**：第三個隊長倒下時，其餘敵人全部跟著倒下，不必逐一消滅。
- **悠妮必須出場**：沒有選她就不能出戰（0x31C79），選了會排在單位 1，見 [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **天空之鑰決定結局**：鑰匙要在出戰的 16 名隊員身上（0x24B29），放在沒有出戰的人身上算沒有。開場與結尾各檢查一次，決定劇情的是結尾那一次。
  鑰匙的來源見 [items.md](../assets/items.md#天空之鑰)。
- **過關後全隊復原**：接到第 28 章時，隊伍名單中的每個人都恢復全部 HP 與 MP，陣亡的隊員也會復活（0x250A9～0x250B9），不論有沒有出戰。
- **機甲守衛會替同伴修理**：四名機甲守衛各帶六個修理套件 (0x66)，可以選 4 步內的一格，替那一格 2 步內的所有同伴各恢復 450～499 HP。
  範圍內有一名同伴的 HP 剩三分之一以下、有機甲隊長剩一半以下，或有兩名以上剩一半以下時，牠們就可能使用。
- **光束砲座**：不能移動，也不做一般攻擊，只會沿直線發射光束炮，射程 15 格。
- **北邊的中央平台走不上去**：平台四周是地形類別 1，只有會飛的隊員與龍劍士能通過，見 [movement_cost.md](../assets/tables/movement_cost.md)；
  也可以用傳送把人送上去。在那一帶結束行動會觸發事件 0x54。
- **原版 bug**：機甲隊長死於中毒時不計入打倒的數目，少算一個，其餘敵人就不會跟著倒下，要全部消滅才能過關，見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：逐一操作隊員時，當回合最後一個能行動的隊員走過 y = 39 或在平台一帶結束行動，事件會遺失；用「行軍」走過 y = 39 則不會。見
  [known_bugs.md](../program_info/known_bugs.md#17-當回合最後一個單位踩到的事件會遺失)。
- **原版 bug**：光束砲座不會優先攻擊打得倒的隊員，見 [known_bugs.md](../program_info/known_bugs.md#28-光束砲座不會優先攻擊打得倒的目標)；
  發射的特寫動畫會少播前幾格，見 [known_bugs.md](../program_info/known_bugs.md#44-光束砲座的發射動畫少了前幾格)。
- **原版 bug**：機甲隊長的 DP 是 596，機甲守衛 548，機甲兵 518，光束砲座也有 480。AP 不夠的鐵諾對牠們施放熾炎刀，反而會替牠們補血，見
  [known_bugs.md](../program_info/known_bugs.md#10-劍技替敵人補血)。
- **原版 bug**：沒有天空之鑰的結局中，索爾最後一段話往上捲動時，第一行左端會留下一條直線，見
  [known_bugs.md](../program_info/known_bugs.md#49-對話捲動後留下殘影)。
- **原版 bug**：沒有天空之鑰的結局逐一介紹隊員時，按任意鍵會跳過其餘隊員，直接介紹悠妮，見
  [known_bugs.md](../program_info/known_bugs.md#45-結局按鍵會跳過隊員或重播最後一位)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_27_init` @ 0x33AF1 | 428 bytes |
| 結尾 | `fd2_chapter_27_end` @ 0x250CC | 920 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式最後在 0x33C98 跳進第 5 章的開場函式（0x3312D），結尾函式接到第 28 章的那條路最後在 0x25343 跳到
別的函式的結尾（0x1B5EA）返回；共用的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。16 名隊員一開始都疊在 (15,56)。
2. `fd2_pan_cursor_and_window(9, 0x31)` 把視窗左上角移到 (9,49)。
3. `fd2_cutscene_event_trigger(0x4C)`：單位 0～0xE 從 (15,56) 走 1～4 格散開，索爾到 (14,54)，悠妮到 (16,54)；單位 0xF 留在原地。
4. 顯示第 0 頁：索爾與亞雷斯發現遺跡中有大批敵人。
5. 有天空之鑰時，多顯示第 3 頁：希爾法說中央的平台似乎就是傳送的地點，要看天空之鑰能不能發生作用。
6. 顯示第 4 頁：兩名機甲突擊兵（單位 0x24、0x25）確認目標，準備動手。鏡頭會移到牠們身上，所以接著再把視窗移回 (9,49)。
7. `fd2_cast_screen_wide_spell_with_fade` 播放一道逐漸變寬的光柱，最後畫面變白再恢復，然後顯示第 5 頁：悠妮慘叫。
   推論：三次光柱都以悠妮所在的 (16,54) 為中心。程式給的是相對於游標的位置，依對話移動游標與鏡頭的規則推算，三次都落在她身上。
8. 第二次光柱，`fd2_cutscene_event_trigger(0x51)`：索爾轉向右邊的悠妮，停住 15 個 tick。顯示第 6 頁：機甲突擊兵宣告已經連接悠妮的記憶庫。
9. 第三次光柱，顯示第 7 頁：機甲突擊兵命令悠妮繼續任務，她卻表現出敵意，要大家發動攻擊。
10. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. 把單位 0～0xF 的旗標清成 0，所以戰鬥中陣亡的隊員也會出現在畫面上。
2. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0xF 排到中央平台上，全部面向上方，視窗左上角移到 (9,8)，再恢復亮度。
   悠妮在 (15,11)，索爾在 (15,13)。x 與 y 取自 `data_fd2_chapter_ch27_end_scene_char_pos_x_table` @ 0x52306 與
   `data_fd2_chapter_ch27_end_scene_char_pos_y_table` @ 0x52316，各 16 bytes。
3. 顯示第 8 頁：悠妮認出轉送站。`fd2_cutscene_event_trigger(0x52)`：悠妮轉身向下，面對眾人，停住 8 個 tick。
4. `fd2_any_char_has_item(0x64)` 檢查天空之鑰，分成兩條路。

有天空之鑰：

1. 顯示第 9 頁：悠妮說出真相，眾人決定一起前往黃金城。
2. `fd2_cutscene_event_trigger(0x53)`：索爾往上走 1 格到 (15,12)，停住 4 個 tick。顯示第 10 頁：他交出天空之鑰。
3. 視窗移回 (9,8)，`fd2_cutscene_event_trigger(0x54)`：悠妮往上走 2 格到 (15,9)。這段腳本後面還有一組沒有執行的停頓，見
   [cut_content](../cut_content/story.md#c083-第-27-章結尾悠妮走上前之後沒有執行的停頓)。
4. 顯示第 11 頁：悠妮啟動轉送程序。
5. `fd2_palette_overbright_settle_step_loop` 讓畫面閃白，再逐級恢復原來的顏色，共六次，前四次越來越快：每一級依序等 5、4、3、2、2、2 毫秒。
   第一次之後顯示第 12 頁（索爾的叫聲）；第二到第五次之後分別再等 500、250、100、50 毫秒。
6. `fd2_cast_screen_wide_spell_with_fade` 在 (15,11) 升起一道更寬的光柱，最後畫面變白，等 500 毫秒。
7. 把整個螢幕填成色盤第 0xFF 格的白色，`fd2_play_palette_fade_to_black` 讓畫面漸漸變黑，再把螢幕清成第 0 格。
8. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單，`data_fd2_chapter_current_chapter_id` 加 1，進入第 28 章，
   最後 `fd2_restore_all_chars_full_hp_mp` 讓全隊復原。

沒有天空之鑰：

1. 顯示第 13 頁：悠妮向索爾告別，說沒有天空之鑰，只有她能前往黃金城。
2. `fd2_cutscene_event_trigger(0x54)`：悠妮往上走 2 格到 (15,9)。顯示第 14 頁：她啟動傳送，索爾想阻止。
3. `fd2_cutscene_event_trigger(0x52)`：悠妮轉身向下。顯示第 15 頁：她與約拿、索爾道別，要獨自帶走黃金城。
4. `fd2_animate_status_effect_overlay_flicker` 讓悠妮的身影閃爍 5 次，`fd2_animate_warp_teleport_char` 再播放傳送的動畫，把她移到地圖外 (255,255)。
5. 顯示第 16 頁：索爾呼喊悠妮。
6. `fd2_restore_all_chars_full_hp_mp` 讓全隊復原，`fd2_play_game_ending_cinematic` 播放結局。結局的內容見
   [endgame_text.md](../assets/text/endgame_text.md#entry-31結局)。
7. 結局播完後停在無窮迴圈（0x25462），只能重新啟動遊戲。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 27 筆，共 24 頁，每一頁都有機會顯示。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0 | 開場函式 | 0x33B2D |
| 1 | 打倒第二個機甲隊長，事件 0x40 | 0x35918 |
| 2 | 打倒第三個機甲隊長，事件 0x40 | 0x35979 |
| 3 | 開場函式，有天空之鑰 | 0x33B63 |
| 4、5、6、7 | 開場函式 | 0x33B8A、0x33BE9、0x33C43、0x33C96 |
| 8 | 結尾函式 | 0x25160 |
| 9、10、11、12 | 結尾函式，有天空之鑰 | 0x251AE、0x251E9、0x25230、0x25263 |
| 13、14、15、16 | 結尾函式，沒有天空之鑰 | 0x2535F、0x2539A、0x253D5、0x2543E |
| 17～23 | 結局 `fd2_play_game_ending_cinematic`，沒有天空之鑰 | 見下表 |

第 17～23 頁的資料中沒有說話者，頭像由程式指定，與角色有沒有轉職無關：

| 頁 | 說話者（頭像） | 位址 |
|---|---|---|
| 17 | 亞雷斯 (0x04) | 0x2BE4D |
| 18 | 約拿 (0x15) | 0x2BF25 |
| 19 | 希爾法 (0x18) | 0x2BF31 |
| 20 | 聖寇拉斯 (0x1A) | 0x2BF3D |
| 21 | 索爾 (0x20) | 0x2C089 |
| 22 | 亞雷斯 (0x24) | 0x2C095 |
| 23 | 索爾 (0x20) | 0x2C0A1 |

## 事件

戰場設定是 FDFIELD.DAT 第 79 筆，有兩個踩格事件、一個由踩格事件排定的回合事件與一個擊倒單位的事件，沒有調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x3E | 單位走過 y = 39 那一列的任何一格 | `fd2_chapter_event_handler_3e__ch27_arm_turn_event` @ 0x35898 | 第一次觸發時，把事件 0x3F 排在下一回合；之後再走過沒有作用 |
| 0x3F | 事件 0x3E 觸發的下一回合，敵方行動前 | `fd2_chapter_event_handler_3f__ch27_spawn_cutscene` @ 0x358C7 | 視窗移到 (3,27) 放置群組 1，再移到 (15,27) 放置群組 2，各閃白一次。沒有對話。這些援軍當回合就會行動 |
| 0x40 | 機甲隊長（紀錄 8～10）被打倒 | `fd2_chapter_event_handler_40__ch27_mech_captain_defeat` @ 0x358EA | 計算打倒的數目。第一個：沒有反應。第二個：顯示第 1 頁，視窗依序移到 (9,44)、(0,9)、(17,9)，放置群組 3、4、5。第三個：顯示第 2 頁，再由 `fd2_kill_runtime_chars_from_index_to_end(0x10)` 讓所有敵人倒下 |
| 0x54 | 單位在中央平台一帶結束行動：x 從 10 到 20、y 從 7 到 18，(14,18) 與 (16,18) 除外。只是經過，或用「行軍」走到都不算 | `fd2_chapter_event_handler_54__ch27_ai_ctrl` @ 0x360C0 | 把場上所有敵人的 AI 類別改成 0，全部主動進攻。每次都會執行 |

- 事件 0x3E 不檢查陣營，敵人走過那一列也算。整列 31 格都算，所以往北走一定會經過。
- 回合事件表的第二項是事件 0x41，它屬於第 28 章，在這一章沒有函式替它寫入回合，見
  [field.md](../program_info/field.md#執行中排定的回合事件)。

## 對話

### Page 0

```text
[索爾]
『這裡就是遺跡了嗎？果然是
[LINE_ADVANCE]
　個很詭異的地方！』
[LINE_ADVANCE]
[亞雷斯]
『此地不僅詭異，還有大批敵
[LINE_ADVANCE]
　人呢！準備迎敵吧！』
[END]
```

### Page 1

```text
[機甲隊長]
『嗶！緊集狀況，請求支援！
[LINE_ADVANCE]
　』
[END]
```

### Page 2

```text
[機甲隊長]
『‥警告，任務中止‥ASR-07
[LINE_ADVANCE]
　出現異常現象，原因無法解
[LINE_ADVANCE]
　析‥‥』
[END]
```

### Page 3

```text
[希爾法]
『中央的平台似乎就是傳送的
[LINE_ADVANCE]
　地點，就看「天空之鑰」能
[LINE_ADVANCE]
　否發生作用了！』
[END]
```

### Page 4

```text
[機甲突擊兵]
『嗶！敵人及目標出現，準備
[LINE_ADVANCE]
　進行第6號戰鬥指令。』
[LINE_ADVANCE]
[機甲突擊兵]
『命令確認。目標位置標定，
[LINE_ADVANCE]
　系統作用功率全開。2秒後
[LINE_ADVANCE]
　動作開始。』
[END]
```

### Page 5

```text
[悠妮]
『呀------』
[END]
```

### Page 6

```text
[索爾]
『悠妮！可惡‥竟敢對她下手
[LINE_ADVANCE]
　！我饒不了你們！』
[LINE_ADVANCE]
[機甲突擊兵]
『制御及管理中樞ASR-07，完
[LINE_ADVANCE]
　成記憶庫連接。進行控制程
[LINE_ADVANCE]
　式更新及損壞資料排除。』
[LINE_ADVANCE]
[悠妮]
『啊！我的頭！‥我的頭好像
[LINE_ADVANCE]
　要炸開來了‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮！』
[END]
```

### Page 7

```text
[機甲突擊兵]
『故障排除完成，初步檢查對
[LINE_ADVANCE]
　應﹕各系統完好無損。ASR-
[LINE_ADVANCE]
　07，繼續執行你的任務。完
[LINE_ADVANCE]
　畢。』
[LINE_ADVANCE]
[悠妮]
『我‥我‥為什麼‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮！悠妮！妳還好吧！‥
[LINE_ADVANCE]
　‥咦，妳‥妳為什麼哭了？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[悠妮]
『索爾，別管我，‥不管怎樣
[LINE_ADVANCE]
　，先打倒這些傢伙，別的以
[LINE_ADVANCE]
　後再說‥‥』
[LINE_ADVANCE]
[機甲突擊兵]
『ASR-07，你有敵對反應！你
[LINE_ADVANCE]
　是我們的中樞之一，不該對
[LINE_ADVANCE]
　我們有敵對意志！』
[LINE_ADVANCE]
[機甲突擊兵]
『緊急狀況，ASR-07出現預期
[LINE_ADVANCE]
　外現象，快通知最高控制中
[LINE_ADVANCE]
　樞‥‥』
[LINE_ADVANCE]
[悠妮]
『敵人就在眼前了，趕快發動
[LINE_ADVANCE]
　攻擊啊！』
[LINE_ADVANCE]
[索爾]
『對啊！我在發什麼呆，大家
[LINE_ADVANCE]
　上！』
[LINE_ADVANCE]
[亞雷斯]
『一切的謎底就在眼前了！』
[END]
```

### Page 8

```text
[悠妮]
『就是這個了，轉送站‥好久
[LINE_ADVANCE]
　沒看到這種東西了‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮？妳還好吧？』
[END]
```

### Page 9

```text
[悠妮]
『索爾，所有過去的事，我都
[LINE_ADVANCE]
　想起來了。請原諒我騙了你
[LINE_ADVANCE]
　，可是那時我真的不知道‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[索爾]
『悠妮，不管是為了什麼事，
[LINE_ADVANCE]
　我都不會怪妳。我只是想送
[LINE_ADVANCE]
　妳回家‥就這樣而已，相信
[PAGE_BREAK]
　我吧！』
[LINE_ADVANCE]
[悠妮]
『好，那麼‥我的家就在這上
[LINE_ADVANCE]
　面，你願意‥送我回家嗎？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『當然！這不是我們的約定嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[希爾法]
『索爾，你要小心！這女孩變
[LINE_ADVANCE]
　得很奇怪，說不定她原本是
[LINE_ADVANCE]
　敵方的人‥‥』
[LINE_ADVANCE]
[悠妮]
『約拿先生，希爾法大師，你
[LINE_ADVANCE]
　們所謂的敵人就在這轉送站
[LINE_ADVANCE]
　之後，被你們稱為「黃金城
[PAGE_BREAK]
　」的第一空中要塞上‥‥如
[LINE_ADVANCE]
　果你們想打倒他，就跟著我
[LINE_ADVANCE]
　來，不然的話，就我和索爾
[PAGE_BREAK]
　上去也可以‥‥你們意下如
[LINE_ADVANCE]
　何呢？』
[LINE_ADVANCE]
[約拿]
『‥‥悠妮小姐，妳的記憶全
[LINE_ADVANCE]
　部甦醒了嗎？』
[LINE_ADVANCE]
[悠妮]
『是的。我在受到剛才那個機
[LINE_ADVANCE]
　兵的傳導衝擊之後，受損的
[LINE_ADVANCE]
　記憶部份強制還原了，它們
[PAGE_BREAK]
　認為我會回到它們那一方，
[LINE_ADVANCE]
　可惜的是，我這段日子以來
[LINE_ADVANCE]
　的記憶並沒有因此消失‥‥
[PAGE_BREAK]
　我已經不是以前的我了。』
[LINE_ADVANCE]
[約拿]
『為什麼？‥我知道妳並不是
[LINE_ADVANCE]
　這個世界的人，但為何妳會
[LINE_ADVANCE]
　為了我們‥‥』
[LINE_ADVANCE]
[悠妮]
『‥自私一點來說，我並不是
[LINE_ADVANCE]
　為了你們，我是為了一個一
[LINE_ADVANCE]
　直保護我、照顧我的人‥‥
[PAGE_BREAK]
　像我這樣的人是很悲哀的，
[LINE_ADVANCE]
　我們擁有人的一切，卻不能
[LINE_ADVANCE]
　做任何平凡人所能做的事情
[PAGE_BREAK]
　，所以，我很珍惜這次的經
[LINE_ADVANCE]
　歷‥‥我不容許那個無視這
[LINE_ADVANCE]
　一切的傢伙傷害他和他所愛
[PAGE_BREAK]
　的這個世界。』
[LINE_ADVANCE]
[約拿]
『‥我明白了。悠妮小姐，我
[LINE_ADVANCE]
　很高興妳自始至終都會是我
[LINE_ADVANCE]
　們的伙伴‥要對付那個傢伙
[PAGE_BREAK]
　，光妳和索爾是不行的，就
[LINE_ADVANCE]
　讓我們大家一起來吧！』
[LINE_ADVANCE]
[悠妮]
『約拿先生，謝謝你‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮，你們在說些什麼啊！
[LINE_ADVANCE]
　我怎麼聽不太懂‥』
[LINE_ADVANCE]
[悠妮]
『‥索爾，等到上了黃金之城
[LINE_ADVANCE]
　，我會讓你知道所有你想知
[LINE_ADVANCE]
　道的，在此之前就不要再問
[PAGE_BREAK]
　起這些事情了‥答應我好嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[索爾]
『當‥當然！我也只是隨口問
[LINE_ADVANCE]
　問而已，就當我沒說好啦！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[約拿]
『好啦！大家可以整裝待發了
[LINE_ADVANCE]
　，準備迎向最後的敵人！悠
[LINE_ADVANCE]
　妮小姐，請妳啟動轉送裝置
[PAGE_BREAK]
　吧！』
[LINE_ADVANCE]
[悠妮]
『好的，請大家在這平台上站
[LINE_ADVANCE]
　好，索爾，請把「天空之鑰
[LINE_ADVANCE]
　」給我。』
[END]
```

### Page 10

```text
[索爾]
『是這個吧！』
[LINE_ADVANCE]
[悠妮]
『謝謝。大家站好了‥』
[END]
```

### Page 11

```text
[悠妮]
『‥01327--344621073。識別
[LINE_ADVANCE]
　碼辨識完成‥第一空中要塞
[LINE_ADVANCE]
　，請解除出入區防護障壁，
[PAGE_BREAK]
　預定五秒後啟動轉送程序。
[LINE_ADVANCE]
　』
[END]
```

### Page 12

```text
[索爾]
『唔哇啊啊啊！‥‥』
[END]
```

### Page 13

```text
[悠妮]
『索爾，所有過去的事，我都
[LINE_ADVANCE]
　想起來了。請原諒我騙了你
[LINE_ADVANCE]
　，可是那時我真的不知道‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[索爾]
『悠妮，不管是為了什麼事，
[LINE_ADVANCE]
　我都不會怪妳，我只是想送
[LINE_ADVANCE]
　妳回家‥相信我吧！』
[LINE_ADVANCE]
[悠妮]
『‥索爾，謝謝你‥一路從羅
[LINE_ADVANCE]
　特帝亞到這裡，你一直都那
[LINE_ADVANCE]
　麼照顧我、保護我‥‥』
[LINE_ADVANCE]
[索爾]
『這是我該做的，你知道‥我
[LINE_ADVANCE]
　一直對妳‥對妳‥‥』
[LINE_ADVANCE]
[悠妮]
『我明白。索爾，但現在是我
[LINE_ADVANCE]
　們分離的時刻了，如果我現
[LINE_ADVANCE]
　在不走，就會太遲了‥‥』
[LINE_ADVANCE]
[索爾]
『為什麼？不是約好要我送你
[LINE_ADVANCE]
　回家的嗎？』
[LINE_ADVANCE]
[悠妮]
『沒有天空之鑰，只有我能直
[LINE_ADVANCE]
　接從此地前往黃金城。索爾
[LINE_ADVANCE]
　，請忘了我吧，我並不是一
[PAGE_BREAK]
　般的人類，既不能也沒有資
[LINE_ADVANCE]
　格接受你的感情，這是命運
[LINE_ADVANCE]
　的安排吧‥‥』
[END]
```

### Page 14

```text
[悠妮]
『系統權限強制插入，A1型分
[LINE_ADVANCE]
　解傳送啟動待命，座標1-1-
[LINE_ADVANCE]
　72‥』
[LINE_ADVANCE]
[索爾]
『悠妮！不要做傻事！』
[END]
```

### Page 15

```text
[悠妮]
『索爾，不要過來！為了你，
[LINE_ADVANCE]
　也為了這個世界‥‥讓我為
[LINE_ADVANCE]
　你做這最後的一件事吧！』
[LINE_ADVANCE]
[約拿]
『悠妮小姐！有關這一切事件
[LINE_ADVANCE]
　的來龍去脈，我們還需要向
[LINE_ADVANCE]
　妳請教‥‥』
[LINE_ADVANCE]
[悠妮]
『沒有必要了，我會帶走這代
[LINE_ADVANCE]
　表災厄的黃金之城，就像很
[LINE_ADVANCE]
　久很久以前一般，讓它沈睡
[PAGE_BREAK]
　在一個誰也找不到的地方‥
[LINE_ADVANCE]
　時間的洪流會把它的痕跡從
[LINE_ADVANCE]
　人們的記憶中抹去，我想，
[PAGE_BREAK]
　這會是最好的結果吧‥‥』
[LINE_ADVANCE]
[約拿]
『這樣嗎？‥也許妳的決定是
[LINE_ADVANCE]
　對的，但沒有其他方法了嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[悠妮]
『沒有，我必須自己去面對最
[LINE_ADVANCE]
　後的一戰‥各位，再見了，
[LINE_ADVANCE]
　和大家這段日子的相處，讓
[PAGE_BREAK]
　我永難忘懷‥』
[LINE_ADVANCE]
[索爾]
『悠妮！不要！不要走！讓我
[LINE_ADVANCE]
　幫妳‥‥』
[LINE_ADVANCE]
[悠妮]
『索爾，永別了，我永遠永遠
[LINE_ADVANCE]
　也不會忘記你的，希望你以
[LINE_ADVANCE]
　後幸福快樂‥‥』
[END]
```

### Page 16

```text
[索爾]
『悠妮！悠妮！‥‥』
[END]
```

### Page 17

```text
『看！是‥是黃金城！』
[END]
```

### Page 18

```text
『啊！又‥又消失了！』
[END]
```

### Page 19

```text
『這次‥是永遠的消失了吧！
[LINE_ADVANCE]
　』
[END]
```

### Page 20

```text
『是的！就像她所承諾的，到
[LINE_ADVANCE]
　一個沒有人找得到的地方去
[LINE_ADVANCE]
　了‥』
[END]
```

### Page 21

```text
『黃金城傳說‥看來永遠都會
[LINE_ADVANCE]
　是個解不開的謎了‥‥』
[END]
```

### Page 22

```text
『索爾‥‥』
[END]
```

### Page 23

```text
『‥再見了，悠妮！雖然妳的
[LINE_ADVANCE]
　離去只留下了更多的謎題，
[LINE_ADVANCE]
　但在未來的歲月中，我仍會
[LINE_ADVANCE]
　永遠記得妳‥和這段非凡的
[LINE_ADVANCE]
　冒險‥‥』
[END]
```
