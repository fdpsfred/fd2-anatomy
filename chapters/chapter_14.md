# 第 14 章 — 平原的會戰

一大群獸人在蘭迪平原上休息，索爾一行主動前去襲擊。戰後審問俘虜，得知獸人奉首領薩卡之命在此集結，準備攻打哈斯米爾，
而薩卡正率領另一隊前往拉卡湖攻打豹人族。眾人決定趕去看看，必要時支援豹人族。

## 加入角色

沒有。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 40 筆，共 70 筆。各出場群組的時機：

- 群組 0：載入戰場時，51 名敵人一次放好。戰鬥中沒有援軍。
- 群組 1：結尾函式放置（0x2391B），是戰後受審的俘虜，不參加戰鬥。

紀錄 6～10、57～69 的群組是 0xFF，沒有任何函式放置。6～10 是五名獸人，見
[cut_content/story.md 的 C075](../cut_content/story.md#c075-第-14-章沒有出場的五名獸人)；57～69 是盜賊 (0x60)，只是填滿名單的空位，見
[cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 8 完全不行動，見 [battle.md](../program_info/battle.md#ai-類別)；事件會在戰鬥中把它改掉，見[事件](#事件)。單位的數值見
[enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0～5、23～24 | 獸人隊長 (0x67) | 17 | 8 | 8 |
| 0 | 11～22、25～33、47～50 | 獸人 (0x66) | 17 | 25 | 8 |
| 0 | 34～35、41～46 | 黑暗射手 (0x58) | 7 | 8 | 8 |
| 0 | 36～40 | 黑暗法師 (0x5B) | 7 | 5 | 8 |
| 0 | 51～55 | 黑暗僧侶 (0x5E) | 7 | 5 | 8 |
| 1 | 56 | 獸人 (0x66) | 5 | 1 | 8 |

戰場上的單位編號：0～0xF 是我方隊員，隊伍不滿 16 人時後面的編號空著；0x10～0x42 依紀錄順序是群組 0 的 51 名敵人；0x43 是俘虜。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (17,30) | 埋藏 | 閃電鎚 (0x26) |

這一格的地形類別是 1，大多數職業走不進去（見 [movement_cost.md](../assets/tables/movement_cost.md)）。這時的隊員中，只有會飛的米亞斯多德，
以及已經轉職成龍騎士的亞雷斯、洛娜、萊汀走得到。

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 1 | 獸人隊長 (0x67) | 0 | 2000 元 |
| 2 | 獸人隊長 (0x67) | 0 | 6000 元 |
| 17 | 獸人 (0x66) | 0 | 8000 元 |
| 25 | 獸人 (0x66) | 0 | 5000 元 |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 12 筆）：

- **武器店**：戰士劍 (0x05)、惡魔之矛 (0x19)、巨斧 (0x24)、巨弓 (0x2F)、忍者裝 (0x89)、合金鎖甲 (0x94)、聖者袍 (0xA8)、鬥士服 (0xAE)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻劑 (0xC5)
- **神秘商店**（游標停在出口時按 Shift+F3）：再生藥 (0xC2)、飛龍卵 (0xCD)

## 特殊機制

- **勝敗條件**：只用一般判定，敵人全滅就過關，索爾陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
- **敵人一開始都在休息**：有人踩到平原上的一條線之前，敵人不會移動也不會攻擊，最多在受到近身攻擊時反擊（黑暗射手拿弓，不會反擊）；
  攻擊他們也不會叫醒任何人。
  這條線由 16 格組成，從 (30,16) 往左下延伸到 (18,30)，把我方的出發地與敵營隔開。走路的單位一定要踩過它才走得到敵人那裡；
  會飛的單位可以從線的兩端，飛過走路過不去的地形繞開，用傳送術越過去也不會叫醒敵人。踩到線以後，全部敵人從當回合的敵方行動起主動進攻。
- **原版 bug**：逐一操作單位時，踩到這條線的如果是當回合最後一個能行動的單位，敵人不會醒來，之後要再有人踩上去才會發生；
  用「行軍」移動則不會遺失。見
  [known_bugs.md](../program_info/known_bugs.md#17-當回合最後一個單位踩到的事件會遺失)。
- **原版 bug**：帶錢的四名敵人死於中毒時，錢拿不到，見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：凱麗不在隊伍中時，她在第 0 頁的台詞會顯示索爾的頭像；哈諾不在隊伍中時，他在第 3 頁的台詞也一樣。見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_14_init` @ 0x3347C | 29 bytes |
| 結尾 | `fd2_chapter_14_end` @ 0x238DC | 225 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式在 0x33497 跳到第 12 章的開場函式（0x3344D），再經第 7 章的（0x33206）
接到第 5 章的（0x33140）結束。這些共用的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。我方隊員在地圖的右下方。
2. `fd2_pan_cursor_and_window(0x14, 0x14)` 把視窗左上角移到 (20,20)。
3. 顯示第 0 頁：凱麗發現休息中的獸人，眾人決定小心接近。
4. `fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_place_spawn_group_and_dump_tmp(1)` 放置俘虜（單位 0x43），位置是 (18,13)；那一格有我方單位時，改放在最近的空格。
2. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0xF 排在俘虜的下方與左右兩側，面向他，視窗左上角移到 (12,10)，
   再恢復亮度。x、y 與面向取自 `data_fd2_chapter_ch14_end_scene_char_pos_x_table` @ 0x52153、
   `data_fd2_chapter_ch14_end_scene_char_pos_y_table` @ 0x52163 與 `data_fd2_chapter_ch14_end_scene_char_facing_table` @ 0x52173，各 16 bytes。
3. 顯示第 2 頁：審問俘虜，索爾答應放他走。
4. 關掉游標，`fd2_cutscene_event_trigger(0x2F)`：俘虜往上走 4 格，離開畫面。過關時如果有單位站在 (18,13)，
   他可能停在畫面最上面一列，之後眾人討論時還站在那裡，這是原版的 bug，見 [known_bugs.md](../program_info/known_bugs.md#60-第-14-章結尾放走的獸人停在畫面內)。
5. 顯示第 3 頁：眾人討論獸人的動機，決定前往拉卡湖。
6. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
7. `data_fd2_chapter_current_chapter_id` 加 1，進入第 15 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 14 筆，共 4 頁。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0 | 開場函式 | 0x33464 |
| 1 | 第一次有單位踩到事件格，事件 0x0A | 0x34E76 |
| 2、3 | 結尾函式 | 0x23961、0x2399C |

## 事件

戰場設定是 FDFIELD.DAT 第 40 筆，只有一個踩格事件，沒有回合、調查寶物格與擊倒的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x0A | 單位走過 (30,16)～(30,18)、(29,19)、(28,20)、(27,21)、(27,22)、(26,23)、(25,24)、(24,25)、(23,26)、(22,27)、(21,28)、(20,29)、(19,30)、(18,30) 之中任何一格，行動完之後 | `fd2_chapter_event_handler_0a__ch14_first_time` @ 0x34E3B | 把單位 0x10～0x47 改成 AI 類別 0（主動找對手攻擊），再顯示第 1 頁：獸人發現有人接近，隊長叫醒全軍；說話的獸人與隊長已經倒下也照樣說話，這是原版的 bug，見 [known_bugs.md](../program_info/known_bugs.md#58-倒下的人照樣說話)。只發生一次（章節事件狀態的第 0x10 項）。範圍比實際的敵人多出 0x43～0x47 五個編號，這時還沒有單位 |

## 對話

### Page 0

```text
[凱麗]
『看到了！
[LINE_ADVANCE]
　那裡有一大群獸人，
[LINE_ADVANCE]
　好像還在休息呢！』
[LINE_ADVANCE]
[索爾]
『好極了，
[LINE_ADVANCE]
　我們去叫醒牠們！』
[LINE_ADVANCE]
[哈瓦特]
『別太猴急，小子！
[LINE_ADVANCE]
　我們先小心接近，
[LINE_ADVANCE]
　再伺機而動！』
[LINE_ADVANCE]
[亞雷斯]
『好，我們上吧！』
[END]
```

### Page 1

```text
[獸人]
『吼嗚！
[LINE_ADVANCE]
　注意，有人接近了！』
[LINE_ADVANCE]
[獸人隊長]
『通通給我醒來！開打了！』
[LINE_ADVANCE]
[獸人隊長]
『咦？對手呢？
[LINE_ADVANCE]
　怎麼都是一堆小鬼頭‥‥』
[LINE_ADVANCE]
[獸人隊長]
『管他的，知道我們大軍在此
[LINE_ADVANCE]
　集結而還敢接近的，
[LINE_ADVANCE]
　一定不是一般的小鬼，
[PAGE_BREAK]
　先打了再說！』
[END]
```

### Page 2

```text
[索爾]
『你們來這裡幹什麼？
[LINE_ADVANCE]
　想要命的話就趕快說！』
[LINE_ADVANCE]
[獸人]
『‥我‥我不知道啊，
[LINE_ADVANCE]
　首領薩卡大人‥
[LINE_ADVANCE]
　四天前命令我們在此集結，
[PAGE_BREAK]
　準備‥準備攻打精靈族的都
[LINE_ADVANCE]
　城哈斯米爾，
[LINE_ADVANCE]
　有一隊伙伴已經先去了，
[PAGE_BREAK]
　到現在還沒回來，結果‥
[LINE_ADVANCE]
　結果你們就先來了‥‥』
[LINE_ADVANCE]
[亞雷斯]
『笨蛋，那一隊早就被我們宰
[LINE_ADVANCE]
　光了！那麼，你們的首領薩
[LINE_ADVANCE]
　卡為何要攻打哈斯米爾？
[PAGE_BREAK]
　趕快說清楚！』
[LINE_ADVANCE]
[獸人]
『‥這‥這‥我也不太清楚，
[LINE_ADVANCE]
　只記得首領吩咐隊長的時候
[LINE_ADVANCE]
　有提到要殺光精靈族以及務
[PAGE_BREAK]
　必要搶到寶物，其它的我就
[LINE_ADVANCE]
　沒聽清楚了‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『什麼寶物？』
[LINE_ADVANCE]
[獸人]
『‥哎，我怎麼可能知道‥‥
[LINE_ADVANCE]
　求你們饒了我吧，我保證不
[LINE_ADVANCE]
　會回去向首領通風報信‥』
[LINE_ADVANCE]
[索爾]
『好吧，
[LINE_ADVANCE]
　再回答我們一個問題，
[LINE_ADVANCE]
　我們就放你走。
[PAGE_BREAK]
　你們的首領薩卡現在
[LINE_ADVANCE]
　在哪裡？』
[LINE_ADVANCE]
[獸人]
『首領啊‥他應該是率領另一
[LINE_ADVANCE]
　隊到拉卡湖去攻打豹人族了
[LINE_ADVANCE]
　如果沒錯的話，他應該還在
[PAGE_BREAK]
　那一帶才對。
[LINE_ADVANCE]
　‥‥我知道的都告訴你們了
[LINE_ADVANCE]
　可以放我走了吧？』
[LINE_ADVANCE]
[索爾]
『好，你可以走了！
[LINE_ADVANCE]
　快滾吧！』
[LINE_ADVANCE]
[獸人]
『謝‥謝謝！』
[END]
```

### Page 3

```text
[亞雷斯]
『索爾，你怎麼可以未經大家
[LINE_ADVANCE]
　的同意就放他走呢！』
[LINE_ADVANCE]
[貝克威]
『不要緊，我們需要的都已經
[LINE_ADVANCE]
　知道了，不過情況好像更加
[LINE_ADVANCE]
　麻煩了‥‥』
[LINE_ADVANCE]
[哈諾]
『獸人族是吃了什麼熊心豹子
[LINE_ADVANCE]
　膽，竟敢同時攻打精靈族和
[LINE_ADVANCE]
　豹人族！』
[LINE_ADVANCE]
[希莉亞]
『我看啊，一定是有人在背後
[LINE_ADVANCE]
　指使，不然獸人族那來這麼
[LINE_ADVANCE]
　大的膽量。』
[LINE_ADVANCE]
[珊]
『豹人族的戰鬥力在這大陸的
[LINE_ADVANCE]
　幾個種族中雖然也是數一數
[LINE_ADVANCE]
　二的，但這種規模的攻擊他
[PAGE_BREAK]
　們也未必擋得住，我們還是
[LINE_ADVANCE]
　先去拉卡湖看看吧，
[LINE_ADVANCE]
　必要時還可以支援他們。』
[LINE_ADVANCE]
[貝克威]
『拉卡湖離此地不遠，途中好
[LINE_ADVANCE]
　像有個小村落，我們可以先
[LINE_ADVANCE]
　在那裡休息一下。』
[LINE_ADVANCE]
[索爾]
『那我們還等什麼？走吧！』
[END]
```
