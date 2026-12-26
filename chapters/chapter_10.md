# 第 10 章 — 洞窟中的激戰

禁衛軍統領葛雷勾結敵方，擄走了國王卡納恩三世。索爾一行與萊汀循線來到瀑布後面的洞窟，打倒看守的地魔神，救出國王與神殿司祭索菲亞。
地魔神要的是王家的至寶黃金徽章，他臨死前說那是飛天戰車的鑰匙。戰後索菲亞決定去協助賢者約拿，希莉亞也獲准繼續冒險，由萊汀隨行保護。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 索菲亞 (0x0B) | 結尾加入隊伍（0x23771） | 無條件；她在戰鬥中陣亡就戰敗，所以過關時一定活著 |
| 萊汀 (0x06) | 開戰時就在場，整場由玩家操作；結尾才加入隊伍（0x2377B） | 無條件，陣亡也會加入，但戰鬥中的成長不會保留，見[特殊機制](#特殊機制) |

索菲亞加入時帶著黃金徽章 (0xD1)，它是第 21 章合成天空之鑰的材料之一，見[第 21 章](chapter_21.md)。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 28 筆，共 60 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 1：第 5 回合友軍行動前，由事件 0x20 放置（0x34BEE）。

紀錄 50～59 的群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；2 在移動後打得到對手時才出擊，否則留在原地；4 走到指定的格子，不攻擊；加 0x80 的會優先得到回復道具，見
[battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md) 與 [characters.md](../assets/characters.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0 | 地魔神 (0x7A) | 5 | 1 | 2 + 0x80 |
| 0 | 1～2 | 黑暗戰士 (0x50) | 4 | 2 | 4 |
| 0 | 3～16 | 黑暗戰士 (0x50) | 4 | 14 | 2 |
| 0 | 17～24 | 黑暗射手 (0x58) | 4 | 8 | 2 |
| 0 | 25～32 | 黑暗法師 (0x5B) | 4 | 8 | 2 |
| 0 | 33～38 | 黑暗僧侶 (0x5E) | 4 | 6 | 2 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 39 | 卡納恩三世 (0x87) | 5 | 1 | 2 |
| 0 | 40 | 索菲亞 (0x0B) | 16 | 1 | 2 |
| 1 | 42～49 | 騎兵 (0x45) | 14 | 8 | 0 + 0x80 |

我方（由玩家操作，不使用 AI 類別）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 41 | 萊汀 (0x06) | 18 | 1 | 5 |

戰場上的單位編號：0～0xA 是我方隊員，0xB～0x34 是紀錄 0～41，其中地魔神是 0xB，卡納恩三世是 0x32，索菲亞是 0x33，萊汀是 0x34；
0x35～0x3C 是第 5 回合出場的騎兵。單位 6 保留給鐵諾，輪到這一格的不是他就空著（0x10AE1）；隊員不足時，最後面的編號空著（0x10AF6）。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (13,2) | 寶箱 | 黑暗劍 (0x04) |
| 1 | (17,2) | 寶箱 | 10000 元 |
| 2 | (2,22) | 寶箱 | 再生藥 (0xC2) |
| 3 | (28,22) | 寶箱 | 藥草 (0xC0) |
| 4 | (10,27) | 寶箱 | 紅寶石 (0xCA) |
| 5 | (20,27) | 寶箱 | 10000 元 |
| 6 | (10,36) | 寶箱 | 解毒劑 (0xC4) |
| 7 | (20,36) | 寶箱 | 回復劑 (0xC1) |
| 8 | (11,31) | 埋藏 | 10000 元 |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 地魔神 (0x7A) | 0 | 事件 0x22 |
| 7 | 黑暗戰士 (0x50) | 0 | 回復劑 (0xC1) |
| 11 | 黑暗戰士 (0x50) | 0 | 魔法水 (0xCE) |
| 13 | 黑暗戰士 (0x50) | 0 | 回復劑 (0xC1) |
| 16 | 黑暗戰士 (0x50) | 0 | 生命之實 (0x5E) |
| 21 | 黑暗射手 (0x58) | 0 | 回復劑 (0xC1) |
| 25 | 黑暗法師 (0x5B) | 0 | 10000 元 |
| 26 | 黑暗法師 (0x5B) | 0 | 槤枷 (0x37) |
| 28 | 黑暗法師 (0x5B) | 0 | 回復劑 (0xC1) |
| 34 | 黑暗僧侶 (0x5E) | 0 | 再生藥 (0xC2) |
| 36 | 黑暗僧侶 (0x5E) | 0 | 再生藥 (0xC2) |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 8 筆）：

- **武器店**：巨劍 (0x03)、戰鎚 (0x23)、黑暗弓 (0x2E)、巨鎚 (0x36)、鐵爪 (0x3F)、魔法皮甲 (0x87)、鱗甲 (0x92)、祭司袍 (0xA7)
- **道具店**：藥草 (0xC0)、回復劑 (0xC1)、解毒劑 (0xC4)
- **神秘商店**（游標停在道具店時按 Alt+F9）：生命之實 (0x5E)、魔力水晶 (0x5F)

## 特殊機制

- **勝敗條件**：敵人全滅就過關；索爾、卡納恩三世或索菲亞陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
- **兩名人質不能行動**：卡納恩三世在 (24,8)，索菲亞在 (6,8)。開場函式讓兩人麻痺 100 回合，正常情形下整場都不能行動，
  結尾函式再解除。
  戰敗條件不看回合數，援軍到了之後仍要保護他們。
- **第 20 回合的處決**：兩名人質附近各有一名黑暗戰士（單位 0xC、0xD），起初只走到 (8,10) 與 (22,10) 站著，不攻擊。第 20 回合敵方行動前，
  地魔神下令殺國王，兩人從這時起主動攻擊。先打倒這兩名黑暗戰士，就能避開這一波攻擊。
- **希莉亞陣亡不必復活**：結尾函式會清除單位 5 的陣亡狀態，再寫回隊伍名單，所以她會以滿 HP 進入下一章。單位 5 平常就是希莉亞，例外見下面的「過場走錯人」。
- **原版 bug**：萊汀在這一章得到的等級、經驗值與道具，過關後全部消失，見
  [known_bugs.md](../program_info/known_bugs.md#6-第-10-章萊汀的成長與道具消失)。
- **原版 bug**：援軍的騎兵打倒敵人時，敵人身上的道具與金錢拿不到；騎兵的攻擊還可能讓敵人升級，見 `known_bugs.md` 的
  [第 7 項](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)與[第 13 項](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **原版 bug**：地魔神死於中毒時，不會出現他的遺言，見 [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：我方最後一個能行動的單位打倒最後一名敵人時，友軍的回合仍會開始。卡納恩三世或索菲亞如果剛好在這時死於中毒，過關會變成戰敗，見
  [known_bugs.md](../program_info/known_bugs.md#55-打倒最後一名敵人時援軍仍出場過關被取消)。
- **原版 bug（過場走錯人）**：哈諾沒有加入隊伍時，單位 5 換成別的隊員，結尾上前與復活的都是那個人，見
  [known_bugs.md](../program_info/known_bugs.md#36-哈諾沒有加入時過場走錯人)。
- **看不到的圖**：這一章的地圖小圖中有一顆沒有用到的大火球，見 [C074](../cut_content/story.md#c074-第-10-章洞窟中沒有出現的大火球)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_10_init` @ 0x3332B | 60 bytes |
| 結尾 | `fd2_chapter_10_end` @ 0x235F9 | 407 bytes |

開場函式的最後兩步（顯示對話、移動游標）是跳到別章開場函式中相同的程式執行的（0x33362 → 0x3344D → 0x33206 → 0x33140），不算在大小之內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. `fd2_pan_cursor_and_window(10, 0)` 把視窗左上角移到 (10,0)，也就是地圖上方地魔神所在的地方。
3. 把卡納恩三世（單位 0x32）與索菲亞（單位 0x33）的麻痺回合數設成 100（0x33350、0x3335E）。
4. 顯示第 0 頁：眾人說明來意，地魔神出聲挑釁。
5. `fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_play_palette_fade_to_black` 讓畫面變暗，`fd2_clear_all_chars_acted_flag` 清除所有單位的已行動狀態。
2. 單位 0～0xA 排到指定的位置，全部面向上方。x 與 y 取自 `data_fd2_chapter_ch10_end_scene_char_pos_x_table` @ 0x52113 與
   `data_fd2_chapter_ch10_end_scene_char_pos_y_table` @ 0x5211E，各 11 bytes。
3. 卡納恩三世（單位 0x32）放在 (15,35)，索菲亞（單位 0x33）放在 (14,35)，並解除兩人的麻痺。
4. 萊汀（單位 0x34）放在 (16,35)。清除他與單位 5 的全部狀態旗標，所以兩人即使已經陣亡也會重新出現。
5. 視窗左上角與游標移到 (9,34)，畫面恢復亮度，等 200 毫秒。
6. 顯示第 4 頁：國王說明被擄的經過，索菲亞請辭司祭。
7. `fd2_cutscene_event_trigger(0x25)`：單位 5（希莉亞）往上走 1 格。
8. 顯示第 5 頁：希莉亞請求繼續冒險，國王派萊汀隨行。
9. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
10. `fd2_init_runtime_char_from_base_growth` 依序讓索菲亞 (0x0B) 與萊汀 (0x06) 加入隊伍名單。
11. `data_fd2_chapter_current_chapter_id` 加 1，進入第 11 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 10 筆，共 6 頁：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0 | 開場函式 | 0x3320C |
| 1 | 第 5 回合，事件 0x20 | 0x34C15 |
| 2 | 第 20 回合，事件 0x21 | 0x34C47 |
| 3 | 打倒地魔神，事件 0x22 | 0x34C15 |
| 4、5 | 結尾函式 | 0x23727、0x23762 |

在第 5 或第 20 回合的事件之前就過關時，那一頁不會顯示。

## 事件

戰場設定是 FDFIELD.DAT 第 28 筆，有兩個回合事件與一個擊倒事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x20 | 第 5 回合友軍行動前 | `fd2_chapter_event_handler_20__ch10_dialog` @ 0x34BE2 | 在地圖下緣（y 41～44）放置群組 1 的八名騎兵，顯示第 1 頁。騎兵當回合就會行動 |
| 0x21 | 第 20 回合敵方行動前 | `fd2_chapter_event_handler_21__ch10_dialog_with_state` @ 0x34C1E | 顯示第 2 頁，再把單位 0xC、0xD 的黑暗戰士改成 AI 類別 0 |
| 0x22 | 打倒地魔神 | `fd2_chapter_event_handler_22__ch10_boss_defeat` @ 0x34C6C | 顯示第 3 頁 |

**原版 bug**：地魔神在第 20 回合敵方行動之前就被打倒，而戰鬥還沒結束時，第 2 頁仍會由他下令；萊汀在第 5 回合友軍行動之前陣亡時，第 1 頁也照樣由他回話，見
[known_bugs.md](../program_info/known_bugs.md#58-倒下的人照樣說話)。

## 對話

### Page 0

```text
[索爾]
『哇塞，好大的洞窟！』
[LINE_ADVANCE]
[亞雷斯]
『若沒有人提供消息的話
[LINE_ADVANCE]
　還真想不到瀑布後面會有
[LINE_ADVANCE]
　這麼一個地方呢！』
[LINE_ADVANCE]
[萊汀]
『公主殿下，屬下已將事
[LINE_ADVANCE]
　情查清楚了，禁衛軍統領
[LINE_ADVANCE]
　葛雷和敵方勾結，他想謀
[PAGE_BREAK]
　害陛下然後自立為王。
[LINE_ADVANCE]
　事實上，陛下在那一晚遇
[LINE_ADVANCE]
　襲時就已經被擄走了，之
[PAGE_BREAK]
　後葛雷就偽稱陛下在寢宮
[LINE_ADVANCE]
　中養傷，然後假借陛下的
[LINE_ADVANCE]
　名義發號施令。』
[LINE_ADVANCE]
[希莉亞]
『他還想藉著我們惹上王
[LINE_ADVANCE]
　國軍的機會，利用你們把
[LINE_ADVANCE]
　我除掉，以後他就可以
[PAGE_BREAK]
　高枕無憂了。』
[LINE_ADVANCE]
[萊汀]
『都怪屬下愚昧。還好葛
[LINE_ADVANCE]
　雷的一名手下曾替他傳遞
[LINE_ADVANCE]
　信件到此地，我們才能找
[PAGE_BREAK]
　到這個所在，相信陛下可
[LINE_ADVANCE]
　能被監禁在此地。』
[LINE_ADVANCE]
[索爾]
『那還等什麼？我們快把
[LINE_ADVANCE]
　那個作怪的傢伙找出來痛
[LINE_ADVANCE]
　打一頓，這件事就可以做
[PAGE_BREAK]
　個了結了。』
[LINE_ADVANCE]
[地魔神]
『不知死活的傢伙們，
[LINE_ADVANCE]
　你們真是天真的可以！』
[LINE_ADVANCE]
[萊汀]
『你就是幕後主使者嗎？
[LINE_ADVANCE]
　快把陛下交還給我們，不
[LINE_ADVANCE]
　然王國禁衛軍是不會放過
[PAGE_BREAK]
　你的！』
[LINE_ADVANCE]
[地魔神]
『你是說卡納恩三世那個
[LINE_ADVANCE]
　老頭嗎？別擔心，等我把
[LINE_ADVANCE]
　你們送上西天，我會讓他
[PAGE_BREAK]
　和你們在天上相見的。
[LINE_ADVANCE]
　哈哈哈哈！』
[LINE_ADVANCE]
[亞雷斯]
『哼，難看的傢伙，先打
[LINE_ADVANCE]
　上一場再來說大話吧！』
[LINE_ADVANCE]
[萊汀]
『敵人數量不少，
[LINE_ADVANCE]
　大家小心應戰！
[LINE_ADVANCE]
　援軍很快就會到了，
[PAGE_BREAK]
　所以大家量力而為，
[LINE_ADVANCE]
　不要太勉強！』
[LINE_ADVANCE]
[地魔神]
『儘管放馬過來吧！今天
[LINE_ADVANCE]
　你們一個都別想活著出去
[LINE_ADVANCE]
　！哇哈哈哈！』
[END]
```

### Page 1

```text
[騎兵]
『萊汀大人！屬下來遲了
[LINE_ADVANCE]
　真是罪該萬死‥‥』
[LINE_ADVANCE]
[萊汀]
『沒關係！陛下確是被監
[LINE_ADVANCE]
　禁在此，憑著王國禁衛軍的
[LINE_ADVANCE]
　名譽，大家要努力作戰，
[PAGE_BREAK]
　將陛下平安救回！』
[LINE_ADVANCE]
[騎兵]
『遵命！』
[END]
```

### Page 2

```text
[地魔神]
『我不得不承認，你們比我預
[LINE_ADVANCE]
　想的還難纏，不過我沒有耐
[LINE_ADVANCE]
　性再和你們玩下去了，
[PAGE_BREAK]
　來人，殺了卡納恩三世。』
[END]
```

### Page 3

```text
[地魔神]
『‥怎‥怎麼可能‥我居然被
[LINE_ADVANCE]
　你們這些無名小卒給打敗了
[LINE_ADVANCE]
　‥主人‥救救我‥』
[LINE_ADVANCE]
[亞雷斯]
『少討饒了！快告訴我們，你
[LINE_ADVANCE]
　綁架國王﹑惹起這一切事端
[LINE_ADVANCE]
　究竟有何目的？』
[LINE_ADVANCE]
[地魔神]
『‥為了‥為了得到王家的至
[LINE_ADVANCE]
　寶「黃金徽章」‥那是‥』
[LINE_ADVANCE]
[索爾]
『怎樣！快說啊！』
[LINE_ADVANCE]
[地魔神]
『‥飛天的‥戰車‥鑰匙‥
[LINE_ADVANCE]
　啊‥‥』
[END]
```

### Page 4

```text
[希莉亞]
『父王，您沒事吧！
[LINE_ADVANCE]
　我好擔心‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『乖女兒放心，我平安無事。
[LINE_ADVANCE]
　這可要多謝妳的朋友們，
[PAGE_BREAK]
　不然這回我真的是難逃劫數
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[貝克威]
『國王陛下，令我們納悶的是
[LINE_ADVANCE]
　敵方為何要對您下手？
[LINE_ADVANCE]
　您可知道其中的原因？』
[LINE_ADVANCE]
[卡納恩三世]
『簡單來說，他們是為了王家
[LINE_ADVANCE]
　至寶「黃金徽章」。』
[LINE_ADVANCE]
[索爾]
『黃金徽章？那是什麼？』
[LINE_ADVANCE]
[索菲亞]
『這個就讓我來回答吧。
[LINE_ADVANCE]
　黃金徽章是亞克斯王家的祖
[LINE_ADVANCE]
　傳之寶，據說它有著莫大的
[PAGE_BREAK]
　神秘力量，所以幾代以來都
[LINE_ADVANCE]
　一直小心的收藏著，但是它
[LINE_ADVANCE]
　究竟有什麼功用，也一直都
[PAGE_BREAK]
　沒有人知道。』
[LINE_ADVANCE]
[卡納恩三世]
『他們把我綁到這裡來，
[LINE_ADVANCE]
　就是要逼我交出黃金徽章。
[LINE_ADVANCE]
　後來我被拷問得受不了了，
[PAGE_BREAK]
　終於告訴他們黃金徽章的所
[LINE_ADVANCE]
　在，還連累了執掌神殿的索
[LINE_ADVANCE]
　菲亞‥‥』
[LINE_ADVANCE]
[貝克威]
『原來如此。約拿果然料得沒
[LINE_ADVANCE]
　錯‥‥』
[LINE_ADVANCE]
[索菲亞]
『賢者約拿？你認識他嗎？』
[LINE_ADVANCE]
[貝克威]
『我和他算是舊識了，這回就
[LINE_ADVANCE]
　是他要我到王城和他碰面，
[LINE_ADVANCE]
　才會遇上這些事情的。』
[LINE_ADVANCE]
[索菲亞]
『前幾天他也曾經來找我，他
[LINE_ADVANCE]
　說幾天後會有一個朋友來王
[LINE_ADVANCE]
　城找他，希望我能把黃金徽
[PAGE_BREAK]
　章借給他，看來他說的就是
[LINE_ADVANCE]
　你了。』
[LINE_ADVANCE]
[貝克威]
『妳果然見過約拿！那麼‥
[LINE_ADVANCE]
　黃金徽章的事，
[LINE_ADVANCE]
　妳能夠答應嗎？』
[LINE_ADVANCE]
[索菲亞]
『這要看陛下的決定‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『沒關係，我早已聽說過賢者
[LINE_ADVANCE]
　約拿的大名，他要借用黃金
[LINE_ADVANCE]
　徽章，一定是有重要的用途
[PAGE_BREAK]
　索菲亞，等我們回城後，
[LINE_ADVANCE]
　便把黃金之徽交給他。』
[LINE_ADVANCE]
[索菲亞]
『陛下，我有一個請求，
[LINE_ADVANCE]
　希望您也能一併答應‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『什麼請求？』
[LINE_ADVANCE]
[索菲亞]
『據約拿所言，最近有邪惡之
[LINE_ADVANCE]
　徒正在進行一樁陰謀，他自
[LINE_ADVANCE]
　己先動身去調查此事，但希
[LINE_ADVANCE]
　望我也能前去幫忙，貢獻我
[PAGE_BREAK]
　自己對神的虔誠與神聖的力
[LINE_ADVANCE]
　量，來阻止邪徒的惡行。
[PAGE_BREAK]
　所以我可能不能再擔任神殿
[LINE_ADVANCE]
　司祭一職，請陛下您答應‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『這樣嗎？好吧，我也不
[LINE_ADVANCE]
　能勉強妳‥‥妳就去吧！
[LINE_ADVANCE]
　要好好保重！』
[LINE_ADVANCE]
[索菲亞]
『感激不盡！願聖靈與陛
[LINE_ADVANCE]
　下同在！』
[END]
```

### Page 5

```text
[希莉亞]
『父王，我也有一個請求‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[卡納恩三世]
『希莉亞，難道妳也‥‥』
[LINE_ADVANCE]
[希莉亞]
『父王，這些天來，我都和這
[LINE_ADVANCE]
　些朋友們一起冒險，覺得自
[LINE_ADVANCE]
　己長大了不少。如今邪徒的
[PAGE_BREAK]
　陰謀已經威脅到我們亞克斯
[LINE_ADVANCE]
　王國，我身為王國第一公主
[LINE_ADVANCE]
　跟著他們去冒險，多少也可
[PAGE_BREAK]
　以盡一點責任‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『‥希莉亞，妳瘦了不少，
[LINE_ADVANCE]
　這些天來吃了不少苦吧？』
[LINE_ADVANCE]
[希莉亞]
『不會啊，大家都對我很好，
[LINE_ADVANCE]
　和敵人戰鬥時，索爾和亞雷
[LINE_ADVANCE]
　斯也總是擋在我前面，
[PAGE_BREAK]
　不讓我受到傷害。』
[LINE_ADVANCE]
[卡納恩三世]
『這樣嗎？索爾，亞雷斯，
[LINE_ADVANCE]
　多謝你們照顧我的女兒，
[LINE_ADVANCE]
　如果時間充裕的話，
[PAGE_BREAK]
　希望能有機會好好謝謝你們
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[亞雷斯]
『多謝陛下，我們不敢當。』
[LINE_ADVANCE]
[索爾]
『是呀！想當初我們就沒料到
[LINE_ADVANCE]
　希莉亞會是公主‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『哈哈哈！希莉亞，妳的保密
[LINE_ADVANCE]
　功夫還真到家。我答應妳的
[LINE_ADVANCE]
　請求，不過為了妳的安全起
[PAGE_BREAK]
　見，由禁衛隊長萊汀與妳隨
[LINE_ADVANCE]
　行，妳沒有異議吧？』
[LINE_ADVANCE]
[希莉亞]
『沒有，沒有！謝謝父王！』
[LINE_ADVANCE]
[萊汀]
『屬下必以生命保護公主，
[LINE_ADVANCE]
　請陛下放心。』
[LINE_ADVANCE]
[卡納恩三世]
『好！其他的事，等我們回到
[LINE_ADVANCE]
　城中再說，我們趕快離開這
[LINE_ADVANCE]
　個陰森的洞窟。』
[LINE_ADVANCE]
[萊汀]
『屬下這就安排禁衛軍前來迎
[LINE_ADVANCE]
　接。諸位，我們走吧！』
[LINE_ADVANCE]
[亞雷斯]
『看來事情越鬧越大了。
[LINE_ADVANCE]
　索爾，這場熱鬧我們還要繼
[LINE_ADVANCE]
　續湊下去嗎？』
[LINE_ADVANCE]
[索爾]
『不管怎樣，先找到賢者約拿
[LINE_ADVANCE]
　治好悠妮的失憶症再說。
[LINE_ADVANCE]
　亞雷斯，你會幫我吧！』
[LINE_ADVANCE]
[亞雷斯]
『那還用說！我們走吧！』
[END]
```
