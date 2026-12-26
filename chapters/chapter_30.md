# 第 30 章 — 傳說的終章

超荷的能量造成空間扭曲，眾人卻都活了下來。空魔神 (ASR-06) 叫出重新製造的地、水、風、火四魔神，要把悠妮 (ASR-07) 和索爾一行徹底消滅。
打倒空魔神之後，悠妮說出古代戰爭與空中要塞的由來，把眾人送回馬拉大陸，自己留在要塞上，要把它帶進超空間，永遠從世界上消失。接著播放結局。

## 加入角色

沒有人在這一章加入。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 88 筆，共 70 筆。各出場群組的時機：

- 群組 0：載入戰場時，是五個魔神與兩名機甲隊長。
- 群組 1、2、3：事件 0x52 第一、二、三階段時放置，各兩名機甲隊長，見「事件」。

紀錄 13～69 是出場群組 0xFF 的盜賊 (0x60)，沒有任何函式放置，不會出場。

表中的 AI 類別 0 會主動找對手攻擊，8 完全不行動，見 [battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md)。

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 | 會用的法術 |
|---|---|---|---|---|---|---|
| 0 | 0 | 空魔神 (0x7E)，首領 | 40 | 1 | 8 | 天火術、神雷術 |
| 0 | 1 | 火魔神 (0x7D) | 30 | 1 | 8 | 天火術 |
| 0 | 2 | 風魔神 (0x7C) | 30 | 1 | 8 | 神雷術 |
| 0 | 3 | 水魔神 (0x7B) | 32 | 1 | 8 | 神恩術、魔刃術、魔鎧術 |
| 0 | 4 | 地魔神 (0x7A) | 30 | 1 | 0 | 裂地術 |
| 0 | 5～6 | 機甲隊長 (0x74) | 28 | 2 | 0 | — |
| 1 | 7～8 | 機甲隊長 (0x74) | 28 | 2 | 0 | — |
| 2 | 9～10 | 機甲隊長 (0x74) | 28 | 2 | 0 | — |
| 3 | 11～12 | 機甲隊長 (0x74) | 28 | 2 | 0 | — |

戰場上的單位編號：0～0x13 是出戰編成選出的隊員，0x14 是空魔神，0x15 是火魔神，0x16 是風魔神，0x17 是水魔神，0x18 是地魔神，
0x19 與 0x1A 是群組 0 的機甲隊長。援軍依出場的先後從 0x1B 接著編號。

## 寶物

地圖上沒有寶物，敵人身上也沒有道具或金錢可以拿。擊倒時有反應的是五個魔神：

| 紀錄 | 單位 | 掉落 |
|---|---|---|
| 0 | 空魔神 (0x7E) | 事件 0x53 |
| 1～4 | 火、風、水、地魔神 | 事件 0x51 |

## 商店

本章出戰前沒有城鎮，沒有商店；只問要不要存檔，接著就選擇出戰的隊員。

## 特殊機制

- **勝敗條件**：打倒空魔神（單位 0x14）就過關，不必消滅其他敵人，也不限回合。索爾或悠妮陣亡就戰敗。見 [field.md](../program_info/field.md#各章的條件)。
- **悠妮必須出場**：沒有選她就不能出戰（0x31C70～0x31CCA），選了會排在單位 1，見 [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **魔神一次來一個**：開戰時只有地魔神與兩名機甲隊長會行動。每打倒一個魔神，下一回合就換下一個來到戰場中央，順序是水、風、火，最後是空魔神。
- **可以提早去打空魔神**：他與等待中的魔神在戰場上方，中間隔著走不過去的地形，要靠會飛的隊員，或用傳送術把人送到 (22,0)～(22,9) 一帶的通道上。
  傳送術不限制目的地的距離（0x115B6）。有單位在那裡完成行動，空魔神就會開始行動，見「事件」的 0x50。
- **魔神的法術**：地魔神的裂地術以自己為中心，打 9 步以內不會飛的隊員。水魔神不會攻擊法術，但會替同伴恢復 HP，範圍內有兩名以上的敵方單位
  還沒有加成、又沒有更好的攻擊機會時，也會使用魔刃術與魔鎧術。空魔神開始行動後，可以在同一回合施法又攻擊。
- **對話中的治療只是演出**：第 2 頁說身上的傷都痊癒了，但開場函式只讓畫面閃白，沒有回復 HP。活著的隊員在第 29 章結尾寫回名單時由 `fd2_save_runtime_char_to_template` @ 0x11506 補滿。
- **原版 bug**：在下一個魔神出現之前又打倒一個，會少一段對話與兩名機甲隊長，見
  [known_bugs.md](../program_info/known_bugs.md#22-第-30-章連續打倒兩個魔神會跳過一個階段)。
- **原版 bug**：地、水、風、火魔神死於中毒時不會進到下一階段，少一段對話與兩名機甲隊長；空魔神也不會來到中央，得用上面的方法過去打他。
  空魔神死於中毒時仍然過關，只是不顯示第 8 頁，其他敵人也不會一起倒下，結尾時還留在場上。見
  [known_bugs.md](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：悠妮如果是這一回合最後一個行動的單位，攻擊時被反擊打倒，第 7 頁的遺言會連續顯示兩次，見
  [known_bugs.md](../program_info/known_bugs.md#56-戰敗的遺言顯示兩次)。
- **原版 bug**：空魔神的 DP 是 620，地魔神 600，水魔神 592，機甲隊長 544，火魔神 520，風魔神也有 500。AP 不夠的鐵諾對牠們施放熾炎刀，反而會替牠們補血，見
  [known_bugs.md](../program_info/known_bugs.md#10-劍技替敵人補血)。
- **原版 bug**：結局逐一介紹隊員時按鍵，會跳過其餘的隊員，見 [known_bugs.md](../program_info/known_bugs.md#45-結局按鍵會跳過隊員或重播最後一位)。
- **走到這一章的條件**：第 27 章結束時要有天空之鑰 (0x64)，否則遊戲在那裡就進入結局，見 [items.md](../assets/items.md)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_30_init` @ 0x33E3C | 316 bytes |
| 結尾 | `fd2_chapter_30_end` @ 0x25757 | 544 bytes |

編譯器把各函式末段相同的指令合併，所以開場函式最後在 0x33F73 跳進第 5 章的開場函式（0x3313B）；共用的部分不算在上面的大小內。

### 開場函式

`fd2_cinematic_warp_char_to_tile` 把游標移到指定的格子，再播放傳送的光柱，讓單位出現在那裡。

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. `fd2_cutscene_event_trigger(0x57)`：單位 0～0x13 都面向上方。
3. `fd2_pan_cursor_and_window(0x10, 0x13)` 把視窗左上角移到 (16,19)，顯示第 0 頁：空魔神決定先消滅眾人，再重新執行計畫。
4. 視窗移到 (16,1)，空魔神就在 (22,4)。四個魔神依序傳送進場：火魔神到 (21,5)、風魔神到 (23,5)、水魔神到 (20,5)、地魔神到 (24,5)。
5. 顯示第 1 頁：空魔神說明這批魔神是改良版本，悠妮要拿出控制中樞真正的力量。
6. `fd2_animate_palette_flash_pulse_white` 讓畫面閃白，再顯示第 2 頁：眾人恢復力氣，空魔神派地魔神出戰。
7. 視窗移到 (16,14)，地魔神傳送到 (22,18)，兩名機甲隊長傳送到他兩旁的 (21,18) 與 (23,18)。
8. `fd2_clear_all_chars_facing` 讓所有單位面向下方，`fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_setup_chars_and_camera_for_intro` 讓畫面變暗，把單位 0～0x13 排到指定的位置，視窗左上角移到 (16,18)，再恢復亮度。
   悠妮（單位 1）站在 (22,19) 面向下方，其他人在她下方面向上方。x、y 與面向取自 `data_fd2_chapter_ch30_end_scene_char_pos_x_table` @ 0x52327、
   `data_fd2_chapter_ch30_end_scene_char_pos_y_table` @ 0x5233B 與 `data_fd2_chapter_ch30_end_scene_char_facing_table` @ 0x5234F，各 20 bytes。
2. 顯示第 9 頁：悠妮說明古代戰爭與要塞的由來。
3. `fd2_cutscene_event_trigger(0x58)`：悠妮轉身朝上，停 15 個 tick，再轉回來朝下。
4. 顯示第 10 頁：悠妮說出自己失去記憶的經過，決定留在要塞上，與眾人道別。
5. 游標移到索爾所在的 (22,23)，`fd2_cast_screen_wide_spell_with_fade` 以他下方一格為中心播放傳送的光柱，最後畫面全白。
6. `fd2_restore_all_chars_full_hp_mp` 讓隊伍名單中的所有人復活並補滿 HP 與 MP，`data_fd2_chapter_current_chapter_id` 加 1，再補滿一次。
   這時的編號 0x1E 不是章節，而是結局的地圖。這一章沒有呼叫 `fd2_save_runtime_char_to_template`，戰鬥中的成長不會寫回名單。
7. `fd2_load_chapter_battle_data` 載入結局的地圖（FDFIELD.DAT 第 90～92 筆）與文字（FDTXT.DAT 第 31 筆）。地圖有 31 個我方欄位，
   隊伍名單中的人都會出現；悠妮排在畫面外的 (1,43)，所以看不到她。
8. 視窗移到 (11,5)，畫面由全白恢復正常，再停 40 個 tick。
9. 顯示結局文字的第 0 頁：眾人回到馬拉大陸，談論慶祝與回國的事。
10. 視窗移到 (11,12)，`fd2_cutscene_event_trigger(0x59)`：獨自站在下方的索爾面向下方停 30 個 tick，其他人往下走 5 格靠近他。
11. 顯示結局文字的第 1 頁。
12. `fd2_play_game_ending_cinematic` @ 0x2BCE5 播放結局：望著黃金城離去的眾人、`fd2_play_final_chapter_30_ending` @ 0x2C405 的旁白與隊員介紹、
    製作人員名單。播完後停在無窮迴圈（0x25975），遊戲到此結束。

隊員介紹的做法見 [anim.md](../program_info/anim.md#結局的角色介紹)。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 30 筆，共 11 頁，每一頁都有機會顯示。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0、1、2 | 開場函式 | 0x33E78、0x33EED、0x33F19 |
| 3、4、5、6 | 事件 0x52 的第一、二、三、四階段，頁碼是階段加 2 | 0x35FCB |
| 7 | 悠妮陣亡，接著戰敗 | 0x20C54 |
| 8 | 空魔神被打倒，事件 0x53 | 0x360A9 |
| 9、10 | 結尾函式 | 0x257D3、0x2580E |

結尾函式接著顯示 FDTXT.DAT 第 31 筆的第 0、1 頁（0x25919、0x25960）。這一筆的全文、其餘各頁的時機與說話者見
[endgame_text.md](../assets/text/endgame_text.md)。

## 事件

戰場設定是 FDFIELD.DAT 第 88 筆，有一個回合事件、一個踩格事件與五個擊倒單位的事件，沒有調查寶物格的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

| 編號 | 觸發時機 | 函式 | 做的事 |
|---|---|---|---|
| 0x50 | 任何單位在戰場上方完成行動：x 是 17～26、y 是 0～15，加上 (27,0)～(27,3)。用「行軍」走到那裡不算 | `fd2_chapter_event_handler_50__ch30_ai_ctrl` @ 0x35F5A | 把空魔神的 AI 類別改成 11，讓他開始施法與攻擊。沒有對話 |
| 0x51 | 地、水、風、火魔神（紀錄 1～4）中的一個被打倒 | `fd2_chapter_event_handler_51__ch30_boss_defeat_pump` @ 0x35F6F | 階段加 1，並把事件 0x52 排到下一回合 |
| 0x52 | 事件 0x51 排定的回合，敵方行動前 | `fd2_chapter_event_handler_52__ch30_major_cinematic` @ 0x35F92 | 視窗移到上方，顯示第「階段 + 2」頁，再把下一個魔神傳送到中央的 (22,18)，見下表 |
| 0x53 | 空魔神（紀錄 0）被打倒 | `fd2_chapter_event_handler_53__ch30_final_boss_defeat` @ 0x36088 | 顯示第 8 頁，再由 `fd2_kill_runtime_chars_from_index_to_end(0x14)` 讓所有敵人倒下 |

事件 0x52 在檔案中的回合是 0xFF，沒有打倒魔神就不會觸發。階段記在事件狀態的第 0x10 項。照順序一次打倒一個時，各階段的內容如下，
來到中央的單位當回合就會行動：

| 階段 | 打倒的魔神 | 頁 | 來到中央的單位 |
|---|---|---|---|
| 1 | 地魔神 | 3 | 水魔神（單位 0x17），AI 類別改成 0；群組 1 的機甲隊長（單位 0x1B、0x1C） |
| 2 | 水魔神 | 4 | 風魔神（單位 0x16），AI 類別改成 0；群組 2 的機甲隊長（單位 0x1D、0x1E） |
| 3 | 風魔神 | 5 | 火魔神（單位 0x15），AI 類別改成 0；群組 3 的機甲隊長（單位 0x1F、0x20） |
| 4 | 火魔神 | 6 | 空魔神（單位 0x14），AI 類別改成 11；沒有援軍 |

- 機甲隊長先放在右側的小房間 (37,22)～(40,22)，再傳送到 (21,18) 與 (23,18)。前一批的機甲隊長還站在那裡時，兩個單位會疊在同一格，
  這是原版的 bug，見 [known_bugs.md](../program_info/known_bugs.md#23-援軍出場時與別的單位疊在同一格)。
- 我方當回合最後一個能行動的單位觸發事件 0x50 時，事件會遺失，空魔神不會開始行動，見
  [known_bugs.md](../program_info/known_bugs.md#17-當回合最後一個單位踩到的事件會遺失)。

## 對話

### Page 0

```text
[亞雷斯]
『唔‥我們還活著嗎？』
[LINE_ADVANCE]
[約拿]
『好強烈的震動！不過我沒有
[LINE_ADVANCE]
　感覺到什麼異狀‥‥』
[LINE_ADVANCE]
[索爾]
『嘿，這是怎麼回事？』
[LINE_ADVANCE]
[空魔神]
『哼，我們的命真大‥看來次
[LINE_ADVANCE]
　元反應爐並未完全失效，雖
[LINE_ADVANCE]
　然超荷的磁界能量爆發造成
[PAGE_BREAK]
　了部份的空間扭曲，不過這
[LINE_ADVANCE]
　應該是暫時性的，影響並不
[LINE_ADVANCE]
　很大。哼哼哼‥‥』
[LINE_ADVANCE]
[悠妮]
『ASR-06，我們才剛撿回一條
[LINE_ADVANCE]
　命難道你還‥？』
[LINE_ADVANCE]
[空魔神]
『ASR-07，我偉大的計畫差點
[LINE_ADVANCE]
　毀在你手裏，這次我不會再
[LINE_ADVANCE]
　重蹈覆轍了，我要先把你和
[PAGE_BREAK]
　這幫螻蟻徹底消滅掉，再重
[LINE_ADVANCE]
　新開始執行計畫‥‥』
[LINE_ADVANCE]
[索爾]
『欠揍的傢伙，到現在你居然
[LINE_ADVANCE]
　還不死心，你真的把我給搞
[LINE_ADVANCE]
　火了‥‥今天非宰了你不可
[PAGE_BREAK]
　！』
[LINE_ADVANCE]
[亞雷斯]
『來吧！伙伴們，我們一起消
[LINE_ADVANCE]
　滅這個萬惡的原凶！』
[LINE_ADVANCE]
[空魔神]
『咈咈咈‥‥‥
[LINE_ADVANCE]
　一群不知死活的傢伙。』
[LINE_ADVANCE]
[空魔神]
『都出來吧！』
[END]
```

### Page 1

```text
[亞雷斯]
『咦！這些傢伙不是早就被我
[LINE_ADVANCE]
　們擺平了？怎麼又‥』
[LINE_ADVANCE]
[空魔神]
『ASR-07，你不在的這段時間
[LINE_ADVANCE]
　我致力於發展生化合成人，
[LINE_ADVANCE]
　這四個魔神就是我的得意傑
[PAGE_BREAK]
　作！它們不過我製造出來的
[LINE_ADVANCE]
　生命體，所以損失了隨時可
[LINE_ADVANCE]
　以再造‥這一批是我最新的
[PAGE_BREAK]
　改良版本，絕對不會再輸給
[LINE_ADVANCE]
　你們！』
[LINE_ADVANCE]
[悠妮]
『‥哼，等一下！』
[LINE_ADVANCE]
[空魔神]
『你還有什麼遺言嗎？』
[LINE_ADVANCE]
[悠妮]
『身為這個要塞的兩大中樞，
[LINE_ADVANCE]
　我們本來應該協力共事的，
[LINE_ADVANCE]
　很遺憾我們今天必須傾力對
[PAGE_BREAK]
　決‥‥所以我也不需再隱藏
[LINE_ADVANCE]
　了，就讓你看看第一空中要
[LINE_ADVANCE]
　塞控制暨管理中樞真正的力
[PAGE_BREAK]
　量吧！』
[END]
```

### Page 2

```text
[亞雷斯]
『咦，上一場仗中身上受的傷
[LINE_ADVANCE]
　都痊癒了！』
[LINE_ADVANCE]
[希爾法]
『嗯，我覺得身上重新充滿了
[LINE_ADVANCE]
　力量！』
[LINE_ADVANCE]
[空魔神]
『哼哼‥想不到你還有這種能
[LINE_ADVANCE]
　力，這樣不過能讓這些螻蟻
[LINE_ADVANCE]
　撐久一點而已‥勝利仍將會
[PAGE_BREAK]
　屬於我！』
[LINE_ADVANCE]
[索爾]
『少囉唆了，要打架就過來啊
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[空魔神]
『大地的代言者，讓這些愚者
[LINE_ADVANCE]
　知道創造者的威嚴！』
[LINE_ADVANCE]
[地魔神]
『地魔神領命！』
[END]
```

### Page 3

```text
[空魔神]
『水與冰的女王，將這些傢伙
[LINE_ADVANCE]
　冰封在永恆的死之牢獄中！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[水魔神]
『水魔神領命！』
[END]
```

### Page 4

```text
[空魔神]
『狂風的吟唱者，用你的利刃
[LINE_ADVANCE]
　將他們撕裂成血肉的飛霧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[風魔神]
『風魔神領命！』
[END]
```

### Page 5

```text
[空魔神]
『烈焰的主宰，燃起你的地獄
[LINE_ADVANCE]
　之火，把他們燒得連灰都不
[LINE_ADVANCE]
　剩！』
[LINE_ADVANCE]
[火魔神]
『火魔神領命！』
[END]
```

### Page 6

```text
[空魔神]
『遺憾得很，不識抬舉的你們
[LINE_ADVANCE]
　竟然選擇接受終末的天罰‥
[LINE_ADVANCE]
　膽敢違抗神的意志的螻蟻們
[LINE_ADVANCE]
　迎接你們的最後一刻吧！』
[END]
```

### Page 7

```text
[悠妮]
『‥我不能就這樣倒下‥控制
[LINE_ADVANCE]
　系統‥索爾‥‥』
[END]
```

### Page 8

```text
[空魔神]
『這怎麼可能‥我是至高無上
[LINE_ADVANCE]
　的創造者和支配者‥竟然會
[LINE_ADVANCE]
　被這些卑微的螻蟻給打倒‥
[PAGE_BREAK]
　‥不‥‥』
[END]
```

### Page 9

```text
[悠妮]
『總算結束了‥‥這個很久以
[LINE_ADVANCE]
　前就鑄成的錯誤，終於就此
[LINE_ADVANCE]
　消失在時間的洪流之中了‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[索爾]
『‥我們終於打贏了這場仗！
[LINE_ADVANCE]
　悠妮，真是太好了！』
[LINE_ADVANCE]
[約拿]
『很高興我們終於解決了這件
[LINE_ADVANCE]
　事情‥‥不過，身為一個學
[LINE_ADVANCE]
　者，我總想知道這一切的來
[PAGE_BREAK]
　龍去脈‥悠妮小姐，妳能給
[LINE_ADVANCE]
　我們一個說明嗎？』
[LINE_ADVANCE]
[悠妮]
『‥‥‥我就簡短的說明吧。
[LINE_ADVANCE]
　這個空中要塞，以及我和空
[LINE_ADVANCE]
　魔神，都是古代人所製造的
[PAGE_BREAK]
　惡魔族也是古代人發展出來
[LINE_ADVANCE]
　的戰鬥用生物。‥‥那時古
[LINE_ADVANCE]
　代人正在互相爭戰，為了獲
[PAGE_BREAK]
　取勝利，雙方製造出無數的
[LINE_ADVANCE]
　恐怖武器，這個要塞就是其
[LINE_ADVANCE]
　中一個‥‥』
[LINE_ADVANCE]
[希爾法]
『自古流傳的「審判之日」戰
[LINE_ADVANCE]
　爭嗎？據說那場戰爭毀滅了
[LINE_ADVANCE]
　天空與大地，直到數萬年後
[PAGE_BREAK]
　萬物才再次復興‥‥』
[LINE_ADVANCE]
[悠妮]
『是的。雙方使用最終武器互
[LINE_ADVANCE]
　相攻擊，最後只有少數古代
[LINE_ADVANCE]
　人的領袖乘著飛行器離開了
[PAGE_BREAK]
　這個星球，其他的都死在這
[LINE_ADVANCE]
　場戰爭中‥‥這個要塞是為
[LINE_ADVANCE]
　了對地壓制攻擊而建造的，
[PAGE_BREAK]
　我和空魔神是負責控制這要
[LINE_ADVANCE]
　塞的中樞，我控制和維持要
[LINE_ADVANCE]
　塞的運行，空魔神----不，
[PAGE_BREAK]
　ASR-06則負責對地面的監視
[LINE_ADVANCE]
　和武器的使用，換言之，這
[LINE_ADVANCE]
　個要塞是由我和空魔神所一
[PAGE_BREAK]
　起指揮的。』
[LINE_ADVANCE]
[約拿]
『真令人難以想像‥‥』
[LINE_ADVANCE]
[悠妮]
『我們都以人的肉體接受過特
[LINE_ADVANCE]
　殊的再造和強化手術，能夠
[LINE_ADVANCE]
　直接以意志和系統連接並傳
[PAGE_BREAK]
　達各項命令，而且能以休眠
[LINE_ADVANCE]
　的方式來防止肉體上的衰老
[LINE_ADVANCE]
　所以，在理論上我們可以永
[PAGE_BREAK]
　生不死，永遠擔任空中要塞
[LINE_ADVANCE]
　的控制工作。』
[END]
```

### Page 10

```text
[悠妮]
『就在殘餘的古代人要撤離此
[LINE_ADVANCE]
　地的時候，我們收到攻擊指
[LINE_ADVANCE]
　令，命令我們用最終兵器「
[PAGE_BREAK]
　黑暗之焰」轟炸地表。可是
[LINE_ADVANCE]
　就在執行命令的前一刻，卻
[LINE_ADVANCE]
　又收到模糊的訊號，命令我
[PAGE_BREAK]
　們中止攻擊。之後我們再也
[LINE_ADVANCE]
　沒有收到過任何訊號，我們
[LINE_ADVANCE]
　就這樣等待著永遠也不會再
[PAGE_BREAK]
　有的戰鬥命令，和這座孤伶
[LINE_ADVANCE]
　伶的要塞在天空中飄盪了三
[LINE_ADVANCE]
　萬年的時光。』
[LINE_ADVANCE]
[索爾]
『三‥三萬年！妳不會覺得很
[LINE_ADVANCE]
　寂寞嗎？』
[LINE_ADVANCE]
[悠妮]
『不。我們都處在休眠狀態，
[LINE_ADVANCE]
　有狀況通訊系統會自動叫醒
[LINE_ADVANCE]
　我們，所以三萬年的時間並
[PAGE_BREAK]
　不算久。我們一直沈睡到不
[LINE_ADVANCE]
　久之前‥‥』
[LINE_ADVANCE]
[約拿]
『原本處在沈睡狀況下的要塞
[LINE_ADVANCE]
　為何會再次甦醒？』
[LINE_ADVANCE]
[悠妮]
『要塞發生了一次意外，安全
[LINE_ADVANCE]
　系統誤報要塞遭受攻擊‥‥
[LINE_ADVANCE]
　ASR-06認為那是來自地面上
[PAGE_BREAK]
　的攻擊，堅持要繼續以前的
[LINE_ADVANCE]
　攻擊命令，我和他發生很大
[LINE_ADVANCE]
　的爭執。由於我醒來後曾對
[PAGE_BREAK]
　地表做過觀察，發現陸地上
[LINE_ADVANCE]
　已再次出現生命和文明，所
[LINE_ADVANCE]
　以就把攻擊電腦所不可或缺
[PAGE_BREAK]
　的單元計算晶片拿出來，從
[LINE_ADVANCE]
　要塞上丟了下去。三萬年前
[LINE_ADVANCE]
　的戰爭已經夠了，我不想看
[PAGE_BREAK]
　到再一次的慘劇‥‥‥‥‥
[LINE_ADVANCE]
　結果ASR-06發現了我的意圖
[LINE_ADVANCE]
　在爭奪晶片的途中，我失足
[PAGE_BREAK]
　跌了下去‥‥』
[LINE_ADVANCE]
[亞雷斯]
『結果‥妳就掉到羅特帝亞來
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[悠妮]
『‥剛醒來的時候，我的系統
[LINE_ADVANCE]
　受到嚴重衝擊，部份記憶無
[LINE_ADVANCE]
　法存取，所以我忘記了以往
[PAGE_BREAK]
　的一切。那時無心的說出想
[LINE_ADVANCE]
　回家的話，索爾你們才和我
[LINE_ADVANCE]
　一路來到這裡，‥這是命運
[PAGE_BREAK]
　之神的安排吧！』
[LINE_ADVANCE]
[約拿]
『真是令人難以置信‥‥‥‥
[LINE_ADVANCE]
　我想，這一切都是神的旨意
[LINE_ADVANCE]
　現在我們已打倒了最後的敵
[PAGE_BREAK]
　人，悠妮小姐，往後‥‥‥
[LINE_ADVANCE]
　妳打算怎麼辦呢？』
[LINE_ADVANCE]
[悠妮]
『我會用空間轉送裝置送你們
[LINE_ADVANCE]
　回馬拉大陸，然後我會把要
[LINE_ADVANCE]
　塞帶到超空間中，讓它永遠
[PAGE_BREAK]
　永遠的從這個世界上消失‥
[LINE_ADVANCE]
　一切就讓它就此結束吧！』
[LINE_ADVANCE]
[索爾]
『悠妮，妳不和我們一起走嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[悠妮]
『不。我本來就是這個要塞的
[LINE_ADVANCE]
　一部份，而為了保證這種事
[LINE_ADVANCE]
　不會再發生，我也必須待在
[PAGE_BREAK]
　這個要塞上‥我想這是和大
[LINE_ADVANCE]
　家說再見的時刻了，這些日
[LINE_ADVANCE]
　子來的冒險與種種回憶‥‥
[PAGE_BREAK]
　我會永遠記在心裡‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮！
[LINE_ADVANCE]
　妳真的要留在這兒？‥‥』
[LINE_ADVANCE]
[悠妮]
『索爾，我真的很感激你，你
[LINE_ADVANCE]
　已經實現了諾言，將我送回
[LINE_ADVANCE]
　家了。你對我來說是很特別
[PAGE_BREAK]
　的，在記憶甦醒的剎那，我
[LINE_ADVANCE]
　為了自己將選擇哪一方而迷
[LINE_ADVANCE]
　亂，然而‥是你讓我做了最
[PAGE_BREAK]
　後的決定。』
[LINE_ADVANCE]
[索爾]
『‥不能為了我‥‥』
[LINE_ADVANCE]
[悠妮]
『索爾，我瞭解你的心情，但
[LINE_ADVANCE]
　是‥我並不是一般的女子，
[LINE_ADVANCE]
　也不屬於這個新的世界‥‥
[PAGE_BREAK]
　就讓我留在這裡吧，這也是
[LINE_ADVANCE]
　我的職責‥‥』
[LINE_ADVANCE]
[約拿]
『索爾，你要諒解悠妮的立場
[LINE_ADVANCE]
　而且，在將來的歲月中，你
[LINE_ADVANCE]
　也一定會再遇到適合你的女
[PAGE_BREAK]
　孩子，更何況你身為羅特帝
[LINE_ADVANCE]
　亞的王子，有美好的將來和
[LINE_ADVANCE]
　前程，別辜負了悠妮的心意
[PAGE_BREAK]
　。』
[LINE_ADVANCE]
[索爾]
『‥‥‥‥我明白了。
[LINE_ADVANCE]
　悠妮，妳要多保重‥』
[LINE_ADVANCE]
[悠妮]
『謝謝‥‥‥我會永遠永遠記
[LINE_ADVANCE]
　得你的，索爾‥在我的生命
[LINE_ADVANCE]
　中‥‥』
[END]
```
