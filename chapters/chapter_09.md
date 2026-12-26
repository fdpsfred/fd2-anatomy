# 第 9 章 — 騎士的抉擇

希莉亞帶索爾一行進城求見國王，禁衛軍隊長萊汀卻奉命率軍捉拿他們。萊汀被打敗之後，才明白自己受了葛雷的欺騙；
葛雷派來的騎兵隨即要逮捕他，他便與眾人並肩作戰。戰後衛兵來報葛雷被殺，萊汀先進王城探查。

## 加入角色

沒有。萊汀被打敗後成為由電腦操作的友軍，要到第 10 章結束時才加入隊伍（0x2377B）。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 25 筆，共 60 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 1：打倒萊汀時，由事件 0x1E 放置（0x34B19），出現在地圖上緣中央。
- 群組 2、3：打倒萊汀之後的下一回合與再下一回合，都在敵方行動前，由事件 0x1F 放置（0x34B71），出現在地圖的左右兩側。
- 群組 4：結尾函式放置（0x235E2），是來報信的衛兵，不參加戰鬥。

紀錄 37～59 的群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 2 只攻擊打得到的對手，打不到就留在原地；0 會主動找對手攻擊；加 0x80 的會優先得到回復道具，見
[battle.md](../program_info/battle.md#ai-類別)。打倒萊汀會改變類別，見[事件](#事件)。單位的數值見
[enemies.md](../assets/enemies.md)。

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0 | 萊汀 (0x76) | 18 | 1 | 2 + 0x80 |
| 0 | 1～2 | 突擊騎兵 (0x53) | 14 | 2 | 2 |
| 0 | 3～8 | 鎧甲武士 (0x4E) | 8 | 6 | 2 |
| 0 | 9～14 | 魔法師 (0x5A) | 11 | 6 | 2 |
| 0 | 15～18 | 僧侶 (0x5D) | 11 | 4 | 2 |
| 0 | 19～22 | 弓箭手 (0x57) | 12 | 4 | 2 |
| 1 | 23 | 突擊騎兵 (0x53) | 16 | 1 | 0 |
| 1 | 24～27 | 騎兵 (0x52) | 14 | 4 | 0 |
| 2 | 28～33 | 鎧甲武士 (0x4E) | 10 | 6 | 0 |
| 3 | 34～35 | 弓箭手 (0x57) | 14 | 2 | 0 |
| 4 | 36 | 士兵 (0x4C) | 5 | 1 | 0 |

戰場上的單位編號：0～0xA 是我方隊員（鐵諾不在隊伍中時單位 6 空著，0x10AE1），0xB 是萊汀，0xC～0x21 是群組 0 的其餘敵人。
之後的單位依出場的先後接著編號：群組 1 是 0x22～0x26，群組 2 是 0x27～0x2C，群組 3 是 0x2D～0x2E，報信的衛兵是 0x2F。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (6,4) | 寶箱 | 生命之實 (0x5E) |
| 1 | (18,4) | 寶箱 | 魔力水晶 (0x5F) |
| 2 | (12,17) | 寶箱 | 5000 元 |
| 3 | (8,31) | 寶箱 | 回復劑 (0xC1) |
| 4 | (16,31) | 寶箱 | 解毒劑 (0xC4) |
| 5 | (12,9) | 埋藏 | 精靈披風 (0x82) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 萊汀 (0x76) | 0 | 事件 0x1E |
| 5 | 鎧甲武士 (0x4E) | 0 | 紅寶石 (0xCA) |
| 7 | 鎧甲武士 (0x4E) | 0 | 魔法水 (0xCE) |
| 18 | 僧侶 (0x5D) | 0 | 1000 元 |
| 19 | 弓箭手 (0x57) | 0 | 回復劑 (0xC1) |
| 22 | 弓箭手 (0x57) | 0 | 速度藥水 (0xC8) |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 7 筆）：

- **武器店**：巨劍 (0x03)、長戟 (0x16)、戰鎚 (0x23)、黑暗弓 (0x2E)、鐵爪 (0x3F)、魔法皮甲 (0x87)、鱗甲 (0x92)、武鬥裝 (0xAD)
- **道具店**：藥草 (0xC0)、回復劑 (0xC1)
- **神秘商店**（游標停在出口時按 Ctrl+F8）：再生藥 (0xC2)、魔法水 (0xCE)

## 特殊機制

- **勝敗條件**：只用一般判定，敵人全滅就過關，索爾陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
  萊汀成為友軍之後陣亡，不影響勝敗。
- **打倒萊汀才會驚動全軍**：在那之前，群組 0 的敵人都留在原地，只攻擊打得到的對手；之後全部主動進攻，援軍也接連出現。
- **援軍可以避開**：打倒萊汀之後，搶在下一批援軍出場前消滅場上所有敵人，就直接過關，還沒出場的援軍不再出現。
- **打倒萊汀沒有經驗值**：事件函式把這一擊的經驗值清成 0（0x34B48）。
- **原版 bug**：萊汀死於中毒時，不會變成友軍，援軍也不出現，見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：萊汀成為友軍之後打倒的敵人，身上的道具與金錢拿不到，見
  [known_bugs.md](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **原版 bug**：群組 2、3 沒有都出場就過關時，結尾報信的衛兵不會走進場，見
  [known_bugs.md](../program_info/known_bugs.md#35-結尾新登場的人沒有走進場)。
- **原版 bug**：哈諾沒有加入隊伍時，開場走上前的不是希莉亞，見
  [known_bugs.md](../program_info/known_bugs.md#36-哈諾沒有加入時過場走錯人)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_09_init` @ 0x3327D | 174 bytes |
| 結尾 | `fd2_chapter_09_end` @ 0x235BC | 61 bytes |

結尾函式在最後跳進第 4 章的結尾函式（0x235F4 跳到 0x231C6），共用顯示第 4 頁以後的部分；這一段不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. 單位 0～0xA（我方隊員）全部面向上方。
3. `fd2_pan_cursor_and_window(6, 0)` 把視窗左上角移到 (6,0)。
4. 顯示第 0 頁：希莉亞說交給她處理。
5. 隱藏游標，`fd2_cutscene_event_trigger(0x23)`：單位 5（希莉亞）往上走 3 格。
6. 顯示第 1 頁：希莉亞與萊汀談判破裂。
7. `fd2_pan_cursor_to_char(0)` 把游標移到索爾身上，`fd2_clear_all_chars_facing` 讓所有單位面向下方。

### 結尾函式

1. 清除單位 0xB（萊汀）的所有旗標，所以他即使已經陣亡，也會重新出現。
2. `fd2_pan_cursor_and_window(6, 1)` 把視窗左上角移到 (6,1)。
3. `fd2_place_spawn_group_and_dump_tmp(4)` 讓衛兵在 (12,0) 出場，這時還在畫面外。
4. `fd2_cutscene_event_trigger(0x24)`：單位 0x2F（衛兵）往下走 5 格。
5. 顯示第 4 頁：衛兵報告葛雷被殺，萊汀決定先進王城。
6. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
7. `data_fd2_chapter_current_chapter_id` 加 1，進入第 10 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 9 筆，共 5 頁：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0、1 | 開場函式 | 0x332D7、0x33312 |
| 2、3 | 打倒萊汀，事件 0x1E，兩頁之間群組 1 出場 | 0x34B0F、0x34B40 |
| 4 | 結尾函式 | 0x231E5 |

## 事件

戰場設定是 FDFIELD.DAT 第 25 筆，有兩個回合事件與一個擊倒事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x1E | 打倒萊汀 | `fd2_chapter_event_handler_1e__ch9_laiten_defeat` @ 0x34A7A | 群組 0 的其餘敵人（0xC～0x21）改成 AI 類別 0，並排定事件 0x1F 在下一回合與再下一回合觸發。萊汀在原地復活成友軍，換成角色 0x06，HP 1，AI 類別 0 + 0x80，不再帶有掉落。顯示第 2 頁，放置群組 1，再顯示第 3 頁。最後把下一批援軍設成群組 2 |
| 0x1F | 打倒萊汀之後的下一回合與再下一回合，敵方行動前 | `fd2_chapter_event_handler_1f__ch9_reinforcement` @ 0x34B5D | 第一次放置群組 2，第二次放置群組 3。視窗依序移到 (0,0)、(12,0)、(12,11)、(0,11)，各停 200 毫秒，讓玩家看到援軍出現的地方。沒有對話 |

事件 0x1F 的兩個項目在檔案中的回合都是 0xFF，由事件 0x1E 寫入實際的回合（0x34AB4、0x34AC5），見
[field.md](../program_info/field.md#執行中排定的回合事件)。

## 對話

### Page 0

```text
[索爾]
『希莉亞，看來妳父王的大軍
[LINE_ADVANCE]
　已經在等我們了！』
[LINE_ADVANCE]
[希莉亞]
『放心，交給我就是了。』
[END]
```

### Page 1

```text
[萊汀]
『殿下，以您王國公主的身份
[LINE_ADVANCE]
　怎可和這些盜匪為伍？
[LINE_ADVANCE]
　陛下已下令逮捕這幫盜賊，
[PAGE_BREAK]
　讓屬下迎接殿下回宮，這些
[LINE_ADVANCE]
　盜匪交給禁衛軍處理就可以
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[希莉亞]
『萊汀，我一直以為你是個聰
[LINE_ADVANCE]
　明人，難道連你也不相信我
[LINE_ADVANCE]
　嗎？趕快把這些禁衛軍撤走
[PAGE_BREAK]
　我要去見父王，把事情說個
[LINE_ADVANCE]
　清楚。』
[LINE_ADVANCE]
[萊汀]
『公主殿下，陛下有令在先，
[LINE_ADVANCE]
　把這幫匪徒通通抓起來再說
[LINE_ADVANCE]
　，如果您還是要護著他們的
[PAGE_BREAK]
　話，那屬下就得罪了。』
[LINE_ADVANCE]
[希莉亞]
『萊汀，你敢對我動手！』
[LINE_ADVANCE]
[萊汀]
『公主殿下，
[LINE_ADVANCE]
　請原諒屬下的無禮。
[PAGE_BREAK]
　來人，把這群盜匪都給我抓
[LINE_ADVANCE]
　起來！』
[END]
```

### Page 2

```text
[萊汀]
『唔‥公主殿下，您為何‥
[LINE_ADVANCE]
　為何要帶這些人來加害
[LINE_ADVANCE]
　陛下‥‥』
[LINE_ADVANCE]
[希莉亞]
『萊汀，我怎麼會想要加害
[LINE_ADVANCE]
　父王！宮中到底發生了
[LINE_ADVANCE]
　什麼事？』
[LINE_ADVANCE]
[萊汀]
『‥前幾天有刺客夜襲陛下的
[LINE_ADVANCE]
　寢宮，想要抓走陛下，幸好
[LINE_ADVANCE]
　打鬥聲驚動了侍衛，
[PAGE_BREAK]
　衛兵衝進來救駕，陛下才倖
[LINE_ADVANCE]
　免於難‥』
[LINE_ADVANCE]
[希莉亞]
『有這種事？！說下去！』
[LINE_ADVANCE]
[萊汀]
『刺客臨走前還揚言，
[LINE_ADVANCE]
　幾天之內一定會再來‥‥
[LINE_ADVANCE]
　陛下遭到這種驚嚇，
[PAGE_BREAK]
　幾天來一直在床上休養‥』
[LINE_ADVANCE]
[索爾]
『這件事又為何會扯到我們
[LINE_ADVANCE]
　身上？』
[LINE_ADVANCE]
[萊汀]
『為了搜查可疑份子，我們在
[LINE_ADVANCE]
　王國各地派出調查隊，結果
[LINE_ADVANCE]
　又發現了不少怪事，例如普
[PAGE_BREAK]
　里茲港的失蹤事件，而你們
[LINE_ADVANCE]
　又惹上了調查隊，結果‥』
[LINE_ADVANCE]
[希莉亞]
『大臣們一致認為我們就是刺
[LINE_ADVANCE]
　客？這太荒謬了！』
[LINE_ADVANCE]
[萊汀]
『葛雷大人相當支持這種說法
[LINE_ADVANCE]
　所以命令我們禁衛軍派兵攻
[LINE_ADVANCE]
　擊你們‥‥』
[LINE_ADVANCE]
[希莉亞]
『不是父王下令的嗎？怎麼又
[LINE_ADVANCE]
　變成葛雷了？』
[LINE_ADVANCE]
[萊汀]
『陛下多日來一直臥病在床，
[LINE_ADVANCE]
　軍令方面都是經由葛雷大人
[LINE_ADVANCE]
　發佈‥』
[END]
```

### Page 3

```text
[突擊騎兵]
『禁衛軍隊長萊汀，想不到你
[LINE_ADVANCE]
　竟敢和盜匪勾結，我們奉葛
[LINE_ADVANCE]
　雷大人之命將你逮捕！
[PAGE_BREAK]
　趕快束手就擒吧！』
[LINE_ADVANCE]
[萊汀]
『可惡，我明白了，葛雷這個
[LINE_ADVANCE]
　該死的叛徒‥‥』
[LINE_ADVANCE]
[希莉亞]
『萊汀，照這樣看來，父王處
[LINE_ADVANCE]
　境危險，我們先設法殺進去
[LINE_ADVANCE]
　再說！』
[LINE_ADVANCE]
[萊汀]
『殿下，屬下被奸人所騙，
[LINE_ADVANCE]
　有負保護陛下的使命，
[LINE_ADVANCE]
　請讓屬下和你們一起去！』
[LINE_ADVANCE]
[希莉亞]
『你受傷這麼重，還是先‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『喂！希莉亞，現在情況緊急
[LINE_ADVANCE]
　我看這傢伙蠻能打的，叫瑪
[LINE_ADVANCE]
　琳用法術給他治一下傷就可
[PAGE_BREAK]
　以上陣了，應該可以多少幫
[LINE_ADVANCE]
　上點忙吧！』
[LINE_ADVANCE]
[希莉亞]
『索爾，你說話也客氣點‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[萊汀]
『公主殿下，請給屬下一個將
[LINE_ADVANCE]
　功贖罪的機會！』
[LINE_ADVANCE]
[索爾]
『這不就好了嗎？』
[LINE_ADVANCE]
[希莉亞]
『好吧，容我再借重一次大家
[LINE_ADVANCE]
　的力量！我們上！』
[END]
```

### Page 4

```text
[士兵]
『不得了了！葛雷大人被殺了
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[萊汀]
『把話講清楚一點！倒底是怎
[LINE_ADVANCE]
　麼一回事？』
[LINE_ADVANCE]
[士兵]
『我‥我是葛雷大人房外的衛
[LINE_ADVANCE]
　兵，剛才忽然聽到房內傳出
[LINE_ADVANCE]
　一陣慘叫聲，我衝進去一看
[PAGE_BREAK]
　葛雷大人已經倒在地上不省
[LINE_ADVANCE]
　人事了‥‥』
[LINE_ADVANCE]
[萊汀]
『有這種事！公主殿下，看來
[LINE_ADVANCE]
　王城內情勢險惡，我先進去
[LINE_ADVANCE]
　探查一番，再回來向殿下報
[PAGE_BREAK]
　告！』
[LINE_ADVANCE]
[希莉亞]
『小心點！』
[END]
```
