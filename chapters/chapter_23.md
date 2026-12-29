# 第 23 章 — 向天空之旅

傳送魔法受到干擾，索爾一行落在大陸西北方沙漠綠洲中的廢墟，遇見正在考古的武聖卡里斯與將軍羅德曼。卡里斯教過索爾與亞雷斯武術，羅德曼則是約拿的老友。
守護遺跡的古代機兵把所有人當成入侵者，眾人合力擊敗牠們。戰後希爾法以傳送法杖啟動飛行岩，一行人飛向不知名的目的地。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 卡里斯 (0x16) | 開戰時就在場上，由玩家操作；結尾加入隊伍（0x247F4） | 出戰的 16 名隊員中有人帶著天空之鑰 (0x64)（0x247BC～0x247C9） |
| 羅德曼 (0x13) | 開戰時就在場上，由玩家操作；結尾加入隊伍（0x2492B） | 蜜蒂不在隊伍名單中（0x24836～0x24842），而且在第 14 回合結束之前過關（0x248B5～0x248BC） |

- **羅德曼的期限是第 14 回合**：程式要求回合數小於 15，而第 1 回合的回合數就是 1，所以到第 15 回合才過關已經來不及。第 14 回合敵方行動時首領被反擊打倒也算數，
  因為敵方行動完回合數才加 1（0x1A5B9）。蜜蒂只要加入過隊伍，有沒有出戰、是否陣亡都一樣，羅德曼不會加入。
- **天空之鑰要在出戰的隊員身上**：程式只看單位 0～0xF（0x24B29）。鑰匙在沒有出戰的人身上，或在戰鬥中交給卡里斯或羅德曼，都算沒有。鑰匙在第 21 章取得，
  還會決定第 27 章之後的劇情，見 [items.md](../assets/items.md)。
- **成長與道具**：兩人在戰鬥中得到的等級、經驗值與道具，加入時都會保留。沒有加入的人會帶走身上的道具，交給他們的東西就拿不回來。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 67 筆，共 70 筆。各出場群組的時機：

- 群組 0：載入戰場時，是卡里斯與羅德曼。
- 群組 1：開場的第 3 頁對話之後，由開場函式放置（0x33820），共 24 名。
- 群組 2、3：第 15 回合敵方行動前，由事件 0x34 放置，各 6 名。
- 群組 8、9：第 18 回合敵方行動前，由事件 0x34 放置，各 4 名。

群組 4～7（紀錄 38～61）共 24 名機甲突擊兵與機甲射手永遠不會出場，見
[known_bugs.md](../program_info/known_bugs.md#20-第-23-章有四批敵人從不出場) 與
[cut_content/story.md](../cut_content/story.md#c077-第-23-章從不出場的四批機甲援軍)。

表中的 AI 類別 0 會主動找對手攻擊；2 移動後打得到對手才出擊，否則留在原地，見 [battle.md](../program_info/battle.md#ai-類別)。單位的數值見
[enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 1 | 2 | 機甲隊長 (0x74)，首領 | 22 | 1 | 2 |
| 1 | 3～4 | 機甲守衛 (0x73) | 17 | 2 | 2 |
| 1 | 5～11 | 機甲兵 (0x6F) | 17 | 7 | 2 |
| 1 | 12～13 | 機甲突擊兵 (0x70) | 17 | 2 | 2 |
| 1 | 14～25 | 機甲兵 (0x6F)，各站在一個寶箱上 | 17 | 12 | 2 |
| 2 | 26～28 | 機甲突擊兵 (0x70) | 19 | 3 | 0 |
| 2 | 29～31 | 機甲射手 (0x72) | 19 | 3 | 0 |
| 3 | 32～34 | 機甲突擊兵 (0x70) | 19 | 3 | 0 |
| 3 | 35～37 | 機甲射手 (0x72) | 19 | 3 | 0 |
| 8 | 62～65 | 機甲突擊兵 (0x70) | 25 | 4 | 0 |
| 9 | 66～69 | 機甲突擊兵 (0x70) | 25 | 4 | 0 |

我方（由玩家操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 裝備 |
|---|---|---|---|---|
| 0 | 0 | 卡里斯 (0x16) | 20 | 裂刃爪 (0x45)、武神護甲 (0xB1) |
| 0 | 1 | 羅德曼 (0x13) | 20 | 流水劍 (0x08)、雷神服 (0x8F) |

戰場上的單位編號：0～0xF 是出戰編成選出的隊員，0x10 是卡里斯，0x11 是羅德曼，0x12 是首領機甲隊長，0x13～0x29 是群組 1 的其他敵人，
0x2A～0x35 是第 15 回合的援軍，0x36～0x3D 是第 18 回合的援軍。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (7,19) | 寶箱 | 破魔槍 (0x1C) |
| 1 | (6,19) | 寶箱 | 光之斧 (0x28) |
| 2 | (6,20) | 寶箱 | 封魔弓 (0x32) |
| 3 | (7,20) | 寶箱 | 黑暗杖 (0x3B) |
| 4 | (14,21) | 寶箱 | 裂刃爪 (0x45) |
| 5 | (17,29) | 寶箱 | 黑暗之衣 (0x8D) |
| 6 | (23,29) | 寶箱 | 黑暗之衣 (0x8D) |
| 7 | (26,21) | 寶箱 | 黑暗鱗甲 (0x98) |
| 8 | (33,20) | 寶箱 | 黑暗鱗甲 (0x98) |
| 9 | (34,20) | 寶箱 | 重鎧甲 (0x9F) |
| 10 | (34,19) | 寶箱 | 天之袍 (0xAB) |
| 11 | (33,19) | 寶箱 | 黑暗之袍 (0xAA) |
| 12 | (30,11) | 埋藏 | 龍鱗甲 (0x9B) |

敵人身上沒有道具或金錢可以拿。擊倒時有反應的只有三個單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 卡里斯 (0x16) | 0 | 對話第 6 頁 |
| 1 | 羅德曼 (0x13) | 0 | 對話第 7 頁 |
| 2 | 機甲隊長 (0x74) | 1 | 事件 0x35 |

## 商店

本章出戰前沒有城鎮，沒有商店；只問要不要存檔，接著就選擇出戰的隊員。

## 特殊機制

- **勝敗條件**：打倒首領機甲隊長（單位 0x12）就過關，不必消滅其他敵人。索爾、希爾法、卡里斯或羅德曼陣亡就戰敗。見
  [field.md](../program_info/field.md#各章的條件)。
- **希爾法必須出場**：沒有選他就不能出戰（0x31CA9），選了會排在單位 1，見 [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **首領倒下時所有敵人一起倒下**：由事件 0x35 執行，見「事件」。
- **機甲守衛會替同伴修理**：首領前方的兩名機甲守衛各帶六個修理套件 (0x66)，可以選 4 步內的一格，
  替那一格 2 步內的所有同伴各恢復 450～499 HP。範圍內有一名同伴的 HP 剩三分之一以下，或有兩名以上剩一半以下時，牠們就可能使用。
- **原版 bug**：援軍事件的回合與群組對不上，四次中有兩次落空，各回合的結果見「事件」，成因見
  [known_bugs.md](../program_info/known_bugs.md#20-第-23-章有四批敵人從不出場)。
- **原版 bug**：首領死於中毒時仍然過關，只是不顯示第 5 頁，其他敵人也不會一起倒下，結尾函式也不移除還活著的敵人。見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：第 12 頁只在蜜蒂不在隊伍中時顯示，頁中卻有一句她的台詞，所以顯示索爾的頭像。巴拿羅西亞沒有加入隊伍時，他在第 2 與第 17 頁的台詞也一樣。見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。
- **原版 bug**：機甲隊長的 DP 是 466，機甲守衛 452，第 18 回合的機甲突擊兵也有 450。AP 不夠的鐵諾對牠們施放熾炎刀，反而會替牠們補血，見
  [known_bugs.md](../program_info/known_bugs.md#10-劍技替敵人補血)。
- **原版 bug**：看過第 24 章的結尾之後，不離開遊戲又回來玩這一章，結尾乘著岩石起飛的背景會捲動得很快，見
  [known_bugs.md](../program_info/known_bugs.md#42-第-24-章的背景捲動變快)。
- **原版 bug**：第 12 頁的文字往上捲動時，第一行右端會留下 4 個點，見 [known_bugs.md](../program_info/known_bugs.md#49-對話捲動後留下殘影)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_23_init` @ 0x336A0 | 548 bytes |
| 結尾 | `fd2_chapter_23_end` @ 0x24754 | 960 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式最後在 0x338BF 跳進第 15 章的開場函式（0x33594）；共用的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. `fd2_mark_char_as_dead` 把單位 0～0xF 都標記為陣亡，讓隊員暫時從畫面上消失；這不會改變 HP。
3. `fd2_pan_cursor_and_window(0xE, 0x20)` 把視窗左上角移到 (14,32)，`fd2_cast_screen_wide_spell_with_fade` 播放傳送的光柱，最後畫面全白。
4. HP 不是 0 的隊員取消陣亡標記並面向上方，畫面恢復正常，等 500 毫秒。之前陣亡而沒有復活的隊員 HP 是 0，所以不會出現。
5. 顯示第 0 頁：眾人發現傳送受到干擾，落在別的地方。
6. 視窗移到 (14,29)，`fd2_cutscene_event_trigger(0x44)`：卡里斯與羅德曼面向上方，卡里斯跳一下，轉身朝下。
7. 顯示第 1 頁，`fd2_cutscene_event_trigger(0x45)`：羅德曼跳一下，轉身朝下。
8. 顯示第 2 頁，`fd2_cutscene_event_trigger(0x46)`：兩人一起往下走 2 格。
9. 顯示第 3 頁：索爾與卡里斯、約拿與羅德曼相認。
10. 視窗移到 (14,13)，`fd2_place_spawn_group_and_dump_tmp(1)` 放置群組 1，畫面閃白後機兵出現。
11. 卡里斯（單位 0x10）與羅德曼（單位 0x11）轉向上方，顯示第 4 頁：機甲隊長宣告要殲滅入侵者。
12. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0x10 排到指定的位置與面向，羅德曼（單位 0x11）放在 (21,21) 面向上方，
   視窗左上角移到 (14,14)，再恢復亮度。單位 0～0x10 的 x、y 與面向取自 `data_fd2_chapter_ch23_end_scene_char_pos_x_table` @ 0x522A3、
   `data_fd2_chapter_ch23_end_scene_char_pos_y_table` @ 0x522B4 與 `data_fd2_chapter_ch23_end_scene_char_facing_table` @ 0x522C5，各 17 bytes。
2. `fd2_any_char_has_item(0x64)` 檢查天空之鑰：
   - 有：顯示第 8 頁，`fd2_init_runtime_char_from_base_growth(0x16)` 讓卡里斯加入隊伍名單。
   - 沒有：顯示第 9 頁，`fd2_cutscene_event_trigger(0x47)`，卡里斯往下走 4 格離開，但第 8、9 步換成岩石的畫面後，
     他又獨自站在岩石南端。這是原版的 bug，見 [known_bugs.md](../program_info/known_bugs.md#57-卡里斯告別後又出現在起飛的畫面)。
3. `fd2_find_template_char_by_id(0x12)` 查隊伍名單中有沒有蜜蒂：
   - 有：顯示第 10 頁，`fd2_cutscene_event_trigger(0x48)`，羅德曼往下走 4 格離開；`fd2_mark_char_as_dead(0x11)` 把他從畫面上移除，再顯示第 11 頁。
   - 沒有，回合數是 15 以上：顯示第 12 頁，羅德曼同樣走開並移除。
   - 沒有，回合數小於 15：顯示第 13 頁，`fd2_init_runtime_char_from_base_growth(0x13)` 讓羅德曼加入隊伍名單。
4. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單，包括剛加入的人；`data_fd2_chapter_current_chapter_id` 加 1，進入第 24 章。
5. 顯示第 14 頁，等 400 毫秒，`fd2_play_rising_pre_cast_effect(1, 0xF, 10)` 以希爾法（單位 1）為中心播放逐漸擴大的光，
   `fd2_animate_screen_shake(0x1E)` 讓畫面震動 30 個影格。
6. 顯示第 15 頁，再重複一次同樣的光與震動。
7. 顯示第 16 頁，等 400 毫秒，播放更大的光 `fd2_play_rising_pre_cast_effect(1, 0x1E, 0x10)`，接著整個畫面逐漸變白。
8. 換成第 24 章的地圖：載入 FDFIELD.DAT 第 69 筆，以及 FDSHAP.DAT 第 46、47 筆的圖磚與圖磚屬性，`fd2_load_chapter_background_layers` 載入背景。
   人物都留在原來的座標；這裡只是演出，沒有戰鬥。
9. 視窗移到 (14,29)，畫面恢復正常；再移到 (14,14)，讓眾人回到畫面中。前後共播放三次 `fd2_cutscene_event_trigger(0x49)`，每次停住 15 個 tick。
10. 顯示第 17 頁：飛行岩已經飛上天空，沒有人知道它要去哪裡。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 23 筆，共 18 頁，每一頁都有機會顯示。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0、1、2、3、4 | 開場函式 | 0x33759、0x33796、0x337C7、0x337F8、0x338AA |
| 5 | 首領機甲隊長被打倒，事件 0x35 | 0x35342 |
| 6 | 卡里斯被打倒，之後戰敗 | 0x1AC42 |
| 7 | 羅德曼被打倒，之後戰敗 | 0x1AC42 |
| 8 | 結尾函式，有天空之鑰 | 0x247E2 |
| 9 | 結尾函式，沒有天空之鑰 | 0x24812 |
| 10、11 | 結尾函式，蜜蒂在隊伍名單中 | 0x2485B、0x248A0 |
| 12 | 結尾函式，蜜蒂不在，第 15 回合以後過關 | 0x248D5 |
| 13 | 結尾函式，蜜蒂不在，第 14 回合以前過關 | 0x24919 |
| 14、15、16、17 | 結尾函式 | 0x2494F、0x249A1、0x249ED、0x24AFD |

第 6、7 頁由掉落物直接顯示，不經過事件函式。第 5～7 頁在該單位死於中毒時都不顯示（0x1A941）。

## 事件

戰場設定是 FDFIELD.DAT 第 67 筆，有四個回合事件與一個擊倒單位的事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x34 | 第 13、15、18、22 回合敵方行動前 | `fd2_chapter_event_handler_34__ch23_spawn_cutscene` @ 0x352E2 | 視窗先後移到 (2,11) 與 (26,11)，各放一個群組並閃白。編號是（回合數 − 14）× 2 與再加 1，只取 8 位元（0x352EC～0x35313）。沒有對話 |
| 0x35 | 首領機甲隊長（紀錄 2）被打倒 | `fd2_chapter_event_handler_35__ch23_mech_captain_defeat` @ 0x35321 | 顯示第 5 頁，再由 `fd2_kill_runtime_chars_from_index_to_end(0x12)` 讓單位 0x12 以後的所有敵人倒下 |

事件 0x34 四次的結果：

| 回合 | 算出的群組 | 出場的敵人 |
|---|---|---|
| 13 | 0xFE、0xFF | 沒有，只有鏡頭移動與閃白 |
| 15 | 2、3 | LV19 的機甲突擊兵與機甲射手各 6 名，當回合就會行動 |
| 18 | 8、9 | LV25 的機甲突擊兵 8 名，當回合就會行動 |
| 22 | 0x10、0x11 | 沒有，只有鏡頭移動與閃白 |

要讓羅德曼加入，就得在第 15 回合之前過關，所以不會遇到援軍。

## 對話

### Page 0

```text
[索爾]
『呼！難過死了‥咦！這裡是
[LINE_ADVANCE]
　‥敵人的根據地嗎？為何看
[LINE_ADVANCE]
　起來一點都不像？』
[LINE_ADVANCE]
[約拿]
『在傳送魔法啟動後，我感覺
[LINE_ADVANCE]
　到有極強的魔力從中干擾，
[LINE_ADVANCE]
　傳送魔法的作用因此發生了
[PAGE_BREAK]
　錯亂‥希爾法，我說得沒錯
[LINE_ADVANCE]
　吧？』
[LINE_ADVANCE]
[希爾法]
『是的，傳送過程受到這種干
[LINE_ADVANCE]
　擾，我們沒有全部嵌到岩壁
[LINE_ADVANCE]
　裏去就該慶幸不已了。不過
[PAGE_BREAK]
　這裡應該離原來的目的地不
[LINE_ADVANCE]
　遠，這個我大概可以確定‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[索爾]
『可惡，原來又是敵人搞的鬼
[LINE_ADVANCE]
　！』
[END]
```

### Page 1

```text
[卡里斯]
『咦？什麼時候多了好大一票
[LINE_ADVANCE]
　人出來？他們是怎麼來到這
[LINE_ADVANCE]
　裡的，我們居然毫無知覺？
[PAGE_BREAK]
　』
[END]
```

### Page 2

```text
[羅德曼]
『什麼？是敵人嗎？』
[LINE_ADVANCE]
[卡里斯]
『看起來不像，還是先過去打
[LINE_ADVANCE]
　個照面再說！』
[LINE_ADVANCE]
[希莉亞]
『哎呀，有人比我們先來了呢
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[巴拿羅西亞]
『敵人這麼快就來了嗎？』
[LINE_ADVANCE]
[哈瓦特]
『不像，對方只有兩個人而已
[LINE_ADVANCE]
　‥好像想和我們談話的樣子
[LINE_ADVANCE]
　。』
[END]
```

### Page 3

```text
[卡里斯]
『不知各位為何跋涉千里，來
[LINE_ADVANCE]
　到這沙漠之中的廢墟？是和
[LINE_ADVANCE]
　我們一樣為了研究遺跡而來
[PAGE_BREAK]
　的嗎？』
[LINE_ADVANCE]
[索爾]
『啊！你不是‥卡里斯叔叔嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[卡里斯]
『你說什麼？你怎麼知道我叫
[LINE_ADVANCE]
　卡里斯？』
[LINE_ADVANCE]
[索爾]
『卡里斯叔叔，我是索爾啊！
[LINE_ADVANCE]
　小時候你經常帶我出去玩，
[LINE_ADVANCE]
　還教我武術的‥‥』
[LINE_ADVANCE]
[亞雷斯]
『你這麼一說，我也想起來了
[LINE_ADVANCE]
　！他的確是曾經教過我們武
[LINE_ADVANCE]
　術的卡里斯叔叔！』
[LINE_ADVANCE]
[卡里斯]
『你是‥索爾王子嗎？那你就
[LINE_ADVANCE]
　是巴拉多的兒子亞雷斯了！
[LINE_ADVANCE]
　我記得你們從小就在一起的
[PAGE_BREAK]
　。』
[LINE_ADVANCE]
[亞雷斯]
『答對啦！卡里斯叔叔，你果
[LINE_ADVANCE]
　然還記得我們！真是好久不
[LINE_ADVANCE]
　見了。』
[LINE_ADVANCE]
[索爾]
『聽父王說你到海外來探險，
[LINE_ADVANCE]
　我們都神往不已呢！真沒想
[LINE_ADVANCE]
　到會在這裡遇到您。』
[LINE_ADVANCE]
[卡里斯]
『時間過的真快，你們都長大
[LINE_ADVANCE]
　啦！雷特王子‥‥，陛下這
[LINE_ADVANCE]
　些日子還好嗎？』
[LINE_ADVANCE]
[索爾]
『父王母后都很安健，不過老
[LINE_ADVANCE]
　嫌生活平淡了些，大概是等
[LINE_ADVANCE]
　著要聽卡里斯叔叔您的冒險
[PAGE_BREAK]
　故事吧！』
[LINE_ADVANCE]
[約拿]
『哪！又遇見了一個熟人，這
[LINE_ADVANCE]
　可不是羅德曼嗎？你一個好
[LINE_ADVANCE]
　好的邊防將軍不做，又跑來
[PAGE_BREAK]
　這裡考古啦？』
[LINE_ADVANCE]
[羅德曼]
『果然是約拿你這把老骨頭，
[LINE_ADVANCE]
　世界上就你最清楚我的習性
[LINE_ADVANCE]
　。你怎麼也捨得跑到這荒山
[PAGE_BREAK]
　野外來了？』
[LINE_ADVANCE]
[約拿]
『我倒忘了問你，這裡到底是
[LINE_ADVANCE]
　哪裡？我們是被魔法傳送來
[LINE_ADVANCE]
　的。』
[LINE_ADVANCE]
[羅德曼]
『喲，這趟路可真遠了！這裡
[LINE_ADVANCE]
　是大陸西北方的沙漠中央的
[LINE_ADVANCE]
　一個綠洲，我一直對這綠洲
[PAGE_BREAK]
　中的廢墟感興趣，所以和這
[LINE_ADVANCE]
　朋友一起來調查。』
[LINE_ADVANCE]
[卡里斯]
『不瞞各位，最近有一位學者
[LINE_ADVANCE]
　幫我解讀了一篇上古經典的
[LINE_ADVANCE]
　記載，我正在追查其中一些
[PAGE_BREAK]
　古物的下落，所以碰巧來到
[LINE_ADVANCE]
　這裡‥‥』
[END]
```

### Page 4

```text
[機甲隊長]
『嗶，發現入侵者！指令﹕保
[LINE_ADVANCE]
　護飛行岩，交戰並殲滅入侵
[LINE_ADVANCE]
　者。』
[LINE_ADVANCE]
[機甲兵]
『嗶，指令確認！開始動作！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[羅德曼]
『嘿，那是什麼怪東西？』
[LINE_ADVANCE]
[卡里斯]
『那是典籍中所記載的古代機
[LINE_ADVANCE]
　兵，他們負責保護所有古代
[LINE_ADVANCE]
　人所留下來的建築和設施，
[PAGE_BREAK]
　會將入侵者殺戮殆盡‥‥現
[LINE_ADVANCE]
　在沒時間說明了，準備應付
[LINE_ADVANCE]
　這些傢伙吧！』
[LINE_ADVANCE]
[索爾]
『說到打架，我精神就來了！
[LINE_ADVANCE]
　我們上！』
[END]
```

### Page 5

```text
[機甲隊長]
『嗶，指令系統失效‥任務中
[LINE_ADVANCE]
　止‥指令傳輸關閉‥‥』
[END]
```

### Page 6

```text
[卡里斯]
『我怎能‥在這種時候‥倒下
[LINE_ADVANCE]
　‥‥』
[END]
```

### Page 7

```text
[羅德曼]
『可惡‥我還沒‥這廢墟的秘
[LINE_ADVANCE]
　密‥‥』
[END]
```

### Page 8

```text
[卡里斯]
『不愧是古代人建造的機兵，
[LINE_ADVANCE]
　應付起來真是棘手的很‥幸
[LINE_ADVANCE]
　好大家都能獨當一面，才能
[LINE_ADVANCE]
　順利消滅這些敵人。』
[LINE_ADVANCE]
[羅德曼]
『危機已過，現在我們可以仔
[LINE_ADVANCE]
　細研究這個遺跡了。』
[LINE_ADVANCE]
[亞雷斯]
『卡里斯叔叔，這遺跡到底有
[LINE_ADVANCE]
　什麼秘密，你還沒告訴我們
[LINE_ADVANCE]
　呢！』
[LINE_ADVANCE]
[卡里斯]
『是這樣嗎？其實我也是從古
[LINE_ADVANCE]
　籍上看來的。據說眼前這個
[LINE_ADVANCE]
　小丘是古代人所造的飛行用
[PAGE_BREAK]
　具，經由一支傳送法杖的力
[LINE_ADVANCE]
　量，可以把擁有「天空之鑰
[LINE_ADVANCE]
　」的人帶到黃金的城堡上去
[PAGE_BREAK]
　。』
[LINE_ADVANCE]
[索爾]
『天空之鑰？那不就在我們手
[LINE_ADVANCE]
　上嗎？』
[LINE_ADVANCE]
[亞雷斯]
『「傳送之杖」也有啊！我們
[LINE_ADVANCE]
　就是被它傳送到這裡來的。
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[卡里斯]
『真的？那真是太巧了！』
[LINE_ADVANCE]
[約拿]
『我一直認為，最近大陸上的
[LINE_ADVANCE]
　天地異變和神秘敵人都和這
[LINE_ADVANCE]
　「黃金城」有關。在古代傳
[PAGE_BREAK]
　說中，黃金城總和戰爭、災
[LINE_ADVANCE]
　厄等脫不了關係，所以我們
[LINE_ADVANCE]
　一直都在追查這其中的關聯
[PAGE_BREAK]
　。』
[LINE_ADVANCE]
[卡里斯]
『這確是有加以查明的必要。
[LINE_ADVANCE]
　索爾殿下，既然這兩件東西
[LINE_ADVANCE]
　都已到手，可以讓我和你們
[PAGE_BREAK]
　一起去看看嗎？』
[LINE_ADVANCE]
[索爾]
『當然可以！有卡里斯叔叔同
[LINE_ADVANCE]
　行，什麼對手都不足為懼了
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[亞雷斯]
『是呀！』
[END]
```

### Page 9

```text
[卡里斯]
『不愧是古代人建造的機兵，
[LINE_ADVANCE]
　應付起來真是棘手的很‥幸
[LINE_ADVANCE]
　好大家都能獨當一面，才能
[PAGE_BREAK]
　順利消滅這些敵人。』
[LINE_ADVANCE]
[羅德曼]
『危機已過，現在我們可以仔
[LINE_ADVANCE]
　細研究這個遺跡了。』
[LINE_ADVANCE]
[亞雷斯]
『卡里斯叔叔，這遺跡到底有
[LINE_ADVANCE]
　什麼秘密，你還沒告訴我們
[LINE_ADVANCE]
　呢！』
[LINE_ADVANCE]
[卡里斯]
『是這樣嗎？其實我也是從古
[LINE_ADVANCE]
　籍上看來的，據說此地可能
[LINE_ADVANCE]
　藏有「天空之鑰」。』
[LINE_ADVANCE]
[約拿]
『我聽過這東西，據說它是通
[LINE_ADVANCE]
　往黃金城堡的唯一方法。』
[LINE_ADVANCE]
[卡里斯]
『我們並未遇料到會有敵人出
[LINE_ADVANCE]
　現，這回算是相當的驚險‥
[LINE_ADVANCE]
　不過，我想我還是先回城休
[PAGE_BREAK]
　養一下好了，將軍殿下，這
[LINE_ADVANCE]
　裡就先交給你了。』
[LINE_ADVANCE]
[索爾]
『卡里斯叔叔，你要多保重喔
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[卡里斯]
『索爾殿下，您和亞雷斯也要
[LINE_ADVANCE]
　多小心！不過以你們的表現
[LINE_ADVANCE]
　看來，我想我是可以放心了
[PAGE_BREAK]
　。我們後會有期！』
[END]
```

### Page 10

```text
[約拿]
『羅德曼，那你打算怎麼辦呢
[LINE_ADVANCE]
　？我很希望能有像你這樣的
[LINE_ADVANCE]
　武士加入，這對我們的戰力
[LINE_ADVANCE]
　有很大的提昇。』
[LINE_ADVANCE]
[羅德曼]
『我‥唉，我想‥我還是不太
[LINE_ADVANCE]
　適合。老友，我也要回城了
[LINE_ADVANCE]
　，希望你們此行順利，都能
[PAGE_BREAK]
　平安歸來。‥‥』
[END]
```

### Page 11

```text
[蜜蒂]
『唉，都是因為我的關係‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[萊汀]
『前輩，這怎麼說？』
[LINE_ADVANCE]
[蜜蒂]
『這是一件很久以前的往事了
[LINE_ADVANCE]
　‥‥那時羅德曼將軍還在禁
[LINE_ADVANCE]
　衛軍統領任內，而我才剛成
[PAGE_BREAK]
　為禁衛軍騎士不久‥‥』
[LINE_ADVANCE]
[萊汀]
『啊！我想起來了！那時前輩
[LINE_ADVANCE]
　妳向將軍他‥‥』
[LINE_ADVANCE]
[蜜蒂]
『是的，那時還年輕的我被感
[LINE_ADVANCE]
　情沖昏了頭，在大庭廣眾面
[LINE_ADVANCE]
　前向將軍表明愛意。但是將
[PAGE_BREAK]
　軍的夫人妮莉公主是陛下最
[LINE_ADVANCE]
　小的妹妹，我這麼做讓他非
[LINE_ADVANCE]
　常為難，結果將軍向陛下請
[PAGE_BREAK]
　調邊疆，就只為了避開我‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[萊汀]
『原來是這樣‥‥。』
[LINE_ADVANCE]
[蜜蒂]
『那時的我傷心欲絕，雖把全
[LINE_ADVANCE]
　部心思用在劍術上，仍然忘
[LINE_ADVANCE]
　不了這件事，因此才又離開
[PAGE_BREAK]
　騎士團到深山中修練‥這麼
[LINE_ADVANCE]
　多年以後，我已經不再釋懷
[LINE_ADVANCE]
　，但將軍還這麼在乎這件事
[PAGE_BREAK]
　，你們就可以知道當年我讓
[LINE_ADVANCE]
　他多麼困擾了。』
[LINE_ADVANCE]
[索爾]
『沒關係！密蒂前輩，將軍的
[LINE_ADVANCE]
　份就算是由妳代替了，今後
[LINE_ADVANCE]
　妳不但是為了大家而戰，也
[PAGE_BREAK]
　是為了將軍而戰，過去的遺
[LINE_ADVANCE]
　憾和感傷，就讓它在戰陣中
[LINE_ADVANCE]
　煙消雲散！』
[LINE_ADVANCE]
[蜜蒂]
『‥索爾，謝謝你。我會記住
[LINE_ADVANCE]
　這句話的。』
[END]
```

### Page 12

```text
[約拿]
『羅德曼，那你打算怎麼辦呢
[LINE_ADVANCE]
　？我很希望能有像你這樣的
[LINE_ADVANCE]
　武士加入，這對我們的戰力
[LINE_ADVANCE]
　有很大的提昇。』
[LINE_ADVANCE]
[羅德曼]
『老友，我很希望能與你們同行
[LINE_ADVANCE]
　，可是我是受陛下的任命，
[LINE_ADVANCE]
　在此擔任邊防將軍，
[PAGE_BREAK]
　除非有陛下的諭命，否則擅
[LINE_ADVANCE]
　離職守視同抗命。』
[LINE_ADVANCE]
[蜜蒂]
『是這樣嗎？‥真是遺憾，我本
[LINE_ADVANCE]
　來以為可以再看到你昔日的
[LINE_ADVANCE]
　英姿呢‥‥』
[LINE_ADVANCE]
[羅德曼]
『這也是件沒辦法的事‥老友，
[LINE_ADVANCE]
　保重！我得回城了。願你們
[LINE_ADVANCE]
　此行順利，平安歸來。』
[END]
```

### Page 13

```text
[約拿]
『羅德曼，那你打算怎麼辦呢
[LINE_ADVANCE]
　？我很希望能有像你這樣的
[LINE_ADVANCE]
　武士加入，這對我們的戰力
[PAGE_BREAK]
　有很大的提昇。』
[LINE_ADVANCE]
[羅德曼]
『是嗎？難得聽你這樣誇讚我
[LINE_ADVANCE]
　，如果我這把老骨頭還能派
[LINE_ADVANCE]
　得上用場，那當然是樂意之
[PAGE_BREAK]
　至。哈哈哈！』
[LINE_ADVANCE]
[希莉亞]
『太好啦！我知道羅德曼將軍
[LINE_ADVANCE]
　的戰技一直都是沒話說的！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[羅德曼]
『咦，妳不是‥妳不是希莉亞
[LINE_ADVANCE]
　公主嗎？為何殿下‥會在這
[LINE_ADVANCE]
　裡？』
[LINE_ADVANCE]
[希莉亞]
『將軍你都可以蹺班來考古了
[LINE_ADVANCE]
　，我怎麼可以待在宮裏發呆
[LINE_ADVANCE]
　呢？』
[LINE_ADVANCE]
[約拿]
『好啦，別大驚小怪了，為了
[LINE_ADVANCE]
　解決這件事情，王國的強者
[LINE_ADVANCE]
　勇士幾乎都到齊了，我們先
[PAGE_BREAK]
　想想接下來要怎麼辦吧！』
[END]
```

### Page 14

```text
[希爾法]
『‥我試了一下，這小丘上的
[LINE_ADVANCE]
　法陣好像對這法杖上的魔力
[LINE_ADVANCE]
　有反應，所以我想實驗看看
[PAGE_BREAK]
　，看能不能讓它飛起來‥。
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[希莉亞]
『快試，快試！我等不及要看
[LINE_ADVANCE]
　了！』
[LINE_ADVANCE]
[希爾法]
『好吧，那我現在就開始‥米
[LINE_ADVANCE]
　洛耶爾．希里卡恩．耶．哈
[LINE_ADVANCE]
　洛納！』
[END]
```

### Page 15

```text
[索爾]
『地震了！』
[END]
```

### Page 16

```text
[索爾]
『哇啊啊，好可怕！』
[LINE_ADVANCE]
[希爾法]
『可能要起飛了，大家站穩！
[LINE_ADVANCE]
　』
[END]
```

### Page 17

```text
[希莉亞]
『哇！飛了，飛了！』
[LINE_ADVANCE]
[巴拿羅西亞]
『真是神奇！古代人的智慧和
[LINE_ADVANCE]
　力量，果然不是我們所能想
[LINE_ADVANCE]
　像的。』
[LINE_ADVANCE]
[約拿]
『這飛行岩開始高速飛行了‥
[LINE_ADVANCE]
　希爾法，你知道它是要飛到
[LINE_ADVANCE]
　哪裡去嗎？』
[LINE_ADVANCE]
[希爾法]
『嗄？這‥我也太不清楚，我
[LINE_ADVANCE]
　只有使用這法杖啟動它而已
[LINE_ADVANCE]
　，現在‥現在它是在飛它自
[PAGE_BREAK]
　己的。』
[LINE_ADVANCE]
[亞雷斯]
『那‥那怎麼辦？我們總不能
[LINE_ADVANCE]
　就這樣一直飛下去吧！』
[LINE_ADVANCE]
[悠妮]
『別緊張‥‥這飛天丘總會飛
[LINE_ADVANCE]
　到一個目的地的，這是在很
[LINE_ADVANCE]
　久以前就已經決定好了的‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[希爾法]
『悠妮小姐，妳知道和這飛行
[LINE_ADVANCE]
　岩有關的事嗎？』
[LINE_ADVANCE]
[悠妮]
『‥好像有點印象‥‥』
[LINE_ADVANCE]
[索爾]
『既然悠妮這麼說，我們就靜
[LINE_ADVANCE]
　觀其變吧！看看這玩意到底
[LINE_ADVANCE]
　會把我們帶到哪裡去！』
[LINE_ADVANCE]
[亞雷斯]
『呀呼！這樣飛真是過癮呢！
[LINE_ADVANCE]
　』
[END]
```
