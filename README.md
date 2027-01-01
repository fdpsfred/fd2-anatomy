# 炎龍騎士團 2 逆向工程專案

這款遊戲不用多作介紹，是不少玩家(包含我自己)心目中的經典。

一直以來都對這款遊戲背後的運作機制感到好奇，想要了解其背後的原理，

最近 AI 大行其道，剛好想練習如何使用 AI 進行遊戲程式的逆向工程，

炎2看來就是最適合的選擇了。

感謝所有前輩對這款遊戲的研究心得，現在在 AI 的幫助下終於完成了這個目標。

這個專案從炎2遊戲執行檔中的機械指令碼還原出原始的 C 語言程式碼，

並且用當年的開發環境重新編譯出 fd2.exe，在 DOS 環境下直接取代原本的執行檔進行遊玩，100% 復刻原始執行檔的程式行為。

專案的目標是藉由原汁原味地復刻原始遊戲執行檔來分析並且理解遊戲的所有內容和每個面向，

感覺就像是把一台經典老爺車拆開來研究完每個零件以後再無損地組裝回去，享受過程的樂趣。

因此以遊戲體驗來說，這個專案的結果沒有新的東西，因為一樣都是在 DOS 環境 (DOSBox, 86Box 模擬器或是 DOS 實機) 裡面玩原本的遊戲內容。

---

## 如何編譯

[`src/`](src) 底下就是從原始執行檔還原出來的完整 C 原始碼，用當年的開發環境就能重新編譯出跟原版行為一致的 `FD2.EXE`（檔案的位元組不會完全相同）。

### 需要的工具

| 工具 | 說明 |
| --- | --- |
| **Watcom C/C++ 9.5a** | 當年開發炎2用的編譯器，可以在 Internet Archive 上找到。版本必須完全相同才能忠實重建(細節見 [`rebuild_info/crt/fid_match.md`](rebuild_info/crt/fid_match.md))。安裝後把環境變數 `%WATCOM%` 指向安裝目錄，或直接放在 `%USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a`。 |
| **DOSBox-X** | Watcom 9.5a 是 DOS 時代的工具，透過 DOSBox-X 來跑。記得加入系統 `PATH`。 |
| **Python 3.12 以上** | 用來執行建置腳本。建置最後的「組語逐條比對」檢查另外需要套件 `capstone`。 |
| **`fd2_game_files/FD2.LE`** 與開著它的 **Ghidra** | 也只有「組語逐條比對」檢查需要。`FD2.LE` 要從原版 `FD2.EXE` 取出來，Ghidra 要由 Ghidra MCP 提供服務。只想得到 `FD2.EXE` 的話，加上 `--no-gate` 略過這項檢查，就不需要這兩樣與 `capstone`。 |

### 指令

在 repo 根目錄執行建置腳本 [`tools/fd2_build/build_fd2.py`](tools/fd2_build/build_fd2.py)：

```bash
python tools/fd2_build/build_fd2.py             # 完整建置，包含組語逐條比對
python tools/fd2_build/build_fd2.py --no-gate   # 略過組語逐條比對
```

腳本會在 DOSBox-X 裡用 Watcom 編譯 `src/` 下的所有原始碼並連結，產出：

```
workspace/fd2_build/exe/out/FD2.EXE
```

先複製一份遊戲資料夾，再用這個 `FD2.EXE` 取代複本中的同名檔案，就能在 DOSBox-X / 86Box / DOS 實機上照常遊玩(編譯本身不需要遊戲資料檔)。從準備工具到確認結果的完整步驟見 [`rebuild_info/quickstart.md`](rebuild_info/quickstart.md)。

95 版的 fd2.exe 有包入 dos4gw.exe，98版則沒有，分開成兩個檔案放置。

這個專案是以 98 版為對象還原，如果要放到 95 版的遊戲資料夾內執行，而那裡沒有 dos4gw.exe，就必須把它複製過去。

本 repo 不包含原始遊戲檔案。

---

## 各人物屬性數值比較表

把每個角色升級時的屬性成長數值全部解出來，整理成一頁可以互動查看、對照的比較表。頁面分成屬性排名、成長曲線比較與角色明細三個分頁，列出每一級成長最小與最大時的數值，也可以選擇在幾級轉職：

[![角色成長數值表預覽](docs/character-stat-comparison/growth_table_preview.png)](https://fdpsfred.github.io/fd2-anatomy/character-stat-comparison/fd2_growth_tables.html)

👉 **[點我開啟互動版：角色成長數值表](https://fdpsfred.github.io/fd2-anatomy/character-stat-comparison/fd2_growth_tables.html)**

(這頁由 [`tools/growth_table/`](tools/growth_table) 從遊戲資料自動產生。)

---

## 有趣的發現

### 找到沒有被用到的對話資料

遊戲第 1~6 章的戰鬥對白裡，各藏著一頁**永遠不會出現在遊戲中**的孤兒台詞——把程式碼所有會叫出對話的路徑都追過一遍，確定沒有任何地方會顯示這幾頁。

內容還是主角索爾的無厘頭獨白，只有兩句：第 1、2、6 章是「奈野啊捏？」，第 3、4、5 章是「這‥‥這是什麼碗糕！」。

> 詳見 [`cut_content/story.md`](cut_content/story.md#c017-前六章不會出現的索爾台語台詞)；其他沒有用到的內容見 [`cut_content/`](cut_content/_index.md)

### 95 年初版和 98 年合輯版的差異

炎2發行過 1995 初版和 1998 合輯版兩個版本。把兩版的資源檔逐一比對後發現，整套遊戲資料**其實只有三個檔案真的不一樣**：

- **5 個法術改了名字**：`咒殺 → 咒殺術`，另外四個從功能描述式改成比較帥氣的稱呼——`攻擊術 → 魔刃術`、`防禦術 → 魔鎧術`、`速度術 → 風行術`、`施毒術 → 毒擊術`。
- **中文字模圖集重新編號**：這是法術改名的連帶結果。字模依文字第一次出現的先後編號，名稱一改，後面的編號就跟著順延；字模本身沒有增減，卻讓文字檔約兩成的位元組不同，看起來像大改，實際上除了那 5 個名稱，一個字都沒動。
- **主角索爾的英雄職戰鬥動畫換版**：初版腳下有個橢圓台座，合輯版把它拿掉了。
- **哈諾魔戰士的待機圖補上 3 個像素**：初版有 3 個點漏了顏色，合輯版補上。

![索爾英雄職站姿 95 vs 98 版對照](resource_info/img/verdiff_figani_sol_hero_frame_a.png)

*上排為 95 初版(腳下有紅褐色橢圓台座)，下排為 98 合輯版(台座已移除)。*

> 詳見 [`resource_info/version_diff.md`](resource_info/version_diff.md)

### 釐清敵人會升級的bug原因

有些玩家或許遇過一個罕見的怪現象：某個**敵人**在交戰後突然獲得經驗值、升級，所有屬性還暴增到誇張的地步。追進程式碼後弄清楚了原因，是四件事剛好湊在一起：

- **經驗值發錯對象**：遊戲在攻擊結束後，是把經驗發給「被打的一方」。這在「敵人打你、你反擊殺敵所以你得經驗」時剛好正確；但換成**我方 AI 友軍**(某些聯合作戰章節才有的自動作戰友軍)去打敵人時，被打的是敵人，經驗就發到敵人身上了。
- **殘留的經驗沒清乾淨**：一個角色殺敵賺到的經驗，是發給「出手殺敵的這個角色本人」。而發經驗的程序在對象「已滿級」或「已陣亡」時會提早結束、卻忘了把暫存的經驗歸零。於是當一個**滿級**角色攻擊敵人，或打傷敵人後被反擊打倒，這份經驗沒被領走、也沒被清掉，就殘留下來，剛好被友軍下一次攻擊灌進敵人。
- **敵人的經驗值一開始就是 255**：升一級只要 100 點，所以只灌進 1 點也會連升兩級。
- **敵人根本沒有升級數值**：敵人本來就沒被設計成會升級，遊戲裡沒有敵人的成長資料。程式硬要幫敵人算升級加成時，讀到的是一段不相干的垃圾資料，算出來的數值大得離譜——這就是屬性暴增的來源。

四個環節同時湊齊才會觸發，所以非常罕見。

> 詳見 [`program_info/known_bugs.md`](program_info/known_bugs.md#13-友軍攻擊使敵人升級)；原版的其他 bug 也列在同一份文件

---

## 專案結構與知識庫

這個專案同時是一套完整的逆向工程知識庫，所有分析資料依用途分成以下幾個 folder：

### Folder 用途

| Folder | 內容 |
| --- | --- |
| [`src/`](src) | 逆向工程重建的完整 C 原始碼，63 個 `.c` 依 anim / battle / field / gfx / spell / ui_menu / table / save 等子系統目錄組織，用 Watcom 9.5a 可編譯成在 DOS 下執行的 `FD2.EXE`。解析遊戲資訊時以 src/ 為主要依據，Ghidra 反組譯為輔 |
| [`program_info/`](program_info) | 遊戲程式怎麼運作，依系統分成一份份文件：整體架構、戰鬥、法術、尋路、章節與事件、操作與選單、存讀檔、畫面、聲音，以及原版的 bug |
| [`resource_info/`](resource_info) | 對每一個遊戲資源檔案格式的解析。FD2.SAV 存檔、11 個 LLLLLL DAT (FDTXT / FDFIELD / FDSHAP / FDOTHER / DATO / FDMUS / ...)、FDICON.B24、中文字編碼 |
| [`rebuild_info/`](rebuild_info) | 把原版執行檔重建成 `FD2.EXE` 需要的知識：編譯器與程式庫、執行檔結構與連結設定、等價規則、`src/` 的寫法，以及怎麼建置、驗證與找出問題 |
| [`libs/`](libs) | 連結時需要的第三方音效程式庫 Miles AIL v3：從原版執行檔抽出並重建的 [`ailv3.lib`](libs/ailv3/ailv3.lib) 與標頭 |
| [`tests/`](tests) | 差分、計數、playthrough 與單元測試的程式、規格與資料；詳見 [`tests/_index.md`](tests/_index.md) |
| [`chapters/`](chapters) | 30 章每章一檔：劇情概要、加入角色、敵人、寶物、商店、特殊機制、開場與結尾的程式流程、事件與對話全文；各章一覽、跨章的影響與開場、結尾函式的對照表在 [`_index.md`](chapters/_index.md) |
| [`assets/`](assets) | 從程式和資源檔解析出的遊戲內容：角色、敵人與友軍、道具、法術、職業、種族的名稱與數值，專有名詞對照表、資料表、共用與結局文字、字模對照表 |
| [`cut_content/`](cut_content/_index.md) | 刪減與未用：遊戲裡做了卻用不到、留了位置卻沒有內容，以及被原版 bug 擋住的東西，附白話說明的總表 |
| [`tools/`](tools) | 可重複利用的工具：建置、驗證重建版的行為、資源檔解碼、Ghidra 與知識庫的檢查 |
| [`ghidra_snapshot/`](ghidra_snapshot/_index.md) | Ghidra 分析狀態（function、簽章、註解、型別、標籤、defined data、bookmark）的文字快照。Ghidra 專案本身不進版控，改過 Ghidra 的 commit 一律帶重新匯出的快照，快照同時是 Ghidra 內容的備份（[ADR 0004](docs/adr/0004-ghidra-state-as-versioned-text.md)）|

### 額外檔案

- [`open_issues.md`](open_issues.md) — 查過之後仍然無法解決的問題，目前沒有
- [`GLOSSARY.md`](GLOSSARY.md) — 專案領域用詞表（原版執行檔、重建版、行為一致、差分測試等的定義與應避免的同義詞）
- [`docs/`](docs) — GitHub Pages 發佈目錄（非知識庫），放角色成長數值比較頁，由 [`tools/growth_table/`](tools/growth_table) 產生；`docs/agents/` 是 AI agent 的工作設定
- [`docs/adr/`](docs/adr) — 架構決策紀錄（ADR），記錄難以反悔、事後看來會意外的取捨，例如手寫組語函式以內嵌組語對齊原版
- `.scratch/` — 工作的規格與議題，格式見 [`docs/agents/issue-tracker.md`](docs/agents/issue-tracker.md)
- `workspace/` — 暫存區（不進版控），工具的中間檔與輸出都寫在這裡，包括建置出來的 `FD2.EXE`。**其中的東西都是暫時的，隨時可能消失。寫知識庫文件（含 _index.md）時不能假設它們會永久存在；tool script 可以在執行時寫入並讀回自己剛產生的暫存資料，但不能引用其中的程式，也不能假設其中已有任何資料**
- `legacy/` — 凍結的舊資料，只在作者的電腦上，不進版控。內容全部過時，工作時絕對不能閱讀和參考，新文件也不引用

### 從哪裡開始讀

- 想了解遊戲整體架構：[`program_info/overview.md`](program_info/overview.md)
- 想讀重建的遊戲原始碼 / 編譯 FD2.EXE：[`src/`](src)（依子系統分目錄） + [`rebuild_info/quickstart.md`](rebuild_info/quickstart.md)
- 想實作存檔修改：[`resource_info/save_format.md`](resource_info/save_format.md) + [`assets/items.md`](assets/items.md)
- 想看遊戲劇情：[`chapters/_index.md`](chapters/_index.md) 然後依章閱讀
- 想看遊戲裡沒有用到的東西：[`cut_content/_index.md`](cut_content/_index.md) 的總表
- 想寫資源檔解碼器：[`resource_info/overview.md`](resource_info/overview.md) + 對應檔案的 `.md`
- 想理解戰鬥 AI：[`program_info/battle.md`](program_info/battle.md)
- 想知道 FD2 用哪個編譯器和 CRT lib：[`rebuild_info/original_compiler.md`](rebuild_info/original_compiler.md) + [`rebuild_info/crt/fid_match.md`](rebuild_info/crt/fid_match.md)
- 想理解等價規則、呼叫慣例與函式的 pool 分類：[`rebuild_info/equivalence/_index.md`](rebuild_info/equivalence/_index.md)
- 想抽 AIL `.obj` 重建：[`rebuild_info/ail/_index.md`](rebuild_info/ail/_index.md) + [`tools/ail_extract/_index.md`](tools/ail_extract/_index.md)
- 想改寫 src/ 或 Ghidra 的命名、型別、常數與 header：[`rebuild_info/src_conventions.md`](rebuild_info/src_conventions.md)
- 想知道 FD2.LE 怎麼連結出來 / wlink 設定：[`rebuild_info/link/wlink_settings.md`](rebuild_info/link/wlink_settings.md) + [`rebuild_info/link/le_layout.md`](rebuild_info/link/le_layout.md)
- 想知道實跑時發現並修正過哪些重建版的問題：[`rebuild_info/build_test/playtest_bugs.md`](rebuild_info/build_test/playtest_bugs.md)；怎麼放進遊戲環境實跑：[`rebuild_info/build_test/workflow.md`](rebuild_info/build_test/workflow.md)
- 想看每個 folder 的檔案清單：各 folder 內的 `_index.md`
