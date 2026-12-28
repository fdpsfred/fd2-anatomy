# 按鍵排程與案例的產生

## 排程

排程是文字檔，以空白或換行分隔，`#` 到行尾是註解，不分大小寫：

| 寫法 | 意思 |
| --- | --- |
| `gap=N` | 每個鍵預設的延遲（BIOS tick），必填，要寫在第一個鍵之前 |
| `rest=N` | 延遲至少 N tick 的鍵前面是一個檢查點，必填；整份排程只有一個值 |
| `+N` | 只有下一個鍵改用延遲 N；後面一定要有鍵，不能連寫兩個 |
| `enter`、`esc`、`space`、`up`、`down`、`left`、`right`、`g`、`j`、`y`、`n` | 一個鍵 |
| `sc_XX` | 掃描碼 XX（十六進位，最大 FF）、ASCII 0，供功能鍵等使用 |
| `鍵*K` | 重複 K 次（至少 1），`sc_XX` 也可以；前面的 `+N` 只套用在第一個 |

- N 與 K 是 0～65535，可寫十進位或 `0x` 十六進位。至少要有一個鍵；整份約一萬鍵以內，太長會報錯。
- 延遲從前一鍵被讀走的那個 tick 起算（那個 tick 算第 1 個，所以 0 與 1 相同）；第一個鍵從 TSR 安裝起算。
- 一次只送一個鍵：緩衝區空了才送，被遊戲讀走才換下一鍵，被遊戲清掉就在下一個 tick 重送。所以每個鍵都一定會被讀到，除非遊戲不再讀鍵。
- **檢查點**以已讀鍵數 k 表示：前 k 個鍵已讀走，而第 k 個鍵（從 0 起算）的延遲至少是 `rest`；另加排程結尾（k = 鍵數）。
- 檢查點只能設在不抽亂數的等待上：戰場待命、城鎮地點選單、出戰編成畫面、標題主選單。工具不檢查，由寫排程的人負責；對話、是／否確認框與城鎮設施的等待會依時間抽亂數，兩邊的狀態會不同，原因見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md#原版-runtime-差分--以原版為正解回填期望值)。
- 靜置要夠長，才拍得到足以判定的快照；案例的 `rest` 與每次靜置都是 500 tick。

長期留存的排程放在 `tests/wgd/`，案例表是 `tests/wgd/cases.tsv`（案例名、存檔、排程，以 tab 分隔，路徑從 repo 根目錄起算）；各案例的值為什麼這樣選，見 [`tests/wgd/case_values.md`](../../tests/wgd/case_values.md)。下面的產生器都不看遊戲狀態，送錯鍵時兩邊收到的仍相同。

## 戰場案例

每章從 `tests/saves/battle/chNN.sav` 出發三個案例，開頭都是 `+60 esc*6 +36 up +18 enter`：跳過片頭，在標題主選單往上繞到最後一項，讀取戰場存檔。

**只按結束回合**（`chNN_end_turn`）：每回合在待命時靜置，把游標推到地圖角落，在空格上開指令選單，選「結束回合」並確認，再以 60 個 `g` 翻過敵方回合的對話。角落與回合數寫在 `tests/wgd/end_turn.tsv`，由判斷者依 `probe` 列出的檢查點決定；角落上不能站著單位，否則 `enter` 會開那個單位的行動選單或狀態畫面。

```
python tools/wgd/endturn.py probe --chapter N --corner nw|ne|sw|se --turns 20
python tools/wgd/endturn.py write [--chapter N ...]
```

**隨機選單巨集**（`chNN_macro_1`、`chNN_macro_2`，種子 1 與 2）：所有章共用相同的兩份排程，由 `python tools/wgd/macro.py --seed N --keys 2000 -o 檔案` 產生。每個行動前靜置一次：

```
行動 := esc enter 方向×0..4 enter 角 enter [上下×0..2 enter] 方向×0..2 enter g×40 esc esc
角   := up（攻擊，權重 5）| left（魔法，2）| right（道具，1）| down（待機，2）
```

中括號那一段用來選法術或道具，只在角是 `left` 或 `right` 時才有。

待命時 `esc` 會把游標移到下一個還能行動的我方單位，所以不必知道單位位置；`g` 在待命時無作用、在對話中翻頁。戰敗後巨集會從標題繼續操作。

## 城鎮到戰場案例

CH02～CH30 各一個 `chNN_town`，從 `tests/saves/town/` 中持有該章的存檔欄位 S（從 0 起算）出發：

```
+60 esc*6 +36 down +18 enter +18 down*S enter       讀城鎮欄位 S
有城鎮的章：+500 left +18 left +18 enter +18 enter  地點選單（檢查點）→ 出口 →「要進入戰場嗎」是
沒有城鎮的章：+18 esc                               取消「存檔嗎」
有編成畫面時：+500 right*J                          編成畫面（檢查點），游標右移 J 格；J 為 0 時靜置放在第一個 enter 前
+18 enter*K                                         勾選成員、翻過章節開場
+500 g                                              戰場第一次待命（檢查點）
```

沒有城鎮的章是 CH23～CH25 與 CH28～CH30（`data_fd2_chapter_no_town_flag_table`，0x526B9），CH02 起的其他章都有城鎮。`town.py` 的輸出、排程的註解與 `town.tsv` 把有城鎮的章稱為 `story`，沒有城鎮的章稱為 `battle`。

是否有編成畫面、J、K 由判斷者寫進 `tests/wgd/town.tsv`，依據見 [`case_values.md`](../../tests/wgd/case_values.md#城鎮到戰場)：

```
python tools/wgd/town.py info  [--chapter N ...]                                  # 欄位、章的類別、編成的成員排列
python tools/wgd/town.py probe --chapter N [--deploy yes|no --right J] [--enters 160]   # 以原版跑一次，報告 K
python tools/wgd/town.py write [--chapter N ...]
```

- K 必須剛好：少送會停在開場的對話，多送的 `enter` 會在戰場待命時打開選單與對話；兩種情形最後的靜置都可能落在會抽亂數的等待上，檢查點就判定不出來。
- `probe` 每 150 tick 才送一個 `enter`，等待較久的對話會多抽亂數，所以探測結果只用來定 K，不能拿來比對。
- `town.py probe` 只跑原版。重建版是否也剛好抵達，由整局差分的戰場檢查點驗證。

## CH01 新遊戲案例

案例 `ch01_new_game` 從標題 START 走到 CH01 戰場：

```
+60 esc*6          跳過片頭（標題主選單不理會 esc）
+500 enter         標題主選單（檢查點），游標起始就在 START
+18 enter*K        翻過序章與 CH01 的開場
+500 g             戰場第一次待命（檢查點）
```

```
python tools/wgd/newgame.py probe [--exe E --map M] [--enters 160]
python tools/wgd/newgame.py write --enters K
```

新遊戲不讀取存檔的進度，但標題主選單會讀 `FD2.SAV` 決定有幾個選項，所以案例仍帶固定的 `tests/saves/battle/ch01.sav`，讓標題畫面每次看到同一個檔案。K 的意思與探測方式同上一節，值見 [`case_values.md`](../../tests/wgd/case_values.md#ch01-新遊戲)。`probe` 不加旗標時跑原版；`--exe` 與 `--map` 要一起給，改跑那一支重建版。

## 城鎮選單巨集案例

有城鎮的 23 章（CH02～CH22、CH26、CH27）各一個 `chNN_town_menu`：以種子打亂順序，把「地點 × 服務」18 種各走一次（武器店、道具店、教會、神秘商店各 4 種，酒店只取狀態與存檔），每次送 30 個隨機鍵再退回地點選單。

```
讀城鎮欄位 S：   +60 esc*6 +36 down +18 enter +18 down*S enter
每個動作：       +500 left*n [sc_熱鍵] enter right*j enter 隨機鍵*30 esc*8
結尾：           +500 esc
```

```
python tools/wgd/townmenu.py list
python tools/wgd/townmenu.py write [--chapter N ...] [--seed 1]
```

選單的輸入規則、神秘商店的熱鍵，以及巨集為什麼不會離開城鎮，寫在 `townmenu.py` 開頭。修改巨集時必須維持：

- 不在出口按 `enter`；隨機鍵不含 `esc`；酒店的隨機鍵只有上、下與 `enter`，否則會選到「讀檔」或「離開遊戲」。
- 隨機鍵中不是 `enter` 的鍵最多連續 2 個。是／否確認框會跨過它吞掉的方向鍵累積眨眼時間，連續太多時兩邊抽亂數的次數會不同。
- 熱鍵的掃描碼等於 `esc` 或 `enter` 的章不能用這個巨集，工具會拒絕；目前沒有這樣的章。

**陣亡衍生存檔**：案例表的存檔欄可以寫 `tests/saves/town/ch06-09.sav#dead=1:3,8`，意思是存檔欄位 1 的第 3、8 位隊員陣亡，兩者都從 0 起算；CH07 用它讓復活選單有對象。`cases.py` 在執行前寫到 `workspace/wgd/<案例>/derived.sav`，repo 不留複本。遊戲不會把主角的陣亡寫進名單，所以指定主角會被拒絕。單獨產生：

```
python tools/wgd/deadsave.py "存檔#dead=欄位:隊員,..." -o OUT.SAV
```
