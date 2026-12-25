# program_info/

遊戲程式怎麼運作，依系統分成一份份文件。檔名大多與 `src/` 底下的資料夾相同，「程式」欄列出每份文件說明的原始碼。

資源檔的格式見 [`resource_info/`](../resource_info/_index.md)，名稱與數值見 [`assets/`](../assets/_index.md)，
各章特有的事件、對話與開場、結尾流程見 [`chapters/`](../chapters/_index.md)。

## 從這裡開始

| 文件 | 程式 | 用途 |
|---|---|---|
| [`overview.md`](overview.md) | `src/life/main.c` | 整體架構：記憶體配置、啟動、主流程，以及單位資料 `runtime_char` 的全部欄位 |
| [`known_bugs.md`](known_bugs.md) | 跨系統 | 原版的 bug：每一項的現象、成因與迴避方法。bug 的完整說明以這份為準 |

## 戰鬥與章節

| 文件 | 程式 | 用途 |
|---|---|---|
| [`battle.md`](battle.md) | `src/battle/` | 戰鬥的規則：亂數、出場數值、回合、傷害公式、電腦的判斷、掉落物、經驗值與升級 |
| [`spell.md`](spell.md) | `src/spell/` | 法術：分派、選單與選目標、演出（含劍技與召喚）、效果與經驗值；道具的使用效果也在這裡 |
| [`pathfind.md`](pathfind.md) | `src/util/pathfnd.c` | 移動範圍與尋路的規則、各函式選用哪一列移動花費、搜尋深度的上限 |
| [`field.md`](field.md) | `src/field/` | 章節的流程、各章的勝敗條件、回合與踩格等事件的觸發方式、事件函式對照表、過場走位腳本 |

## 操作與選單

| 文件 | 程式 | 用途 |
|---|---|---|
| [`input.md`](input.md) | `src/input/` | 等待與讀取按鍵的函式、掃描碼、選擇目標格、以 BIOS tick 計時 |
| [`ui_menu.md`](ui_menu.md) | `src/ui_menu/` 的 `menu.c`、`cursor.c`、`menufld.c`、`menucfg.c`，與 `status.c` 的一部分 | 戰場上的操作：各按鍵、游標與捲動、移動與行動選單、道具選單、寶箱、指令選單與設定、戰術俯瞰圖 |
| [`town_menu.md`](town_menu.md) | `src/ui_menu/` 的 `chintro.c`、`shop.c`、`promote.c`、`status.c`，與 `src/field/chtrans.c` 的一部分 | 章節之間的畫面：城鎮、商店、酒店、教會、轉職、復活、出戰編成，以及戰場也會用到的角色狀態畫面與背包 |
| [`save.md`](save.md) | `src/save/` | 存讀檔：標題選單、戰場存檔、slot 存檔，以及章節結束時寫回隊伍名單 |

## 畫面與聲音

| 文件 | 程式 | 用途 |
|---|---|---|
| [`gfx.md`](gfx.md) | `src/gfx/` | 繪圖的緩衝區與基本函式、戰場畫面的合成、調色盤 |
| [`anim.md`](anim.md) | `src/anim/` | 動畫：戰鬥特寫、法術、召喚、轉職、陣亡與結局的演出，地圖上的法術動畫，面板滑動 |
| [`dialog.md`](dialog.md) | `src/dialog/` | 文字的顯示、對話框的外框與開關、等待按鍵、是／否確認框 |
| [`audio.md`](audio.md) | `src/audio/`、`src/table/audtab.c` | 背景音樂與音效的播放、音效庫的載入，以及隨遊戲附的驅動程式清單 |
| [`ail.md`](ail.md) | `src/ail/` | 音效程式庫隨附的支援模組 `DLLLOAD.C`：記憶體鎖定、LX 模組載入器、整檔讀寫，以及誰在使用它們 |

## 資料與工具

| 文件 | 程式 | 用途 |
|---|---|---|
| [`rsrc.md`](rsrc.md) | `src/rsrc/` | 資源檔的共用載入函式、進入戰場時的載入、戰場背景、地圖小圖快取 |
| [`table.md`](table.md) | `src/table/` | 資料表的索引：哪張表在哪個檔案與位址、由哪個函式取用 |
| [`util.md`](util.md) | `src/util/` 的 `misc.c`、`noop.c` | 雜項工具：隊伍名單的查詢與重排、出戰編成的必帶角色、固定延遲 |

`src/crt/` 是以 C 重寫的幾個 Watcom 執行期程式庫函式，不屬於遊戲系統，見 [`rebuild_info/crt/`](../rebuild_info/crt/_index.md)。
`src/` 各模組與 Ghidra 名稱的對照見 [`src_map.md`](../rebuild_info/src_map.md)。
