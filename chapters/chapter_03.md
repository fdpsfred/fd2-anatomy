# 第 3 章 — 往塞拉村途中

索爾一行人想請塞拉村的祭司治療悠妮的失憶症，在村外的橋上看見一群士兵追殺鐵諾，決定出手相救。
追兵是禁衛軍統領葛雷派來的，起因是他和鐵諾三年前爭奪一名女孩；葛雷在第 9、10 章的對話中還會提到。
戰鬥結束時鐵諾還活著，就會加入隊伍。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 0x02 | 鐵諾 | 結尾對話之後（0x231AF） | 過關時單位 6（鐵諾）沒有陣亡（0x2312B-0x23137） |

加入的鐵諾由角色基礎值建立：等級 4，帶著短劍與布衣。他在這場戰鬥中的狀態與道具不會帶過來。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 7 筆，共 40 筆。群組 1 在開場的過場中放上戰場，群組 2 是第 3 回合的援軍（見[事件](#事件)）。
沒有群組 0，所以載入戰場時只有我方隊員。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 1 | 1～8 | 士兵 (0x4C) | 3 | 8 | 0 |
| 2 | 9～19 | 士兵 (0x4C) | 3 | 11 | 0 |
| 2 | 20 | 精英戰士 (0x4D) | 5 | 1 | 0 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 1 | 0 | 鐵諾 (0x02) | 4 | 1 | 1 + 0x80 |

- 敵人會主動進攻；鐵諾只接近 28 步內的敵人，找不到就休息，0x80 讓回復道具優先用在他身上。
  類別的完整說明見 [`battle.md`](../program_info/battle.md#ai-類別)，敵人的數值見 [`enemies.md`](../assets/enemies.md)。
- 紀錄 21～39 是 19 筆內容相同的士兵，出場群組是 0xFF，沒有任何函式會放。它們只是用來填滿名單，見
  [`cut_content/`](../cut_content/_index.md#排除清單) 的 C023。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (14,25) | 埋藏 | 長弓 (0x2D) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 鐵諾 (0x02) | 1 | 對話第 9 頁 |
| 3 | 士兵 (0x4C) | 1 | 藥草 (0xC0) |
| 6 | 士兵 (0x4C) | 1 | 綠寶石 (0xC9) |
| 9 | 士兵 (0x4C) | 2 | 2000 元 |
| 10 | 士兵 (0x4C) | 2 | 1500 元 |
| 11 | 士兵 (0x4C) | 2 | 藥草 (0xC0) |
| 15 | 士兵 (0x4C) | 2 | 藥草 (0xC0) |
| 20 | 精英戰士 (0x4D) | 2 | 對話第 5 頁 |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 1 筆）：

- **武器店**：短劍 (0x00)、闊劍 (0x01)、手斧 (0x20)、皮甲 (0x84)、法師袍 (0xA5)
- **道具店**：藥草 (0xC0)
- **神秘商店**（游標停在武器店時按 Ctrl+F2）：回復劑 (0xC1)、魔法水 (0xCE)

## 特殊機制

- **勝敗條件**：只用一般判定，見 [`field.md`](../program_info/field.md#各章的條件)。鐵諾陣亡不算戰敗。
- **鐵諾搶先打倒敵人就拿不到掉落物**：敵人被鐵諾打倒時，身上的道具與金錢會消失，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **鐵諾的攻擊可能讓敵人升級**：我方在回合的最後一次行動打傷敵人後被反擊打倒，鐵諾接著攻擊的敵人如果沒有倒下，會連升數級。
  這是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **哈諾的頭像**：第 1 章沒有讓哈諾加入時，第 3、7 頁中他的台詞會顯示索爾的頭像，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_03_init` @ 0x32E8C | 294 bytes |
| 結尾 | `fd2_chapter_03_end` @ 0x230F2 | 202 bytes |

開場的最後幾步（從顯示第 3 頁對話起，0x3312D）與結尾的最後一步（改成下一章，0x2328A）借用第 5 章的函式中相同的程式碼，不算在大小內。

### 開場函式

1. 初始化戰場：`fd2_init_battle_state_for_chapter`。
2. 把視窗捲到隊伍所在的南端：`fd2_pan_cursor_and_window(3, 0x11)`，停 200 毫秒，顯示第 0 頁對話。
3. 隊員（單位 0～5；哈諾沒有加入時只有五人，單位 5 空著）一起轉向上方：`fd2_cutscene_event_trigger(0x12)`。
4. 放置出場群組 1，也就是鐵諾與八名士兵：`fd2_place_spawn_group_and_dump_tmp(1)`。
5. 把視窗捲到橋上：`fd2_pan_cursor_and_window(3, 6)`，停 200 毫秒。
6. 鐵諾往下走 6 格，再左右張望：`fd2_cutscene_event_trigger(0x11)`，顯示第 1 頁對話。
7. 八名士兵往下追 5 格，鐵諾跳一下，再轉身面向他們：`fd2_cutscene_event_trigger(0x13)`，顯示第 2 頁對話。
8. 把視窗捲回南端：`fd2_pan_cursor_and_window(3, 0x11)`，顯示第 3 頁對話。
9. 所有單位轉回面向下方，游標移到索爾：`fd2_clear_all_chars_facing`、`fd2_pan_cursor_to_char(0)`。

### 結尾函式

1. 把戰場上的成長寫回隊伍名單：`fd2_save_runtime_char_to_template`。
2. 檢查鐵諾是否陣亡：`fd2_check_char_is_dead(6)`。
   - 陣亡：只顯示第 6 頁對話。
   - 活著：畫面變暗，把單位 0～6 擺到地圖北端、視窗移到 (2,0)，再淡入（`fd2_setup_chars_and_camera_for_intro`）。
     位置與面向取自 `data_fd2_chapter_ch03_end_scene_char_pos_x_table`（0x520BA）、`data_fd2_chapter_ch03_end_scene_char_pos_y_table`（0x520C1）與
     `data_fd2_chapter_ch03_end_scene_char_facing_table`（0x520C8），各 7 bytes。
     接著顯示第 7 頁對話，再讓鐵諾加入：`fd2_init_runtime_char_from_base_growth(2)`。
3. 目前章節改成第 4 章。

### 對話頁的來源

文字在 FDTXT.DAT 第 3 筆，共 10 頁。

| 頁 | 顯示的時機 | 位置 |
|---|---|---|
| 0～3 | 開場，依序顯示 | 0x32ED3、0x32F3B、0x32F76、0x33133 |
| 4 | 第 3 回合的援軍登場後 | 0x34535 |
| 5 | 精英戰士（紀錄 20）被擊倒 | 0x1AC49 |
| 6 | 結尾，鐵諾已陣亡 | 0x23158 |
| 7 | 結尾，鐵諾活著 | 0x231A5 |
| 8 | 不會顯示，見 [`story.md`](../cut_content/story.md#c017-前六章不會出現的索爾台語台詞) | — |
| 9 | 鐵諾（紀錄 0）被擊倒 | 0x1AC49 |

## 事件

觸發條件在 FDFIELD.DAT 第 7 筆，觸發的方式見 [`field.md`](../program_info/field.md#劇情事件怎麼觸發)。
這一章只有一個回合事件，沒有踩格與調查事件；擊倒單位只會掉落道具、金錢或顯示對話，不會呼叫事件函式。

| 觸發時機 | 編號 | 函式 | 內容 |
|---|---|---|---|
| 第 3 回合我方行動前 | 0x09 | `fd2_chapter_event_handler_09__ch3_reinforcement` @ 0x344C2 | 鐵諾活著時，放置出場群組 2，視窗先後捲到地圖北端與南端，再顯示第 4 頁對話 |

援軍分成兩路：紀錄 9～14 的六名士兵從北端來，紀錄 15～20 的五名士兵與精英戰士從南端來，也就是隊伍出發的地方。
鐵諾在第 3 回合開始前就陣亡時，整個事件都跳過（0x344D8），援軍與第 4、5 頁對話都不會出現。
在第 2 回合結束前打倒開場的八名士兵就直接過關，也看不到援軍與第 4、5 頁對話。

## 對話

### Page 0

```text
[希莉亞]
『過了這座橋，就快到以醫術
[LINE_ADVANCE]
　聞名的賽拉村了。這村子中
[LINE_ADVANCE]
　的祭司醫療法術非常神奇，
[PAGE_BREAK]
　應該能治好悠妮的失憶症。
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『希望如此‥咦‥』
[END]
```

### Page 1

```text
[鐵諾]
『‥呼，這回大概是追不上了
[LINE_ADVANCE]
　‥‥』
[END]
```

### Page 2

```text
[士兵]
『鐵諾，總算追上你了吧！
[LINE_ADVANCE]
　這下子看你怎麼逃！』
[LINE_ADVANCE]
[鐵諾]
『你們到底和我有什麼仇恨，
[LINE_ADVANCE]
　非得要殺死我不可？！』
[LINE_ADVANCE]
[士兵]
『若你能活到我們隊長趕到的
[LINE_ADVANCE]
　時候，你再自己去問他吧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[鐵諾]
『可惡！我和你們拼了！』
[END]
```

### Page 3

```text
[希莉亞]
『唉呀！看，橋上有人準備要
[LINE_ADVANCE]
　打架耶！』
[LINE_ADVANCE]
[索爾]
『以多打少，這太不公平了！
[LINE_ADVANCE]
　走，亞雷斯，我們去幫那個
[LINE_ADVANCE]
　落單的人！』
[LINE_ADVANCE]
[亞雷斯]
『索爾，我們還沒搞清楚這是
[LINE_ADVANCE]
　怎麼一回事，這太‥』
[LINE_ADVANCE]
[索爾]
『看那些士兵蠻不講理的樣子
[LINE_ADVANCE]
　，就知道他一定是好人！
[LINE_ADVANCE]
　亞雷斯，你到底去不去？』
[LINE_ADVANCE]
[亞雷斯]
『去，去！我總不能看著你一
[LINE_ADVANCE]
　個人去拼命，認識你算我倒
[LINE_ADVANCE]
　楣！』
[LINE_ADVANCE]
[希莉亞]
『我也去！我也去！』
[LINE_ADVANCE]
[哈諾]
『既然如此，那麼大家都去吧
[LINE_ADVANCE]
　！走囉！』
[END]
```

### Page 4

```text
[精英戰士]
『鐵諾，你果然很耐命！怪不
[LINE_ADVANCE]
　得頭子一定要我親自來看看
[LINE_ADVANCE]
　‥‥不過，你的好運也到此
[PAGE_BREAK]
　為止了！』
[LINE_ADVANCE]
[鐵諾]
『如果不是這些年輕人幫忙的
[LINE_ADVANCE]
　話，我早就沒命了！不過既
[LINE_ADVANCE]
　然我還活著，我還是要問你
[PAGE_BREAK]
　一個問題﹕到底是誰命令你
[LINE_ADVANCE]
　來殺我？』
[LINE_ADVANCE]
[精英戰士]
『告訴你也不要緊，是葛雷大
[LINE_ADVANCE]
　人命令我們來除掉你的！』
[LINE_ADVANCE]
[希莉亞]
『葛雷？那個心胸狹窄的禁衛
[LINE_ADVANCE]
　軍統領？是為了三年前爭奪
[LINE_ADVANCE]
　卡蘿那女孩的事吧！』
[LINE_ADVANCE]
[鐵諾]
『妳‥妳怎麼會知道這件事？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[希莉亞]
『秘密！不過你可以放心，我
[LINE_ADVANCE]
　們都會幫你的。』
[LINE_ADVANCE]
[精英戰士]
『可惡！幫他的都得死，何況
[LINE_ADVANCE]
　你們已經知道了這個秘密，
[LINE_ADVANCE]
　那就別怪我不留情！給我殺
[LINE_ADVANCE]
　！』
[END]
```

### Page 5

```text
[精英戰士]
『我竟然會敗在一批小鬼的手
[LINE_ADVANCE]
　下‥‥葛雷大人‥‥』
[END]
```

### Page 6

```text
[索爾]
『真遺憾，我們已經盡力了，
[LINE_ADVANCE]
　結果還是幫不了他‥‥』
[LINE_ADVANCE]
[希莉亞]
『也好，讓他到地下和愛人相
[LINE_ADVANCE]
　聚，也不用再四處躲避別人
[LINE_ADVANCE]
　的追殺‥‥』
[LINE_ADVANCE]
[亞雷斯]
『希莉亞，妳的真實身份究竟
[LINE_ADVANCE]
　是什麼？』
[LINE_ADVANCE]
[希莉亞]
『秘密！總之，我們安葬他之
[LINE_ADVANCE]
　後就趕快離開這裡吧，要不
[LINE_ADVANCE]
　然的話，麻煩可能還在後頭
[PAGE_BREAK]
　呢！』
[LINE_ADVANCE]
[索爾]
『就這麼辦吧！』
[END]
```

### Page 7

```text
[鐵諾]
『多謝各位的幫助，我才能逃
[LINE_ADVANCE]
　過這次追殺。不過葛雷是不
[LINE_ADVANCE]
　會就此罷手的，我在這片土
[PAGE_BREAK]
　地上，還是找不到安居之所
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[希莉亞]
『那你可以加入我們啊！像你
[LINE_ADVANCE]
　這樣老練的戰士，對我們來
[LINE_ADVANCE]
　說是不可多得的伙伴，而我
[PAGE_BREAK]
　們一群人在一起，我保證葛
[LINE_ADVANCE]
　雷不敢隨便對你下手。』
[LINE_ADVANCE]
[鐵諾]
『小姐，妳為什麼會知道這些
[LINE_ADVANCE]
　事，我‥』
[LINE_ADVANCE]
[希莉亞]
『秘密！反正你加入我們就是
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[索爾]
『哼！一副故作神秘的樣子，
[LINE_ADVANCE]
　真是個古靈精怪的丫頭。』
[LINE_ADVANCE]
[希莉亞]
『你說什麼？我可是在為你們
[LINE_ADVANCE]
　增加有力的伙伴呢！』
[LINE_ADVANCE]
[索爾]
『不希罕！』
[LINE_ADVANCE]
[鐵諾]
『我已經決定了，如果各位不
[LINE_ADVANCE]
　嫌棄我的話，以後就請多多
[LINE_ADVANCE]
　關照。』
[LINE_ADVANCE]
[亞雷斯]
『歡迎！不過，我們還是趕快
[LINE_ADVANCE]
　離開此地，剩下的事以後再
[LINE_ADVANCE]
　說了！』
[LINE_ADVANCE]
[哈諾]
『說得對，我們上路吧！』
[END]
```

### Page 8

```text
[索爾]
『這‥‥這是什麼碗糕！』
[END]
```

### Page 9

```text
[鐵諾]
『卡蘿那‥‥‥！』
[END]
```
