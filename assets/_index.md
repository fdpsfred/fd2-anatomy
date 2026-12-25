# assets/

從遊戲執行檔與資源檔解析出的遊戲內容：角色、單位、道具、法術、職業、種族的名稱與數值，以及遊戲文字。

程式如何使用這些資料見 [`program_info/`](../program_info/_index.md)，資源檔的格式見 [`resource_info/`](../resource_info/_index.md)，
各章的敵人、寶物、商店、事件與對話見 [`chapters/`](../chapters/_index.md)。

## 檔案清單

### 名稱與數值

- [`characters.md`](characters.md)：能加入我方的角色，含加入的時機與條件、基礎值、各形態的成長、升級習得的法術。
- [`enemies.md`](enemies.md)：敵人與友軍單位的種族、職業、移動力，以及每等級的能力與經驗值係數。
- [`items.md`](items.md)：全部道具的數值、使用效果與買價，各類型最強的裝備，以及玩家拿不到的道具。
- [`spells.md`](spells.md)：全部法術的距離、範圍、消耗 MP 與效果。
- [`jobs.md`](jobs.md)：各職業的魔法抗性、暴擊率與復活單價，有哪些角色與單位，轉職物品，以及職業影響的其他事項。
- [`races.md`](races.md)：各種族有哪些角色與單位，以及種族的影響。

### 名稱的寫法

- [`names.md`](names.md)：角色名稱的異寫，也就是名稱表與對白、結局、攻略本寫法的對照。
- [`proper_nouns.md`](proper_nouns.md)：全部專有名詞的中文名與英文識別字對照表。由工具產生，不直接修改，正本與產生方式寫在該檔開頭；命名規則見
  [`GLOSSARY.md`](../GLOSSARY.md)。

### 子資料夾

- [`tables/`](tables/_index.md)：執行檔中主要資料表的位址、欄位、索引方式與讀取的函式。可裝備的道具類型、地形移動花費、轉職路線等數值也以那裡為準。
- [`text/`](text/_index.md)：FDTXT.DAT 中不屬於各章對話的文字全文（名稱表、系統訊息、結局、序章），以及字模編號與文字的對照表。
