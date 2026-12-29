# 第 6 章 — 普里茲港

索爾一行人到普里茲港尋找賢者約拿，瑪琳的護衛艾迪．沙林斯卻被巡邏的士兵認出是通緝犯，雙方打了起來。
戰後貝克威說明約拿兩天前已經離開，並約了他在亞克斯王國的王城碰面，於是大家隨他一起前往王城。

## 加入角色

| 編號 | 角色 | 時機 | 條件 |
|---|---|---|---|
| 0x0D | 貝克威 | 章節結尾（0x232A2） | 沒有條件，過關就加入 |

加入時的等級、裝備與道具取自出場紀錄 39：等級 9，長弓、魔法皮甲與回復劑，見 [`characters.md`](../assets/characters.md#由出場紀錄決定的角色)。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 16 筆，共 40 筆。我方固定佔單位 0～7，之後的單位依出場的先後編號，所以群組 0 是單位 0x08～0x20。
「AI 類別」的數字與 0x80 旗標的意義見 [`battle.md`](../program_info/battle.md#ai-類別)，單位的數值見 [`enemies.md`](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 0 | 0 | 精英戰士 (0x4D) | 9 | 1 | 2 + 0x80 | 載入戰場時 |
| 0 | 1～8 | 士兵 (0x4C) | 8 | 8 | 2 | 載入戰場時 |
| 0 | 9～12 | 魔法師 (0x5A) | 7 | 4 | 2 | 載入戰場時 |
| 0 | 13～16 | 僧侶 (0x5D) | 7 | 4 | 2 | 載入戰場時 |
| 0 | 17～20 | 弓箭手 (0x57) | 8 | 4 | 2 | 載入戰場時 |
| 1 | 25 | 萊汀 (0x76) | 10 | 1 | 0 | 事件 0x16 |
| 1 | 26～37 | 突擊騎兵 (0x53) | 10 | 12 | 0 | 事件 0x16 |
| 2 | 38 | 士兵 (0x4C) | 5 | 1 | 0 | 事件 0x17 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 0 | 21～24 | 傭兵 (0x46) | 7 | 4 | 0 + 0x80 | 載入戰場時 |

我方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 出場時機 |
|---|---|---|---|---|---|---|
| 3 | 39 | 貝克威 (0x0D) | 9 | 1 | 0 | 章節結尾 |

- 紀錄 0 的精英戰士（單位 0x08）就是對白中的小隊長，兩個事件要看他是否還活著，他倒下又會觸發另一個，見[事件](#事件)。
- 紀錄 38 的士兵是對白中的史恩，只在小隊長倒下的演出中出現，演完就離場，不會交戰。
- 四名傭兵是瑪琳的護衛，其中一人是艾迪．沙林斯。對白以 0x46 指定他，顯示的是第一個還活著的傭兵，開場時是單位 0x1D。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (19,13) | 寶箱 | 魔法水 (0xCE) |
| 1 | (7,15) | 埋藏 | 紅寶石 (0xCA) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 精英戰士 (0x4D) | 0 | 事件 0x17 |
| 2 | 士兵 (0x4C) | 0 | 回復劑 (0xC1) |
| 4 | 士兵 (0x4C) | 0 | 紅寶石 (0xCA) |
| 7 | 士兵 (0x4C) | 0 | 2000 元 |
| 8 | 士兵 (0x4C) | 0 | 長劍 (0x02) |
| 26～37 | 突擊騎兵 (0x53) | 1 | 每人一把短劍 (0x00) |

紀錄 38 的史恩與紀錄 39 的貝克威也填了短劍，但他們不會被打倒，所以拿不到。

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 4 筆）：

- **武器店**：闊劍 (0x01)、長劍 (0x02)、刺矛 (0x14)、騎槍 (0x15)、迴旋斧 (0x21)、短弓 (0x2C)、長弓 (0x2D)、鎖子甲 (0x91)、夜行裝 (0x86)、僧侶袍 (0xA6)
- **道具店**：藥草 (0xC0)、回復劑 (0xC1)、解毒劑 (0xC4)
- **神秘商店**（游標停在教會時按 Ctrl+F5）：再生藥 (0xC2)、魔法水 (0xCE)

## 特殊機制

- **勝敗條件**：只用一般判定，見 [`field.md`](../program_info/field.md#各章的條件)。
- **小隊長決定援軍來不來**：開場的敵人都不會主動靠近，只在攻擊得到對手時才行動。打倒小隊長之後，其餘敵人改成主動進攻。
  在第 15 回合我方行動前打倒他，萊汀與 12 名突擊騎兵就不會出現，也拿不到突擊騎兵的短劍。
- 小隊長死於中毒時，事件 0x17 不會執行，其餘敵人不會改成主動進攻，這是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- 結尾的貝克威有時不會走進場，這是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#35-結尾新登場的人沒有走進場)。
- 傭兵打倒敵人時，敵人帶的道具與金錢會消失；傭兵的攻擊還可能讓敵人升級。兩者都是原版的 bug，見 `known_bugs.md` 的
  [第 7 項](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)與[第 13 項](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- 第 1 章沒有讓哈諾加入時，第 0、6 頁中他的台詞會顯示索爾的頭像，這是原版的 bug，見
  [`known_bugs.md`](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_06_init` @ 0x3314B | 30 bytes |
| 結尾 | `fd2_chapter_06_end` @ 0x23296 | 82 bytes |

編譯器把各函式末段相同的指令合併，所以兩個函式都在最後跳進別章的函式：開場在 0x33164 跳到 0x3344D，結尾在 0x232E3 跳到 0x231DF。

### 開場函式

1. 載入戰場並放好我方與群組 0：`fd2_init_battle_state_for_chapter()`。
2. 隱藏游標：`data_fd2_battle_cursor_overlay_mode` 設成 0（0x3315A）。
3. 顯示第 0 頁：士兵認出艾迪．沙林斯，雙方開戰。`fd2_display_dialog_scene(…, 0, …)`。
4. 把游標移到索爾身上：`fd2_pan_cursor_to_char(0)`。

這一章的開場沒有過場走位。

### 結尾函式

1. 貝克威加入隊伍名單：`fd2_init_runtime_char_from_base_growth(0x0D)`。
2. 把貝克威放上戰場：`fd2_place_spawn_group_and_dump_tmp(3)`。
3. 視窗捲到 (5,14)：`fd2_pan_cursor_and_window(5, 0xE)`。
4. 貝克威往上走 3 格：`fd2_cutscene_event_trigger(0x1B)`，腳本固定移動單位 0x22（事件 0x17 放出史恩之後，貝克威才會是這一號）。
5. 顯示第 6 頁：貝克威說明約拿的去向，並邀大家同行。`fd2_display_dialog_scene(…, 6, …)`。
6. 把戰場上的單位寫回隊伍名單：`fd2_save_runtime_char_to_template()`。貝克威在第 1 步已經加入，所以他的出場紀錄也寫進名單。
7. `data_fd2_chapter_current_chapter_id` 加 1，進到第 7 章。

### 對話頁的來源

本章的文字是 FDTXT.DAT 第 6 筆，共 8 頁。「位置」是把頁碼傳給 `fd2_display_dialog_scene` 的指令；第 0、3 頁的在與別章共用的指令中。

| 頁 | 顯示的時機 | 位置 |
|---|---|---|
| 0 | 開場 | 0x33464 |
| 1 | 事件 0x14 | 0x347D2 |
| 2 | 事件 0x15，小隊長還活著才顯示 | 0x34808 |
| 3 | 事件 0x16，小隊長還活著才顯示 | 0x3491D |
| 4 | 事件 0x17 | 0x34873 |
| 5 | 事件 0x17，回合數是 14 以下才顯示 | 0x348C7 |
| 6 | 結尾 | 0x232E1 |
| 7 | 沒有任何地方顯示，見 [`story.md` 的 C017](../cut_content/story.md#c017-前六章不會出現的索爾台語台詞) | — |

## 事件

戰場設定在 FDFIELD.DAT 第 16 筆。有三個回合事件與一個擊倒單位的事件，沒有踩格事件，兩個寶物也都不是事件。
觸發的機制見 [`field.md`](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x14 | 第 5 回合我方行動前 | `fd2_chapter_event_handler_14__ch6_dialog` @ 0x347B1 | 顯示第 1 頁。小隊長已經倒下也照樣說話，這是原版的 bug，見 [`known_bugs.md`](../program_info/known_bugs.md#58-倒下的人照樣說話) |
| 0x15 | 第 10 回合我方行動前 | `fd2_chapter_event_handler_15__ch6_dialog` @ 0x347D9 | 小隊長還活著時顯示第 2 頁，否則什麼都不做 |
| 0x16 | 第 15 回合我方行動前 | `fd2_chapter_event_handler_16__ch6_reinforcement` @ 0x34819 | 小隊長還活著時放群組 1，再顯示第 3 頁，否則什麼都不做。萊汀與突擊騎兵從 (11,23) 附近的空格出場，也就是我方開場時的那一帶 |
| 0x17 | 擊倒小隊長 | `fd2_chapter_event_handler_17__ch6_captain_defeat` @ 0x34844 | 見下 |

事件 0x17 依序做這些事：

1. 單位 0x08～0x1C（群組 0 的全部敵人）的 AI 類別改成 0，開始主動進攻（0x34854）。
2. 顯示第 4 頁（0x3487B）。
3. 回合數是 15 以上就到此為止（0x34883）。
4. 放群組 2，史恩成為單位 0x21（0x34892）。
5. 視窗捲到 (5,17)，過場 0x19 讓史恩往上走 5 格（0x3489E、0x348A8）。
6. 顯示第 5 頁：小隊長要史恩去通報邊境守衛隊（0x348CF）。
7. 視窗再捲到 (5,17)，過場 0x1A 讓史恩往下走 5 格（0x348DB、0x348E5）。
8. 把史恩標記為陣亡，讓他離場，並恢復游標的顯示（0x348EF、0x348F7）。

## 對話

### Page 0

```text
[瑪琳]
『奇怪了，約拿好像不在城裡
[LINE_ADVANCE]
　，只好先來這裡找找看了
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[亞雷斯]
『前面好像有士兵在巡邏，大
[LINE_ADVANCE]
　家要小心點！』
[LINE_ADVANCE]
[士兵]
『喂！你們站住！這裡不是禁
[LINE_ADVANCE]
　止進入了嗎？你們來這裡
[LINE_ADVANCE]
　幹什麼？』
[LINE_ADVANCE]
[哈諾]
『真抱歉，我們是來找人的‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[士兵]
『找什麼找，這裡什麼人都沒
[LINE_ADVANCE]
　有！回去回去！‥‥咦？
[PAGE_BREAK]
　等等，你們通通給我站住！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『又怎麼了？』
[LINE_ADVANCE]
[士兵]
『你是艾迪．沙林斯吧！
[LINE_ADVANCE]
　自從上次你們一夥搶劫了
[LINE_ADVANCE]
　維克勒城之後，
[PAGE_BREAK]
　我們一直在找你，想不到你
[LINE_ADVANCE]
　居然跑去當別人的護衛了！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[艾迪．沙林斯]
『‥‥‥‥』
[LINE_ADVANCE]
[士兵]
『所以啊，我看你還是乖乖
[LINE_ADVANCE]
　束手就擒，跟我們回去，
[LINE_ADVANCE]
　這樣對你比較好。嗯？』
[LINE_ADVANCE]
[瑪琳]
『等一下！護衛是爸爸派給
[LINE_ADVANCE]
　我的，你們要抓走他，叫我
[LINE_ADVANCE]
　回去怎麼交代？』
[LINE_ADVANCE]
[士兵]
『那可不干我們的事！再無
[LINE_ADVANCE]
　理取鬧的話，就連妳也一起
[LINE_ADVANCE]
　逮捕！』
[LINE_ADVANCE]
[瑪琳]
『你敢！』
[LINE_ADVANCE]
[精英戰士]
『那邊在吵什麼吵？』
[LINE_ADVANCE]
[士兵]
『隊長，我在這群人中發現
[LINE_ADVANCE]
　一個通緝犯，但他的主人拒
[PAGE_BREAK]
　絕讓我們逮捕他。』
[LINE_ADVANCE]
[精英戰士]
『那就全部抓起來！
[LINE_ADVANCE]
　拒捕者格殺勿論！』
[LINE_ADVANCE]
[亞雷斯]
『看來我們又有麻煩了，
[LINE_ADVANCE]
　索爾，怎麼辦？』
[LINE_ADVANCE]
[索爾]
『這些士兵也太蠻橫了！
[LINE_ADVANCE]
　亞雷斯，我們上！』
[LINE_ADVANCE]
[希莉亞]
『這下子想不打都不行嘍！
[LINE_ADVANCE]
　』
[END]
```

### Page 1

```text
[精英戰士]
『看你們的身手不像是普通人
[LINE_ADVANCE]
　，你們到底是誰？』
[LINE_ADVANCE]
[索爾]
『剛剛說過了，我們只是普通
[LINE_ADVANCE]
　了旅行者罷了』
[LINE_ADVANCE]
[精英戰士]
『不可能！你們絕對不是普通
[LINE_ADVANCE]
　的旅行者！』
[LINE_ADVANCE]
[索爾]
『信不信由你了！』
[END]
```

### Page 2

```text
[精英戰士]
『可恨！這些人還真強！
[LINE_ADVANCE]
　，弟兄們再撐一會兒萊汀
[LINE_ADVANCE]
　大人就來了，
[PAGE_BREAK]
　再撐一會兒！』
[LINE_ADVANCE]
[索爾]
『看他們的樣子似乎還有援軍
[LINE_ADVANCE]
　！大家，先把小隊長打倒吧
[LINE_ADVANCE]
　！』
[END]
```

### Page 3

```text
[萊汀]
『小隊長，這是怎麼一回事？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[精英戰士]
『萊‥萊汀大人！
[LINE_ADVANCE]
　這一群匪徒公然拒捕，
[LINE_ADVANCE]
　他們戰技高超，
[PAGE_BREAK]
　我們正嘗試要拿下他‥』
[LINE_ADVANCE]
[萊汀]
『原來不過是些匪徒而已，
[LINE_ADVANCE]
　通通給我抓起來！』
[END]
```

### Page 4

```text
[精英戰士]
『你‥你們不是一般匪徒，
[LINE_ADVANCE]
　你們‥到底有何目的？‥』
[LINE_ADVANCE]
[索爾]
『這一切只是誤會而已，我
[LINE_ADVANCE]
　們--』
[END]
```

### Page 5

```text
[史恩]
『隊‥隊長！這‥這是怎麼
[LINE_ADVANCE]
　回事？！』
[LINE_ADVANCE]
[精英戰士]
『史恩！快去通報邊境守衛
[LINE_ADVANCE]
　隊，叫他們追捕這批匪徒，
[LINE_ADVANCE]
　我‥我已經盡力了‥‥』
[LINE_ADVANCE]
[史恩]
『隊‥隊長！你放心，這件
[LINE_ADVANCE]
　事我一定辦到！』
[END]
```

### Page 6

```text
[貝克威]
『天啊！你們居然攻擊王國派
[LINE_ADVANCE]
　來的調查隊，還把小隊長給
[LINE_ADVANCE]
　殺了，難道你們不怕被全王
[PAGE_BREAK]
　國軍通緝嗎？』
[LINE_ADVANCE]
[希莉亞]
『這只是一場誤會，可是他們
[LINE_ADVANCE]
　不肯聽我們解釋‥‥』
[LINE_ADVANCE]
[貝克威]
『唉，現在說什麼都沒用啦！
[LINE_ADVANCE]
　你們到底是來幹什麼的？』
[LINE_ADVANCE]
[瑪琳]
『我們來此找賢者約拿‥』
[LINE_ADVANCE]
[貝克威]
『你們是來找約拿的？約拿兩
[LINE_ADVANCE]
　天前就已經離開此地了。』
[LINE_ADVANCE]
[瑪琳]
『為什麼？聽說他近年來很少
[LINE_ADVANCE]
　離開普里茲港的啊！』
[LINE_ADVANCE]
[貝克威]
『是沒錯。不過這個港城最近
[LINE_ADVANCE]
　夜裡發生不少樁失蹤事件，
[LINE_ADVANCE]
　狀況嚴重到連王國都派守備
[PAGE_BREAK]
　隊來調查了，想必你們還不
[LINE_ADVANCE]
　知道吧！』
[LINE_ADVANCE]
[亞雷斯]
『怪不得碼頭一帶到處都是士
[LINE_ADVANCE]
　兵。』
[LINE_ADVANCE]
[貝克威]
『我叫做貝克威，和約拿算是
[LINE_ADVANCE]
　滿熟的朋友。前兩天他來找
[LINE_ADVANCE]
　我，說他發現一件大陰謀，
[PAGE_BREAK]
　和連日來的失蹤事件有關，
[LINE_ADVANCE]
　必須立刻前去調查。他委託
[LINE_ADVANCE]
　我一些事之後就離開了‥』
[LINE_ADVANCE]
[索爾]
『真倒楣，那這趟不就又白跑
[LINE_ADVANCE]
　了嗎？還因此和王國軍結了
[LINE_ADVANCE]
　怨‥』
[LINE_ADVANCE]
[瑪琳]
『你是在指我嗎？
[LINE_ADVANCE]
　這又不全是我的錯！』
[LINE_ADVANCE]
[索爾]
『妳還敢說，要不是因為妳爸
[LINE_ADVANCE]
　爸派給妳的護衛‥』
[LINE_ADVANCE]
[貝克威]
『好啦好啦！吵架解決不了事
[LINE_ADVANCE]
　情，這樣吧，約拿約了我兩
[LINE_ADVANCE]
　天後到亞克斯王國的王城去
[PAGE_BREAK]
　和他碰面，既然你們有事找
[LINE_ADVANCE]
　他，就和我一起去好了。』
[LINE_ADVANCE]
[哈諾]
『嗄？到王城去？那我們不是
[LINE_ADVANCE]
　自投羅網嗎？』
[LINE_ADVANCE]
[希莉亞]
『這個你們倒可以不用擔心，
[LINE_ADVANCE]
　我保證一定不會有事的。』
[LINE_ADVANCE]
[亞雷斯]
『希莉亞，妳為什麼敢做這種
[LINE_ADVANCE]
　保證？』
[LINE_ADVANCE]
[希莉亞]
『這是秘密，不告訴你！』
[LINE_ADVANCE]
[索爾]
『好，既然如此，我們就準備
[LINE_ADVANCE]
　上路吧！貝克威先生，您怎
[LINE_ADVANCE]
　樣呢？』
[LINE_ADVANCE]
[貝克威]
『先和我回城裏一趟，等我收
[LINE_ADVANCE]
　拾一下東西，待會兒就可以
[LINE_ADVANCE]
　啟程了。走吧！』
[END]
```

### Page 7

```text
[索爾]
『奈野啊捏？』
[END]
```
