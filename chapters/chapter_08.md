# 第 8 章 — 王城前的戰鬥

索爾一行來到亞克斯王國的王城前，守軍卻把他們當成盜匪。希莉亞拿出歷代王后的首飾「女神之淚」，表明自己是公主，
帶隊的隊長仍堅持奉國王的命令消滅他們；隊長的部下洛娜抗命，站到公主這一邊。戰後洛娜隨行保護公主，大家一起進城。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 洛娜 (0x05) | 開戰時就在場上，由玩家操作；過關後正式加入隊伍（0x235B5） | 無條件。她在戰鬥中得到的等級、經驗值與道具都會保留；陣亡時仍會加入，但要到教會復活 |

她出場時的等級與裝備見 [characters.md](../assets/characters.md#由出場紀錄決定的角色)。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 22 筆，共 60 筆。各出場群組的時機：

- 群組 0：載入戰場時。
- 群組 2～7：第 2～7 回合敵方行動前，由事件 0x1B 放置，第幾回合就放第幾組（0x349F9）。
- 群組 1、8、9、10：騎兵 (0x52) 每組兩名，共八名，沒有任何函式放置，見
  [cut_content 的 C082a](../cut_content/story.md#c082a-第-8-章沒有派出的四批騎兵增援)。

紀錄 39～59 的群組是 0xFF，單位都是等級 11 的騎兵，只是填滿名單的空位，不會出場，見
[cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；2 只攻擊打得到的對手，打不到就留在原地；加 0x80 的會優先得到回復道具，見
[battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0 | 突擊騎兵 (0x53) | 15 | 1 | 2 + 0x80 |
| 0 | 1～5 | 鎧甲武士 (0x4E) | 8 | 5 | 2 |
| 0 | 6～11 | 魔法師 (0x5A) | 11 | 6 | 2 + 0x80 |
| 0 | 12～15 | 僧侶 (0x5D) | 11 | 4 | 2 + 0x80 |
| 0 | 16～17 | 弓箭手 (0x57) | 13 | 2 | 2 |
| 2～7 | 21～32 | 騎兵 (0x52) | 12 | 每組 2，共 12 | 0 |

我方（由玩家操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 18 | 洛娜 (0x05) | 12 | 1 | 0 |

紀錄 0 的突擊騎兵就是對話中的隊長。

戰場上的單位編號：0～9 是我方隊員（鐵諾不在隊伍中時單位 6 空著，0x10AE1），0x0A 是隊長，0x0B～0x1B 是紀錄 1～17，
0x1C 是洛娜，0x1D 起依序是各回合的騎兵。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (0,16) | 寶箱 | 3000 元 |
| 1 | (23,34) | 寶箱 | 耐力藥水 (0xC7) |
| 2 | (4,34) | 寶箱 | 2500 元 |
| 3 | (14,32) | 寶箱 | 再生藥 (0xC2) |
| 4 | (3,43) | 埋藏 | 風精之羽 (0x60) |

擊倒單位：

| 紀錄 | 單位 | 出場群組 | 掉落 |
|---|---|---|---|
| 0 | 突擊騎兵 (0x53) | 0 | 事件 0x1D |
| 3 | 鎧甲武士 (0x4E) | 0 | 巨劍 (0x03) |
| 5 | 鎧甲武士 (0x4E) | 0 | 魔法水 (0xCE) |
| 7 | 魔法師 (0x5A) | 0 | 魔法水 (0xCE) |
| 10 | 魔法師 (0x5A) | 0 | 回復劑 (0xC1) |
| 12 | 僧侶 (0x5D) | 0 | 3000 元 |
| 15 | 僧侶 (0x5D) | 0 | 紅寶石 (0xCA) |
| 16 | 弓箭手 (0x57) | 0 | 3000 元 |
| 17 | 弓箭手 (0x57) | 0 | 紅寶石 (0xCA) |
| 23 | 騎兵 (0x52) | 3 | 2800 元 |
| 27 | 騎兵 (0x52) | 5 | 2200 元 |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 6 筆）：

- **武器店**：長劍 (0x02)、巨劍 (0x03)、騎槍 (0x15)、長戟 (0x16)、長弓 (0x2D)、戰斧 (0x22)、巨鎚 (0x36)、夜行裝 (0x86)、鎖子甲 (0x91)、僧侶袍 (0xA6)
- **道具店**：藥草 (0xC0)、回復劑 (0xC1)
- **神秘商店**（游標停在武器店時按 Shift+F7）：黑暗劍 (0x04)、先鋒矛 (0x17)、再生藥 (0xC2)、魔法水 (0xCE)

## 特殊機制

- **勝敗條件**：只用一般判定，敵人全滅就過關，索爾陣亡就戰敗，見 [field.md](../program_info/field.md#各章的條件)。
  場上的敵人全部倒下就過關，不必等後面的騎兵出場；還沒出場的騎兵身上的錢也就拿不到。
- **隊長決定守軍何時進攻**：開戰時在場的敵人不會主動靠近我方。打倒隊長，或到了第 15 回合敵方行動前，他們全部改成主動進攻。
  從第 2 回合開始出場的騎兵則一出場就主動進攻。
- **原版 bug**：隊長死於中毒時，不會說遺言，其他敵人也不會提早進攻，見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：站在王城前的木橋上戰鬥時，背景是城鎮，見
  [known_bugs.md](../program_info/known_bugs.md#53-第-8-章在木橋上戰鬥時背景是城鎮)。
- **原版 bug**：哈諾沒有加入隊伍時，他在第 0 頁的台詞會顯示索爾的頭像，見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)；結尾陪洛娜進城的也不是希莉亞，見
  [known_bugs.md](../program_info/known_bugs.md#36-哈諾沒有加入時過場走錯人)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_08_init` @ 0x33219 | 100 bytes |
| 結尾 | `fd2_chapter_08_end` @ 0x234BB | 257 bytes |

編譯器把各函式末段相同的指令合併，所以兩個函式都在最後跳進別章的函式：開場在 0x33278 跳到 0x33028，再由 0x33044 跳到 0x3312D；
結尾在 0x235B7 跳到 0x2327D。大小不含這些共用的指令。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. `fd2_pan_cursor_and_window(7, 0x20)` 把視窗左上角移到 (7,32)。我方隊員在 y = 41～44，這時還在畫面下方外面。
3. `fd2_cutscene_event_trigger(0x1F)`：單位 0～9 一起往上走 5 格，進入畫面。
4. 顯示第 0 頁：希莉亞表明身分，隊長仍下令進攻。
5. `fd2_pan_cursor_and_window(7, 0x17)` 把視窗左上角移到 (7,23)，看得到站在 (14,26) 的洛娜。
6. `fd2_cutscene_event_trigger(0x20)`：洛娜往下走 4 格，靠近我方。
7. 顯示第 1 頁：洛娜決定保護公主。
8. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～9 排到指定的位置，全部面向上方，洛娜（單位 0x1C）放在 (14,16)
   面向下方，視窗左上角移到 (8,14)，再恢復亮度。單位 0～9 的 x 與 y 取自 `data_fd2_chapter_ch08_end_scene_char_pos_x_table` @ 0x520FF
   與 `data_fd2_chapter_ch08_end_scene_char_pos_y_table` @ 0x52109，各 10 bytes。
2. 顯示第 3 頁：洛娜請求隨行，希莉亞邀大家一起進城。
3. `fd2_cutscene_event_trigger(0x21)`：單位 5（希莉亞）往上走 3 格，洛娜先往左讓開，再回到原來那一行；接著兩人一起往上走 5 格，離開畫面。
4. 顯示第 4 頁：索爾決定跟著希莉亞進城。
5. `data_fd2_chapter_cutscene_fade_level` 設成 1，`fd2_cutscene_event_trigger(0x22)` 讓其餘的隊員（單位 0～4、6～9）往上走 7 格，畫面隨著走路逐漸變暗，之後設回 0。
6. `fd2_set_vga_palette_range(0, 0xFF, 0x40)` 把畫面變成全黑，再把整個畫面記憶體清成 0。
7. `fd2_init_runtime_char_from_base_growth(5)` 把洛娜加入隊伍名單。
8. `fd2_save_runtime_char_to_template` 把戰場上的狀態寫回隊伍名單。
9. `data_fd2_chapter_current_chapter_id` 加 1，進入第 9 章。

已經陣亡的單位不會畫出來，所以在這一戰倒下的隊員不會出現在這段演出中。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 8 筆，共 5 頁。「位置」是把頁碼傳給 `fd2_display_dialog_scene` 的指令。

| 頁 | 顯示的時機 | 位置 |
|---|---|---|
| 0、1 | 開場函式 | 0x33255、0x33042 |
| 2 | 打倒隊長，事件 0x1D | 0x34A5D |
| 3、4 | 結尾函式 | 0x2351D、0x23558 |

## 事件

戰場設定是 FDFIELD.DAT 第 22 筆，有七個回合事件（其中六個是同一個編號）與一個擊倒事件，沒有踩格與調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x1B | 第 2～7 回合，每回合敵方行動前 | `fd2_chapter_event_handler_1b__ch8_cinematic` @ 0x349D9 | 視窗左上角移到 (8,2)，等 100 毫秒，放置編號等於目前回合數的群組，再等 100 毫秒。兩名騎兵出現在 (13,7) 與 (15,7)，那裡有人時改放在最近的空格，當回合就會行動 |
| 0x1C | 第 15 回合敵方行動前 | `fd2_chapter_event_handler_1c__ch8_ai_ctrl` @ 0x34A0E | 群組 0 的全部敵人（0x0A～0x1B）改成 AI 類別 0，開始主動進攻，0x80 旗標保留 |
| 0x1D | 打倒隊長 | `fd2_chapter_event_handler_1d__ch8_captain_defeat` @ 0x34A3C | 顯示第 2 頁：隊長的遺言。接著呼叫事件 0x1C 的函式，讓其餘守軍開始進攻 |

## 對話

### Page 0

```text
[貝克威]
『看！城堡就在眼前了！』
[LINE_ADVANCE]
[亞雷斯]
『可是，我們一路上居然都沒
[LINE_ADVANCE]
　遇到敵軍，莫非‥‥』
[LINE_ADVANCE]
[哈諾]
『你說對啦，他們都在這裡等
[LINE_ADVANCE]
　我們呢！』
[LINE_ADVANCE]
[突擊騎兵]
『大膽的盜匪，不管你們有多
[LINE_ADVANCE]
　厲害，這裡就是你們的葬身
[LINE_ADVANCE]
　之處了！』
[LINE_ADVANCE]
[希莉亞]
『等等！大家聽我說，不要再
[LINE_ADVANCE]
　打了！我們不是敵人‥‥』
[LINE_ADVANCE]
[突擊騎兵]
『你們以為這種話我會相信？
[LINE_ADVANCE]
　你們當我是白癡嗎？』
[LINE_ADVANCE]
[希莉亞]
『無禮者！好吧，你瞧瞧這是
[LINE_ADVANCE]
　什麼？』
[LINE_ADVANCE]
[突擊騎兵]
『咦！這是‥這是歷代王后所
[LINE_ADVANCE]
　擁有的「女神之淚」首飾！
[LINE_ADVANCE]
　這首飾應該是在公主的手中
[PAGE_BREAK]
　，難道‥‥』
[LINE_ADVANCE]
[希莉亞]
『沒錯，我就是亞克斯王國的
[LINE_ADVANCE]
　公主希莉亞，我以公主之名
[LINE_ADVANCE]
　命令你們立刻收起武器！』
[LINE_ADVANCE]
[突擊騎兵]
『可‥可是‥殿下您們攻擊我
[LINE_ADVANCE]
　軍的探查隊與士兵，此事證
[LINE_ADVANCE]
　據確鑿，為何殿下您會‥』
[LINE_ADVANCE]
[希莉亞]
『我們和他們間發生了點誤會
[LINE_ADVANCE]
　這些士兵極為蠻橫，不肯聽
[LINE_ADVANCE]
　我說明，只好先把他們打發
[PAGE_BREAK]
　掉啦！』
[LINE_ADVANCE]
[洛娜]
『隊長，這的確是公主殿下沒
[LINE_ADVANCE]
　錯！我們先迎接公主進城，
[LINE_ADVANCE]
　餘事以後再說‥‥』
[LINE_ADVANCE]
[突擊騎兵]
『這‥這怎麼行！陛下親自吩
[LINE_ADVANCE]
　咐，要我把這些亂黨消滅，
[LINE_ADVANCE]
　我若沒有做到，就是違抗王
[PAGE_BREAK]
　命！』
[LINE_ADVANCE]
[洛娜]
『可是‥‥』
[LINE_ADVANCE]
[突擊騎兵]
『不用多說了！誰敢違抗王命
[LINE_ADVANCE]
　，一律殺無赦！弟兄們上啊
[LINE_ADVANCE]
　！』
[END]
```

### Page 1

```text
[洛娜]
『公主，妳放心！我身為史卡
[LINE_ADVANCE]
　迪家的人，一定會捨命保護
[LINE_ADVANCE]
　妳的！』
[LINE_ADVANCE]
[突擊騎兵]
『洛娜，妳竟敢違逆我的命令
[LINE_ADVANCE]
　！妳也準備死吧！』
[END]
```

### Page 2

```text
[突擊騎兵]
『公主殿下‥‥屬下也是遵命
[LINE_ADVANCE]
　行事，冒犯之處，請您原諒
[LINE_ADVANCE]
　‥‥啊‥‥』
[END]
```

### Page 3

```text
[希莉亞]
『唉！事情為什麼會變成這樣
[LINE_ADVANCE]
　‥‥我得去見父王一面，
[LINE_ADVANCE]
　把事情弄個清楚才行。』
[LINE_ADVANCE]
[洛娜]
『公主殿下，現在宮中情勢混
[LINE_ADVANCE]
　亂，請容屬下隨行，以保護
[LINE_ADVANCE]
　殿下的安全。』
[LINE_ADVANCE]
[希莉亞]
『剛才妳說妳是史卡迪家的人
[LINE_ADVANCE]
　‥‥可是指騎士世家的史卡
[LINE_ADVANCE]
　迪家族？』
[LINE_ADVANCE]
[洛娜]
『是的！我史卡迪家的族人世
[LINE_ADVANCE]
　代都擔負保護王族的使命，
[LINE_ADVANCE]
　如今雖然我家族只剩下我一
[PAGE_BREAK]
　個人，屬下仍會盡忠職守，
[LINE_ADVANCE]
　誓以性命保護殿下的安全。
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[希莉亞]
『我明白了，妳就跟我來吧‥
[LINE_ADVANCE]
　‥索爾，亞雷斯，以後我還
[LINE_ADVANCE]
　要借重你們的力量，你們也
[PAGE_BREAK]
　和我一起進城吧！』
[END]
```

### Page 4

```text
[索爾]
『希莉亞‥‥是王國公主？
[LINE_ADVANCE]
　那悠妮的身份又是怎麼
[LINE_ADVANCE]
　一回事？』
[LINE_ADVANCE]
[亞雷斯]
『很簡單，是我們搞錯啦。
[LINE_ADVANCE]
　現在該怎麼辦？』
[LINE_ADVANCE]
[索爾]
『事到如今，也只有跟著希莉
[LINE_ADVANCE]
　亞進去看看了。走吧！』
[END]
```
