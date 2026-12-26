# 第 17 章 — 血與冰之刃

蜜蒂查到有大批敵人聚集在冰島上，索爾一行與她一起殺上島，打倒帶頭的水魔神（對白稱他冰魔神），得到寶石「冰之眼」。
戰後，奉龍人之王聖寇拉斯之命來調查、卻被關在冰穴裡的龍人劍士凱拉斯脫身出來，加入隊伍。蜜蒂在第 16 章沒有加入時，這一章仍會一起作戰，戰後才告別離開。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 凱拉斯 (0x10) | 結尾加入隊伍（0x23CC1） | 無條件 |

加入的是依角色基礎值新建的資料：等級 2，裝備暗殺刀 (0x10) 與潛行服 (0x8A)。他不能轉職，否則遊戲會停住，這是原版的 bug，見
[known_bugs.md](../program_info/known_bugs.md#1-凱拉斯轉職時遊戲停住)。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 49 筆，共 60 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 1：隊伍名單中沒有蜜蒂時，由開場函式放置（0x335CD），出現在 (23,34)。
- 群組 2：第 4 回合友軍行動前，由事件 0x28 放置（0x34FD7），出現在地圖下緣 (23,43) 附近。
- 群組 3：結尾函式放置（0x23BDE 或 0x23C55），只在結尾的演出中出現，不參加戰鬥。

紀錄 46～59 是盜賊 (0x60)，群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；1 只追 28 步以內的對手；2 移動後打得到對手才出擊，否則留在原地。加 0x40 的在同分時優先用物理攻擊，
加 0x80 的會優先得到回復道具，見 [battle.md](../program_info/battle.md#ai-類別)。這一章沒有事件會改變 AI 類別。單位的數值見
[enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0 | 水魔神 (0x7B) | 10 | 1 | 2 + 0xC0 |
| 0 | 1～3 | 黑暗騎士 (0x55) | 10 | 3 | 2 |
| 0 | 4～9、12～18 | 黑暗戰士 (0x50) | 9 | 13 | 2 |
| 0 | 10、19 | 黑暗戰士 (0x50) | 9 | 2 | 1 |
| 0 | 11、20～25 | 黑暗法師 (0x5B) | 9 | 7 | 2 |
| 0 | 26～35 | 獸人隊長 (0x67) | 21 | 10 | 0 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 2 | 37～44 | 士兵 (0x44) | 25 | 8 | 0 + 0x80 |
| 3 | 45 | 凱拉斯 (0x10) | 3 | 1 | 0 |

我方（由玩家操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 1 | 36 | 蜜蒂 (0x12) | 1 | 1 | 0 + 0x80 |

戰場上的單位編號：0～0xF 是我方隊員（不足 16 人時最後面的編號空著，0x10AF6），0x10 是水魔神，0x11～0x33 是紀錄 1～35。之後的編號依蜜蒂在不在隊伍名單中而不同：

| 單位 | 蜜蒂在隊伍名單中 | 蜜蒂不在隊伍名單中 |
|---|---|---|
| 蜜蒂 | 0～0xF 之中的一個 | 0x34 |
| 士兵 | 0x34～0x3B | 0x35～0x3C |
| 凱拉斯 | 0x3C | 0x3D |

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (1,0) | 寶箱 | 神聖之水 (0xC3) |
| 1 | (0,1) | 寶箱 | 控制中樞 (0xD0) |
| 2 | (44,43) | 寶箱 | 鑽石 (0xCC) |
| 3 | (45,44) | 寶箱 | 護手刀 (0x11) |
| 4 | (19,6) | 寶箱 | 10000 元 |
| 5 | (28,6) | 寶箱 | 10000 元 |
| 6 | (23,14) | 寶箱 | 神聖之水 (0xC3) |
| 7 | (6,22) | 寶箱 | 力量藥水 (0xC6) |
| 8 | (39,20) | 寶箱 | 生命之實 (0x5E) |
| 9 | (22,17) | 寶箱 | 再生藥 (0xC2) |
| 10 | (24,17) | 寶箱 | 風精之羽 (0x60) |
| 11 | (23,17) | 寶箱 | 心眼之書 (0x5C) |

寶物 0～3 在地圖左上角與右下角，與戰場之間隔著只有飛行單位能通過的地形（類別 1）。步行的單位走不到，要由飛行單位過去，或以傳送術把隊員送過去。

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 水魔神 (0x7B) | 0 | 事件 0x29，得到冰之眼 (0xD5) |
| 1 | 黑暗騎士 (0x55) | 0 | 再生藥 (0xC2) |
| 6 | 黑暗戰士 (0x50) | 0 | 神聖之水 (0xC3) |
| 12 | 黑暗戰士 (0x50) | 0 | 再生藥 (0xC2) |
| 17 | 黑暗戰士 (0x50) | 0 | 18000 元 |
| 20 | 黑暗法師 (0x5B) | 0 | 神聖之水 (0xC3) |
| 27 | 獸人隊長 (0x67) | 0 | 再生藥 (0xC2) |
| 33 | 獸人隊長 (0x67) | 0 | 藍寶石 (0xCB) |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 15 筆）：

- **武器店**：暗殺刀 (0x10)、惡魔之矛 (0x19)、血之斧 (0x25)、狙擊弓 (0x31)、魔法杖 (0x38)、毒爪 (0x41)、潛行服 (0x8A)、魔法鱗甲 (0x95)、霧之袍 (0xA9)、鎧甲 (0x9C)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻劑 (0xC5)
- **神秘商店**（游標停在酒店時按 Shift+F5）：神聖之水 (0xC3)、水晶粒 (0xCF)、十字弓 (0x61)

## 特殊機制

- **勝敗條件**：敵人全滅就過關；索爾陣亡就戰敗。蜜蒂不在隊伍名單中時，另外登場的她（單位 0x34）陣亡也算戰敗，戰況畫面列出的戰敗條件也會
  多出這一項（0x1B5AC）。見 [field.md](../program_info/field.md#各章的條件)。
- **蜜蒂必須出戰**：她在隊伍名單中，而且隊伍（含索爾）超過 16 人、需要選擇出戰隊員時，一定要選她，見
  [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **沒有加入隊伍的蜜蒂由玩家操作**：她可以撿寶物、得到掉落物與經驗值，但結尾只把隊伍名單中有的人寫回名單（0x11555），她身上的東西過關後全部失去。
  由她打倒水魔神時，冰之眼會進到她的道具欄，要在過關之前交給別人，否則會跟著她消失，之後換不到天空之鑰，見
  [known_bugs.md](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **我方分成四隊開場**：單位 0～3 在南方 (23,36) 附近，4～7 在北方 (22,6) 附近，8～0xB 在西方 (6,23) 附近，0xC～0xF 在東方 (39,23) 附近。
- **用不到的解毒劑**：八名士兵都帶著解毒劑，但電腦不會使用，見
  [C099a](../cut_content/items.md#c099a-友軍帶著卻不會使用的解毒劑)。
- **原版 bug**：水魔神死於中毒時，得不到冰之眼，第 3、4 頁對話也不出現，見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：士兵打倒敵人時，敵人身上的道具與金錢會消失；打倒水魔神時對話照常播放，冰之眼卻永久消失，見
  [known_bugs.md](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)。
- **原版 bug**：不在隊伍名單中的蜜蒂如果是這一回合最後一個行動的單位，攻擊時被反擊打倒，第 2 頁的遺言會連續顯示兩次，見
  [known_bugs.md](../program_info/known_bugs.md#56-戰敗的遺言顯示兩次)。
- **原版 bug**：士兵攻擊敵人時，偶爾會讓那個敵人連升數級，見
  [known_bugs.md](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **原版 bug**：黑暗法師可能整回合什麼都不做，見
  [known_bugs.md](../program_info/known_bugs.md#25-電腦的三種行動同分時什麼都不做)。
- **原版 bug**：八名士兵出場之前就過關時，結尾的凱拉斯不會走進場，見
  [known_bugs.md](../program_info/known_bugs.md#35-結尾新登場的人沒有走進場)。
- **原版 bug**：哈諾沒有加入隊伍時，他在第 0 頁的台詞會顯示索爾的頭像，見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_17_init` @ 0x335AA | 48 bytes |
| 結尾 | `fd2_chapter_17_end` @ 0x23B5F | 374 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式最後跳進第 12 章的開場函式（0x3344D），顯示對話與移動游標的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. `fd2_check_party_has_char_id(0x12)` 查隊伍名單中有沒有蜜蒂；沒有時以 `fd2_place_spawn_group_and_dump_tmp(1)` 放置群組 1，也就是蜜蒂。
3. 顯示第 0 頁：眾人看見島上的敵人，水魔神向蜜蒂叫陣。
4. `fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
2. `fd2_check_party_has_char_id(0x12)` 查隊伍名單中有沒有蜜蒂，分成兩條路。

   蜜蒂在隊伍名單中：

   - 顯示第 5 頁：蜜蒂邀眾人繼續追查。隊員留在戰鬥結束時的位置。
   - `fd2_pan_cursor_and_window(0x11, 0xE)` 把視窗左上角移到 (17,14)。
   - `fd2_place_spawn_group_and_dump_tmp(3)` 讓凱拉斯在 (23,11) 出場。
   - `fd2_cutscene_event_trigger(0x34)`：凱拉斯（單位 0x3C）往下走 5 格。

   蜜蒂不在隊伍名單中：

   - `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0xF 排到指定的位置、全部面向下方，蜜蒂（單位 0x34）放在 (23,23) 面向上方，
     視窗左上角移到 (17,17)，再恢復亮度。單位 0～0xF 的 x 與 y 取自 `data_fd2_chapter_ch17_end_scene_char_pos_x_table` @ 0x521A3 與
     `data_fd2_chapter_ch17_end_scene_char_pos_y_table` @ 0x521B3，各 16 bytes。
   - 顯示第 7 頁：蜜蒂向眾人告別。
   - `fd2_cutscene_event_trigger(0x32)`：蜜蒂往下走 5 格，離開畫面。
   - 視窗左上角移到 (17,14)，放置群組 3，與另一條路相同。
   - `fd2_cutscene_event_trigger(0x33)`：凱拉斯（單位 0x3D）往下走 5 格。
3. 顯示第 6 頁：凱拉斯問冰魔神是不是他們打倒的。
4. `fd2_cutscene_event_trigger(0x35)`：單位 0～0xF 一起轉向上方。
5. 顯示第 8 頁：凱拉斯說明來歷，加入隊伍。
6. `fd2_init_runtime_char_from_base_growth(0x10)` 把凱拉斯加入隊伍名單。
7. `data_fd2_chapter_current_chapter_id` 加 1，進入第 18 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 17 筆，共 9 頁。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0 | 開場函式 | 0x33464 |
| 1 | 第 4 回合，事件 0x28 | 0x34C0D |
| 2 | 不在隊伍名單中的蜜蒂（單位 0x34）陣亡，由勝敗判定函式顯示，之後戰敗 | 0x208B4 |
| 3、4 | 打倒水魔神，事件 0x29 | 0x35020、0x35058 |
| 5 | 結尾函式，蜜蒂在隊伍名單中 | 0x23BB6 |
| 6 | 結尾函式 | 0x23C7E |
| 7 | 結尾函式，蜜蒂不在隊伍名單中 | 0x23C23 |
| 8 | 結尾函式 | 0x23CAF |

## 事件

戰場設定是 FDFIELD.DAT 第 49 筆，有一個回合事件與一個擊倒事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x28 | 第 4 回合友軍行動前 | `fd2_chapter_event_handler_28__ch17_dialog_with_state` @ 0x34FCB | 放置群組 2 的八名士兵，視窗左上角移到 (17,37)，顯示第 1 頁。士兵當回合就會行動 |
| 0x29 | 打倒水魔神 | `fd2_chapter_event_handler_29__ch17_eye_gem_drop` @ 0x34FF0 | 顯示第 3 頁，把冰之眼交給得到掉落物的單位，再顯示第 4 頁。道具欄已滿時，要丟掉一件才能收下，不換就失去冰之眼 |

## 對話

### Page 0

```text
[蜜蒂]
『我所料果然不差，瞧，一大
[LINE_ADVANCE]
　堆敵人集結在這小小的冰島
[LINE_ADVANCE]
　上，一定有什麼圖謀‥‥』
[LINE_ADVANCE]
[哈瓦特]
『讓我看看‥哎呀！有獸人
[LINE_ADVANCE]
　黑暗戰士和沒見過的傢伙呢
[LINE_ADVANCE]
　聲勢似乎頗為浩大的樣子！
[PAGE_BREAK]
　』
[LINE_ADVANCE]
[亞雷斯]
『密蒂前輩，我們‥我們現在
[LINE_ADVANCE]
　該怎麼辦呢？』
[LINE_ADVANCE]
[索爾]
『那還用說！把他們全宰了，
[LINE_ADVANCE]
　事情就可以告一段落了！』
[LINE_ADVANCE]
[蜜蒂]
『這樣嗎？我也同意索爾的看
[LINE_ADVANCE]
　法‥總勝於站在這裡發呆吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[亞雷斯]
『是啊！我們千里迢迢的趕來
[LINE_ADVANCE]
　這裡，不就是要把事情弄清
[LINE_ADVANCE]
　楚嗎？』
[LINE_ADVANCE]
[哈諾]
『小心！敵人已經注意到我們
[LINE_ADVANCE]
　了！』
[LINE_ADVANCE]
[水魔神]
『劍聖密蒂嗎？妳總算來了，
[LINE_ADVANCE]
　我知道這幾天來妳一直在調
[LINE_ADVANCE]
　查此地的事‥唔，看來妳還
[PAGE_BREAK]
　帶了不少陪葬的傢伙，這一
[LINE_ADVANCE]
　來這冰島上可有得熱鬧了‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[貝克威]
『密蒂前輩，這奇怪的傢伙就
[LINE_ADVANCE]
　是事件的元兇首惡嗎？』
[LINE_ADVANCE]
[蜜蒂]
『我想應該是。別小看他這奇
[LINE_ADVANCE]
　形怪狀的模樣，我感覺得到
[LINE_ADVANCE]
　他身上有強大的魔力‥‥總
[PAGE_BREAK]
　之，這是個棘手的強敵，索
[LINE_ADVANCE]
　爾你要特別小心！』
[LINE_ADVANCE]
[索爾]
『哼，我才不怕這傢伙呢！
[LINE_ADVANCE]
　大家上啊！』
[LINE_ADVANCE]
[水魔神]
『真沒格調的傢伙，本來還想
[LINE_ADVANCE]
　和你們聊聊的，只好早點送
[LINE_ADVANCE]
　你們下地獄了‥給我殺個片
[PAGE_BREAK]
　甲不留！』
[END]
```

### Page 1

```text
[士兵]
『密蒂閣下，我們沒有來遲吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[蜜蒂]
『各位來的正好！敵人兵力強
[LINE_ADVANCE]
　大，請各位盡力作戰，我們
[LINE_ADVANCE]
　務必取得勝利！』
[LINE_ADVANCE]
[士兵]
『是！我們一定不會讓閣下您
[LINE_ADVANCE]
　失望的！』
[END]
```

### Page 2

```text
[蜜蒂]
『啊‥黑暗的力量果真強大，
[LINE_ADVANCE]
　我的修練還是不夠‥剩下的
[LINE_ADVANCE]
　只好拜託你們了‥‥』
[END]
```

### Page 3

```text
[水魔神]
『為什麼‥為什麼這些下賤的
[LINE_ADVANCE]
　人類居然能打倒我？‥‥
[LINE_ADVANCE]
　主人，救救我‥‥』
[END]
```

### Page 4

```text
[米亞斯多德]
『咦！這可不是‥「冰之眼」
[LINE_ADVANCE]
　寶石？原來是在冰魔神的
[LINE_ADVANCE]
　身上‥‥』
[LINE_ADVANCE]
[蜜蒂]
『你也知道「魔眼寶石」的事
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[米亞斯多德]
『嗯，自從我知道某個古老的
[LINE_ADVANCE]
　傳說以來，就一直在追尋
[LINE_ADVANCE]
　其中的秘密。但為什麼這
[PAGE_BREAK]
　些傢伙會擁有其中之一？
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[蜜蒂]
『我們也正在調查這一點，目
[LINE_ADVANCE]
　前唯一可以肯定的是，這
[LINE_ADVANCE]
　絕對不會是什麼好事‥嗯
[PAGE_BREAK]
　這件事還是等打完仗再來
[LINE_ADVANCE]
　談好了‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『也好，反正這場仗已是勝利
[LINE_ADVANCE]
　在望了！』
[END]
```

### Page 5

```text
[蜜蒂]
『原來我們打倒的傢伙叫做冰
[LINE_ADVANCE]
　魔神，看來和你們上次救出
[LINE_ADVANCE]
　國王時遇到的地魔神是一夥
[PAGE_BREAK]
　的。他們真正的目的究竟為
[LINE_ADVANCE]
　何，現在仍然是一個謎，看
[LINE_ADVANCE]
　來我們還有好長一段路要走
[PAGE_BREAK]
　‥‥各位可願意和我繼續一
[LINE_ADVANCE]
　起追索這批邪惡之徒？』
[LINE_ADVANCE]
[索爾]
『可是‥我們原先是要找到賢
[LINE_ADVANCE]
　者約拿，請他醫治悠妮小姐
[LINE_ADVANCE]
　的失憶症的‥‥』
[LINE_ADVANCE]
[蜜蒂]
『約拿？他就是這次調查行動
[LINE_ADVANCE]
　的發起人啊！他以各種方法
[LINE_ADVANCE]
　召集了馬拉大陸各地的勇士
[PAGE_BREAK]
　能人，一起向這個未知的陰
[LINE_ADVANCE]
　謀和其計畫者挑戰，難道你
[LINE_ADVANCE]
　們不知道此事？』
[LINE_ADVANCE]
[索菲亞]
『約拿確是有請我前往北方的
[LINE_ADVANCE]
　黑森林與他會合，但他並沒
[LINE_ADVANCE]
　有說明原因‥‥現在我總算
[PAGE_BREAK]
　明白了！』
[END]
```

### Page 6

```text
[凱拉斯]
『小伙子們！是你們一行打敗
[LINE_ADVANCE]
　冰魔神的嗎？』
[END]
```

### Page 7

```text
[蜜蒂]
『原來我們打倒的傢伙叫做冰
[LINE_ADVANCE]
　魔神，看來和你們上次救出
[LINE_ADVANCE]
　國王時遇到的地魔神是一夥
[PAGE_BREAK]
　的。他們真正的目的究竟為
[LINE_ADVANCE]
　何，現在仍然是一個謎‥』
[LINE_ADVANCE]
[塞可邦勒]
『密蒂閣下，那您往後有什麼
[LINE_ADVANCE]
　打算？』
[LINE_ADVANCE]
[蜜蒂]
『繼續追查敵人的底細。此行
[LINE_ADVANCE]
　有多麼危險，你們現在應該
[LINE_ADVANCE]
　很清楚了，如果愛惜性命的
[PAGE_BREAK]
　話，就到此為止比較好。
[LINE_ADVANCE]
　賽可邦德，他們就交給你了
[LINE_ADVANCE]
　時間緊迫，我得先走一步
[PAGE_BREAK]
　‥‥』
[END]
```

### Page 8

```text
[索爾]
『這還需要懷疑嗎？對了，你
[LINE_ADVANCE]
　是從哪裡跑出來的？和冰魔
[LINE_ADVANCE]
　神是一夥的嗎？』
[LINE_ADVANCE]
[凱拉斯]
『別誤會，我是龍人族的劍士
[LINE_ADVANCE]
　凱拉斯，奉命前來冰島調查
[LINE_ADVANCE]
　時不小心中了這些雜碎的奸
[PAGE_BREAK]
　計，一直被關在地下的冰穴
[LINE_ADVANCE]
　中；不久前我才設法掙脫繩
[LINE_ADVANCE]
　結跑出來。』
[LINE_ADVANCE]
[亞雷斯]
『冰魔神和其部下確實已被我
[LINE_ADVANCE]
　們打倒了，我想你可以放心
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[凱拉斯]
『這樣嗎？能夠打倒冰魔神，
[LINE_ADVANCE]
　真是一件了不起的成就‥‥
[LINE_ADVANCE]
　不過你們為何要與他們作對
[PAGE_BREAK]
　呢？』
[LINE_ADVANCE]
[索爾]
『這哪需要理由！那些傢伙在
[LINE_ADVANCE]
　大陸各地胡作非為，我們的
[LINE_ADVANCE]
　目的雖然是尋找賢者約拿，
[PAGE_BREAK]
　但是看到他們的種種惡行，
[LINE_ADVANCE]
　怎麼可以置之不理？』
[LINE_ADVANCE]
[亞雷斯]
『我們一路上與敵人交戰，不
[LINE_ADVANCE]
　但因此交了不少朋友，戰技
[LINE_ADVANCE]
　也大為提昇，而約拿恰巧也
[PAGE_BREAK]
　在調查此事，我們的方向正
[LINE_ADVANCE]
　好與他不謀而合。』
[LINE_ADVANCE]
[凱拉斯]
『原來如此‥我族之王聖寇拉
[LINE_ADVANCE]
　斯也受到約拿之邀出面調查
[LINE_ADVANCE]
　此事，因此他與我分頭前往
[PAGE_BREAK]
　冰島和西方的沙漠，想查明
[LINE_ADVANCE]
　敵人的底細，結果我沒料到
[LINE_ADVANCE]
　敵人大軍聚集於此，一下子
[PAGE_BREAK]
　就被抓了‥』
[LINE_ADVANCE]
[米亞斯多德]
『聖寇拉斯陛下竟然也親自出
[LINE_ADVANCE]
　馬了，看來事態一定非同小
[LINE_ADVANCE]
　可。』
[LINE_ADVANCE]
[凱拉斯]
『是啊！只是我有負陛下使命
[LINE_ADVANCE]
　被關了這麼多天，約定的日
[LINE_ADVANCE]
　期早過了，也不知道接下來
[PAGE_BREAK]
　該怎麼辦‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『那你乾脆加入我們一行好了
[LINE_ADVANCE]
　反正陛下遲早也會和賢者約
[LINE_ADVANCE]
　拿會合，和我們一起去找約
[PAGE_BREAK]
　拿，不是也一樣可以找到陛
[LINE_ADVANCE]
　下嗎？』
[LINE_ADVANCE]
[凱拉斯]
『你說的有理，不過不知道這
[LINE_ADVANCE]
　些朋友們‥‥』
[LINE_ADVANCE]
[亞雷斯]
『龍人戰士是尊貴的武士，既
[LINE_ADVANCE]
　然目的一致，我們當然歡迎
[LINE_ADVANCE]
　你加入！』
[LINE_ADVANCE]
[索爾]
『是啊！被抓並不可恥，這筆
[LINE_ADVANCE]
　帳以後再和敵人清算就好了
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[凱拉斯]
『多謝各位！劍士凱拉斯，以
[LINE_ADVANCE]
　後請多多指教。』
[LINE_ADVANCE]
[索爾]
『好極了，又多了一個新伙伴
[LINE_ADVANCE]
　不過，我可不想繼續待在這
[LINE_ADVANCE]
　個光禿禿的冰島上，索菲亞
[PAGE_BREAK]
　我們下一步該怎麼走？』
[LINE_ADVANCE]
[索菲亞]
『應該是再往北經過山道，前
[LINE_ADVANCE]
　往史威特平原‥‥』
[LINE_ADVANCE]
[哈瓦特]
『那是條滿偏僻的山道，知道
[LINE_ADVANCE]
　的人不多，想必往後的旅程
[LINE_ADVANCE]
　應該會比較平靜了。
[PAGE_BREAK]
　哈哈哈！』
[LINE_ADVANCE]
[索爾]
『但願如此。我們這就上路吧
[LINE_ADVANCE]
　！』
[END]
```
