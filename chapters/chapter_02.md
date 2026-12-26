# 第 2 章 — 羅德鎮

索爾一行人抵達馬拉大陸沿岸的羅德鎮，鎮上卻幾乎沒有人：強盜團預告要來洗劫，居民都逃走了，只剩幾名回來拿財物的村民。
打退強盜之後，一直躲在屋裡看的少女希莉亞表示知道誰能醫治悠妮的失憶症，條件是帶她一起走，於是加入隊伍。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 希莉亞 (0x08) | 結尾，第 10 頁對話之後（0x230D9） | 沒有條件，過關就加入 |

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 4 筆，共 40 筆。紀錄 23～39 都是出場群組 0xFF 的盜賊，沒有任何函式放這個群組，不會出場；
它們只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單) C023。這一章沒有載入時就放的群組 0。

「AI 類別」是電腦操縱單位的方式：0 會攻擊並主動靠近對方，4 只走向指定的格子，不攻擊。詳見
[`battle.md`](../program_info/battle.md#ai-類別)。單位的能力值見 [`enemies.md`](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 2 | 6～15 | 盜賊 (0x60) | 2 | 10 | 0 | 開場函式，第 3 頁對話之前 |
| 3 | 16～21 | 盜賊 (0x60) | 3 | 6 | 0 | 第 3 回合友軍行動前的事件 0x06 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 1 | 0、2、4 | 男村民 (0x86) | 3 | 3 | 4 | 開場函式，第 2 頁對話之前 |
| 1 | 1、3、5 | 女村民 (0x85) | 3 | 3 | 4 | 同上 |

我方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 4 | 22 | 希莉亞 (0x08) | 3 | 1 | 0 | 結尾函式，第 8 頁對話之前；這時戰鬥已經結束 |

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (19,16) | 寶箱 | 藥草 (0xC0) |
| 1 | (10,13) | 寶箱 | 旅行裝 (0x81) |
| 2 | (6,20) | 寶箱 | 綠寶石 (0xC9) |
| 3 | (21,17) | 埋藏 | 回復劑 (0xC1) |

寶物表的第 12～15 項（一個事件、光之杖、光之斧與 0 元）沒有地圖格子指到，拿不到，見
[C096](../cut_content/items.md#c096-第-12-章沒有放進地圖的四件寶物)。

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 14 | 盜賊 (0x60) | 2 | 藥草 (0xC0) |
| 16 | 盜賊 (0x60) | 3 | 藥草 (0xC0) |
| 17 | 盜賊 (0x60) | 3 | 1000 元 |

六名村民的掉落欄填的是陣亡時說的話，見[對話頁的來源](#對話頁的來源)。

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 0 筆）：

- **武器店**：布衣 (0x80)、旅行裝 (0x81)、皮甲 (0x84)、法師袍 (0xA5)
- **道具店**：藥草 (0xC0)
- **神秘商店**（游標停在酒店時按 Shift+F1）：闊劍 (0x01)、長戟 (0x16)、釘頭鎚 (0x35)、藥草 (0xC0)、回復劑 (0xC1)、皮甲 (0x84)

## 特殊機制

- **勝敗條件**：除了一般判定，六名村民（單位 5～0xA）全部陣亡也算戰敗，見 [`field.md`](../program_info/field.md#各章的條件)。
- **隱藏獎勵**：過關時六名村民都活著，會得到一瓶力量藥水 (0xC6)，放進第一個道具欄有空格的我方單位（0x22F9A）。
  只要有一名陣亡就沒有獎勵。全隊的道具欄都滿時藥水會消失，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#15-道具欄全滿時第-2-章的力量藥水消失)。
- **村民會自己走動**：開場時的目的地都在北邊，兩名往 (19,6)，一名往 (16,0)，三名往 (15,0)。第 3 回合的盜賊援軍正好從
  (15,0) 進場，事件接著把六名村民的目的地都改成東南邊的 (26,15)。
- **援軍可以避開**：在援軍出場之前打倒開場的 10 名盜賊就直接過關。這時希莉亞在結尾不會走動，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#35-結尾新登場的人沒有走進場)。例外是第 3 回合由我方最後一個能行動的單位打倒最後一名盜賊：
  援軍仍會出場，戰鬥繼續，這也是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#55-打倒最後一名敵人時援軍仍出場過關被取消)。
- **援軍可能與別的單位疊在同一格**：這也是原版的 bug，援軍停下的格子見
  [`known_bugs.md`](../program_info/known_bugs.md#23-援軍出場時與別的單位疊在同一格)。
- **哈諾的頭像**：第 1 章沒有讓哈諾加入時，第 1、3、9 頁中他的台詞會顯示索爾的頭像，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 函式 | 位址 | 大小 |
|---|---|---|
| 開場 `fd2_chapter_02_init` | 0x32D18 | 372 bytes |
| 結尾 `fd2_chapter_02_end` | 0x22F37 | 443 bytes |

開場函式最後以 `JMP`（0x32E87）跳進第 7 章開場函式，在那裡顯示第 3 頁（0x3320C），再跳進第 5 章開場函式移動游標（0x33142）；這些指令不算在大小之內。

### 開場函式

1. 載入戰場：`fd2_init_battle_state_for_chapter`。
2. 把視窗移到 (13,11)：`fd2_pan_cursor_and_window(0xD, 0xB)`。
3. 隊員從地圖東緣往西走進鎮上：`fd2_cutscene_event_trigger(9)`，再顯示第 0 頁對話。
4. 索爾往前一步，四處張望：`fd2_cutscene_event_trigger(0xA)`，再顯示第 1 頁對話。
5. 放出六名村民：`fd2_place_spawn_group_and_dump_tmp(1)`。
6. 兩名村民（單位 5、6）往下走，單位 5 東張西望，與索爾照面後，他和索爾都跳了一下：`fd2_cutscene_event_trigger(0xB)`，再顯示第 2 頁對話。
7. 把視窗移到 (6,12)：`fd2_pan_cursor_and_window(6, 0xC)`。
8. 放出 10 名盜賊：`fd2_place_spawn_group_and_dump_tmp(2)`。放的時候 `data_fd2_chapter_spawn_exact_position_flag` 是 1，
   其中六名都站在 (9,20)。
9. 這六名盜賊往北走並散開：`fd2_cutscene_event_trigger(0xC)`，再顯示第 3 頁對話。
10. 把游標移到索爾身上：`fd2_pan_cursor_to_char(0)`，戰鬥開始。

### 結尾函式

1. 檢查六名村民有沒有人陣亡（0x22F52-0x22F71）。都活著就顯示第 6 頁對話，並以 `fd2_give_item_to_first_player_char(0xC6)`
   送出力量藥水；有人陣亡就顯示第 7 頁對話。
2. 把視窗移到 (14,2)：`fd2_pan_cursor_and_window(0xE, 2)`，再放出希莉亞：`fd2_place_spawn_group_and_dump_tmp(4)`。
3. 希莉亞往下走兩格：`fd2_cutscene_event_trigger(0xE)`，再顯示第 8 頁對話。
4. 隊員（單位 0～4）跳一下：`fd2_cutscene_event_trigger(0xF)`，再顯示第 9 頁對話。
5. 把視窗移到 (14,1)：`fd2_pan_cursor_and_window(0xE, 1)`。
6. 希莉亞往左上方走到地圖上緣的 (15,0)：`fd2_cutscene_event_trigger(0x10)`，再顯示第 10 頁對話。
7. 希莉亞加入隊伍名單：`fd2_init_runtime_char_from_base_growth(8)`。
8. 把戰場上的成長寫回名單：`fd2_save_runtime_char_to_template`，再把目前章節改成第 3 章（0x230E6）。

### 對話頁的來源

對話在 FDTXT.DAT 第 2 筆，共 17 頁。

| 頁 | 顯示的地方 | 時機與條件 |
|---|---|---|
| 0～3 | 開場函式（0x32D66、0x32DBB、0x32E24、0x3320C） | 依序顯示 |
| 4 | 事件 0x06（0x34491） | 第 3 回合友軍行動前，援軍進場之後 |
| 6 | 結尾函式（0x22F92） | 六名村民都活著 |
| 7 | 結尾函式（0x22FC8） | 至少一名村民陣亡。說話的固定是單位 6 的女村民，陣亡的是她本人時也一樣 |
| 8～10 | 結尾函式（0x23019、0x23061、0x230CF） | 依序顯示 |
| 11～16 | `fd2_process_battle_drop_entries`（0x1AC49） | 六名村民各一頁，依序是單位 5～0xA，被打倒時由本人說 |

第 5 頁沒有任何地方顯示，見 [C017](../cut_content/story.md#c017-前六章不會出現的索爾台語台詞)。

## 事件

事件設定在 FDFIELD.DAT 第 4 筆，觸發的機制見 [`field.md`](../program_info/field.md#劇情事件怎麼觸發)。這一章只有一個回合事件，
沒有踩格事件，也沒有會觸發事件的寶物或掉落。

| 觸發 | 編號 | 函式 | 做的事 |
|---|---|---|---|
| 第 3 回合，友軍行動前 | 0x06 | `fd2_chapter_event_handler_06__ch2_reinforcement` @ 0x34422 | 把視窗移到 (9,1)，放出場群組 3 的六名盜賊，播放過場 0xD 讓他們從 (15,0) 走進場並散開，顯示第 4 頁對話，再把六名村民的目的地改成 (26,15)（0x344B0、0x344B5）。第 4 頁說話的兩名村民是單位 7、8，已經倒下也照樣說話，這是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#58-倒下的人照樣說話) |

## 對話

### Page 0

```text
[亞雷斯]
『我們已經抵達羅德鎮了。
[LINE_ADVANCE]
　聽說這裡是沿岸最繁榮的城
[LINE_ADVANCE]
　鎮，我們可以在這裡歇一下
[PAGE_BREAK]
　，順便到酒店裡打聽一下消
[LINE_ADVANCE]
　息‥』
[END]
```

### Page 1

```text
[索爾]
『亞雷斯，我看你的情報有誤
[LINE_ADVANCE]
　這裡連半個人都沒有，
[LINE_ADVANCE]
　倒像是座鬼城！』
[LINE_ADVANCE]
[悠妮]
『好可怕‥』
[LINE_ADVANCE]
[哈諾]
『這可怪了，上次我和老爹來
[LINE_ADVANCE]
　這裡買酒的時候，鎮上還熱
[LINE_ADVANCE]
　鬧的很啊！怎麼會‥』
[END]
```

### Page 2

```text
[男村民]
『啊！強盜來了！快逃啊！』
[LINE_ADVANCE]
[索爾]
『等等！我們不是強盜！』
[LINE_ADVANCE]
[男村民]
『你們不是強盜，
[LINE_ADVANCE]
　那你們是來幹什麼的？』
[LINE_ADVANCE]
[亞雷斯]
『我們不過是路過此地，
[LINE_ADVANCE]
　想在鎮上休息一下而已！
[LINE_ADVANCE]
　請把事情說個清楚，
[PAGE_BREAK]
　說不定我們可以助各位一臂
[LINE_ADVANCE]
　之力！』
[LINE_ADVANCE]
[男村民]
『唉！你們這些小毛頭能做什
[LINE_ADVANCE]
　麼？窮兇極惡的強盜團預告
[LINE_ADVANCE]
　要在此時洗劫本鎮，鎮上的
[PAGE_BREAK]
　人都逃光了，我們是回來多
[LINE_ADVANCE]
　帶走一些財物的，馬上也要
[LINE_ADVANCE]
　逃離此地。你們也快逃吧，
[PAGE_BREAK]
　要是碰上了那群強盜就糟啦
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[蓋亞]
『‥‥！！！』
[END]
```

### Page 3

```text
[盜賊]
『呀呼！
[LINE_ADVANCE]
　我們照預告準時抵達！
[LINE_ADVANCE]
　咦？
[PAGE_BREAK]
　居然還有不怕死的沒走？』
[LINE_ADVANCE]
[男村民]
『啊！強盜來了！
[LINE_ADVANCE]
　完啦！』
[LINE_ADVANCE]
[盜賊]
『我們不是說過，我們來的時
[LINE_ADVANCE]
　候不准有人留在鎮上嗎？
[LINE_ADVANCE]
　你們是活的不耐煩了！』
[LINE_ADVANCE]
[男村民]
『‥啊，強盜大人，
[LINE_ADVANCE]
　請放我們一馬，
[LINE_ADVANCE]
　以後不敢了‥』
[LINE_ADVANCE]
[亞雷斯]
『這些強盜真猖狂啊！索爾，
[LINE_ADVANCE]
　我們來教訓他們一頓！』
[LINE_ADVANCE]
[索爾]
『什麼教訓！不用給這些傢伙
[LINE_ADVANCE]
　悔改的機會，把他們全宰了
[LINE_ADVANCE]
　再說！』
[LINE_ADVANCE]
[哈諾]
『我贊成！』
[LINE_ADVANCE]
[盜賊]
『哎呀！那群小伙子說要把
[LINE_ADVANCE]
　我們全宰了呢！』
[LINE_ADVANCE]
[盜賊]
『好可怕呀！我好怕！』
[LINE_ADVANCE]
[盜賊]
『既然如此，我們就陪他們玩
[LINE_ADVANCE]
　個兩手！上！』
[END]
```

### Page 4

```text
[盜賊]
『咦！弟兄們在幹什麼？
[LINE_ADVANCE]
　他們早該把事情辦好了吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[盜賊]
『好像和別人打的正起勁呢！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[盜賊]
『我看到有漏網之魚向這裡逃
[LINE_ADVANCE]
　來呢！我們先打發了他們再
[LINE_ADVANCE]
　說！』
[LINE_ADVANCE]
[女村民]
『救命啊！這裡又有強盜出現
[LINE_ADVANCE]
　了！』
[LINE_ADVANCE]
[亞雷斯]
『可惡，沒想到敵人居然兵分
[LINE_ADVANCE]
　兩路‥‥』
[LINE_ADVANCE]
[索爾]
『不管怎樣，得想辦法援救那
[LINE_ADVANCE]
　些無辜的居民！』
[LINE_ADVANCE]
[亞雷斯]
『怎麼辦呢？索爾‥‥』
[LINE_ADVANCE]
[索爾]
『喂！你們，往東南邊逃吧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[男村民]
『好的！大伙兒往東南邊逃吧
[LINE_ADVANCE]
　！』
[END]
```

### Page 5

```text
[索爾]
『奈野啊捏？』
[END]
```

### Page 6

```text
[女村民]
『謝謝各位的幫助，
[LINE_ADVANCE]
　這是我們的一點小意思，
[LINE_ADVANCE]
　請收下吧。』
[END]
```

### Page 7

```text
[女村民]
『謝謝各位的幫助，
[LINE_ADVANCE]
　讓我們逃過一劫。』
[END]
```

### Page 8

```text
[希莉亞]
『好棒！好棒！打的真漂亮！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『咦？哪裡蹦出來的野丫頭？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[希莉亞]
『說話客氣點，
[LINE_ADVANCE]
　我可不是野丫頭。
[LINE_ADVANCE]
　剛才你們在打的時候，
[PAGE_BREAK]
　我一直都躲在屋子裡看，
[LINE_ADVANCE]
　真是看了一場好戲。』
[LINE_ADVANCE]
[亞雷斯]
『小姐，妳的膽量可真大。
[LINE_ADVANCE]
　有什麼我們能效勞的嗎？』
[LINE_ADVANCE]
[希莉亞]
『也沒什麼啦，只是想問問你
[LINE_ADVANCE]
　們，你們這麼好的身手，
[LINE_ADVANCE]
　應該不只是來這裡打強盜的
[PAGE_BREAK]
　吧？』
[LINE_ADVANCE]
[索爾]
『是這樣的，我們想醫治這個
[LINE_ADVANCE]
　女孩子的失憶症，
[LINE_ADVANCE]
　並且送她回家。』
[LINE_ADVANCE]
[希莉亞]
『這是怎麼一回事呢？』
[LINE_ADVANCE]
[索爾]
『簡單的來說，我們在森林撿
[LINE_ADVANCE]
　到了悠妮這女孩‥‥‥』
[LINE_ADVANCE]
[希莉亞]
『撿？』
[LINE_ADVANCE]
[索爾]
『不對不對，是找到了悠妮，
[LINE_ADVANCE]
　雖然失去了記憶，但是我們
[LINE_ADVANCE]
　相信她是這馬拉大陸的人，
[PAGE_BREAK]
　甚至是某王國的公主也說不
[LINE_ADVANCE]
　定，因此設法渡海送她回來
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[希莉亞]
『奇怪了，這大陸上就只有一
[LINE_ADVANCE]
　個亞克斯王國，而這個王國
[LINE_ADVANCE]
　的公主就‥‥』
[LINE_ADVANCE]
[亞雷斯]
『就怎樣？』
[LINE_ADVANCE]
[希莉亞]
『沒‥沒什麼啦。這樣吧，
[LINE_ADVANCE]
　我知道哪裡有人能醫治失憶
[LINE_ADVANCE]
　症，我可以帶你們去，不過
[PAGE_BREAK]
　‥要附帶一個條件喔。』
[LINE_ADVANCE]
[索爾]
『先說來聽聽，
[LINE_ADVANCE]
　我們會盡量想辦法的。』
[LINE_ADVANCE]
[希莉亞]
『其實也很簡單，
[LINE_ADVANCE]
　就是要帶我一起去。』
[END]
```

### Page 9

```text
[亞雷斯]
『這‥‥』
[LINE_ADVANCE]
[索爾]
『小姐，這可不是好玩的，
[LINE_ADVANCE]
　妳一個年輕女孩子跟著我們
[LINE_ADVANCE]
　，恐怕會倒大楣喔。』
[LINE_ADVANCE]
[希莉亞]
『小看我的本領，
[LINE_ADVANCE]
　你才準備倒大楣呢。
[PAGE_BREAK]
　怎樣？
[LINE_ADVANCE]
　接不接受我的條件啊？』
[LINE_ADVANCE]
[哈諾]
『索爾大哥，現在強盜也不知
[LINE_ADVANCE]
　道何時會再來，把一個女孩
[LINE_ADVANCE]
　子就這樣丟在這裡太危險了
[PAGE_BREAK]
　，我看還是先帶她離開的好
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[亞雷斯]
『是啊，索爾，悠妮的事必須
[LINE_ADVANCE]
　盡快解決，了不起我們多為
[LINE_ADVANCE]
　她操份心就是了。』
[LINE_ADVANCE]
[索爾]
『好吧！不過小姐妳給我聽好
[LINE_ADVANCE]
　，妳是負責帶路的，別給我
[LINE_ADVANCE]
　們添麻煩。知道嗎？』
[LINE_ADVANCE]
[希莉亞]
『沒問題！走吧走吧，
[LINE_ADVANCE]
　我來帶路！往這邊！』
[END]
```

### Page 10

```text
[索爾]
『真是沒辦法，唉！』
[END]
```

### Page 11

```text
[男村民]
『啊‥‥！』
[END]
```

### Page 12

```text
[女村民]
『哇‥啊‥‥！』
[END]
```

### Page 13

```text
[男村民]
『啊‥‥！』
[END]
```

### Page 14

```text
[女村民]
『哇‥啊‥‥！』
[END]
```

### Page 15

```text
[男村民]
『啊‥‥！』
[END]
```

### Page 16

```text
[女村民]
『哇‥啊‥‥！』
[END]
```
