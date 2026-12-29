# 第 18 章 — 遙遠的彼岸

索爾一行來到山頂的長吊橋，在橋上遇見賢者約拿與保護他的騎士蘭斯洛特。黑暗傭兵團「死亡骷髏」為了賞金前來暗殺約拿，眾人合力擊退他們。
戰後約拿替悠妮診斷，說他治不好失憶症，但之後或許能告訴他們悠妮來自何處。一行人決定繼續同行，前往前方的小鎮。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 約拿 (0x15) | 結尾加入隊伍（0x23E1B） | 無條件；他在戰鬥中陣亡就戰敗，所以過關時一定還活著 |
| 蘭斯洛特 (0x07) | 結尾加入隊伍（0x23E25） | 同上 |

兩人加入時的資料依角色基礎值新建，不沿用戰場上的那一份：約拿等級 5，裝備封咒杖 (0x39) 與霧之袍 (0xA9)；蘭斯洛特等級 4，裝備聖之槍 (0x1E) 與
血環甲 (0x96)。等級與裝備和他們出場時相同，戰鬥中的變化不會帶過來。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 52 筆，共 70 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 1：第 8 回合敵方行動前，由事件 0x2A 放置（0x3506B），共 22 名，出現在地圖左側，也就是我方出發的地方。

紀錄 59～69 是盜賊 (0x60)，群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；2 移動後打得到對手才出擊，否則留在原地；9 跟著指定的角色走，不攻擊；加 0x80 的會優先得到回復道具，見
[battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 2～6 | 突擊騎兵 (0x53) | 21 | 5 | 0 |
| 0 | 7～11 | 突擊騎兵 (0x53) | 21 | 5 | 2 |
| 0 | 12～13 | 鎧甲武士 (0x4E) | 22 | 2 | 0 |
| 0 | 14～17 | 鎧甲武士 (0x4E) | 22 | 4 | 2 |
| 0 | 18 | 狙擊手 (0x59) | 8 | 1 | 0 |
| 0 | 19～23 | 狙擊手 (0x59) | 8 | 5 | 2 |
| 0 | 24 | 巫師 (0x5C) | 8 | 1 | 0 |
| 0 | 25～29 | 巫師 (0x5C) | 8 | 5 | 2 |
| 0 | 30～35 | 魔鬼 (0x6C) | 7 | 6 | 0 |
| 0 | 36 | 黑暗騎士 (0x55)，首領 | 10 | 1 | 2 |
| 1 | 37～44 | 突擊騎兵 (0x53) | 21 | 8 | 0 |
| 1 | 45～50 | 鎧甲武士 (0x4E) | 22 | 6 | 0 |
| 1 | 51～54 | 狙擊手 (0x59) | 8 | 4 | 0 |
| 1 | 55～56 | 大祭師 (0x5F) | 8 | 2 | 0 |
| 1 | 57～58 | 魔鬼 (0x6C) | 7 | 2 | 0 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0 | 約拿 (0x15) | 5 | 1 | 9 + 0x80，跟著索爾 |
| 0 | 1 | 蘭斯洛特 (0x07) | 4 | 1 | 9 + 0x80，跟著約拿 |

戰場上的單位編號：0～0xF 是我方隊員（隊伍不足 16 人時，最後面的編號空著，0x10AF6），0x10 是約拿，0x11 是蘭斯洛特，0x12～0x34 是群組 0 的敵人，
其中 0x34 是首領黑暗騎士，0x35～0x4A 是群組 1。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (39,23) | 寶箱 | 暗殺服 (0x8C) |
| 1 | (48,0) | 寶箱 | 殭屍爪 (0x42) |
| 2 | (47,13) | 寶箱 | 10000 元 |
| 3 | (43,4) | 寶箱 | 鑽石 (0xCC) |
| 4 | (0,3) | 寶箱 | 退麻劑 (0xC5) |
| 5 | (1,22) | 寶箱 | 再生藥 (0xC2) |
| 6 | (48,6) | 埋藏 | 水晶弓 (0x62) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 約拿 (0x15) | 0 | 對話第 3 頁 |
| 1 | 蘭斯洛特 (0x07) | 0 | 對話第 4 頁 |
| 5、10 | 突擊騎兵 (0x53) | 0 | 每個各一瓶再生藥 (0xC2) |
| 15 | 鎧甲武士 (0x4E) | 0 | 再生藥 (0xC2) |
| 19 | 狙擊手 (0x59) | 0 | 再生藥 (0xC2) |
| 24 | 巫師 (0x5C) | 0 | 再生藥 (0xC2) |
| 26 | 巫師 (0x5C) | 0 | 水晶粒 (0xCF) |
| 31 | 魔鬼 (0x6C) | 0 | 水晶粒 (0xCF) |
| 35 | 魔鬼 (0x6C) | 0 | 神聖之水 (0xC3) |
| 36 | 黑暗騎士 (0x55) | 0 | 對話第 5 頁 |
| 40 | 突擊騎兵 (0x53) | 1 | 神聖之水 (0xC3) |
| 44 | 突擊騎兵 (0x53) | 1 | 5000 元 |
| 48 | 鎧甲武士 (0x4E) | 1 | 神聖之水 (0xC3) |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 16 筆）：

- **武器店**：忍者刀 (0x12)、黃金之戟 (0x1A)、閃電鎚 (0x26)、狙擊弓 (0x31)、魔法杖 (0x38)、毒爪 (0x41)、潛行服 (0x8A)、魔法鱗甲 (0x95)、霧之袍 (0xA9)、鎧甲 (0x9C)、武者鎧甲 (0xAF)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻劑 (0xC5)
- **神秘商店**（游標停在武器店時按 Ctrl+F7）：力之杖 (0x3A)、水晶粒 (0xCF)

## 特殊機制

- **勝敗條件**：打倒首領黑暗騎士（單位 0x34）就過關，不必消滅其他敵人；反過來說，只要他還在，其他敵人全滅也不會過關。索爾、約拿或蘭斯洛特陣亡就戰敗。
  這是第一個以打倒指定敵人為勝利條件的章節。見 [field.md](../program_info/field.md#各章的條件)。
- **提早過關就遇不到援軍**：在他們出現之前打倒首領，也就拿不到他們身上的兩瓶神聖之水與 5000 元。
- **悠妮必須出場**：隊伍超過 16 人時要選擇出戰的隊員，沒有選悠妮就不能出戰（0x31C79）。她會排在單位 1，結尾的過場走向約拿的就是她，見
  [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **約拿第 4 回合起會攻擊與施法**：前三回合他只跟著索爾走。之後射程內有敵人時，他多半先用聖光彈（射程 8 格、消耗 24 MP）；MP 不夠或附近沒有敵人時，
  才比較會改用封咒杖、封咒術，或替我方恢復 HP、解毒、解除麻痺、施放魔鎧術與風行術。沒有可做的行動才走向索爾。蘭斯洛特整場只跟著約拿，不主動攻擊。
- **原版 bug**：敵人被約拿打倒，或是攻擊約拿、蘭斯洛特時被反擊打倒，身上的道具與金錢會消失。首領被他們打倒仍然算過關。見
  [known_bugs.md](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **原版 bug**：約拿以封咒杖攻擊敵人時，偶爾會讓那個敵人連升數級，見
  [known_bugs.md](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **原版 bug**：敵人死於中毒時，身上的道具與金錢拿不到；首領死於中毒仍然會過關，只是不顯示第 5 頁。見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：巫師與大祭師的攻擊、法術與道具評分相同時，可能整回合站著不動，見
  [known_bugs.md](../program_info/known_bugs.md#25-電腦的三種行動同分時什麼都不做)。
- **原版 bug**：哈諾沒有加入隊伍時，他在第 0 頁的台詞會顯示索爾的頭像，見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_18_init` @ 0x335DA | 154 bytes |
| 結尾 | `fd2_chapter_18_end` @ 0x23CD5 | 356 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式最後在 0x3366F 跳進第 5 章的開場函式（0x3310C）；共用的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. 顯示第 0 頁：眾人看到吊橋，認出橋上的約拿。
3. `fd2_pan_cursor_and_window(0x10, 4)` 把視窗左上角移到 (16,4)，約拿與蘭斯洛特站在 (22,7) 與 (22,8)。
4. `fd2_cutscene_event_trigger(0x36)`：兩人一起朝上、下、上、右、左張望，再朝左跳一下。
5. 顯示第 1 頁：約拿與眾人打招呼，珊警告他背後有人。
6. 視窗再移到 (16,4)，`fd2_cutscene_event_trigger(0x37)`：兩人轉身朝右。
7. 顯示第 2 頁：傭兵團現身，約拿與蘭斯洛特準備迎戰。
8. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
2. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0x10 排到指定的位置與面向，蘭斯洛特（單位 0x11）放在 (25,8) 面向左方，
   視窗左上角移到 (18,4)，再恢復亮度。單位 0～0x10 的 x、y 與面向取自 `data_fd2_chapter_ch18_end_scene_char_pos_x_table` @ 0x521C3、
   `data_fd2_chapter_ch18_end_scene_char_pos_y_table` @ 0x521D4 與 `data_fd2_chapter_ch18_end_scene_char_facing_table` @ 0x521E5，各 17 bytes。
3. 顯示第 7 頁：索爾說明來意，約拿請悠妮過去。
4. `fd2_cutscene_event_trigger(0x38)`：悠妮（單位 1）往右、往上各走 1 格，再面向右方的約拿。她在戰鬥中陣亡時畫面上看不到她，其餘照常。
5. 顯示第 8 頁，`fd2_cutscene_event_trigger(0x39)`：約拿轉身朝右，背對眾人。
6. 顯示第 9 頁，`fd2_cutscene_event_trigger(0x3A)`：約拿轉回來朝左。
7. 顯示第 10 頁：約拿要之後才能給答案，眾人決定繼續同行。
8. `fd2_init_runtime_char_from_base_growth` 依序把約拿 (0x15) 與蘭斯洛特 (0x07) 加入隊伍名單。
9. `data_fd2_chapter_current_chapter_id` 加 1，進入第 19 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 18 筆，共 11 頁，每一頁都有機會顯示。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0、1、2 | 開場函式 | 0x33600、0x33647、0x3312B |
| 3 | 約拿被打倒，之後戰敗 | 0x1AC42 |
| 4 | 蘭斯洛特被打倒，之後戰敗 | 0x1AC42 |
| 5 | 首領黑暗騎士被打倒，之後過關 | 0x1AC42 |
| 6 | 第 8 回合敵方行動前，事件 0x2A | 0x3508A |
| 7、8、9、10 | 結尾函式 | 0x23D58、0x23D93、0x23DCE、0x23E09 |

第 3～5 頁由掉落物直接顯示，不經過事件函式；三人死於中毒時都不顯示（0x1A941）。

## 事件

戰場設定是 FDFIELD.DAT 第 52 筆，只有兩個回合事件，沒有踩格、調查寶物格與擊倒單位的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x2B | 第 3 回合敵方行動前 | `fd2_chapter_event_handler_2b__ch18_ai_ctrl` @ 0x35091 | 約拿（0x10）改成 AI 類別 3，保留 0x80：攻擊或施法，沒有可做的行動就走向索爾。沒有對話 |
| 0x2A | 第 8 回合敵方行動前 | `fd2_chapter_event_handler_2a__ch18_reinforcement` @ 0x3505F | 放置群組 1 的 22 名援軍，顯示第 6 頁：援軍要從後方與橋上的同伴夾擊。援軍當回合就會行動 |

## 對話

### Page 0

```text
[亞雷斯]
『好長的吊橋！在這山岳絕頂
[LINE_ADVANCE]
　構築這麼長的吊橋，
[LINE_ADVANCE]
　一定很不容易吧！』
[LINE_ADVANCE]
[索爾]
『這吊橋通往哪裡？』
[LINE_ADVANCE]
[索菲亞]
『過了這道吊橋，地形便急轉
[LINE_ADVANCE]
　直下，通往史威特平原和
[LINE_ADVANCE]
　黑暗沼澤‥‥』
[LINE_ADVANCE]
[哈瓦特]
『咦！有人比我們先到此地了
[LINE_ADVANCE]
　呢！』
[LINE_ADVANCE]
[哈諾]
『老爹，吊橋上有一個高大的
[LINE_ADVANCE]
　騎士和一位老者，是吧？』
[LINE_ADVANCE]
[貝克威]
『老者？莫非是‥‥』
[LINE_ADVANCE]
[索菲亞]
『是他的背影沒錯！約拿先生
[LINE_ADVANCE]
　！』
[END]
```

### Page 1

```text
[約拿]
『哎呀！可不是索菲亞和貝克
[LINE_ADVANCE]
　威嗎？還帶了一票小朋友呢
[LINE_ADVANCE]
　你們什麼時候來的？』
[LINE_ADVANCE]
[貝克威]
『剛剛才到的，約拿先生，
[LINE_ADVANCE]
　真高興能遇見您‥』
[LINE_ADVANCE]
[約拿]
『呵呵呵！聽說你們一路上戰
[LINE_ADVANCE]
　績卓著，想必法術戰技也都
[LINE_ADVANCE]
　鍛鍊得不錯了，這對我們日
[PAGE_BREAK]
　後與黑暗勢力的決戰大有助
[LINE_ADVANCE]
　益‥』
[LINE_ADVANCE]
[珊]
『小心，約拿先生，您的背後
[LINE_ADVANCE]
　有人！』
[END]
```

### Page 2

```text
[魔鬼]
『嘿嘿，由他們的話聽來，這
[LINE_ADVANCE]
　老頭果然是約拿沒錯！』
[LINE_ADVANCE]
[黑暗騎士]
『大家聽清楚了，宰了他就可
[LINE_ADVANCE]
　以獲得豐厚的賞金！大家努
[LINE_ADVANCE]
　力作戰，回去就可以快活度
[PAGE_BREAK]
　日了！』
[LINE_ADVANCE]
[鎧甲武士]
『那還等什麼？
[LINE_ADVANCE]
　大夥兒上吧！』
[LINE_ADVANCE]
[哈瓦特]
『糟啦，由他們鎧甲上的紋飾
[LINE_ADVANCE]
　看來，我們好像有大麻煩了
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[亞雷斯]
『怎麼回事？』
[LINE_ADVANCE]
[哈瓦特]
『如果我沒記錯的話，這是一
[LINE_ADVANCE]
　支叫做「死亡骷髏」的黑暗
[LINE_ADVANCE]
　傭兵團，這些惡名昭彰的傢
[PAGE_BREAK]
　伙專接暗殺和劫掠的生意，
[LINE_ADVANCE]
　為了賺血腥錢無所不為！』
[LINE_ADVANCE]
[萊汀]
『我想起來了，以前我們王國
[LINE_ADVANCE]
　騎士團曾對他們發動過一次
[LINE_ADVANCE]
　清剿，自那之後就沒再聽過
[PAGE_BREAK]
　他們的消息了。』
[LINE_ADVANCE]
[貝克威]
『他們在此出現，難道是為了
[LINE_ADVANCE]
　約拿先生而來？‥‥糟了，
[LINE_ADVANCE]
　約拿先生有危險！』
[LINE_ADVANCE]
[索爾]
『敵人人數不少，我們趕快過
[LINE_ADVANCE]
　去支援！走吧！』
[LINE_ADVANCE]
[蘭斯洛特]
『約拿先生，出現在橋彼端的
[LINE_ADVANCE]
　似乎是「死亡骷髏」傭兵團
[LINE_ADVANCE]
　這批傭兵應該是衝著我們來
[PAGE_BREAK]
　的。』
[LINE_ADVANCE]
[約拿]
『是麼？敵人終於下殺手了‥
[LINE_ADVANCE]
　也好，我好久沒活動這把老
[LINE_ADVANCE]
　骨頭啦，還可以順便看看小
[PAGE_BREAK]
　子們的表現，蘭斯洛特，你
[LINE_ADVANCE]
　應該沒問題吧？』
[LINE_ADVANCE]
[蘭斯洛特]
『請您放心，不管情勢如何，
[LINE_ADVANCE]
　我都誓以生命來保護您的安
[LINE_ADVANCE]
　全。』
[LINE_ADVANCE]
[約拿]
『不用這麼客氣，這又不是我
[LINE_ADVANCE]
　們第一次聯手‥‥敵人來了
[LINE_ADVANCE]
　我們小心迎戰吧！』
[END]
```

### Page 3

```text
[約拿]
『唔，我畢竟是上了年紀，
[LINE_ADVANCE]
　玩不起這種運動了‥‥
[LINE_ADVANCE]
　啊‥‥』
[END]
```

### Page 4

```text
[蘭斯洛特]
『約拿先生，
[LINE_ADVANCE]
　您自己要保重‥‥
[LINE_ADVANCE]
　我不行了‥‥』
[END]
```

### Page 5

```text
[黑暗騎士]
『可惡‥我的同伴們會為我報
[LINE_ADVANCE]
　仇的‥‥等著瞧吧‥‥』
[END]
```

### Page 6

```text
[突擊騎兵]
『好耐命的老頭！約拿和那個
[LINE_ADVANCE]
　騎士居然都還活著？』
[LINE_ADVANCE]
[鎧甲武士]
『他們好像找來了幫手，弟兄
[LINE_ADVANCE]
　們好像死傷慘重！首領要我
[LINE_ADVANCE]
　們來增援果然是對的。』
[LINE_ADVANCE]
[突擊騎兵]
『既然如此，我們就從這裡突
[LINE_ADVANCE]
　擊他們的後方，和橋上的弟
[LINE_ADVANCE]
　兄左右夾擊，讓他們插翅也
[PAGE_BREAK]
　難飛！』
[LINE_ADVANCE]
[鎧甲武士]
『好，就這麼辦！
[LINE_ADVANCE]
　我們上吧！』
[END]
```

### Page 7

```text
[約拿]
『多謝大家的幫助！瑪琳，索
[LINE_ADVANCE]
　菲亞，貝克威，很高興你們
[LINE_ADVANCE]
　能趕來此地與我會合；還有
[PAGE_BREAK]
　不少我認識的朋友們，我也
[LINE_ADVANCE]
　在此向你們問好。至於幾位
[LINE_ADVANCE]
　初次見面的‥這幾位年輕的
[PAGE_BREAK]
　勇士們怎麼稱呼呢？』
[LINE_ADVANCE]
[索爾]
『約拿先生，我叫索爾，這兩
[LINE_ADVANCE]
　位是我的好友亞雷斯和悠妮
[LINE_ADVANCE]
　小姐，我們來自東方的羅特
[PAGE_BREAK]
　帝亞。』
[LINE_ADVANCE]
[約拿]
『啊！羅特帝亞嗎？那可真是
[LINE_ADVANCE]
　遠道而來了。不知道你們為
[LINE_ADVANCE]
　何大老遠前來此地？』
[LINE_ADVANCE]
[索爾]
『老實說，是想請約拿先生您
[LINE_ADVANCE]
　醫治悠妮小姐的失憶症‥』
[LINE_ADVANCE]
[約拿]
『失憶症？這可難倒我了，如
[LINE_ADVANCE]
　果是魔法所造成的，我或許
[LINE_ADVANCE]
　還能幫得上忙；但若是頭部
[PAGE_BREAK]
　受傷或是疾病引起的，那就
[LINE_ADVANCE]
　是僧侶分內的工作了‥‥‥
[LINE_ADVANCE]
　不過既然你們都大老遠跑來
[PAGE_BREAK]
　了，我還是幫她看看吧，悠
[LINE_ADVANCE]
　妮小姐，請妳過來這邊‥』
[END]
```

### Page 8

```text
[約拿]
『嗯‥‥有趣，有趣！這種事
[LINE_ADVANCE]
　我還是第一次見到‥‥』
[LINE_ADVANCE]
[索爾]
『約拿先生，怎麼樣？』
[END]
```

### Page 9

```text
[約拿]
『壞消息是，我無法醫治她的
[LINE_ADVANCE]
　失憶症，這有特別的原因；
[LINE_ADVANCE]
　好消息則是，或許我能告訴
[PAGE_BREAK]
　你她來自何處。』
[LINE_ADVANCE]
[索爾]
『這樣也行，我們本來就是要
[LINE_ADVANCE]
　送她回家的。約拿先生，能
[LINE_ADVANCE]
　告訴我們地點在哪裡嗎？』
[END]
```

### Page 10

```text
[約拿]
『現在還不行，因為這涉及我
[LINE_ADVANCE]
　正在調查的古代秘密，我自
[LINE_ADVANCE]
　己也無法確定‥‥不過，也
[PAGE_BREAK]
　許在這次的事情告一段落之
[LINE_ADVANCE]
　後，我就可以給你們一個確
[LINE_ADVANCE]
　切的答案。』
[LINE_ADVANCE]
[索爾]
『那就是說，我們又得‥‥
[LINE_ADVANCE]
　唉！』
[LINE_ADVANCE]
[亞雷斯]
『索爾，別嘆氣啦！我們不如
[LINE_ADVANCE]
　就跟著大家完成這場痛快的
[LINE_ADVANCE]
　大冒險，這種經驗以後也很
[PAGE_BREAK]
　難再有啦！』
[LINE_ADVANCE]
[希莉亞]
『是啊！索爾，
[LINE_ADVANCE]
　你要是不在了，以後的戰鬥
[LINE_ADVANCE]
　就沒人領導了！』
[LINE_ADVANCE]
[索爾]
『可是，我只是想趕快回復悠
[LINE_ADVANCE]
　妮的記憶‥‥』
[LINE_ADVANCE]
[悠妮]
『沒關係，索爾，我一直有種
[LINE_ADVANCE]
　奇異的預感，我覺得‥我覺
[LINE_ADVANCE]
　得好像只要再這樣走下去，
[PAGE_BREAK]
　事情一定會有結果的，所以
[LINE_ADVANCE]
　我想‥我希望能繼續這段旅
[LINE_ADVANCE]
　程‥‥』
[LINE_ADVANCE]
[索爾]
『真‥真的嗎？好極了，既然
[LINE_ADVANCE]
　妳這麼認為，我就沒有意見
[LINE_ADVANCE]
　了！』
[LINE_ADVANCE]
[瑪琳]
『萬歲！
[LINE_ADVANCE]
　索爾他們會留下來了！』
[LINE_ADVANCE]
[貝克威]
『索爾，我們以後要靠你出力
[LINE_ADVANCE]
　的地方還很多，歡迎你繼續
[LINE_ADVANCE]
　和我們一起奮鬥。』
[PAGE_BREAK]
[索爾]
『謝謝大家！』
[LINE_ADVANCE]
[約拿]
『呵呵呵，這裡可不是個敘舊
[LINE_ADVANCE]
　的好地方，前面的路上有個
[LINE_ADVANCE]
　小鎮，我們還是先離開這個
[PAGE_BREAK]
　危險的山崖，去那裡好好休
[LINE_ADVANCE]
　息一下吧！』
[LINE_ADVANCE]
[索爾]
『我同意！大家上路吧！』
[END]
```
