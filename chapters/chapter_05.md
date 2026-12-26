# 第 5 章 — 塞拉村

盜賊團首領卡特那率眾洗劫塞拉村。索爾一行趕到時，村中的瑪琳請他們幫忙打退盜賊。戰後眾人得知神術治不了悠妮的失憶症；
瑪琳提議到南部的大港普里茲找賢者約拿，並與眾人同行。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 瑪琳 (0x0A) | 開場登場，戰鬥中就由玩家操作；過關後正式加入隊伍（0x2327D） | 無條件。她在戰鬥中得到的等級、經驗值與道具都會保留；陣亡時仍會加入，但要到教會復活 |

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 13 筆，共 50 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 1：開場函式放置（0x330A4）。
- 群組 2：第 4 回合友軍行動前，由事件 0x0F 放置（0x3464B）。
- 群組 3：第 7 回合敵方行動前，由事件 0x10 放置（0x346A2）。

紀錄 45～49 的群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；2 移動後打得到對手才出擊，否則留在原地；加 0x80 的會優先得到回復道具，見
[battle.md](../program_info/battle.md#ai-類別)。事件會在戰鬥中改變類別，見[事件](#事件)。單位的數值見
[enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0～4、6～10、12～16 | 盜賊 (0x60) | 7 | 15 | 2 |
| 0 | 5 | 卡特那 (0x75) | 8 | 1 | 2 + 0x80 |
| 0 | 11、17 | 盜賊頭目 (0x61) | 7 | 2 | 2 |
| 0 | 18～22 | 盜賊 (0x60) | 7 | 5 | 0 |
| 0 | 23 | 盜賊頭目 (0x61) | 7 | 1 | 0 |
| 0 | 24～25 | 魔法師 (0x5A) | 6 | 2 | 0 |
| 0 | 26～27 | 魔法師 (0x5A) | 6 | 2 | 2 |
| 0 | 28 | 僧侶 (0x5D) | 7 | 1 | 2 |
| 0 | 29 | 僧侶 (0x5D) | 7 | 1 | 0 |
| 3 | 41～44 | 獸人 (0x66) | 7 | 4 | 0 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 30～33 | 士兵 (0x44) | 7 | 4 | 2 + 0x80 |
| 2 | 35～40 | 騎兵 (0x45) | 7 | 6 | 0 + 0x80 |

我方（由玩家操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 1 | 34 | 瑪琳 (0x0A) | 6 | 1 | 0 |

戰場上的單位編號：0～6 是我方隊員（鐵諾或哈諾沒有加入隊伍時單位 6 空著，兩人都沒有加入時單位 5 也空著，0x10AE1～0x10B13），7～0x28 是紀錄 0～33，0x29 是瑪琳，0x2A～0x2F 是騎兵，0x30～0x33 是獸人。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (28,13) | 寶箱 | 10000 元 |
| 1 | (27,7) | 寶箱 | 回復劑 (0xC1) |
| 2 | (8,11) | 寶箱 | 長劍 (0x02) |
| 3 | (0,11) | 寶箱 | 力量藥水 (0xC6) |
| 4 | (31,21) | 埋藏 | 淬毒刀 (0x0E) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 盜賊 (0x60) | 0 | 1000 元 |
| 5 | 卡特那 (0x75) | 0 | 事件 0x13 |
| 7 | 盜賊 (0x60) | 0 | 回復劑 (0xC1) |
| 11 | 盜賊頭目 (0x61) | 0 | 5000 元 |
| 12 | 盜賊 (0x60) | 0 | 2000 元 |
| 17 | 盜賊頭目 (0x61) | 0 | 紅寶石 (0xCA) |
| 18 | 盜賊 (0x60) | 0 | 解毒劑 (0xC4) |
| 22 | 盜賊 (0x60) | 0 | 解毒劑 (0xC4) |
| 23 | 盜賊頭目 (0x61) | 0 | 5000 元 |
| 27 | 魔法師 (0x5A) | 0 | 綠寶石 (0xC9) |
| 41～44 | 獸人 (0x66) | 3 | 每個各一顆紅寶石 (0xCA) |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 3 筆）：

- **武器店**：闊劍 (0x01)、長劍 (0x02)、刺矛 (0x14)、騎槍 (0x15)、硬皮甲 (0x85)、環狀甲 (0x90)
- **道具店**：藥草 (0xC0)、回復劑 (0xC1)、解毒劑 (0xC4)
- **神秘商店**（游標停在道具店時按 Shift+F4）：力量藥水 (0xC6)、耐力藥水 (0xC7)、速度藥水 (0xC8)、生命之實 (0x5E)

## 特殊機制

- **勝敗條件**：只用一般判定，敵人全滅就過關，索爾陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
- **敵人會逃走**：打倒卡特那之後盜賊團撤退，獸人則在第 8 回合撤退。逃離戰場的敵人等同陣亡，不妨礙過關，但身上的道具與金錢就拿不到了
  （0x13D8D）。盜賊團中紀錄 6～17 逃往 (21,0)，其餘逃往 (38,8)；四個獸人各自逃往 (38,8)、(0,8)、(14,22)、(21,22)，也就是他們出場的地方。
- **原版 bug**：卡特那死於中毒時，盜賊不會撤退，見 [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：第 4 回合騎兵進場時，可能與停在那裡的單位疊在同一格，見
  [known_bugs.md](../program_info/known_bugs.md#23-援軍出場時與別的單位疊在同一格)。
- **原版 bug**：士兵或騎兵打倒敵人時，敵人身上的道具與金錢會消失；打倒卡特那的事件仍會發生。見
  [known_bugs.md](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **原版 bug**：士兵或騎兵攻擊敵人時，偶爾會讓那個敵人連升數級，見
  [known_bugs.md](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **原版 bug**：第 8 回合獸人決定逃走時，悠妮會短暫顯示成亞雷斯，見
  [known_bugs.md](../program_info/known_bugs.md#34-第-5-章悠妮變成亞雷斯)。
- **原版 bug**：哈諾沒有加入隊伍時，他在第 2、9 頁的台詞會顯示索爾的頭像，見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_05_init` @ 0x33049 | 258 bytes |
| 結尾 | `fd2_chapter_05_end` @ 0x231F9 | 157 bytes |

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. 顯示第 0 頁：卡特那與士兵對話。
3. `fd2_pan_cursor_and_window(3, 3)` 把視窗左上角移到 (3,3)，等 200 毫秒。
4. `fd2_place_spawn_group_and_dump_tmp(1)` 讓瑪琳在 (9,8) 出場，重畫畫面後再等 200 毫秒。
5. `fd2_cutscene_event_trigger(0x16)`：瑪琳往下走 1 格，再往右走 2 格。
6. 顯示第 1 頁：瑪琳斥責卡特那。
7. `fd2_pan_cursor_and_window(8, 0xE)` 把視窗左上角移到 (8,14)，靠近地圖下緣。我方隊員站在最底一列 (y = 22)，這時還在畫面外。
8. `fd2_cutscene_event_trigger(0x15)`：我方隊員從畫面下方走進來。單位 0～6 先一起往上走 1 格，接著單位 0～3 再走 1 格，最後索爾再走 1 格。
9. 顯示第 2 頁：瑪琳請索爾一行幫忙。
10. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～6 排到指定的位置與面向，瑪琳（單位 0x29）放在 (12,8) 面向下方，
   視窗左上角移到 (6,4)，再恢復亮度。單位 0～6 的 x、y 與面向取自 `data_fd2_chapter_ch05_end_scene_char_pos_x_table` @ 0x520CF、
   `data_fd2_chapter_ch05_end_scene_char_pos_y_table` @ 0x520D6 與 `data_fd2_chapter_ch05_end_scene_char_facing_table` @ 0x520DD，各 7 bytes。
2. 顯示第 9 頁。
3. `fd2_init_runtime_char_from_base_growth(0x0A)` 把瑪琳加入隊伍名單。
4. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
5. `data_fd2_chapter_current_chapter_id` 加 1，進入第 6 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 5 筆，共 12 頁：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0、1、2 | 開場函式 | 0x33077、0x330EC、0x33133 |
| 3 | 第 3 回合，事件 0x0E | 0x34627 |
| 4 | 第 4 回合，事件 0x0F | 0x34691 |
| 5 | 第 7 回合，事件 0x10 | 0x346C1 |
| 6、7 | 第 8 回合，事件 0x11，兩頁之間獸人跳一下 | 0x346FF、0x34711 |
| 8 | 打倒卡特那，事件 0x13 | 0x34755 |
| 9 | 結尾函式 | 0x23273 |
| 10 | 不會顯示，見 [cut_content 的 C017](../cut_content/story.md#c017-前六章不會出現的索爾台語台詞) | — |
| 11 | 緊接第 8 頁，盜賊團（單位 7～0x24）還有人活著時才顯示 | 0x347A4 |

## 事件

戰場設定是 FDFIELD.DAT 第 13 筆，有四個回合事件與一個擊倒事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x0E | 第 3 回合敵方行動前 | `fd2_chapter_event_handler_0e__ch5_dialog_with_state` @ 0x345EA | 四名士兵（0x25～0x28）與紀錄 6～17 的盜賊、盜賊頭目（0x0D～0x18）改成 AI 類別 0，開始主動進攻。顯示第 3 頁 |
| 0x0F | 第 4 回合友軍行動前 | `fd2_chapter_event_handler_0f__ch5_dialog_with_state` @ 0x3462E | 在 (21,0) 放置群組 2 的六名騎兵，視窗左上角移到 (14,0)，以過場腳本 0x17 讓他們散開。卡特那與紀錄 0～4 的盜賊（7～0x0C）、紀錄 26～28 的魔法師與僧侶（0x21～0x23）改成 AI 類別 0。顯示第 4 頁 |
| 0x10 | 第 7 回合敵方行動前 | `fd2_chapter_event_handler_10__ch5_dialog` @ 0x34696 | 放置群組 3 的四個獸人，顯示第 5 頁。獸人當回合就會行動 |
| 0x11 | 第 8 回合敵方行動前 | `fd2_chapter_event_handler_11__ch5_dialog_with_state` @ 0x346C8 | 四個獸人（0x30～0x33）改成 AI 類別 7，不再攻擊，走向各自的出口離場。顯示第 6 頁，播放過場腳本 0x18，再顯示第 7 頁 |
| 0x13 | 打倒卡特那 | `fd2_chapter_event_handler_13__ch5_boss_defeat` @ 0x34716 | 群組 0 的全部敵人（7～0x24）改成 AI 類別 7，走向各自的出口離場。顯示第 8 頁，還有人活著時再顯示第 11 頁 |

事件 0x0E 與 0x0F 不檢查卡特那是否還活著：如果在它們發生之前就打倒她，已經開始撤退的這幾個單位會改回主動進攻，她也照樣說第 3、4 頁的台詞。
依移動距離推論，正常遊玩來不及在這之前走到她面前打倒她，所以不會遇到，見
[known_bugs.md](../program_info/known_bugs.md#58-倒下的人照樣說話)。

**原版 bug**：事件 0x11 也不檢查。四個獸人在第 8 回合敵方行動之前就都被打倒，而戰鬥還沒結束時，第 6、7 頁仍會由獸人說話，見同一項。

## 對話

### Page 0

```text
[卡特那]
『喔呵呵呵！
[LINE_ADVANCE]
　擺平了這些士兵，
[LINE_ADVANCE]
　塞拉村就是我的啦！』
[LINE_ADVANCE]
[士兵]
『別作夢了！我們的援軍再過
[LINE_ADVANCE]
　一會兒就到了，等著瞧吧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[卡特那]
『那就要看你們能不能活到那
[LINE_ADVANCE]
　個時候了！』
[END]
```

### Page 1

```text
[瑪琳]
『可惡的強盜，連這個神聖的
[LINE_ADVANCE]
　村莊都敢侵犯，我不會放過
[LINE_ADVANCE]
　你們的！』
[LINE_ADVANCE]
[卡特那]
『小女孩來湊什麼熱鬧，
[LINE_ADVANCE]
　若不想受傷就快回家去！』
[LINE_ADVANCE]
[瑪琳]
『可惡，妳敢輕視我！
[LINE_ADVANCE]
　我的護衛們很快就到了，
[LINE_ADVANCE]
　那時後就‥‥』
[END]
```

### Page 2

```text
[希莉亞]
『哎呀呀呀！果然出事了！』
[LINE_ADVANCE]
[哈諾]
『好大群的盜賊啊！這下子有
[LINE_ADVANCE]
　得打了‥』
[LINE_ADVANCE]
[卡特那]
『喔呵呵呵！這些就是妳的護
[LINE_ADVANCE]
　衛嗎？怎麼看起來都是些小
[LINE_ADVANCE]
　毛頭？』
[LINE_ADVANCE]
[瑪琳]
『這個‥‥』
[LINE_ADVANCE]
[索爾]
『誰是小毛頭！老女人，
[LINE_ADVANCE]
　妳說話最好小心點！』
[LINE_ADVANCE]
[卡特那]
『不知死活的小鬼，讓你吃些
[LINE_ADVANCE]
　苦頭，你才會知道大姐我的
[LINE_ADVANCE]
　厲害。通通都給我殺了！』
[LINE_ADVANCE]
[瑪琳]
『喂！你們來幫個忙吧！打退
[LINE_ADVANCE]
　這個盜賊團，我可以付你們
[LINE_ADVANCE]
　不低的酬金‥‥』
[LINE_ADVANCE]
[索爾]
『要打架嗎？我興緻可高得很
[LINE_ADVANCE]
　，亞雷斯，我們上！』
[LINE_ADVANCE]
[悠妮]
『敵人數量很多，大家小心了
[LINE_ADVANCE]
　！』
[END]
```

### Page 3

```text
[卡特那]
『就幾個小鬼還打發不掉嗎？
[LINE_ADVANCE]
　好，第二隊，第三隊上！』
[END]
```

### Page 4

```text
[騎兵]
『無法無天的盜賊，竟然侵犯
[LINE_ADVANCE]
　受神所庇護的神聖之村，
[LINE_ADVANCE]
　難道不怕遭天罰嗎？
[PAGE_BREAK]
　我們王國正規軍這就來替天
[LINE_ADVANCE]
　行道！』
[LINE_ADVANCE]
[卡特那]
『你們來的正好，還來得及幫
[LINE_ADVANCE]
　你們的伙伴收屍。喔呵呵呵
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[騎兵]
『可惡，大家上啊！和這些傢
[LINE_ADVANCE]
　伙拼了！』
[END]
```

### Page 5

```text
[獸人]
『嗚吼～好吵啊！』
[LINE_ADVANCE]
[獸人]
『嗚吼～又發生什麼事了？』
[LINE_ADVANCE]
[獸人]
『嗚吼～又有人類在打架了！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[獸人]
『有趣有趣！我們再去打人少
[LINE_ADVANCE]
　的那一邊！』
[END]
```

### Page 6

```text
[獸人]
『吼‥等等，那好像是我們上
[LINE_ADVANCE]
　次遇到的那一批人耶！』
[END]
```

### Page 7

```text
[獸人]
『好可怕，不要和他們打！
[LINE_ADVANCE]
　快逃快逃！』
[END]
```

### Page 8

```text
[卡特那]
『‥啊‥我居然就這樣被一群
[LINE_ADVANCE]
　小鬼打敗了，
[LINE_ADVANCE]
　我不甘心‥‥』
[END]
```

### Page 9

```text
[瑪琳]
『多謝大家幫我們打敗盜賊，
[LINE_ADVANCE]
　我代表村中的祭司們向各位
[LINE_ADVANCE]
　致謝。
[PAGE_BREAK]
　除了我答應的酬勞外，各位
[LINE_ADVANCE]
　是否還需要任何醫療與協助
[LINE_ADVANCE]
　？相信祭司們會很樂意幫忙
[PAGE_BREAK]
　的。』
[LINE_ADVANCE]
[索爾]
『酬勞可以免啦，幫我們醫好
[LINE_ADVANCE]
　這位小姐的失憶症就可以了
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[瑪琳]
『失憶症？這個‥這種病，
[LINE_ADVANCE]
　他們恐怕是幫不上忙喔！』
[LINE_ADVANCE]
[索爾]
『為什麼？』
[LINE_ADVANCE]
[瑪琳]
『我曾跟著村中的祭司學過一
[LINE_ADVANCE]
　陣子神術，據我所知，神術
[LINE_ADVANCE]
　能醫治的都是肢骨肉體上的
[PAGE_BREAK]
　疾病，失憶症算是一種心病
[LINE_ADVANCE]
　，神術並不會對心靈記憶等
[LINE_ADVANCE]
　產生影響，所以也無從治起
[PAGE_BREAK]
　。』
[LINE_ADVANCE]
[索爾]
『嗄？那豈不是‥白忙一場了
[LINE_ADVANCE]
　？希‥希莉亞！』
[LINE_ADVANCE]
[希莉亞]
『這‥這不是我的錯啊！我本
[LINE_ADVANCE]
　來也以為祭司們醫術高超，
[LINE_ADVANCE]
　一定能治好悠妮的失憶症的
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[亞雷斯]
『索爾，現在怪希莉亞
[LINE_ADVANCE]
　也沒用，還是想想下一步該
[LINE_ADVANCE]
　怎麼做吧。』
[LINE_ADVANCE]
[悠妮]
『索爾，我也不好意思再麻煩
[LINE_ADVANCE]
　你們了，不如‥‥』
[LINE_ADVANCE]
[瑪琳]
『別急嘛！我還知道有另一個
[LINE_ADVANCE]
　方法可以醫治悠妮小姐的失
[LINE_ADVANCE]
　憶症，想不想試試看啊？』
[LINE_ADVANCE]
[索爾]
『有附帶條件吧？』
[LINE_ADVANCE]
[瑪琳]
『別說這麼難聽嘛！是這樣的
[LINE_ADVANCE]
　啦，有個叫約拿的賢者住在
[LINE_ADVANCE]
　南部的大港普里茲，他見多
[PAGE_BREAK]
　識廣，應該知道怎麼醫治悠
[LINE_ADVANCE]
　妮小姐的失憶症吧！』
[LINE_ADVANCE]
[亞雷斯]
『所以妳就‥』
[LINE_ADVANCE]
[瑪琳]
『我正好也要到普里茲港去找
[LINE_ADVANCE]
　約拿，這一帶最近都不怎麼
[LINE_ADVANCE]
　安寧，所以我想和你們結伴
[PAGE_BREAK]
　而行，如此就可以互相照顧
[LINE_ADVANCE]
　啦。你們放心，我自己有帶
[LINE_ADVANCE]
　護衛隨行，不會太麻煩你們
[PAGE_BREAK]
　的。』
[LINE_ADVANCE]
[亞雷斯]
『這樣妥當嗎？』
[LINE_ADVANCE]
[哈諾]
『既然是要治好悠妮的失憶症
[LINE_ADVANCE]
　，我想什麼辦法都值得一試
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[索爾]
『說的也是。那我們就一起去
[LINE_ADVANCE]
　找約拿吧！還有，希莉亞，
[LINE_ADVANCE]
　妳今後打算怎麼辦呢？』
[LINE_ADVANCE]
[希莉亞]
『我還是跟著你們吧，多少也
[LINE_ADVANCE]
　可以幫上一些忙。而且和你
[LINE_ADVANCE]
　們同行，總是會遇到不少有
[PAGE_BREAK]
　趣的事呢！』
[LINE_ADVANCE]
[索爾]
『這個瘋丫頭真是‥不管了，
[LINE_ADVANCE]
　我們上路吧！』
[END]
```

### Page 10

```text
[索爾]
『這‥‥這是什麼碗糕！』
[END]
```

### Page 11

```text
[盜賊]
『糟啦！首領被打倒了！快逃
[LINE_ADVANCE]
　啊！』
[END]
```
