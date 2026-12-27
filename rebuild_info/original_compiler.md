# 原版的編譯器與原始碼語言

原版執行檔的遊戲函式是哪一個編譯器產生的、原始碼是哪一種語言，以及這對重建版代表什麼。數字由 `tools/compiler_id/`
產生（做法與重跑方式見該資料夾的 `_index.md`），量的是「src/ 以某個編譯器編譯」與原版的差距，所以會隨 src/ 的改寫而變動；
字串常數一節的數字只看原版本身與兩個編譯器的固定行為，不隨 src/ 變動。「證據」、「版本與編譯選項」與「沒有堆疊探測的函式」三節中含重建版的數字量自 commit `c7ec6828` 的 src/，不是目前的 src/；量自別的版本的在該處註明。「原版的指令對應的寫法」比較的是改寫各函式當時的 src/。

## 結論

| 問題 | 結論 | 把握 |
|---|---|---|
| 帶堆疊探測的遊戲函式由哪個編譯器產生 | Watcom 的 C++ 編譯器 **WPP386**，不是 C 編譯器 WCC386 | 已驗證（三條互相獨立的證據，見下） |
| 有沒有混用 WCC386 | 沒有任何一處帶有 WCC386 的特徵；兩個編譯器輸出相同或沒有可分辨寫法的區段無法分辨 | 已驗證到可觀察的範圍 |
| WPP386 的版本 | 不是 9.5；9.5a、9.5b、9.5c 從機器碼分不出來。CRT 是 9.5a（`crt/fid_match.md`），知識庫其他地方寫的「Watcom C/C++ 9.5a 編譯」是由 CRT 的版本推論整套工具鏈 | 9.5 已排除；a／b／c 無法分辨，9.5a 是推論 |
| 編譯選項 | 在重建版的旗標之外不再加改變最佳化的選項（`-od`、`-d2`、`-os`、`-ot`、`-ox`、`-oneatx`、`-otexan`）時最接近，有堆疊探測（沒有 `-s`） | 已驗證到實測的 9 組附加選項；重建版旗標中只有記憶體模型逐一替換過（下一列），其餘（`-3s`、`-zp4`、`-fp5` 等）沒有 |
| 記憶體模型 | 遊戲函式是 flat 模型（`-mf`，兩個編譯器不給 `-m` 選項時的預設），重建版相同（見「記憶體模型」） | 已驗證：有字串指令的 60 個遊戲函式沒有任何一個載入 `ES`，而 `-ms` 下兩個編譯器在測過的寫法中每一個都會載入 |
| 原始碼語言 | C 風格的程式，以 C++ 編譯器編譯：沒有 C++ 執行期、虛擬函式表、靜態建構、修飾名稱的痕跡 | 會留痕跡的用法已排除；不留痕跡的用法無法分辨 |
| 沒有堆疊探測的遊戲函式（91 個） | 68 個是手寫組語（經組譯器，不經編譯器），23 個是編譯器合併相同結尾或相同本體留下的片段（見「沒有堆疊探測的函式」） | 逐一判定，沒有無法分辨的 |
| 手寫組語函式在 C 這一邊的宣告 | 被 C 呼叫的 43 個都讓編譯器把 `EBX` 也當成被呼叫者會改動的暫存器：`cdecl` 或等效的 `#pragma aux` | 整體已驗證；是 `cdecl` 還是 `#pragma aux` 無法分辨，個別函式的證據強弱見該節 |
| 音效程式庫隨附的 `DLLLOAD.C` 模組（`0x36107`～`0x36AE6` 的 18 個函式） | vendor 的 C 原始碼，以 C 編譯器 WCC386（9.5a、9.5b 或 9.5c）加 `-4s` 或 `-5s`、flat 記憶體模型（`-mf`，編譯器的預設）、關掉堆疊探測編譯；函式以 `cdecl` 宣告（見「音效程式庫的 `DLLLOAD.C` 模組」） | 已驗證：`src/ail/dllload.c` 這樣編譯時 18 個函式與原版的距離全為 0；三個版本之間、`-4s` 與 `-5s` 之間無法分辨 |
| CRT 與 AIL 的其餘部分 | 廠商以自己的工具建置的程式庫，不在上述範圍內 | — |

重建版照原版的方式建置：遊戲檔以 WPP386、flat 記憶體模型編譯，`ail/dllload.c` 以 WCC386 加 `-4s` 編譯（`link/wlink_settings.md`）。
這樣編譯 `c7ec6828` 的 src/ 時，帶堆疊探測的 541 個遊戲函式中有 170 個與原版的指令序列完全相同，距離總和是 20680（量法見「逐函式的距離」）；
剩下的差別來自 src/ 的寫法，不是編譯器，哪一種寫法對應原版的哪一種指令見「原版的指令對應的寫法」。

「C 風格的原始檔為什麼會交給 C++ 編譯器」有一個不需要原作者刻意選擇的解釋：Watcom 的編譯驅動程式 WCL386 依副檔名選編譯器，
`.c` 執行 WCC386，`.cpp`、`.cc`、`.cxx` 執行 WPP386（9.5、9.5a、9.5b、9.5c 四個版本實測相同）。原始檔取了 C++ 的副檔名就會如此；
原版的副檔名是什麼無法驗證（執行檔中沒有任何原始檔名）。

## 證據

以下的「原版」都只算帶堆疊探測開頭（`PUSH n`／`CALL __CHK`）的 541 個遊戲函式；另外 91 個沒有堆疊探測的函式不是一般編譯出來的完整函式（見「沒有堆疊探測的函式」），
兩個編譯器的比較對它們沒有意義。比較兩個編譯器的建置都用重建版的旗標 `-bt=dos4g -fp5 -fpi87 -3s -zp4` 再加 `-ms`，在 DOSBox-X 內執行
（`ail/dllload.c` 另加 `-4s`，它的函式都沒有堆疊探測，不在這 541 個之內）。加 `-ms` 是因為 WCC386 在 flat 模型下把 `const` 資料與區域陣列的初值放進程式碼段，
而且取它的位址來引用，工具無法判定目的檔開頭那一段不是程式碼（`tools/compiler_id/` 的 `omf.functions` 拒絕這種目的檔）；兩種模型的指令差別只有字串指令之前載入 `ES`（見「記憶體模型」），兩個編譯器都一樣，不影響它們之間的比較。

兩個編譯器編譯的是同一份 src/：src/ 不用 C 允許而 C++ 不允許的寫法（`void *` 隱含轉成其他指標、未宣告就呼叫函式、`offsetof` 帶陣列索引、
`#pragma aux` 字串引用還沒定義的函式），規定見 `src_conventions.md`「C++ 編譯器接受的寫法」。目前的 src/ 只保證 WPP386 能編譯：`field/chend2.c` 為了照原版的指令順序在區塊中間宣告變數，WCC386 不接受，
要重新比較兩個編譯器時以 `c7ec6828` 的 src/ 進行。

### 一、字串常數的份數（不靠機器碼）

同一個模組多次使用同一個字串常數時，WCC386 只存一份，WPP386 每用一次存一份；小型測試在 36 組編譯選項下都是如此。
原版每用一次存一份：

| 字串 | 原版的份數 | 全部模組以 WCC386 編譯的總數 | 以 WPP386 編譯的總數 |
|---|---|---|---|
| `rb` | 18 | 9 | 18 |
| `FD2.SAV` | 9 | 4 | 9 |
| `FDICON.B24` | 8 | 6 | 8 |
| `%0.8d` | 4 | 1 | 4 |
| `FD2.TMP` | 3 | 2 | 3 |

兩個編譯器總數不同的 5 個遊戲字串，原版全部等於 WPP386 的總數。逐模組來看，`save.c`、`menufld.c`、`promote.c`、`aniui.c` 以 WPP386
編譯的整串字串序列在原版中連續出現（例如 `save.c` 的 `rb`、`FD2.SAV`、`wb`、`FD2.SAV`、`rb`、`FD2.SAV`、`rb`、`FDICON.B24` 在
`0x5026C`）。唯一等於 WCC386 的是 `LX`（原版 1 份），它在 src/ 的 `ail/dllload.c`，那是音效程式庫隨附、以 WCC386 編譯的模組（見「音效程式庫的 `DLLLOAD.C` 模組」），不是遊戲的程式。1995 年初版的 `FD2.EXE` 有相同的份數。

### 二、迴圈的排列

WPP386 把一部分 `for` 迴圈排成「先跳到測試、遞增排在測試之前、本體在測試之後、最後無條件跳回遞增」：

```
    JMP  T
L:  遞增
T:  測試
    Jcc  離開
    本體
    JMP  L
```

| | 原版 | WCC386 | WPP386 |
|---|---|---|---|
| 上述排列（`L` 與 `T` 之間只有遞增） | 100 處、78 個函式 | 0 | 100 處、77 個函式 |
| 放寬成「跳到測試進入、以無條件 `JMP` 跳回」 | 135 處、103 個函式 | 0 | 129 處、98 個函式 |

WCC386 產不產生得出這個排列，以 34 種迴圈寫法（`for` 的各種條件與遞增、`while`、`do`、`goto`）配 36 組選項實測：

- 有最佳化時（包括預設、`-ox`、`-ot`、`-os`、`-oneatx` 與各個單項 `-o` 選項），這 34 種寫法都產生不出來。
- 關閉最佳化（`-od`、`-d2`、`-d3`）時，只有原始碼自己寫成這個形狀才會出現：`for (;;)` 開頭接 `if (...) break;`，或以 `goto` 手寫。
  但整份原始碼以 `-od` 或 `-d2` 編譯時沒有任何函式與原版相同、總距離是預設選項的 2 倍左右（WCC386 是 1.97 與 2.08 倍，WPP386 是 2.25 與 2.38 倍）（見「編譯選項」），原版不是這樣編譯的。
- 放寬的形狀另有一個來源：WCC386 加 `-ox` 時，整份原始碼有 4 處把「底部測試」的迴圈排成 `JMP T; L: 本體; 遞增; T: 測試; Jcc 離開; JMP L`。
  `-ox` 會拿掉堆疊探測，與原版不符。

所以在實測的寫法與選項範圍內，原版的 100 處不會是 WCC386 的輸出；整份 src/ 以 WCC386 編譯（四個版本、9 組附加選項）也都是 0 處。

### 三、位元組與常數的比較

把一個位元組（`unsigned char` 的全域、欄位或指標所指）與非零常數比較時：

| | 原版 | WCC386 | WPP386 |
|---|---|---|---|
| 窄：`CMP byte [mem], imm` | 0 | 209 | 0 |
| 寬：`MOVZX r32, byte [mem]`／`CMP r32, imm` | 190 處、96 個函式 | 7 | 167 |
| 寬的零值測試：`MOVZX r32, byte [mem]`／`TEST r32, r32` | 137 處、79 個函式 | 2 | 159 |

（原版另有 3 處窄比較，都在手寫組語函式。）

這一項的排他性比迴圈弱，要分開看：

- WPP386 對 `x == 5`、`x != 5`、`x > 5`、與 `#define`、enum 或字元常數比較，一律產生寬的形式。
- WCC386 對同樣的寫法一律產生窄的形式；它只有在原始碼明確把運算元變成 `int` 時才產生寬的形式：`(int)x == 5`、`(unsigned)x == 5`、
  `x + 0 == 5`，或先存進 `int` 區域變數。
- 所以原版若是 WCC386 編譯的，必須 327 處比較全部寫了這種轉型、一處都沒漏。單看這一項不能說「不可能」，只能說與自然的寫法不符；
  與第一、二項合起來才構成結論。

### 四、逐函式的距離

每個函式算「原版的指令序列」與「src/ 以某個編譯器編譯的指令序列」之間要刪除加插入的指令數（位址與跳躍目標不計）：

| | WCC386 | WPP386 |
|---|---|---|
| 與原版完全相同的函式 | 145 | 168 |
| 541 個函式的距離總和 | 24149 | 20690 |
| 比另一個編譯器更接近原版的函式 | 60 | 230 |

其餘 251 個函式兩邊距離相同（其中 139 個兩邊都與原版完全相同）。兩個編譯器的輸出不同的函式有 300 個。
重建版實際的建置（WPP386、flat 模型）是 170 個相同、距離總和 20680。它與上表的 WPP386 只有 5 個函式的指令不同：`-ms` 在字串指令之前多出載入 `ES` 的兩條指令（其中一個函式另有兩個堆疊位置對調）；原版沒有這兩條指令，所以 flat 的建置多 2 個相同的函式。

一個函式的指令取它全部的程式碼，不只是入口到下一個函式之間的那一段。同一個編譯單位中有以呼叫它結束的函式時（例如本體只呼叫它的包裝函式），兩個編譯器在建置的旗標下都把它的入口那一段搬到呼叫者後面，讓呼叫者直接接進去，迴圈則留在它自己定義的位置、定義在它前面的函式的 `RET` 之後；所以迴圈排在入口之前還是之後，取決於它與呼叫者的定義先後（`tools/compiler_id/micro/` 的 `runon.c`、`runlate.c` 實測；36 組選項中有 22 或 23 組如此，`-od`、`-os`、`-ox`、`-s` 等不會）。只依符號切目的檔會把這個迴圈算給前一個函式。原版有兩個函式的迴圈不接在入口之後：`fd2_check_battle_end_condition`（入口 `0x205BE`，迴圈在 `0x2067D`～`0x206C4`，`fd2_check_battle_end_default_handler` 的堆疊探測接進它的入口）與 `fd2_play_palette_fade_to_black`（入口 `0x1F882`，迴圈在 `0x1F503`～`0x1F524`，`fd2_load_and_fade_in_cinematic_image` 的結尾接進它的入口）。目的檔中 `switch` 的跳躍表排在使用它的函式之前，它與前面的對齊填充都不算任何函式的指令。接進去的那個呼叫者只算到被呼叫函式的入口為止，兩邊相同。

`fd2_check_battle_end_condition` 的迴圈在重建版排在入口之前，指令序列與原版相同，成因就是定義的先後：src/ 把它定義在 `fd2_check_battle_end_default_handler` 之前。在 `btl_turn.c` 的副本上把它的定義移到包裝函式與另一個函式之後，編出來的排列就與原版相同（包裝函式、入口、另一個函式、迴圈），兩個函式與原版的距離都是 0。由此推論原版原始碼的定義順序是 `fd2_check_battle_end_default_handler`、`fd2_init_battle_state_for_chapter`、`fd2_check_battle_end_condition`；`fd2_play_palette_fade_to_black` 同理推論定義在 `fd2_play_palette_fade_in` 與 `fd2_load_and_fade_in_cinematic_image` 之前。

偏向 WCC386 的 60 個函式已逐一讀過「WCC386 與原版相同而 WPP386 不同」的每一段（紀錄在 `tools/compiler_id/data/nearer_wcc.tsv`），
沒有任何一個是 WCC386 編譯的跡象。前四類（22 個）的成因是 src/ 的寫法與原始碼不同，而兩個編譯器對那種寫法的反應不一樣，小型測試重現了前三類；
後兩類（38 個）是兩個編譯器都沒有重現原版的地方，差距不能歸因於編譯器：

| 成因 | 函式數 | 說明 |
|---|---|---|
| 零值測試的寫法 | 15 | 原版是 `CMP byte [mem], 0`，src/ 寫成 `!= 0`／`== 0`。WPP386 只對 `if (x)`／`if (!x)` 產生這條指令，對 `!= 0` 產生 `MOVZX`／`TEST`；WCC386 兩種寫法都產生 `CMP` |
| 遮罩常數的寫法 | 4 | 原版是 `TEST byte [mem], imm` 或 `MOV AL`／`AND AL, imm`／`MOVZX`，WPP386 對字面常數的遮罩正是產生這些；src/ 以 enum 常數寫遮罩而沒有加 `(int)`，WPP386 就先擴成 32 位元再測試（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」） |
| 常數的寬度 | 1 | src/ 以 enum 常數寫的兩個值擇一，WPP386 給 enum 常數一個位元組的型別，在 `AL` 中產生後再擴展 |
| 號性 | 2 | 原版是有號的除法或比較，同一段 src/ 以 WPP386 編譯是無號的、以 WCC386 編譯是有號的；是哪一個型別造成的沒有以小型測試重現 |
| 暫存器與堆疊位置的配置 | 11 | 同樣的運算，三邊各用不同的暫存器或位置 |
| src/ 的結構與原版不同 | 27 | 兩個編譯器都離原版很遠，或差別落在原版根本沒有的程式（例如原版以 `REP MOVSD` 複製初始化過的陣列，src/ 寫成逐 byte 的迴圈） |

把兩個編譯器之間每一段不同的指令（2128 段）拿去對原版：原版與 WPP386 那一邊相同的有 881 段，與 WCC386 那一邊相同的有 356 段，
兩邊都對得上的 15 段，兩邊都不同的 876 段。依段內出現的指令樣式分類（一段可以屬於多類；「出現次數」是整個函式的計數，不限於差異段）：

| 類別（出現在哪個編譯器的輸出） | 出現次數：原版／WCC386／WPP386 | 差異段中原版與 WCC386 相同／與 WPP386 相同／都不同 |
|---|---|---|
| 迴圈：遞增在測試之前（WPP386） | 100／0／100 | 3／33／7 |
| 迴圈：跳到測試進入、無條件 `JMP` 跳回（WPP386） | 135／0／129 | 6／44／14 |
| 迴圈：跳到底部的測試（兩者） | 406／346／469 | 32／160／45 |
| 位元組與非零常數的寬比較（WPP386） | 190／7／170 | 10／90／68 |
| 位元組的寬零值測試（WPP386） | 137／2／177 | 35／76／58 |
| 位元組與非零常數的窄比較（WCC386） | 3／212／0 | 5／123／70 |
| 位元組的 `CMP byte [mem], 0`（兩者） | 56／192／5 | 37／92／54 |
| `signed char` 的寬零值測試（WPP386） | 0／0／12 | 4／0／7 |
| word 與非零常數的寬比較（WPP386） | 2／0／2 | 0／0／3 |
| word 的寬零值測試（WPP386） | 8／0／21 | 4／6／6 |
| word 的窄比較（WCC386） | 3／14／0 | 3／9／8 |
| 位元組遮罩的寬測試（WPP386） | 2／1／49 | 19／2／30 |
| 位元組遮罩的窄測試（WCC386） | 64／66／17 | 17／14／31 |
| 位元組暫存器的寬零值測試（WPP386） | 4／10／28 | 2／3／14 |
| 位元組暫存器的窄零值測試（兩者） | 2／29／2 | 0／1／16 |
| 常數經位元組暫存器再擴展（WPP386） | 2／1／8 | 2／3／6 |
| 沒有上述樣式：同樣的指令、不同的暫存器或位移 | — | 92／111／399（另 12 段兩邊都對得上） |
| 沒有上述樣式：其他 | — | 163／387／236（另 3 段兩邊都對得上） |

出現次數包含手寫組語函式的 C 版，所以窄比較的 212 比第三項（只算 541 個函式）的 209 多，WPP386 的寬比較 170 對 167、寬零值測試 177 對 159 也是同樣的原因。原版站在 WCC386 那一邊多於 WPP386 那一邊的只有三類，
成因都是 src/ 的寫法：以 enum 常數寫的遮罩（寬測試 19 對 2、窄測試 17 對 14；原版是窄測試，WPP386 對字面常數的遮罩也產生窄測試），
以及 `signed char` 的 `!= 0`（4 對 0；原版是 `CMP byte [mem], 0`，WPP386 對 `if (x)` 也產生它）。

### 五、依位址的分布

src/ 的檔案是重建版的分法，不是原版的模組，所以「有沒有混用」要沿著原版的位址看：541 個函式中 189 個帶有第二項（寬鬆的形狀）或第三項的特徵（第三項在這裡也算 word 的寬比較），
帶有 WCC386 那一邊特徵（位元組的窄比較）的是 0 個。沒有特徵的函式連續出現最長的一段是 29 個（`0x34E90`～`0x358C7`，
2650 bytes，都是只有函式呼叫的章節事件處理函式），這類程式兩個編譯器的輸出相同，從機器碼無從分辨，也沒有分辨的實益。

### 沒有分辨力的項目

- **堆疊探測的數值**：`PUSH n` 的 `n` 兩個編譯器在 541 個函式中有 530 個相同，原版有 429 個等於 WCC386、427 個等於 WPP386；兩個編譯器不同的 11 個之中，原版等於 WCC386 的 4 個、等於 WPP386 的 2 個，沒有偏向。
- **`const` 與已初始化、未初始化全域變數的區段**：兩個編譯器的放法不同（見「記憶體模型」的資料擺放表），
  但 src/ 的 `const` 是重建版依「遊戲不寫入」加上的，原始碼有沒有寫 `const` 不知道，所以不能拿來對照原版的排列。
- **程式庫**：WPP386 編譯不含 C++ 語法的程式時，只有含 `main` 的模組多要求 `plib3s`，而且連結時不會從中取用任何模組；
  原版沒有連結 C++ 執行期程式庫只表示程式沒有用到 C++ 的執行期功能，不表示編譯器是 WCC386。

## 版本與編譯選項

四個版本各以兩個編譯器編譯 src/（都加 `-ms`）：

| 版本 | WCC386 與原版相同的函式／距離總和／第二項的排列 | WPP386 與原版相同的函式／距離總和／第二項的排列 |
|---|---|---|
| 9.5 | 137／24327／0 | 152／21199／65 |
| 9.5a | 145／24149／0 | 168／20690／100 |
| 9.5b | 145／24149／0 | 168／20769／100 |
| 9.5c | 145／24131／0 | 168／20741／100 |

- 四個版本的 WCC386 都產生不出第二項的排列，所以「別的版本的 C 編譯器」不能解釋原版。
- WPP386 9.5 與 9.5a 輸出不同的 136 個函式中，16 個在 9.5a 與原版完全相同而 9.5 不同，反過來是 0 個：9.5 已排除。
- 9.5a 對 9.5b 有 19 個函式不同、對 9.5c 有 28 個，沒有任何一個在其中一版與原版完全相同，較接近原版的函式數是 11 對 5、12 對 11，沒有一版明顯勝出：
  從機器碼分不出這三版。CRT 的函式只吻合 9.5a（`crt/fid_match.md`），原版以同一套 9.5a 編譯是最簡單的解釋，但那是推論。
- 本機沒有 10.0 以後的版本，沒有驗證。

| 選項（加在重建版的旗標之後） | WPP386 與原版相同的函式／距離總和 |
|---|---|
| （不加） | 170／20680 |
| `-d1` | 170／20680（輸出與不加相同） |
| `-od` | 0／46515 |
| `-d2` | 0／49223 |
| `-ox` | 1／30103 |
| `-os` | 37／29854 |
| `-ot` | 26／24874 |
| `-oneatx`、`-otexan` | 0／37226 |
| `-s`（不要堆疊探測） | 3／21551 |

這張表的 WPP386 是重建版實際的旗標（flat 模型），所以「不加」那一列就是重建版。不加任何選項最接近原版；把 WCC386（加 `-ms`）同樣的 9 組也算進來，
每個函式各取最接近的一次建置時，541 個中有 432 個是 WPP386 不加選項（含並列）。
`-od`、`-d2` 會把全部迴圈排成第二項的形狀（490 處，原版是 100 處），`-ox` 拿掉堆疊探測，都與原版不符。

## 記憶體模型

Watcom 的 32 位元編譯器有 small（`-ms`）與 flat（`-mf`）兩種記憶體模型可以用在 DOS/4G 的程式。9.5a 的 WCC386 與 WPP386 在不給任何 `-m` 選項時
產生的目的檔與給 `-mf` 時逐 byte 相同：flat 是預設，`-ms` 要明確指定。證據由 `tools/compiler_id/memmodel.py` 產生。

**兩種模型可觀察的差別**（小型測試 `micro/model.c` 的 38 個函式，兩個編譯器、不加與加 `-oi`）：

| 項目 | `-ms` | `-mf` |
|---|---|---|
| 字串指令之前的指令（兩個編譯器相同） | 每一次字串搬移或比較之前先 `MOV EAX,DS`／`MOV ES,EAX`（`-oi` 展開的 `memcpy`、`strlen`、`memcmp` 另以 `PUSH ES`／`POP ES` 保存） | 沒有，直接使用 `ES` |
| 其他指令 | — | 測過的寫法中相同（不載入 `ES` 的函式兩種模型的指令序列距離都是 0） |
| WCC386 的資料擺放 | `const` 全域（陣列與不是陣列的）與 `static const` 在 `CONST2`；帶初值的區域陣列與結構的初值、`static const` 的函式指標表在 `_DATA` | 上述全部在程式碼段 `_TEXT`（`CONST2` 是空的） |
| WPP386 的資料擺放 | `const` 陣列、帶初值的區域陣列與結構的初值在 `_DATA`（零初值在 `_BSS`）；不是陣列的 `const` 物件（純量、`double`、結構）在 `CONST2` | 陣列與初值同左，在 `_DATA`；不是陣列的 `const` 物件在程式碼段 `_TEXT` |
| 字串常數、浮點常數 | `CONST` | `CONST` |
| `switch` 的跳躍表 | `_TEXT` | `_TEXT` |
| 目的檔的群組 | `DGROUP` | `DGROUP` 與 `FLAT` |
| 要求的預設程式庫 | `math387s`、`noemu387`（含 `main` 的模組另有 `clib3s`） | 相同 |

「字串指令」包含 `REP MOVSD`、不帶 `REP` 的 `MOVSD`／`MOVSW`／`MOVSB`（結構複製、帶初值的區域陣列與結構、`strcpy` 字串常數的展開），
以及 `-oi` 下的 `REPNE MOVSB`、`REPNE SCASB`、`REPE CMPSB`。在重建版旗標加上 `-ms` 之後再加 `micro.py` 的 36 組選項之一時，
只有 `-mf` 讓載入 `ES` 的函式數變成 0（WPP386 含 `-d2`、`-d3` 的 4 組目的檔含工具不讀的紀錄、`-zu` 編不過，不計）。

**原版的遊戲函式**。不是手寫組語的 564 個遊戲函式（帶堆疊探測的 541 個與編譯器留下的片段 23 個）逐一檢查：

| | 數量 |
|---|---|
| 有字串指令的函式 | 60 個（`REP MOVSD` 67 條、`MOVSD` 90 條、`MOVSW` 27 條、`MOVSB` 37 條） |
| 其中載入 `ES` 的函式（`MOV ES,…`、`POP ES`、`LES`） | 0 個 |
| 564 個函式中載入 `ES` 的 | 0 個 |
| 指向程式碼物件、又不是呼叫或跳躍運算元的 fixup | 0 個 |

這四種字串指令都在小型測試中出現，`-ms` 下每一個含有它們的函式都載入 `ES`。原版的 60 個函式一個都沒有，所以遊戲函式是 flat 模型的輸出；
既然 flat 是預設，最簡單的解釋是原作者沒有給記憶體模型的選項。原版其他函式中載入 `ES` 的有 79 處、33 個函式，都在 CRT、音效程式庫與手寫組語
（例如 `strlen`、`memcpy`、`div`、`_asctime` 的 `MOV ES,AX`），不是遊戲函式編譯的結果。

**沒有分辨力的項目**：

- 資料擺在哪一段：遊戲函式是 WPP386 的輸出，WPP386 在兩種模型下只有「不是陣列的 `const` 物件」擺放不同（flat 時在程式碼段）。原版的程式碼物件中的資料只有 `DLLLOAD.C` 模組的 8 byte
  （`link/code_coverage.md`），遊戲模組一個都沒有：這與 flat 模型不衝突，只說明原版的原始碼沒有把任何不是陣列的全域定義成 `const` 物件。
- 預設程式庫與 `FLAT` 群組：前者兩種模型相同，後者只存在於目的檔。

**不是陣列的 `const` 物件與帶初值的區域陣列**（同一個小型測試，flat 模型）：

| 寫法 | WPP386 | WCC386 |
|---|---|---|
| 在定義它的模組裡讀 `const` 純量（`if (k_int == 21)`） | 值被折進指令：比較與走不到的分支都消失，沒有指令讀這個物件（物件仍定義在 `_TEXT`） | `CMP dword ptr [物件], 21`，從 `_TEXT` 讀 |
| 讀不帶 `const` 的全域（`if (g_init == 5)`） | `CMP dword ptr [物件], 5`，物件在 `_DATA` | 同左 |
| 4 byte 的區域陣列帶初值 | `MOV EAX,[初值]`／`MOV [ESP+n],EAX`，初值在 `_DATA` | 指令相同，初值在 `_TEXT` |
| 3 byte 的區域陣列或結構帶初值 | `MOV EDI,ESP`／`MOV ESI,初值`／`MOVSW`／`MOVSB`，初值在 `_DATA` | 指令相同，初值在 `_TEXT` |
| 1 byte 的區域陣列帶初值 | `MOV AL,[初值]`／`MOV [ESP+n],AL`，初值在 `_DATA` | 指令相同，初值在 `_TEXT` |

**重建版的記憶體模型與原版相同**：遊戲檔以 WPP386、`ail/dllload.c` 以 WCC386 編譯，都不給 `-m` 選項（flat）。src/ 不定義不是陣列的 `const` 全域，
所以重建版的程式碼物件與原版一樣沒有遊戲模組的資料；原版在資料物件而不是陣列的唯讀資料在 src/ 怎麼寫，見 `src_conventions.md`「唯讀資料的 `const` 與擺放」，建置在連結後檢查這一點。

## 原始碼語言

會在執行檔留下痕跡的 C++ 用法，逐項的查法與結果：

| 用法 | 查法 | 結果 |
|---|---|---|
| 類別的虛擬函式 | 資料物件中連續兩個以上的函式指標，以及把這種表的位址經暫存器寫入記憶體的指令（建構子寫入虛擬函式表指標的形狀） | 8 張表都是已知的派送表與 CRT 的表；寫入的指令 0 條 |
| 靜態物件的建構與解構、以函式呼叫當全域變數初值 | 啟動程式走訪的初始化表（8 筆）與結束表（2 筆）每一筆指向的函式 | 全部是 CRT 的函式，沒有指向遊戲程式的 |
| `new`／`delete`、例外、串流、執行期型別資訊 | 快照中 1410 個函式與 CRT 對照表中的名稱；執行檔全部的字串 | 沒有 C++ 執行期的函式、修飾名稱或訊息 |
| 原始檔名（`assert` 之類留下的） | 執行檔全部的字串 | 沒有任何 `.c`、`.cpp`、`.h` 檔名 |

無法分辨的用法（編譯後與 C 的寫法沒有差別，或差別無法歸因）：

- 區塊中間宣告變數、`//` 註解、函式多載、參考型別的參數、預設引數。
- `const` 全域變數被折成指令中的常數：沒有查法，被折進指令的常數與字面常數、`#define` 產生的指令相同。
- `inline` 函式：原版有在多個函式中重複出現的指令片段（例如把掃描碼正規化的 12 條指令在 6 個函式中出現），
  但巨集與複製貼上產生同樣的結果。
- 沒有虛擬函式、沒有建構子的 `struct`／`class` 與其非虛擬的成員函式（`this` 的傳法與一般的指標參數相同）。

同一家公司的其他執行檔（在 repo 外）只提供旁證：1995 年初版的 `FD2.EXE` 與本專案的原版有相同的執行期版權字串與相同的重複字串份數；
外傳的 `FDPS.EXE` 是 Watcom 較新的執行期（版權年份到 1994），沒有符號或檔名；一代的 `FD.EXE` 不是這個編譯器的產物。
沒有任何一個帶有未去除的符號。

## 沒有堆疊探測的函式

原版有 91 個 `fd2_` 開頭的函式不以 `PUSH n`／`CALL __CHK` 開頭。逐一讀過 asm 後的判定與依據在 `tools/compiler_id/data/no_probe.tsv`
（證據由 `tools/compiler_id/noprobe.py` 產生）：

| 判定 | 函式數 | 是什麼 |
|---|---|---|
| 編譯器留下的片段 | 23 | 編譯器把多個函式相同的結尾合併成一份，或把內容相同的函式編成 `PUSH n` 加 `JMP` 到前一個的 `CALL __CHK`；快照把這些片段切成函式。沒有任何 `CALL` 進入，只有跳躍、順序落入或派送表中的位址 |
| 手寫組語 | 68 | ANI 解碼的 12 個（`0x36AE7`～`0x36CCE`）與 `0x4DB84` 到程式碼結尾的 56 個 |

手寫組語的 68 個是不是其實由 WPP386 編譯（關掉堆疊探測的 C、或含內嵌組語的 C 函式），以四種彼此獨立的證據檢查。
「編譯器的輸出」取三個母體：原版帶堆疊探測的 541 個函式；src/ 以兩個編譯器在 16 組選項下的編譯結果（WPP386 用重建版的旗標，WCC386 另加 `-ms`；各組是不加、`-od`、`-d1`、`-d2`、`-os`、`-ot`、`-s`，
以及手寫組語函式改編可攜 C 版的不加、`-s`、`-s -os`、`-s -ot`、`-s -ox`、`-s -of`、`-s -of+`、`-oneatx`、`-s -oneatx`；src/ 中整個本體是內嵌組語的函式不算）；
把這些函式做的事以 C 寫成的小型測試（`micro/noprobe.c`，43 組選項；WPP386 加 `-d2`／`-d3` 的 4 組目的檔含工具不讀的紀錄，不計）。

1. **暫存器間指令的編碼**。`MOV`、`ADD`、`SUB`、`XOR`、`OR`、`AND`、`CMP` 等指令在兩個運算元都是暫存器時有兩種編碼（r/m,reg 的 `89`、`01`…與 reg,r/m 的 `8B`、`03`…）。
   編譯器用前一種：原版帶探測的函式是 3085 條對 32 條，而用後一種的在原版與每一次建置中都只有三段固定的指令片段——
   有號數除以 2 的次方（`SAR EDX,0x1F` 之後的 `SUB`／`SBB`，原版的 32 條全部是它）、`memcpy` 展開結尾的 `MOV CL,AL`、`-ot` 下當填充用的 `MOV EAX,EAX`。
   編譯器以 `-of`、`-of+`、`-oo` 產生框架時，`MOV EBP,ESP` 也是 `89 E5`。內嵌組譯器（`#pragma aux` 的組語字串）同樣只用前一種（小型測試 510 條對 0 條）。
   68 個手寫組語函式則是 422 條用後一種、4 條用前一種（4 條都是 8 位元的 `CMP`）；其中 64 個函式至少有一條。
   所以它們不是這個編譯器的輸出，也不是以它的內嵌組譯器寫的；Watcom 9.5 系列沒有附組譯器，它們經過的是別的組譯器。
2. **編譯器沒有的指令形式**。68 個中的 60 個至少有一種指令形式（助記符加運算元種類）在三個母體中都不存在：`LODSB`／`LODSW`／`LODSD`、`STOSB`／`STOSW`／`STOSD`、
   `LOOP`、`PUSHAD`／`POPAD`、不是結構複製的 `REP STOSB`／`REP MOVSB`／`REP STOSW`／`REP MOVSW`（編譯器的 `memcpy` 展開是 `REP MOVSD` 加 `F2` 前綴的 `MOVSB`）、`ROL`、`RCL`、
   `MUL r32`（編譯器乘常數用 `IMUL`）、`STC`、16 位元的 `PUSH`／`POP`。同一件事以 C 寫（逐 byte 的複製、填值、查表、加總、以移位寫成的旋轉、讀 BIOS 資料區）在 43 組選項下都沒有編出這些形式。
3. **與關掉探測的可攜 C 的距離**。68 個函式的可攜 C 版以 `-s` 配各種最佳化目標編譯，67 個沒有任何一次與原版相同（唯一相同的是只有一條 `RET` 的 `fd2_noop_ret_pad`）；
   取每個函式最接近的一次，1948 條指令的距離總和是 3294。對照組是編譯出來的 `DLLLOAD.C` 模組（見「音效程式庫的 `DLLLOAD.C` 模組」）：它的 18 個函式以遊戲函式的 `-3s` 編譯時 5 個與原版相同、其餘差 2 到 108 條，換成原廠的處理器旗標後全部相同。
4. **寫法**。條件跳躍之後緊接 4 個 `NOP`（組譯器替往前的跳躍保留 6 byte 後縮短，ANI 解碼的 3 個函式）、把框架指標 `EBP` 或它的低 16 位元改作資料暫存器、
   以 `AH`／`AL`／`DL`／`DH`／`ESI`／`EDI`／`EBP` 傳遞參數而沒有堆疊參數、以進位旗標回傳、一個函式的條件跳躍直接進入另一個函式的結尾。

第 1、2 項都沒有的函式有 4 個，依介面與位置判定：`fd2_ani_decoder_chunk_palette_load_literal`（來源指標以 `ESI` 傳入傳出，位址只在組語分派用的派送表）、
`fd2_pathfind_record_destination_xy`（輸入在 `DL`、`DH`、`EBX`，唯一的呼叫者是組語函式）、`fd2_clear_keyboard_buffer`（以 `PUSH ESI`、`MOV ESI,0x41A` 當基底，
編譯器對同樣的 C 在每一組選項下都用不必保存的 `EAX`、`EDX`；呼叫端對它的處理與其他組語函式相同，見「手寫組語函式在 C 這一邊的宣告」）、`fd2_noop_ret_pad`（一條 `RET`，夾在兩個組語函式之間，
而 `0x4DB84` 到程式碼結尾沒有任何帶探測的函式）。

### 音效程式庫的 `DLLLOAD.C` 模組

原版 `0x36107`～`0x36AE6` 的 18 個函式是音效程式庫（AIL 3）隨附、另外編譯的支援模組 `DLLLOAD.C`（原廠 header `DLL.H`），不是遊戲原始碼，所以不在上表的 91 個之內。重建版把整個模組以 C 定義在 `src/ail/dllload.c`（宣告在 `src/include/ail.h`），
函式、全域、參數與區域變數都用原廠名稱（原廠含大寫的區域變數如 `LX_hdr` 寫成小寫）；各函式做什麼見 `program_info/ail.md`。

**依據**：

- 另一款以 Watcom 連結 AIL 3 的 1996 年 DOS 遊戲（Master of Orion 2）的執行檔帶有除錯資訊，其中模組 `dllload.c` 的函式依位址是 `DLL_read`（static）、`MEM_use_malloc`、
  `MEM_use_free`、`MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、`VMM_unlock_range`、`VMM_lock`、`VMM_unlock`、`DLL_size`、`DLL_load`、
  `FILE_error`、`FILE_size`、`FILE_read`、`FILE_write`、`FILE_append`，共 18 個；原版這一段也是 18 個函式，順序與每個函式的參數個數都相同
  （例如第 1 個是 5 個參數、`MEM_free_DOS` 是 3 個參數而只用第 3 個、`MEM_free_lock` 是 `(ptr, size)` 兩個參數）。
  出處：<https://github.com/jbalcomb/ReMoM/blob/master/doc/%40MoO2/modules/0307-dllload.c.md>。
- 這些函式的原型宣告在 AIL 3 的 `DLL.H`（"386FX file & DLL loader functions/equates"），都是 `cdecl`：
  `LONG cdecl MEM_alloc_DOS(ULONG n_paras, void **protected_ptr, ULONG *segment_far_ptr, ULONG *selector)`、
  `void cdecl MEM_free_DOS(void *protected_ptr, ULONG segment_far_ptr, ULONG selector)`、`LONG cdecl VMM_lock_range(void *p1, void *p2)`、
  `LONG cdecl VMM_unlock_range(void *p1, void *p2)`、`LONG cdecl VMM_lock(void *start, ULONG size)`、`LONG cdecl VMM_unlock(void *start, ULONG size)`、
  `void * cdecl MEM_use_malloc(void *(*fn)(size_t))`、`void * cdecl MEM_use_free(void (*fn)(void *))`。
  出處是兩份遊戲原始碼釋出中附帶的 `DLL.H`（<https://github.com/expenses/thief2_src/blob/master/h/dll.h>、<https://github.com/gondur/mig_src/blob/master/SRC/H/DLL.H>），
  兩份的這一段相同；找不到帶版本與版權行、未經遊戲公司改動的原廠檔。
- 較舊的 AIL/32 1.05 的 `DLLLOAD.C` 與 `DLL.H` 原始碼（<https://github.com/FoxAhead/IDA-Projects/tree/master/Ascendancy/Miles%20AIL%20and%20VFX/AIL2/RELEASE.105>）中，
  `DLL_read`、`DLL_size`、`DLL_load`、`FILE_error`、`FILE_size`、`FILE_read`、`FILE_write`、`FILE_append` 的寫法與原版對得上。原版（3.0x）相對於它有三處不同：
  配置改經 `MEM_alloc`／`MEM_free` 兩個指標；`DLL_size` 對每個物件各加 15 byte（1.05 只加一次）；`DLL_load` 只對第一個以外的物件做段落對齊，
  對齊量取自輸出區塊位址 `dll` 的低 4 位元而不是寫入位置。
- 後來的版本把這個檔改名為 `MEMFILE.C`，檔頭的修訂紀錄寫著 1994 年 6 月加入 `MEM_alloc_DOS()`／`MEM_free_DOS()`、1994 年 9 月加入 `VMM_lock()`／`VMM_unlock()`
  （MSS 6.5c，<https://github.com/sigmaco/milesss-v6.5c/blob/master/dos/MEMFILE.C>）；記憶體函式的寫法以它對照。
- 18 個函式的參數個數與行為都逐一讀過原版的 asm，與 `DLL.H` 的原型相符。

**編譯器與旗標**。這個模組與遊戲函式不是用同一組設定編譯的。`src/ail/dllload.c` 整檔 `#pragma off (check_stack)`，原型帶 `modify [eax ebx ecx edx]`，
以 C 編譯器 WCC386 加 `-4s` 編譯時，18 個函式與原版的距離（指令序列要刪除加插入的指令數）全部是 0，各函式的 byte 數也與原版相同。
下表是每個函式的位址、byte 數，以及改用遊戲函式的 `-3s` 時的距離：

| 位址 | 函式 | byte 數 | `-3s` 的距離 |
|---|---|---|---|
| `0x36107` | `DLL_read`（static） | 87 | 36 |
| `0x3615E` | `MEM_use_malloc` | 16 | 0 |
| `0x3616E` | `MEM_use_free` | 16 | 0 |
| `0x3617E` | `MEM_alloc_lock` | 39 | 6 |
| `0x361A5` | `MEM_free_lock` | 39 | 13 |
| `0x361CC` | `MEM_alloc_DOS` | 137 | 18 |
| `0x36255` | `MEM_free_DOS` | 47 | 0 |
| `0x36284` | `VMM_lock_range` | 109 | 2 |
| `0x362F1` | `VMM_unlock_range` | 37 | 0 |
| `0x36316` | `VMM_lock` | 23 | 3 |
| `0x3632D` | `VMM_unlock` | 23 | 3 |
| `0x36344` | `DLL_size` | 311 | 21 |
| `0x3647B` | `DLL_load` | 1151 | 108 |
| `0x368FA` | `FILE_error` | 6 | 0 |
| `0x36900` | `FILE_size` | 85 | 16 |
| `0x36955` | `FILE_read` | 173 | 14 |
| `0x36A02` | `FILE_write` | 111 | 20 |
| `0x36A71` | `FILE_append` | 118 | 26 |

各種組合的結果：

| 編譯器與宣告 | 處理器旗標 | 與原版不同的函式 |
|---|---|---|
| WCC386 9.5a、9.5b、9.5c，`#pragma aux … modify [eax ebx ecx edx]` | `-4s` 或 `-5s` | 0 個 |
| WCC386 9.5，同上 | `-4s` 或 `-5s` | 1 個：`MEM_alloc_DOS` 差 4 |
| WCC386，同上 | `-3s`（遊戲函式的旗標） | 13 個，距離總和 286（上表） |
| WCC386，改用 `cdecl` 關鍵字加 `#pragma aux <函式> "*"`（保留符號名稱） | — | 14 個，距離總和 366 |

- `-4s` 由整個模組的 18 個函式證明。`-3s` 下消不掉的差別是 486 的指令選法，例如 `VMM_lock`、`VMM_unlock` 的 `MOV EBX,[ESP+8]`／`PUSH EBX`，`VMM_lock_range` 的 `SETE AL`／`AND EAX,0xFF`，
  `MEM_alloc_DOS` 以 `EDX` 當暫存；這三處在 22 組最佳化選項與各種 C 寫法下以 `-3s` 都編不出來。
- `-4s` 與 `-5s` 對這個檔的輸出相同，分不出來；9.5a、9.5b、9.5c 也分不出來，9.5 已排除。
- C++ 編譯器 WPP386（9.5a、9.5b、9.5c，`-4s` 或 `-5s`）只量過 `MEM_alloc_DOS`、`MEM_free_DOS` 與 4 個 `VMM_*`：`MEM_alloc_DOS` 在試過的兩種區域變數宣告順序下都差 16 條，其餘 5 個是 0；整個檔以 WPP386 編不過（`void *` 隱含轉成其他指標，C++ 不允許），所以沒有整個模組的數字。
  所以推論是 C 編譯器（沒有窮舉所有寫法）；`"LX"` 字串在原版只有一份也與 WCC386 相符（見「字串常數的份數」）。
- 區域變數的宣告順序會影響輸出，`src/ail/dllload.c` 的順序是與原版相同的那一種。
- 原廠以 `cdecl` 宣告這些函式，原版的函式也是 `cdecl` 函式的編譯結果（改寫 `EBX` 而不保存）。src/ 不用 `cdecl` 關鍵字：它會改變連結用的符號名稱，
  再以 `#pragma aux <函式> "*"` 把名稱改回來時編譯結果就不同了（上表最後一列）。`ail.h` 的 17 個公開原型各帶一行 `#pragma aux <函式> modify [eax ebx ecx edx];`，
  static 的 `DLL_read` 在 `dllload.c` 內同樣宣告。
- 建置只對這個檔加 `-4s`（`tools/fd2_build/build_fd2.py` 的 `FILE_CF`）。

**記憶體模型**。原版把 `DLL_size`、`DLL_load` 的區域陣列 `cword` 的兩份 4 byte 初值（`20 20 00 00`）放在程式碼段、模組第一個函式之前（`0x360FF`、`0x36103`），
`"LX"` 字串則在 DGROUP（`0x502F0`，一份）。WCC386 以 flat 記憶體模型（`-mf`，也是不給 `-m` 選項時的預設，見「記憶體模型」）編譯時的輸出正是這個擺法；
這個模組沒有字串指令，所以指令不變、距離仍全為 0：

- `-mf`：`_TEXT` 的開頭是 8 byte 的資料（兩份初值），`_DATA` 12 byte，`CONST` 3 byte（`"LX"`）。
- `-ms`：兩份初值在 `_DATA`，`_DATA` 是 20 byte。

`-zc`、`-zt0`、`-zu`、`-ze`、`-zdp`、`-zff` 都不會把兩份初值移進程式碼段；`-zc -mf` 連 `"LX"` 也移進程式碼段，與原版不符。
所以原廠是以 flat 模型、`-4s`（或 `-5s`）、關掉堆疊探測編譯這個模組。

重建版對這個檔與原廠相同，不給 `-m` 選項（flat 模型）：這 8 byte 在 `FD2.EXE` 的程式碼段，落在連結順序在前的遊戲函式與這個模組第一個函式之間。讀程式碼段的三個工具都把它判定為資料，
依據是引用方式：指向它的每個 fixup 都是某條指令（`LEA` 除外）的記憶體運算元位移，這種指令在原地讀寫，不產生位址，所以那裡不會是程式碼。
區塊涵蓋率的檢查（`tools/wgd/blockcov.py` 的 `check_unreached`）允許它不是區塊起點，機器碼比對（`tools/code_compare/`）把它當成兩個資料區段來比，
`tools/compiler_id/` 的 `omf.functions`、`cid.object_functions` 接受 `_TEXT` 第一個符號之前的這一段；以立即數、`LEA` 或資料中的指標引用的位址，三個工具都當成程式碼。

### 手寫組語函式在 C 這一邊的宣告

68 個手寫組語函式中，43 個被帶堆疊探測的 C 函式呼叫（其餘只被組語函式呼叫、只經派送表進入，或沒有呼叫者）。兩種證據：

**原版的呼叫點**（`noprobe.py live`，不靠 src/）。編譯器只會把值留在它認為被呼叫者不會改動的暫存器跨越呼叫，所以數「呼叫之後、寫入之前讀取某個暫存器」的呼叫點：

| 被呼叫者 | 呼叫點 | 把值留在 `EBX` | 留在 `ESI`／`EDI`／`EBP` 任一個 |
|---|---|---|---|
| 帶堆疊探測的遊戲函式 | 3182 | 713（22%） | — |
| CRT 的函式（`delay` 等） | 932 | 267（29%） | — |
| 43 個手寫組語函式合計 | 382 | 0（工具標出 1 處，不是留值，見下） | 283 |

（工具在手寫組語函式這一列標出 1 處，`0x21D0D`：`MOVZX BX` 之後的 `SUB ECX,EBX` 讀到 `EBX` 的高半部，結果只取低 16 位元，不是留值。）
CRT 那一列不含 `__CHK` 的 541 處：它是每個函式開頭的堆疊探測，之後讀取的是保存呼叫者暫存器的 `PUSH`，不是跨越呼叫的值。音效程式庫的函式（`AIL_` 25 處、`VMM_lock` 1 處）另計，沒有一處把值留在 `EBX`。
依 22% 的比例，382 個呼叫點應該有 80 個以上把值留在 `EBX`；一個都沒有，而 `ESI`、`EDI`、`EBP` 照常使用。
所以原始碼對這 43 個函式的宣告讓編譯器把 `EAX`、`EBX`、`ECX`、`EDX` 都當成被呼叫者會改動的暫存器，Watcom 的 `cdecl` 呼叫慣例就是如此。

**逐函式的建置實驗**（`asmdecl.py --each`）。在不含這些宣告的 src/ 副本上，每個函式單獨加上 `#pragma aux … modify [eax ebx ecx edx]`，量它的呼叫者對原版的距離（兩個編譯器都加 `-ms`；src/ 取自 `26981e16`，加上讓 WPP386 能編譯的 42 處宣告與型別改法，重現的做法見 `tools/compiler_id/_index.md`「判讀時要知道的事」）：

| | WCC386 | WPP386 |
|---|---|---|
| 呼叫者整體變近的函式 | 33 | 32 |
| 不變的函式 | 9 | 10 |
| 變遠的函式 | 1（`fd2_blit_buffer_with_per_row_offset`，唯一的呼叫者遠 4 條指令） | 1（同左） |
| 274 組呼叫關係中變近／不變／變遠 | 148／116／10 | 146／114／14 |
| 274 組的距離總和 | 35793 → 32311 | 32523 → 28624 |
| 與原版完全相同的呼叫者 | 0 → 10 | 0 → 13 |

`#pragma aux (cdecl)` 與 `modify [eax ebx ecx edx]` 在每一個函式、兩個編譯器下的結果都相同；`cdecl` 關鍵字與 `extern "C"` 以 `fd2_update_palette_cycle_anim`、`fd2_rle_blit_sprite`
兩個函式實測，前者等效、後者沒有作用。所以原始碼寫的是 `cdecl` 還是等效的 `#pragma aux` 分不出來，這也與編譯器是哪一個無關。

個別函式的證據強弱不同：呼叫點多的函式（`fd2_clear_keyboard_buffer` 61 處、`fd2_advance_rng_state` 39 處、`fd2_rle_blit_sprite` 37 處、`fd2_dialog_sprite_blit_normal` 36 處、
`fd2_battle_reset_tile_transient_state` 32 處、`fd2_get_item_effect_entry` 23 處）各自就足以判定；建置實驗不變的 9 個函式
（`fd2_save_crypt_buffer`、`fd2_tile_blit_24x24_remap`、`fd2_tile_blit_24x24_with_remap_table`、`fd2_blit_palette_remap_with_sprite_mask`、`fd2_get_spell_learning_entry`、
`fd2_get_chapter_town_metadata_entry`、`fd2_get_attack_anim_pattern_for_weapon`、`fd2_get_job_allowed_items_table_entry`、`fd2_get_cutscene_event_script`）與變遠的 1 個，
單獨看分不出來，依「同一個組語模組的函式以同一種方式宣告」歸為相同；其中 `fd2_get_attack_anim_pattern_for_weapon` 的本體改寫 `EBX` 而不保存，宣告必須如此。
src/ 的 header 對這 43 個函式都寫 `#pragma aux <函式> modify [eax ebx ecx edx];`（不用 `cdecl`，它會改變連結用的符號名稱）。
逐函式的呼叫點數、建置實驗的距離與決定記在 `tools/compiler_id/data/asm_decl.tsv`。43 個宣告合起來讓不含宣告的 src/ 以 WCC386 編譯時多 10 個函式與原版完全相同、
541 個函式的距離總和少 2626。

src/ 帶著全部 43 個宣告，本文其他各節的數字都含它們的效果。以 `c7ec6828` 的 src/ 為準、每個函式單獨拿掉宣告（其餘 42 個留著）時，274 組呼叫關係的距離總和
WCC386 是 30550 → 32566、WPP386 是 26927 → 29098；呼叫者整體變遠的函式 WCC386 有 24 個、WPP386 有 22 個，不變的 17 與 19 個，變近的各 2 個
（兩邊都有 `fd2_blit_buffer_with_per_row_offset`，另一個 WCC386 是 `fd2_tile_blit_24x24_with_dialog_bg_fill`、WPP386 是 `fd2_get_item_effect_entry`）。
不變的函式比單獨加上時多，推論是因為同一個呼叫者通常還呼叫別的手寫組語函式，那些宣告已經讓編譯器不把值留在 `EBX`。

## 編譯單位

原版遊戲的 C 程式（`0x10056`～`0x360FD`，也就是 `DLLLOAD.C` 模組之前的全部編譯器輸出）是當成一個編譯單位編譯的（由下面的共用結尾推得，並以兩個檔合編的實測支持；沒有原版的目的檔或 map 可以直接證實）；原始檔怎麼分從執行檔看不出來（可以是許多檔由一個主檔 `#include` 進來）。src/ 的檔案是重建版的分法，每個檔各自編譯。

依據（`python tools/compiler_id/units.py clusters` 重產）：

- 編譯器只在同一個編譯單位內合併不同函式相同的結尾：它一次輸出一個目的檔，別的目的檔中某個函式的中間沒有符號可以跳，連結器也不改寫指令。原版有 233 個遊戲函式的控制流程離開自己的程式碼（直接跳進另一個函式本體內的結尾，或不帶 `RET`／`JMP` 接上下一個函式；從入口跳到自己排在別處的迴圈不算），這些跳躍把 `0x10056`～`0x360D3` 串成沒有斷點的一段（303 處；相隔很遠的例子：`main` `0x25EB6` → `0x16F04`、`fd2_chapter_25_init` `0x33AA9` → `0x1D4F6`、`0x35D03` → `0x196CB`），緊接的 `0x360DD`～`0x360FD` 是同樣共用結尾的 4 處。這一段結束的地方接著另外編譯的 `DLLLOAD.C` 模組（`0x360FF` 起）。手寫組語另有 `0x4E1A4`～`0x4E39C` 的 2 處。
- 這整段中函式之間沒有任何填充 byte。
- 實測（`python tools/compiler_id/units.py probe rsrc/rsrc.c spell/spellcin.c fd2_play_rising_pre_cast_effect`）：`spellcin.c` 單獨編譯時這個函式是 85 條指令、以自己的結尾結束；排在 `rsrc.c` 之後合成一個編譯單位編譯時是 79 條、以一條 `JMP` 結束，與原版的條數和結尾相同（原版 `0x219A8` 的 `JMP 0x10B43`，目的在 `rsrc.c` 的函式本體內）。

對重建版的影響：

- 合併的對象在 src/ 同一個檔的函式，重建版照樣合併（例如四個走步函式）。不在同一個檔時，重建版的函式有自己的結尾：只有一個出口的函式比原版少執行一條 `JMP`，原版接上下一個函式的地方重建版多一條 `JMP`；其餘指令不受影響。控制流程離開自己程式碼的函式中有 34 個是時序敏感函式；哪些函式的重建版與原版只差結尾這一條 `JMP`，由 `units.py clusters` 對當時的建置列出。
- 重建版不改成單一編譯單位。逐次呼叫計數對這一條 `JMP` 以判斷者紀錄 `tests/timing/shared_epilogue.tsv` 排除，其餘照樣要求完全相等（`tools/timing/exceptions.md`「與別的函式共用的結尾」）；靜態 review 中這種結尾記為重建版的檔案分法造成的差別，不是寫法的差別。

## 暫存器配置造成的一條搬移

同一句 `R = A + T`（A 是堆疊上的參數或全域，T 是一串暫存值 `T1 = x*y`、`T2 = T1 …` 的最後一個）WPP386 有兩種編法，行為相同、差一條指令：

- T 這一串落在 `EAX`：`MOV R,[A]`／`ADD R,EAX`；
- T 這一串與 R 配到同一個暫存器：`ADD R,[A]`。

已確認原版是前一種、重建版是後一種的兩處：`fd2_display_dialog_scene` 的換行（原版 `0x1634A`～`0x16360` 6 條，重建版 5 條；同函式換頁的同一句 `0x15FF5`～`0x1600B` 兩邊都是 6 條）與 `fd2_assemble_dialog_frame_layered` 的左上角位址（原版 `0x168F5`～`0x16904` 5 條，重建版 4 條）。

實測（約 360 次編譯、230 多個變體，對這兩個函式與單一基本區塊的小型函式）：

- 選哪一種取決於整個函式的暫存器配置狀態，不是這一句的寫法：同一句在同一個函式的兩個位置編成不同的樣子；把兩個分支的先後對調、或在這一句之後很遠的地方多加一個呼叫，兩種編法就互換。
- 對這兩處沒有影響的：區域變數的宣告順序（21 種排列的目的碼完全相同）、加號與乘號兩邊對調及括號的結合方式、7 個變數的 `int`／`uint32` 全部 128 種組合、指標型別、`++` 併入運算式、敘述拆開或合併、`for`／`while`／`continue` 的換寫、全域定義的位置與 `static`、合成一個編譯單位（最多 10 個檔，只有函式結尾改變）、DOSBox-X 的記憶體大小、WPP386 9.5／9.5b／9.5c、33 組編譯選項中除 `-oa` 以外的每一組。
- `-oa` 讓 `fd2_display_dialog_scene` 的兩處都成為原版的編法，但它不是原版的選項（以 `37f860eb` 的 src/ 量，整份原始碼加 `-oa` 時 541 個函式中與原版相同的由 173 個降為 160 個），對 `fd2_assemble_dialog_frame_layered` 那一處也沒有作用。
- 沒有找到能讓這兩處編成原版樣子的自然寫法。把 `fd2_display_dialog_scene` 的 `uint8 digit_count` 改成 `int` 會讓這兩處相同，卻改變數字迴圈每一圈的指令，不能用。

推論（未驗證）：編譯器為 T1、T2 選暫存器時兩者的優先度相同，先後由整個函式的衝突清單排序決定，清單中任何一項改變都可能讓兩者對調；原版在這兩個函式一律是「先產生的暫存值先配」，這個方向的來源不明。四個走步函式的堆疊位移與原版不同（見「在個別函式上實測的寫法」）可能是同一個成因。

另一種形式是多一條暫存器間的複製：`fd2_animate_spell_impact_per_target` 的原版在 `0x1C5C1` 有一條 `MOV EAX,EDX`，重建版把值直接算在目的暫存器；這一處不在上面的實測範圍內，由改寫該函式的判斷者試過寫法後記錄（`tests/timing/register_move.tsv` 的 `note`）。

處理：這種差別不是 src/ 的寫法能決定的。判斷者依「原版的指令對應的寫法」試過仍無法重現時，逐次呼叫計數以判斷者紀錄 `tests/timing/register_move.tsv` 排除那一條 `MOV`（`tools/timing/exceptions.md`「多一條暫存器搬移」），靜態 review 記明兩邊的指令。

## 原版的指令對應的寫法

重建版的遊戲檔與原版用同一個編譯器（WPP386 9.5a）與同樣的旗標，所以原版的每一段指令都反映原始碼當時的寫法：同一件事有幾種寫法、
它們在 WPP386 下產生不同的指令時，照原版的 asm 選那一種。各種寫法的行為相同，差別只在指令。這一節是改寫 src/ 時查的對照表；
enum 常數的規定另見 `src_conventions.md`「列舉、旗標與常數」。

### 比較、遮罩、常數與迴圈

以小型測試實測（`tools/compiler_id/micro/` 的 `compare.c`、`enums.c`、`arith.c`、`loops.c`、`strings.c`，正式建置的旗標；
`python tools/compiler_id/micro.py <檔名> --show` 印出每個函式的指令）。`x` 是 `uint8` 的全域、欄位或指標所指，`w` 是 `uint16`：

| 原版的指令 | 產生它的寫法 | 產生別種指令的寫法 |
|---|---|---|
| `MOVZX r32, byte [mem]`／`CMP r32, imm`（imm 不是 0） | `x == 5`、`x != 5`、`x > 5`，常數寫成字面值、`#define`、enum 常數或字元常數都一樣 | 沒有：測過的寫法都不產生 `CMP byte [mem], imm` |
| `MOVZX r32, byte [mem]`／`TEST r32, r32` | `x != 0`、`x == 0`、`x > 0` | `if (x)`、`if (!x)`：`CMP byte [mem], 0` |
| `CMP byte [mem], 0` | `if (x)`、`if (!x)`（`signed char` 也一樣） | `x != 0`、`x == 0`：上一列 |
| `CMP word [mem], 0` | `if (w)`、`if (!w)` | `w != 0`：`MOVZX r32, word [mem]`／`TEST r32, r32` |
| `MOV AL, [mem]`／`MOVZX EAX, AL`／`CMP EAX, imm` | 先存進 `uint8` 區域變數再比較 | 直接比較、或存進 `int` 區域變數：第一列 |
| `MOV AL, [mem]`／`CMP AL, imm`（連續幾個值） | `switch (x)` | `if`／`else if` 逐一比較：第一列 |
| `CALL`／`TEST AL, AL` | 回傳 `uint8` 的函式寫成 `if (f())` | `f() != 0`：`CALL`／`MOVZX EAX, AL`／`TEST EAX, EAX` |
| `TEST byte [mem], imm` | 以字面常數、`#define` 或 `(int)enum 常數` 遮罩：`if (x & 1)`、`(x & 1) != 0`、`!(x & 1)` | enum 常數不轉型：`MOVZX r32, byte [mem]`／`TEST r8, imm` |
| `MOV AL, [mem]`／`AND AL, imm`／`CMP AL, imm` | `(x & 1) == 1` | — |
| `MOV AL, [mem]`／`AND AL, imm`（之後才擴展） | 把遮罩的結果當成值：`return x & 1` | `return (x & 1) != 0`：`TEST byte [mem], imm`／`SETNE` |
| `MOV EAX, imm`（兩個值擇一） | 字面常數，或 `c ? (int)A : (int)B` | enum 常數不轉型：在 `AL`（或 `AX`）產生後再以 `CBW`／`CWDE` 擴展 |
| `CMP r/m32, imm` 後接無號的條件跳躍（`JA`、`JAE`、`JB`、`JBE`） | 32 位元無號值與字面常數、`(int)enum 常數` 或 `(uint32)enum 常數` 比大小 | enum 常數不轉型：同一條 `CMP` 後接有號的條件跳躍（`JG`、`JGE`、`JL`、`JLE`），任何 enum 都一樣，常數寫在左邊或右邊也一樣；數值在 0x80000000 以上時結果不同 |
| `CMP r/m32, N`／`JGE`（或 `JL`） | `x >= N`（或 `x < N`） | `x > N-1`（或 `x <= N-1`）：行為相同，但比較的常數就是寫的那一個，編成 `CMP r/m32, N-1`／`JG`（或 `JLE`）；兩個編譯器都一樣 |
| 迴圈先跳到測試、遞增排在測試之前、本體之後無條件跳回遞增（「證據」第二項的排列） | `for` 迴圈的本體有 `continue` | 本體沒有 `continue` 的 `for`（本體有 `break`、`if`／`else`、巢狀迴圈，或條件是複合的也一樣）與 `while`、`do`：沒有這個排列 |
| 一個函式只有 `PUSH n`，接著 `JMP` 到前一個函式的 `CALL __CHK` | 兩個內容完全相同的函式，各寫一份 | — |
| 同一個字串在資料段連續出現好幾份 | 每個使用處各寫一次字串字面值（WPP386 每用一次存一份） | — |

原版另有「一個函式只有一條 `PUSH n`，接著直接落入下一個函式的 `CALL __CHK`」的形狀（`equivalence/rules.md` 的 fall-through 樣式之一），推論是內容相同的函式同一個機制的結果，沒有以小型測試重現。

函式結尾以 `JMP` 跳進同一個檔中另一個函式的本體、共用它的尾段，也是編譯器合併相同結尾的結果，原始碼不必寫成共用的形式：`src/field/chinit.c` 的章節初始化函式各把整段寫出來，其中 `fd2_chapter_03_init`、`_04_`、`_05_`、`_07_`、`_08_`、`_11_`、`_18_`、`_24_`、`_26_`、`_27_`、`_29_`、`_30_` 這 12 個的指令序列與每一條跳躍的落點（落在哪個函式的哪個位移）都與原版相同，例如 `fd2_chapter_03_init` 在 0x32FAD 推完最後一段對話的八個參數後跳到 `fd2_chapter_05_init` 的 0x3312D。

宣告後沒有用到的帶初值區域陣列，陣列與複製它的指令會被刪掉，初值仍依函式的順序留在資料段。這是以 WPP386 編譯小型測試得到的結果；推論原版 0x51EC5 起沒有任何引用的 16 byte（四個整數 0～3）就是這樣來的。

`const` 資料擺在哪一段、帶初值的區域陣列怎麼編，見「記憶體模型」的表與 `src_conventions.md`「唯讀資料的 `const` 與擺放」。

### 在個別函式上實測的寫法

下列每一列都在所列的函式上實測（兩種寫法各編譯一次，與原版逐條比較）：

| 原版的指令 | 與原版相同的寫法 | 產生別種指令的寫法 | 實測的函式 |
|---|---|---|---|
| 對常數取餘數用 `SAR EDX,0x1F`／`IDIV`，2 的次方也一樣；緊接著除以同一個常數時沿用暫存器中的除數再 `IDIV` 一次 | 被除數是 `int`（`int roll = f(); (roll % 0x40) * n / 0x40`、`roll % 360`） | 被除數是 `uint32`：對 0x40 取餘數變成 `AND`，對 360 取餘數變成 `XOR EDX,EDX`／`DIV`，之後 `int` 除以 0x40 變成移位加修正 | `fd2_scatter_sprite_around_origin_with_random_offset`（0x21DD0、0x21DDC、0x21DF2） |
| `FILD` 整數、`FMUL` double 字面值、`__CHP`、`FISTP` 寫回同一個整數變數，函式沒有對齊的堆疊框架 | `x = (int)((float)x * 1.5)` | `x = (int)((double)x * 1.5)`、`x *= 1.5`：函式開頭多出 `MOV EBP,ESP`、`AND ESP,-8`，參數改經 `EBP` 存取 | `fd2_score_spell_candidate`（0x15BBF）、`fd2_recalculate_combat_stats`（0x1B7EF-0x1B819）、`fd2_render_filled_circle_band_anim`（0x2209F-0x220AE） |
| `sqrt` 回傳的 double 乘上 `FILD` 載入的整數參數，再 `FDIV` double 字面值，函式沒有對齊的堆疊框架 | 整數轉成 `float`：`sqrt(…) * (float)scale_num / 10.0` | 整數不轉型，或轉成 `double`：函式開頭多出 `MOV EBP,ESP`、`AND ESP,-8`，參數改經 `EBP` 存取 | `fd2_render_circle_anim_row`（0x21A6B-0x21A83） |
| 兩個和在呼叫之前先後算好：第一個和存進堆疊（`ADD EBX,EDX`、`MOV [ESP+8],EBX`），再算位址，最後 `PUSH EAX`、`PUSH [堆疊]` | 兩個引數各先存進區域變數，長度在前、位址在後 | 只有長度存進變數、位址寫在引數中：指令與暫存器相同，只有堆疊槽的分配不同；兩個都寫在引數中，或把第二個加數就地加進第一個變數（`left_width += right_width;`）：指令數與暫存器配置都不同 | `fd2_render_circle_anim_row`（0x219EB-0x21A0C） |
| 結構指標加上「索引 × 元素大小」，最後才加陣列成員的位移（`MOV EDX,[指標]`、`ADD EDX,EAX`、`ADD EDX,4`） | `(T *)((uint8 *)p + i * sizeof(T) + offsetof(S, arr))` | `&p->arr[i]`：先算「指標 + 成員位移」再加索引 | `fd2_blit_animated_tile_at_pos`（0x12B3C-0x12B44） |
| 以變數索引讀全域指標所指的結構陣列的欄位：「索引 × 元素大小」算在另一個暫存器，接著才載入指標、以兩個暫存器加位移定址（`LEA EBX,[EDX+EAX]`、`SHL EBX,4`、`MOV EAX,[指標]`、`MOVZX EAX,byte [EBX+EAX+8]`；多用 `EBX`，堆疊探測是 8） | 全域宣告成 `uint32` 時，把全域的位址轉成結構指標的指標再取值：`(*(runtime_char **)&ptr)[i].char_id` | 轉換全域的值（`((runtime_char *)ptr)[i].char_id`），或以整數相加（`*(uint8 *)(i * 0x50 + 8 + ptr)`）：兩種寫法的指令相同，`ADD EAX,[指標]`、`MOVZX EAX,byte [EAX+8]`，不用 `EBX`，堆疊探測是 4 | `fd2_find_template_char_by_id`（0x24BFA-0x24C0A）、`fd2_check_party_has_char_id`（0x334B5-0x334C5） |
| 整數全域當結構指標、取陣列元素的位址：指標先載入 `EAX` 再相加（`MOV EAX,[指標]`、`ADD EBX,EAX`）；接著兩個元素的同一個位元組欄位相等時，再與 0 比較（`MOVZX EAX,byte [EDI+8]`、`MOVZX EDX,byte [EBX+8]`、`CMP EAX,EDX`、`TEST EDX,EDX`） | 位址寫成 `&(*(runtime_char **)&ptr)[i]`；第二個條件讀先出現的那個元素（`if (a->char_id != b->char_id) continue; if (a->char_id == CHAR_SOL && …)`） | 轉換全域的值（`&((runtime_char *)ptr)[i]`，或以整數、byte 指標相加）：`ADD EBX,[指標]`，少一條；第二個條件讀後出現的元素（`b->char_id == CHAR_SOL`），或兩個欄位先存進 `int` 區域變數：條數相同，`EAX` 與 `EDX` 對調 | `fd2_save_runtime_char_to_template`（0x1154E-0x11561） |
| 一個和先加常數、再加另一個乘積（`ADD EBX,4`、`IMUL ESI,[參數],6`、`ADD EBX,ESI`） | 分成兩個敘述：`a = b + c + 4; a += i * 6;` | 寫成一個運算式：乘積先算，常數以 `LEA` 併入 | `fd2_blit_money_digit_sprite`（0x2D63F-0x2D647） |
| 呼叫引數是「全域指標加常數」再加一個乘積，乘積先算在 `EDX`、指標與常數算在 `EAX`（`MOV EDX,EBX`、`AND EDX,1`、`IMUL EDX,EDX,0x1C8`、`MOV EAX,[指標]`、`ADD EAX,0x8088`、`ADD EAX,EDX`） | 乘積寫在左邊、指標加常數括起來寫在右邊：`(frame & 1) * WORK_AREA_PITCH + ((uint32)ptr + WORK_AREA_VIEW_OFFSET)`，計數是 `int32` | 指標加常數寫在左邊（`(uint32)ptr + OFFSET + (frame & 1) * PITCH`）：先算指標加常數在 `EDX`、乘積算在 `EAX`；計數是 `uint32` 時乘積先算但放在 `EAX`；乘積寫在左邊而不加括號：`ADD EAX,[指標]`、`ADD EAX,0x8088`；常數與乘積括在一起（`ptr + (OFFSET + 乘積)`）：常數先加到乘積；整個寫成 byte 指標運算：最後是 `ADD EDX,EAX`、`PUSH EDX` | `fd2_animate_screen_shake`（0x24BA2-0x24BB9） |
| 位元組遮罩後才擴展成 word（`AND AL,0x1F`、`MOVZX AX,AL`） | `word = (uint8)(byte & MASK)` | `word = byte & MASK`：先 `MOVZX` 再遮罩 | `fd2_read_tile_attribute_at_pos`（0x12E6D-0x12E72） |
| `if`／`else` 的區塊照原始碼的順序排：條件跳躍跳走的是後寫的那一邊 | 依原版區塊的先後決定哪一邊寫在 `if`、條件要不要反過來寫 | 條件反過來寫：兩個區塊的位置對調，分支的方向相反 | `fd2_ai_score_item_use`（0x15849-0x15865） |
| 同一個運算式在連續幾個呼叫的引數中出現，第一個呼叫在推入較右邊的引數之後才計算它並留在暫存器，之後的呼叫直接推入那個暫存器（`PUSH 0x140`、…、`LEA ESI,[EAX+5]`、`PUSH ESI`，之後四次 `PUSH ESI`） | 每個呼叫都把運算式照樣寫出來（`dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN`），由編譯器合併 | 先存進區域變數再傳：計算排在第一個呼叫的所有 `PUSH` 之前，而且區域變數佔住一個暫存器，另一個參數因此被放進 `EBP`（入口多 `PUSH EBP` 與一條載入、結尾多 `POP EBP`） | `fd2_play_dialog_open_animation`（0x166E9-0x166FF、0x16745） |
| 函式入口就把堆疊參數載入暫存器，之後以它當游標前進（`MOV ESI,[ESP+0x38]` 排在區域變數的初值之前，接著 `MOVSX EAX,word [ESI+EAX*2]`、`ADD ESI,EAX`） | 直接改寫參數本身（`text_base += *(int16 *)(text_base + page_idx * 2)`） | 複製到區域變數再前進：入口沒有這條載入，起點改由參數的堆疊位置讀兩次（`ADD EAX,[ESP+0x38]`、`MOVSX EDI,word [EAX]`、`ADD EDI,[ESP+0x38]`） | `fd2_display_dialog_scene`（0x15F95、0x15FB9-0x15FBD） |
| 座標變數算完後在同一個暫存器加上列基底、之後當位移前進（目的欄在 `EBX`：`MOV EBX,EAX`、`MOV ESI,EAX`、`SUB ESI,EBX`、`MOV EBX,ESI`、`ADD EBX,0x2E40`、`ADD EBX,0x140`），列計數接著用空出來的 `ESI` | 座標變數本身就地改成位移（`dst_x += 0x25 * SCREEN_PITCH;`，迴圈內 `dst_x += SCREEN_PITCH;`），來源同樣就地改寫參數（上一列） | 位移存進另一個區域變數（`dst_offset = dst_x + 0x25 * SCREEN_PITCH;`，`int` 或 `uint32` 都一樣）：目的欄改放 `ESI`、列計數改放 `EBX`，少兩條 `MOV` | `fd2_slide_panel_step_left_main`（0x1AF3A、0x1AF4F-0x1AF53、0x1AF68、0x1AF88） |
| 兩個分支以不同的第 1 個引數呼叫同一個函式：每個分支各自先推入右邊的引數、再算第 1 個引數（`PUSH [ESP+0x14]`、`PUSH ESI`、`MOV EAX,EBX`、`SHL EAX,4`、`SUB EAX,0x60`、`MOV EDX,5`、`SUB EDX,EAX`、`PUSH EDX`；另一邊 `PUSH 5`），共用一條 `CALL` | 每個分支各寫一次完整的呼叫，運算式直接寫在引數中 | 先存進區域變數再呼叫：分支只算值（`MOV EAX,5`），所有 `PUSH` 排在合流之後；連後面另一個呼叫的引數也改變（`MOV EAX,EBX`、`SHL EAX,4`、`ADD EAX,0x5E` 變成就地改寫 `EBX`） | `fd2_render_status_screen_slide_frame`（0x18432-0x18452、0x18464-0x18487、0x18499-0x184A1） |
| 先後兩個迴圈的計數放在同一個暫存器（填色帶的列計數與畫精靈的內層計數都在 `ESI`，外層畫格計數在 `EDI`） | 兩個迴圈共用同一個計數變數（`i`） | 各用自己的變數（`row` 與 `i`）：指令數相同，第一個迴圈的計數改放 `EDI` | `fd2_animate_town_menu_options_spread`（0x2D6AC、0x2D6D6、0x2D739） |
| 全域讀進暫存器並與常數比較，之後沒有條件跳躍，暫存器也沒有再用（`MOV EDI,[計數]`、`CMP EDI,3`，接著是別的運算式的 `MOV EAX,[畫格]`、`SAR`、`SUB`、`SAR`） | 把整個換算照樣寫出來：`frame = count; if (frame == 3) { frame = 1; }`；這個值沒有被用到，指派被刪除，讀取與比較留下 | 不寫：少這兩條 | `fd2_render_town_menu_panels`（0x2DA32-0x2DA38） |
| 游標 × 2 加常數算在 `EDI`，與同一個函式中畫格索引用的暫存器相同（`MOV EDI,[游標]`、`ADD EDI,EDI`、`ADD EDI,3`、`ADD EAX,EDI`） | 存進與畫格索引同一個區域變數，再加到精靈索引（`frame = cursor * 2 + 3; sprite_idx += frame;`） | 寫成一個運算式或另用一個變數：算在 `EDX`；借用迴圈計數的變數：算在 `ESI`；指令數都相同 | `fd2_render_town_menu_panels`（0x2DA4D-0x2DA58） |
| 函式最後的迴圈以 `EAX` 算索引的和、列以 `IMUL EAX,ESI,0x1A`／`LEA EDX,[EAX+0x75]` 算；迴圈之前有好幾個「圖集起點加上表中的位移」的呼叫 | 之前每一個精靈位址都分成兩個敘述：`sprite = (uint32)atlas; sprite += *(int32 *)(sprite + 6 + idx * 4);`，索引是常數的那幾個也一樣 | 寫成一個運算式（全部或只有其中幾個）：呼叫那幾段的指令不變，但迴圈中 2 到 4 條改用別的暫存器 | `fd2_render_town_menu_panels`（0x2DC01-0x2DC03、0x2DC2C-0x2DC2F） |
| 畫格索引參數在入口載入 `EBX`，減 3、從 4 減去、乘 6 之後仍存回 `EBX`（`SUB EBX,3`、`MOV ESI,4`、`SUB ESI,EBX`、`IMUL EBX,ESI,6`） | 兩個中間值都存回參數本身，分成兩個敘述（`frame_idx -= 3; frame_idx = (4 - (int)frame_idx) * 6;`） | 結果存進區域變數、參數不改寫：入口沒有這條載入，參數以堆疊位置比較兩次、之後再載入；只有減 3 改寫參數，或合成一個敘述 `frame_idx = (4 - (frame_idx - 3)) * 6`：條數相同，暫存器不同 | `fd2_slide_panel_step_top_small`（0x1B02B、0x1B047-0x1B051） |
| 迴圈的目的位移在 `ESI`、列計數在 `EBX`（`ADD EAX,ESI`、`ADD ESI,0x140`、`INC EBX`），畫格參數在入口載入 `EAX` 並就地減 5（`MOV EAX,[ESP+0x18]`、`SUB EAX,5`） | 兩處要一起寫：參數就地改寫（`frame_idx -= 5;`），目的寫成指標運算（`data_fd2_graphics_work_area_ptr + dst_offset`） | 只改其中一處，指令數都相同而暫存器不同：參數就地改寫但目的寫成 `(void *)((uint32)data_fd2_graphics_work_area_ptr + dst_offset)`，或參數不改寫而目的寫成指標運算：目的位移放 `EBX`、列計數放 `ESI`；兩處都不改：迴圈相同，但參數以堆疊位置比較兩次、之後才載入 | `fd2_slide_panel_step_bottom_main`（0x1B0BF、0x1B0DD、0x1B12A-0x1B142） |
| 同一個「全域指標加常數」在迴圈內與迴圈後各計算一次（各自 `MOV EAX,[指標]`、`ADD EAX,常數`） | 兩處的型別不同：一處是指標運算 `(uint32)(ptr + OFFSET)`，另一處是整數運算 `(uint32)ptr + OFFSET` | 兩處寫成同一個運算式：編譯器把它提到迴圈的測試之前算一次（多佔 `ECX`），迴圈後直接推入 | `fd2_animate_floating_damage_queue`（0x1E054-0x1E059 與 0x1DFBD-0x1DFC2） |
| 常數在函式入口載入暫存器一次（`MOV EDI,0x780`），之後各處以暫存器相加（`ADD EAX,EDI`、`LEA ECX,[EDX+EDI]`） | 常數存進區域變數（`int first_slot_data_start = MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE;`），各處用變數 | 各處直接寫常數：每處都是 `ADD r32,0x780`，沒有入口的載入；空出來的暫存器改放另一個區域變數，堆疊框架少 4 byte（`PUSH 0x58`、`SUB ESP,0x34`） | `fd2_load_map_sprites_to_cache`（0x1102E、0x110D6、0x110EB、0x11109） |
| 取出全域計數再加 1 寫回：`MOV EDX,[計數]`、`LEA EAX,[EDX+1]`、`MOV [計數],EAX` | 分成兩個敘述：`slot = count; count = slot + 1;` | `slot = count++;`：`MOV EAX,[計數]`、`MOV EDX,EAX`、`INC EAX`、`MOV [計數],EAX`（多一條） | `fd2_load_map_sprites_to_cache`（0x111A2-0x111AB） |
| 索引先減 1 再乘元素大小，陣列成員的位移留在定址模式（`DEC EAX`、`ADD EAX,EAX`、`MOV EDX,[指標]`、`ADD EAX,EDX`、`MOVZX EDX,byte [EAX+0x33]`） | 減 1 寫成獨立的敘述，再以變數索引：`n--; x = p->arr[n].field;` | `p->arr[n - 1].field`：減 1 併進位移（`ADD EAX,EAX`、`ADD EAX,EDX`、`MOVZX EDX,byte [EAX+0x31]`），`n` 是 `int` 或 `uint32` 都一樣；`&p->arr[n - 1]` 存進區域指標再讀欄位：先算「指標 + 成員位移」再加索引（`ADD EDX,0x33`、`ADD EAX,EDX`）；整數運算 `(uint32)p + (n - 1) * 2` 再加欄位位移：`ADD EAX,EAX`、`SUB EAX,2`、`ADD EAX,[指標]` | `fd2_check_tile_event_post_action`（0x13A74-0x13A83） |
| 位址整個算在暫存器後才讀，不併進定址模式；陣列索引乘元素大小的結果留在第二個暫存器（`ADD EDX,EAX`、`SHL EDX,4`、`MOV EAX,[指標]`、`ADD EDX,EAX`，接著 `ADD EAX,EAX`、`ADD EAX,EDX`、`ADD EAX,0xB`、`MOVZX EAX,byte [EAX]`） | 位址以 byte 指標運算、格索引是有號整數，並存進區域指標再讀（`const uint8 *item_id = (const uint8 *)&arr[i] + slot * (int)sizeof(inventory_slot) + 位移; return *item_id;`，`slot` 是 `int`） | 不經區域指標（`return arr[i].inventory[slot].item_id;`，或同一個 byte 指標運算式直接取值）：`MOVZX EAX,byte [EDX+EAX*2+0xB]`；區域指標指向結構欄位（`&arr[i].inventory[slot].item_id`）：`ADD EDX,EDX`、`ADD EAX,0xA`、`ADD EAX,EDX`、`INC EAX`；格索引是無號（`uint32 slot`，或乘上不轉型的 `sizeof`）：最後四條相同，但索引乘元素大小改留在 `EAX`（`ADD EAX,EDX`、`SHL EAX,4`、`MOV EDX,[指標]`） | `fd2_get_inventory_slot_item_id`（0x1B735-0x1B74C） |
| 只有 0／1 兩個值的 `uint8` 區域旗標以 `MOVZX EAX,byte [ESP]`／`CMP EAX,0x1`／`JNZ` 判斷，成立的那一邊呼叫的引數 1 以 `PUSH EAX` 推入 | `if (flag == 1)`，引數照樣寫字面值 `1`：編譯器知道此時 `EAX` 是 1，直接推入暫存器 | `if (flag != 0)`：`TEST EAX,EAX`／`JE`，引數變成 `PUSH 1` | `fd2_chapter_event_handler_13__ch5_boss_defeat`（0x3477D-0x34786） |
| 兩個 byte 指標參數放在 `ESI`（先讀的那一個）與 `EBX`；「表起點加上表中的位移」算在 `EDX` 後 `MOV EAX,EDX`，接著 `INC byte [EBX]`、`MOVZX EDX,byte [EBX]`、`MOVZX EAX,byte [EAX+6]`、`CMP EDX,EAX` | 位移表項以 byte 運算取（`*(const int32 *)((const uint8 *)sheet + *p_idx * (int)sizeof(int32) + offsetof(anim_sheet, frame_offsets))`，`* 4` 也一樣），遞增寫在條件內（`if (++*p_ticks == frame->hold_count)`） | 以陣列成員索引（`sheet->frame_offsets[*p_idx]`，索引轉成 `int` 也一樣）：其餘指令相同，兩個指標參數的暫存器對調；遞增寫成獨立的敘述（`(*p_ticks)++;`）：沒有 `MOV EAX,EDX`，先讀 `hold_count`（`MOVZX EAX,byte [EDX+6]`）再讀計數 | `fd2_tick_sprite_animation_step`（0x2674B-0x26785） |
| 呼叫引數是「堆疊參數加常數」再加表的一項、再加一個乘積，前一個和同時存進堆疊槽供之後的呼叫用（`MOV [ESP+0x70],EDX`、`MOV EAX,EDX`、`ADD EAX,[表]`、`IMUL EDX,[變數],0x190`、`ADD EAX,EDX`） | 乘積寫在最前面，其餘括起來：`dy * PITCH + (workspace + OFFSET + shake_x[step])` | 乘積寫在最後：沒有 `MOV EAX,EDX`，和直接算在 `EDX`、乘積算在 `EAX`，少一條；表的一項寫在最前面：指令數相同而順序不同。同一個函式中全部是減法的那一處（0x29AD0-0x29AF2）照順序寫就相同 | `fd2_execute_combat_hit_cinematic`（0x297FC-0x2981E） |
| `uint8` 區域計數遞增後與以位移表取得的 byte 欄位相等時：先讀欄位（`MOVZX EAX,byte [EDX+6]`）、再遞增與讀計數（`INC byte [ESP+0x88]`、`MOVZX EDX,byte [ESP+0x88]`），`CMP EDX,EAX` | 遞增寫在比較的左邊，欄位以陣列成員索引取：`++ticks == ((anim_frame *)((uint8 *)sheet + sheet->frame_offsets[pose]))->hold_count` | 欄位寫在左邊：`CMP EAX,EDX`；遞增在左邊而位移表項以 byte 運算取：欄位改讀進 `EDX`、計數讀進 `EAX` | `fd2_execute_combat_hit_cinematic`（0x299C1-0x299F0） |
| 兩個 `uint8` 全域計數依序遞增、比較、歸零：`INC`／`MOVZX EDX,byte [計數]`／`CMP EDX,EAX`／`JL` 返回、計數歸零、`INC byte [索引]`、`MOVZX EDX,byte [索引]`、`MOVZX EAX,byte [EBX]`、`CMP EDX,EAX` | 遞增寫在條件內的巢狀 `if`（`if (++ticks >= 欄位) { ticks = 0; if (++idx >= sheet->frame_count) { idx = 0; } }`），而且第一個條件的位移表項以 byte 運算取 | 位移表項以陣列成員索引取：只有最後的比較不同，`idx` 讀進 `EAX`、`frame_count` 讀進 `EBX`；遞增寫成獨立的敘述：另外先遞增才讀欄位；未到期先 `return`、歸零放在共同的結尾：少兩條指令 | `fd2_step_figani_pose_animation`（0x2B9DD-0x2BA17） |
| 表的索引先乘元素大小、再載入表的指標，以兩個暫存器定址讀一個 byte，之後幾個位元測試沿用同一個暫存器（`MOV EDX,EBX`、`SHL EDX,2`、`MOV EAX,[指標]`、`MOVZX EAX,byte [EDX+EAX]`、`TEST AL,8`，另一條路徑 `TEST AL,0x10`） | 每個條件各寫一次同一個讀取，由編譯器合併；索引寫成 byte 位移，索引與元素大小都是有號（`((const uint8 *)ptr)[id * (int)sizeof(T)] & FLAG`，`id` 是 `int32`） | 先存進區域變數再測試：倍率併進定址模式（`MOVZX EAX,byte [EDX+EAX*4]`），少一條指令；各條件寫 `ptr[id].flags`、或乘上不轉型的 `sizeof`：同樣少指令 | `fd2_composite_battle_tile_map`（0x12242-0x12250、0x121CB、0x121E2） |
| 起點先載入游標的暫存器，乘積另外算在 `EAX` 再加上去（`IMUL EAX,EAX,0x18`、`MOV EDI,[參數]`、`ADD EDI,EAX`） | 分成兩個敘述：`dst = dst_buf; dst += row * stride * TILE_SIZE;` | 寫成一個運算式（兩個運算元的次序都一樣）：乘積直接算在 `EDI`，再 `ADD EDI,[參數]`，少一條指令 | `fd2_composite_battle_tile_map`（0x121B6-0x121C5） |
| 變數加常數當位移表的索引，加法是獨立的一條（`LEA EAX,[ESI+0x72]`、`MOV EDX,[表]`、`MOV EDI,[EDX+EAX*4+6]`） | 索引先存進區域變數：`idx = frame + 0x72;`，再 `*(uint32 *)(sheet + 6 + idx * 4)` | 寫在索引中（`sheet + 6 + (frame + 0x72) * 4`）：常數併進位移（`MOV EAX,ESI`、`MOV EDI,[EDX+EAX*4+0x1CE]`） | `fd2_animate_warp_portal_open_at`（0x22489-0x22492） |
| 欄的乘積由 `EAX` 算進 `EDX`，「全域指標加常數」算在 `EAX`（`SUB EAX,[欄起點]`、`IMUL EDX,EAX,0x18`、`MOV EAX,[指標]`、`ADD EAX,0x8088`、`LEA EBX`），再算列的乘積 | 欄的乘積寫在最前面、指標轉成 `uint32` 後加常數：`col * TILE_SIZE + ((uint32)ptr + OFFSET) + row * …`（只有 `LEA` 的兩個來源暫存器次序相反） | 指標先加常數再轉成 `uint32`（`(uint32)(ptr + OFFSET)`）：欄全在 `EDX` 算（`IMUL EDX,EDX,0x18`）；指標寫在欄的前面：欄全在 `EAX` 算、指標改放 `EDX`；指令數都相同 | `fd2_animate_warp_portal_open_at`（0x224AF-0x224C6） |
| 後面的引數先推入，中間那個引數才算（`PUSH EDI`、`PUSH 0xC0`，再 `IDIV`、`IMUL EAX,EBX`、`PUSH EAX`） | 算式直接寫在引數中：`f(x, y, r, (y / 5) * n, h, remap)` | 先存進區域變數再傳：`IDIV` 與 `IMUL` 移到 `PUSH EDI` 之前（指令數相同） | `fd2_animate_warp_light_rise`（0x225D7-0x225EE） |
| 乘積算好後先把全域指標載入另一個暫存器再相加（`IMUL EAX,EBX,0x138`、`MOV EDX,[指標]`、`ADD EAX,EDX`），`memmove` 的長度排在位址計算之前推入 | 全域是 byte 指標，直接以指標運算寫在引數中：`buf + row * PITCH` | 把指標轉成 `uint32` 再加：`ADD EAX,[指標]`，少一條；先存進區域指標再傳：長度改在位址算完後才推入 | `fd2_scroll_map_bg_down_by_rows`（0x24D74-0x24D7A、0x24D98-0x24DA9） |
| 位址是「緩衝區起點加常數」再加兩個乘積：第一個乘積先算在存放總和的暫存器（`MOV ESI,EDI`、`SHL ESI,2`、`ADD ESI,EDI`、`SHL ESI,6`），起點加常數算在另一個（`MOV EAX,[參數]`、`ADD EAX,0x91C`），再 `ADD ESI,EAX` | 起點寫在最前面、乘積在後：`src + 常數 + skip * PITCH + row * PITCH`（起點加常數加不加括號、起點是整數或 byte 指標都一樣） | 起點是整數，乘積寫在前面、起點加常數括起來（`skip * PITCH + (src + 常數) + row * PITCH`）：條數相同，兩個暫存器對調；乘積寫在前面而不加括號：起點直接從記憶體相加（`ADD EAX,[參數]`、`ADD EAX,常數`），整個函式的暫存器配置跟著變（列位移參數改放在 `EBP`），共少兩條指令 | `fd2_paint_status_panel_layer_right`（0x1834C-0x1835F、0x18373-0x18384） |
| 算出的欄（`EBX`）加上列的起點後，同一個暫存器接著當迴圈的目的位移，列計數在 `ESI`（`LEA EBX,[EAX+0x4B]`、`ADD EBX,0x2E40`、`ADD EBX,0x140`、`INC ESI`） | 欄與位移是同一個區域變數：`dst_off = x_shift + 0x4B; … dst_off += 0x25 * SCREEN_PITCH;` | 位移另存一個區域變數（`dst_off = dst_x + 0x25 * SCREEN_PITCH;`，`int` 或 `uint32` 都一樣）：指令數相同，但位移改放 `ESI`、列計數改放 `EBX` | `fd2_slide_panel_step_right_main`（0x1AFCA、0x1AFE8、0x1B008-0x1B00E） |
| 欄減 1 換到另一個暫存器再乘（`SUB EDX,[欄起點]`、`LEA EAX,[EDX-1]`、`IMUL EAX,EAX,0x18`），「全域指標加常數」算在 `EDX`，兩者以 `LEA ECX,[EDX+EAX]` 相加，再算列的乘積、`ADD EAX,ECX`、`SUB EAX,0xAB0` | 兩處要一起寫：位址存進區域變數，列的乘積寫在最前面、後面括號中是 `(uint32)(ptr + OFFSET)` 加欄的乘積（`row * … + ((uint32)(ptr + OFFSET) + (x - ox - 1) * TILE_SIZE) - 6 * WORK_AREA_PITCH`）；同一個迴圈中稍早的精靈表是 byte 指標（`sheet + *(int32 *)(sheet + 6 + frame * 4)`） | 指標加常數寫在最前面、精靈表是 byte 指標：欄放在 `EBX`、列放在 `EDX`，加總也在 `EBX`（少兩條）；指標加常數寫在最前面、精靈表是 `uint32`：指令數相同，但欄全在 `EDX` 算（`DEC EDX`、`IMUL EDX,EDX,0x18`），後面兩個迴圈中索引乘元素大小的暫存器也跟著變 | `fd2_animate_party_addition_with_appear_effect`（0x32A6E-0x32AA9） |
| 圖塊的 byte 位移先算列（`SHL`／`ADD`／`SUB` 分解的乘 0x2AC0，結果在 `EAX`）、再算欄（`IMUL EDX,EDX,0x18`、`ADD EAX,EDX`），存進堆疊的區域變數；接著「表起點加上表中的位移」只用三條（`MOV EDX,[全域]`、`MOV EAX,[索引參數]`、`ADD EDX,[EDX+EAX*4+6]`） | 列依序乘兩個常數（`(y - oy) * TILE_SIZE * WORK_AREA_PITCH + (x - ox) * TILE_SIZE`），整數全域先轉成 byte 指標存進區域變數，索引轉成 `int`（`(uint32)sheet + *(const int32 *)(sheet + 6 + (int)idx * 4)`） | 兩個常數以括號先相乘（`* (TILE_SIZE * WORK_AREA_PITCH)`）：先算欄，多一個堆疊槽；查表寫成 `uint32` 位址相加：位移以 `EDX` 累加；載入表項到另一個區域變數：多一條 `MOV EAX,[EDX+EAX*4+6]` | `fd2_blit_24x24_at_window_relative_pos`（0x12747-0x12783） |
| 兩個引數各是「堆疊參數加常數加變數，再加同一個乘積」：來源先算（`MOV EAX,[參數]`、`ADD EAX,0x8C5`、`LEA ECX,[EAX+ESI]`，乘積算在 `EAX` 後 `ADD ECX,EAX`、`PUSH ECX`），目的的起點另算在 `EDX` 再併入乘積（`MOV EDX,[參數]`、`ADD EDX,0x8C0`、`ADD EDX,EBP`、`ADD EAX,EDX`） | 目的位址寫成 byte 指標運算（`PIXEL_ADDR((uint8 *)dst, SCREEN_PITCH, 0, 7) + x + row * SCREEN_PITCH`）；來源是指標或 `uint32`、區域變數是 `int` 或 `uint32`、乘積寫在哪一邊都一樣 | 目的位址是 `uint32` 的加法：來源直接算在 `ECX`（`ADD ECX,ESI`）；乘積又寫在最左邊而不加括號時，目的直接累加在乘積的 `EAX`，少一條指令 | `fd2_paint_status_panel_layer_left`（0x182D7-0x182FE） |
| 函式內先後幾個迴圈的計數都放在 `ESI`，包括本體沒有呼叫、放在 `EAX` 也可以的迴圈（`XOR ESI,ESI`、`INC ESI`、`CMP ESI,8`）；只有 0／1 的區域旗標放在 `EDI`（`MOV EDI,1`、`XOR EDI,EDI`、`TEST EDI,EDI`） | 幾個迴圈共用同一個計數變數（其中一個迴圈的本體有呼叫，整個變數因此放在被呼叫者保存的暫存器）；旗標宣告成 `int` | 有呼叫的那個迴圈另用一個變數：其餘迴圈的計數改放 `EAX`；旗標是 `uint8`：放在堆疊，以 `CMP byte [ESP+0x3C],0` 測試，堆疊框架多 4 byte | `fd2_animate_money_increment`（0x2D427、0x2D458、0x2D46B、0x2D498；旗標 0x2D466、0x2D48C、0x2D490）、`fd2_animate_money_decrement`（0x2D53E、0x2D56F、0x2D582、0x2D5C0；旗標 0x2D57D、0x2D5A3、0x2D5BC） |
| 角色精靈的查表：四個欄位都留在暫存器（`ESI`、`EBP`、`EDI`、`EDX`），列距參數每次從堆疊讀（`IMUL EDX,[ESP+0x1C]`）；`IMUL EDI,EDI,0xC`，索引算在 `EAX` 後 `MOV EDX,[指標]`、`MOV EAX,[EDX+EAX*4]`、`ADD EAX,EDX`；位址的最後一項是 `MOV EDX,[ESP]`、`IMUL EDX,ECX`、`ADD EDX,ESI` | 圖像編號就地乘（`sprite_slot *= 12;`），索引存回 `facing`，位移表以 byte 運算讀（`*(int32 *)(cache + facing * 4) + (uint32)cache`，`(int)sizeof(int32)` 也一樣）；位址的最後一項寫成 `walk_step * walk_phase` | 乘積寫在索引運算式中：列距參數改放在 `EBP`，堆疊框架從 4 變成 0xC，60 條以上不同；索引存進另一個區域變數或 `frame`、面向是 `uint32`、以 `((int32 *)cache)[facing]` 讀，或最後一項寫成 `walk_phase * walk_step`：指令數相近，暫存器配置不同 | `fd2_paint_char_sprite_at_world_with_mode`（0x1DA3D-0x1DA50、0x1DADF-0x1DB27） |
| 從區域 `int16` 陣列的一項減去一個位元組後與常數比較：先在暫存器減，再存回並沿用同一個暫存器（`MOV CX,[ESP+EDX*2]`、`SUB ECX,EBX`、`MOV [ESP+EDX*2],CX`、`MOVSX EAX,CX`），索引在 `EDX`、迴圈上限在 `EAX` | `y[i] = (int16)(y[i] - speed[i]); if (y[i] < N)` | `y[i] -= speed[i];`：直接在記憶體減（`SUB [ESP+EDX*2],BX`）再讀回，少兩條；先存進 `int16` 區域變數再寫回與比較：指令數相同，但索引與上限的暫存器對調 | `fd2_animate_radial_scatter_rising_sprites`（0x21D54-0x21D7F） |
| 位移表項先讀進索引用的暫存器，再加上表起點（`MOV EBX,[指標]`、`MOV EDX,[EBX+EDX*4]`、`ADD EDX,EBX`、`PUSH EDX`） | 以 byte 運算取表項，分成兩個敘述：`addr = *(int32 *)(sheet + idx * (int)sizeof(int32)); addr += (uint32)sheet;` | 寫成一個運算式（表起點在加號哪一邊、存進區域變數或直接當引數都一樣）：`ADD EBX,[EBX+EDX*4]`，少一條；表項以陣列索引取（`((int32 *)sheet)[idx]`）：乘 3 與加總改用別的暫存器 | `fd2_close_cross_menu_with_slide`（0x1775B-0x17764）、`fd2_open_cross_menu_with_slide`（0x17513-0x1751C） |
| 「表起點加上表中的位移」算在 `EDX`，表項以一條指令定址（`MOV EDX,[表參數]`、`MOV EAX,[索引參數]`、`ADD EDX,[EDX+EAX*4+6]`） | 直接加到表的參數本身：`sheet += *(int32 *)(sheet + 6 + idx * 4);`，再傳 `sheet` | 存進另一個區域變數或直接當引數（`sheet + *(int32 *)(…)`；整數、byte 指標、陣列索引、索引轉成 `int` 都一樣）：先把「索引 × 4 + 表」算在 `EAX`（多 `SHL EAX,2`、`ADD EAX,[表參數]` 兩條） | `fd2_blit_indexed_sprite_rle`（0x16891-0x16899） |
| 讀出一個值後沒有 `CMP`／`TEST` 就接條件跳躍，跳躍看的是更早一條指令留下的旗標（`ADD ESP,0xC`、`MOV EAX,0x46C`、`MOVSX EAX,word [EAX]`、`JZ`） | 與沒有指定初值的區域變數比較：`int last_tick; … if ((int)(int16)BIOS_TICK_WORD != last_tick)`；編譯沒有警告 | 變數有初值，或改成相減：多一個堆疊槽與 `CMP`／`SUB EAX,[堆疊]`；與常數 0 比較：多一條 `TEST EAX,EAX`；轉成無號後 `>= 0`：沒有 `JZ`，而且有警告 W354 | `fd2_play_class_promotion_cinematic`（0x2A46A-0x2A475） |
| 兩個值擇一，預設值先載入再依條件覆寫（`MOV EAX,0x2A`、`CMP`／`JNZ`、`MOV EAX,0x1F`） | 先指定預設值，再以 `if` 改寫：`v = A; if (c) { v = B; }` | `v = c ? B : A`：比較之後兩個分支各載入一次，中間多一條 `JMP`（enum 常數不轉成 `int` 時再多一條擴展） | `fd2_render_number_white_when_full`（0x18767-0x18776） |
| 結構陣列的線性搜尋：兩個 byte 欄位都先讀出（`MOVZX EDX,byte [EBX]`、`MOVZX EAX,byte [EBX+1]`）才做第一次比較 | 兩個欄位先存進 `int` 或 `uint32` 區域變數再比較，而且元素指標的遞增寫在迴圈本體最後（`rc++;`），`for` 只遞增索引 | 欄位直接寫在條件中：讀一個比一個（第一個欄位不符時少執行一條）；存進區域變數但 `rc++` 寫在 `for` 的遞增：條數相同，6 條指令不同；以索引取元素：多一條指令 | `fd2_find_char_at_cursor_pos`（0x12C23-0x12C44） |
| 迴圈的測試在頂端，本體最後更新計數、無條件跳回測試（`CMP ESI,[ESP+0x18]`、`JGE 離開`、…、`ADD EDI,0x1C8`、`INC ESI`、`JMP` 回 `CMP`；遞減的迴圈是 `CMP EBX,EDI`、`JL` 離開、…、`DEC EBX`、`JMP` 回 `CMP`） | `while (row < cy) { …; run += PITCH; row++; }`，`row` 的初值寫在算半寬之前；在頂端測試後 `break` 或 `return` 的無窮迴圈相同（遞減的寫成 `for (;;) { if (n < end) { break; } …; n--; }`） | `for (; row < cy; row++)`：測試移到底部，`row` 與位址的暫存器對調；`for (; n >= end; n--)`：先跳到排在本體之後的測試，再以 `JGE` 跳回本體，結束值的運算式寫在條件中也一樣，而且每次重算 | `fd2_render_filled_circle_band_anim`（0x2209B、0x220FB-0x2211A）；遞減的在 `fd2_animate_combat_hit_with_hp_drain`（0x1E93E-0x1E976） |
| 函式入口依參數順序把兩個堆疊參數載入暫存器，迴圈內沿用（`MOV EDI,[ESP+0x1C]`、`MOV EBP,[ESP+0x24]`）；同樣只在迴圈中用一次的另一個參數每次從堆疊推入（`PUSH dword [ESP+0x34]`） | 載入的兩個參數各存進區域變數，依參數順序宣告：`uint32 background = snapshot; uint32 center_y = circle_y;` | 都直接用參數：暫存器給了另一個參數（`EDI` 放圓心欄，快照每次從堆疊推入）；只複製第一個、或兩個的順序相反：兩條載入的次序相反；指令數都相同 | `fd2_animate_warp_light_fade_out`（0x22664、0x22668、0x2269D） |
| 兩個放在堆疊的座標中，先算的欄座標在 `[ESP+4]`、後算的列座標在 `[ESP]`；每格累加的半徑參數在入口載入 `ESI` | 累加直接寫在參數上：`radius += radius_increment;` | 參數先存進區域變數再累加（`uint32 radius = starting_radius;`）：兩個座標的位移對調，指令數相同；兩個座標與 `radius` 的宣告順序、座標是 `int` 或 `uint32` 都不影響 | `fd2_cast_screen_wide_spell_with_fade`（0x2463A、0x24646） |
| 欄位讀進暫存器後先存進堆疊槽，再從那個槽相乘（`MOVZX EAX,word [EBP+0x40]`、`MOV [ESP+8],EAX`、`IMUL EDX,[ESP+8],0x46`），之後同一個槽改存函式的回傳值 | 前後兩個值共用一個區域變數（`hp = unit->hp_current; … hp = f();`） | 兩個值各用一個變數：第一個值只放在暫存器（`IMUL EDX,EDX,0x46`），少一條指令，其他堆疊槽的位置也對調 | `fd2_animate_combat_hit_with_hp_drain`（0x1E8EC-0x1E8FB、0x1E91C） |
| 整個函式的暫存值幾乎都用 `EDX` 而不用 `EAX`（`MOV EDX,[指標]`、`ADD EDX,0x8088`、`PUSH EDX`；`MOVZX EDX,word [EBX+0x40]`、`TEST EDX,EDX`）；最內層迴圈的查表是 `LEA EBX,[EDI+0x44]`、`MOV EDX,[表]`、`ADD EDX,[EDX+EBX*4+6]` | 查表的結果先存進區域變數，位移表項以 `int32` 陣列索引取、寫在加號左邊：`sprite = ((int32 *)(sheet + 6))[id] + sheet;` | 表起點寫在加號左邊，或查表直接當引數：全函式的暫存值改用 `EAX`（110 條左右不同）；表項寫成 `*(int32 *)(sheet + 6 + id * 4)`：第一個迴圈多一條 `SHL EBX,2` | `fd2_play_death_animation_and_mark_dead`（0x1DDB6-0x1DDBF、0x1DE23-0x1DE2C） |
| 迴圈內由索引算出的欄位移留在 `EBP`、列座標存進堆疊（`IDIV EBP`、`MOV EBP,EDX`、…、`MOV [ESP+8],EAX`），列以移位除以 2（`SAR EDX,0x1F`、`SUB EAX,EDX`、`SAR EAX,1`），`runtime_char` 的位址在 `EDI` | 角色位址寫成整數和再轉型（`(runtime_char *)((uint32)arr + idx * sizeof(runtime_char))`），之後以指標讀欄位 | `&arr[idx]`、byte 指標相加：欄位移改存堆疊、列座標留在 `EBP`，列沿用除數再 `IDIV` 一次，少三條；分成 `p = arr; p += idx;` 兩個敘述：差兩條 | `fd2_render_party_roster_grid`（0x2EB37-0x2EB72） |
| 離位址計算很遠的兩個 byte 相等比較：先讀的計數放 `EAX`、後讀的欄位放 `EDX`（`MOVZX EAX,byte [ESP+0x18]`、`MOVZX EDX,byte [EDI]`、`CMP EAX,EDX`） | 函式開頭的角色位址寫成整數和再轉型（同上一列），比較照樣寫 `++idx == sheet->frame_count` | `&arr[idx]`、`arr + idx`、byte 指標相加：兩個暫存器對調；`&arr[idx]` 而比較的兩邊互換：載入相同，`CMP` 的兩個運算元對調 | `fd2_play_figani_animation_loop`（0x2B902-0x2B90A） |
| 迴圈計數乘 32 再加緩衝區起點，算在 `EAX`，計數留在原暫存器（`MOV EAX,ESI`、`SHL EAX,5`、`ADD EAX,EBP`、`PUSH EAX`），即使計數之後不再使用；同一個函式另一個迴圈的全域陣列以索引乘 4 定址（`PUSH [EDX*4+陣列]`） | 起點先轉成 byte 指標再加位移：`(uint32)((uint8 *)workspace + frame_iter * 32)` | 兩個整數相加（起點寫在哪一邊、乘法或移位、有號或無號都一樣）：就地移位計數（`SHL ESI,5`、`ADD ESI,EBP`、`PUSH ESI`），另一個迴圈的陣列多兩條（`MOV EDI,EDX`、`SHL EDI,2`、`PUSH [EDI+陣列]`） | `fd2_animate_bg_scroll_left_transition`（0x29E20、0x29F4C-0x29F53） |
| 位移表的項以「槽的起點、槽內索引」兩步取（`LEA EBX,[EDX+EAX]`、`MOV EAX,[ESP]`、`MOV EBX,[EBX+EAX*4]`、`ADD EBX,EDX`） | 槽的起點以 byte 運算算出後當 `int32` 陣列索引：`((const int32 *)(cache + slot * 0x30))[frame] + (uint32)cache`；`cache` 是 byte 指標時寫成 `*(int32 *)(cache + slot * 0x30 + frame * 4)` 也一樣 | 起點先轉成 `uint32` 再加：表起點改以記憶體運算元加兩次（`ADD EAX,[指標]`、…、`ADD EBX,[指標]`）；整張表一個索引（`((const int32 *)cache)[slot * 12 + frame]`）：23 條不同 | `fd2_render_party_roster_grid`（0x2EB76-0x2EB8F） |
| 呼叫之前保存的兩個座標中，先存的欄在 `ESI`（`MOV ESI,[游標 x]`）、列在堆疊；`ESI` 之後存放同一條路徑上的目標數 | 欄存進之後放目標數的同一個變數（`n_targets = cursor_x; … n_targets = f(…, n_targets, caster_y, …)`） | 欄另用一個變數：欄與列的位置對調（欄在堆疊、列在 `ESI`），指令數相同；宣告順序、`int` 或 `uint32` 都不影響 | `fd2_spell_selection_menu_main`（0x1D2C7-0x1D2D3、0x1D332） |

同一個函式裡看似無關的寫法會一起改變暫存器配置。`fd2_load_map_sprites_to_cache` 有四個迴圈與兩次 `fread`，下列每一項單獨換成另一種寫法，改變的都不只是它自己的那幾條指令，連別的迴圈的暫存器與定址方式也跟著變（例如讀檔案位移表的 `MOV EDX,[EBP+EDX*4]` 變成 `SHL`、`MOV EBX,[EBX+EBP]` 兩條，或回傳值改放 `EAX`）：兩次 `fread` 的目的位址寫成整數運算（`(uint32)ptr + n`）或指標運算（`ptr + n`）；兩個寫快取位移表的迴圈寫成陣列索引（`((int32 *)ptr)[i]`）或位元組運算（`*(int32 *)(ptr + i * 4)`）；位元組運算的步幅寫 `4` 或 `sizeof(int32)`（後者讓整個索引變成無號運算）。與原版最接近的組合是「兩次 `fread` 用整數運算、第一個迴圈用陣列索引、第二個迴圈用位元組運算與字面值 4」，126 條指令中只剩第一個迴圈的 3 條不同：原版把相對位移算在 `EDX`、算完才 `MOV EDX,EAX`（0x110E5-0x110EE），重建版先 `MOV EDX,EAX`、相對位移算在 `EBX`，指令數相同。試過而不能消除這個差別的寫法：區域變數的宣告順序（5 個純量的 120 種排列）與型別（`int`、`int32`、`uint32`）、四個迴圈共用或各用自己的計數變數、相對位移或整個值先存進區域變數、和的運算元順序、索引的型別轉換、`goto` 或三個 `return`、`if`／`else` 或提早返回。

區域變數在堆疊上的先後通常不隨寫法改變（已知的例外是上表把參數存進區域變數再累加的那一列）。四個走步函式（`fd2_walk_step_down`、`_left`、`_up`、`_right`，0x12EAA-0x1345B）各有三個放在堆疊的區域變數（畫格計數、單位的座標、視窗捲動格數），重建版的指令序列與原版逐條相同，只有這三個變數的位移不同：原版依序是畫格計數、座標、捲動格數（`fd2_walk_step_left` 是座標、畫格計數、捲動格數），重建版四個函式都是座標、捲動格數、畫格計數。在 `fd2_walk_step_down` 上實測，下列寫法都不改變重建版的順序：六個區域變數的宣告順序（10 種）、變數名稱（10 組）、`int` 或 `uint32`、宣告時給初值或在區塊中間宣告、`for (int …)`、`while`、連鎖指定、`++` 的幾種寫法、參數的型別；WCC386 與 WPP386 的 9.5、9.5a、9.5b、9.5c 對 `fd2_walk_step_left` 也都是同一個順序。拿掉 `fd2_update_palette_cycle_anim` 的 `modify` 宣告時捲動格數改放 `EBX`，剩下兩個的順序是座標、畫格計數。`fd2_recompute_runtime_char_total_stats` 與 `fd2_recalculate_combat_stats`（0x1145A、0x1B750）也一樣：四個 int 合計（AP、DP、命中、迴避）的指令序列與原版相同，原版的位移是命中 [ESP]、AP [ESP+4]、DP [ESP+8]、迴避 [ESP+0xC]（後者是命中 [ESP]、迴避 [ESP+4]、AP [ESP+8]、DP [ESP+0xC]），重建版是 AP、DP、命中、迴避（後者是 DP、命中、AP、迴避）；四個變數的宣告順序（三種）、連鎖指定、迴圈計數是 `int` 或 `uint32` 都不改變重建版的位移，只有把「從 `base_dx` 指定」與「複製」的兩個合計對調時，兩者的位移跟著對調。因為兩邊的位移不同，後者跳進前者共用結尾的落點也不同：原版在 0x1B838 跳到寫入 `evade` 的 0x114FB，重建版的兩個函式迴避合計同在 [ESP+0xC]，落點早一條、從寫入 `hit` 開始。原版在寫法相同的四個走步函式上有兩種順序，推論它取決於尚未找到的因素；這種差別不影響指令數。

### `ail/dllload.c`：C 編譯器的寫法對應

正式建置中只有 `ail/dllload.c` 由 C 編譯器 WCC386 編譯（見「音效程式庫的 `DLLLOAD.C` 模組」）。上面的對照表不適用於這個檔；同樣的寫法在 WCC386 下的結果：

| 寫法 | WCC386 |
|---|---|
| 位元組與非零常數比較（`x == 5`） | `CMP byte [mem], imm`；明確轉成 `int`（`(int)x == 5`、`x + 0 == 5`、先存進 `int` 區域變數）才是 `MOVZX`／`CMP r32` |
| 位元組的 `x != 0`、`x == 0`、`if (x)`、`if (!x)` | 都是 `CMP byte [mem], 0` |
| 位元組以字面常數、`#define` 或 enum 常數遮罩 | 都是 `TEST byte [mem], imm` |
| enum 常數當作運算式的值 | 當作 `int`；成員超過一個位元組的 enum 的常數在有號的比較、除法與取餘數會變成無號 |
| `for` 迴圈 | 一律底部測試，沒有「遞增排在測試之前」的排列 |
| 同一模組重複使用的字串常數 | 合併成一份 |
| `const` 資料、帶初值的區域陣列的初值 | flat 模型下放進程式碼段 `_TEXT`、模組第一個函式之前 |
| `<math.h>` 的 `sqrt`、`sin`、`cos` | 不定義 `__NO_MATH_OPS` 時呼叫 `IF@D*` |
| 未初始化的全域 | 不照定義的先後排列，順序隨前面的宣告改變（`equivalence/rules.md`） |
| 區塊中間的宣告 | 不接受（`build_test/toolchain_quirks.md`） |

