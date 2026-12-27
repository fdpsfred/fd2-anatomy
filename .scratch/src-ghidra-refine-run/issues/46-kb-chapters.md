# 46: 知識庫：章節

Status: resolved
Blocked by: 43, 45

## What to build

知識庫翻新第 4 步：逐句核對章節文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。

前置票：[43：刪減與未用：條目調查與驗證](43-cut-content-entries.md)（正本先定案）、[45：對話說話者改成人名](45-dialog-speaker-names.md)

規模：31 份 15,178 行，最大的是 `chapters/chapter_23.md` 916 行，共 292 個對話頁。內容行中 9,326 行是對話全文區塊，由比對工具核對；agent 核對的是每章的敘述與約 56 個位址。一章一個 agent。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

## Acceptance criteria

- [x] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [x] 對話說話者全部是人名

依據：[spec](../spec.md)。
- 第 60 張第三批交接：`rebuild_info/records/data/object3_00062980.md`「## 重大翻案」「## 交出的事項」：第 24 號過場（第 5 章，0x34707）把角色 1 的面向設成 5（0x13727-0x1373F，畫面效果待查證）；第 27 章結束的第 84 號過場最後一個群組不會執行（0x2520F、0x25379）。

## Comments

- 第 36 張交接：逐函式改寫時 agent 發現、屬於知識庫的過時或與 asm 不符的說法列在 [`phase3_kb_followups.tsv`](../phase3_kb_followups.tsv)（`n time unit role text`，由 `python tools/rewrite_run/problems.py kb` 在每次執行結束後接續寫入，說明見 `tools/rewrite_run/problems.md`「problems.py」）。每則所指的文件屬於本票範圍的由本票處理；每則都只是線索，處理前要依 asm 核對。
- 第 45 張交接（說話者怎麼引用）：對話全文的段落除了 `compare <名稱>`，另寫一列說話者的說法，證據寫 `repo rebuild_info/records/dialog_speakers/entry_NN.tsv` 與 `characters.tsv`（沒有 `entry_NN.tsv` 的筆改寫 `entries.tsv`），並以 `python tools/decoders/fdtxt_dialog_decoder.py --check <文件>` 確認文件與紀錄相同。改了紀錄就用同一支程式的 `--update` 改寫文件，不手改全文。比對規則的寫法：章節的 `heading` 是 `對話`、`block` 要容許頁標題後的括號註記；`endgame_text.md` 有 3 個 `Pages` 標題，第 31 筆要寫 `nth = 1`。
- 第 45 張交接（後續事項）：判斷者讀每一章的 src/ 與 asm 時發現的章節文件不符，逐章列在 [`speaker_kb_followups.md`](../speaker_kb_followups.md)。核對該章時逐則處理；每則都只是線索，處理前要依 asm 核對。
- 第 39 張交接：核對 `resource_info/` 與 `assets/` 時發現的不符，列在 [`kb39_followups.tsv`](../kb39_followups.tsv)（`n ticket doc text`），`ticket` 是 46 的由本票處理。每則都是線索，處理前要依 asm 核對。其中商店段每一章都差一章，改正後的段落用 `python tools/kb_overhaul/gen_ch_shops.py --chapter N` 產生；敵人與寶物的名稱用 `gen_ch_section3.py`。對話全文的控制碼名稱與一格兩字的橫線（ASR-07）已在第 39 張重新產生，不必再改。
- 第 42 張交接（都已對 asm 確認）：
  - 名稱：`chapter_27.md`、`chapter_28.md`、`chapter_29.md` 的「光束炮座」是「光束砲座」；`chapter_23.md` 的機甲射手（0x72）與機甲突擊兵（0x70）互換了，第 18 回合的 8 名援軍是機甲突擊兵。
  - `chapter_28.md`：踩格事件 0x41、0x43 把援軍排到目前這一回合（0x359B5-0x359BB、0x35A3E-0x35A44），援軍在同一回合的敵方階段開頭出現，不是「下一回合」。寫入下一回合的是第 27 章的 0x3E。
  - `chapter_09.md`、`chapter_27.md`、`chapter_28.md`、`chapter_29.md`：`turn=0xFF` 不是「永遠不會等於回合數」，第 255 回合會等於，那時遊戲會停住，見 `program_info/known_bugs.md` 第 2 項。
  - `chapters/_index.md`：第 29 章的勝利旗標由擊倒三隻龍的掉落物事件設定，不是踩格事件；第 26 章的結尾對話只看渥德是否加入（0x24F35、0x24FB6），不是五個寶箱選哪一個；開場函式最小的是第 16、19～21 章的 10 bytes，不是第 13 章的 17 bytes；`game_event_flag` 是舊名。
  - 章節特有的原版 bug（援軍不來、援軍疊格、莎拉不加入、說話者頭像不對等）的正本是 `program_info/known_bugs.md`，章節文件寫一句話加連結。各章的勝敗條件與事件函式對照表的正本是 `program_info/field.md`。
  - `chapter_10.md`：萊汀整場由玩家操作（FDFIELD 第 10 章紀錄 41，陣營 2），文件只寫章末加入；他在這一章的成長不會保留，見 `program_info/known_bugs.md`。
  - `chapter_17.md`：沒有招募到的蜜蒂（紀錄 36，出場組 1）的陣營是我方，不是「友軍 NPC」；只依出場資料判斷，未以 runtime 確認。
  - `chapter_17.md` 的「Init handler」段（「載入其肖像」）與 `chapter_29.md` 事件表 0x4A 那一列（「旋轉肖像」）還用舊用詞「肖像」；知識庫其他文件都寫「頭像」，要一致。0x4A 那一列的內容也不對，見 `speaker_kb_followups.md` 的事件 0x4A。
- 第 43 張交接（依據在 `rebuild_info/records/cut_content/` 的同編號紀錄；沒有出場的敵人、沒有顯示的對話、沒有放進地圖的寶物，正本是 `cut_content/`，章節文件寫一行連結）：
  - 25 份章節文件把名單後面不出場的紀錄寫成「race_id 0xFF 保留記錄」：0xFF 是出場組，形態是盜賊等單位（C023、C007、C082）。
  - `chapter_01.md`：敵人配置把三名獸人隊長與四名士兵列為會出場，其實不會（C073）。
  - `chapter_01.md`、`chapter_02.md`：寶物段的光之杖、光之斧、空寶箱與第 12 項「劇情事件觸發點」在地圖上沒有對應的格子，要移除（C096）。
  - `chapter_08.md`：會出場的紀錄是 31 筆，其中騎兵 12 名（C082）。
  - `chapter_15.md`：獸人的藍寶石得不到，文件沒有提到（C076、`program_info/known_bugs.md`）。
  - `chapter_23.md`：有 24 筆紀錄不會出場，不是 70 筆都會（C077）。
  - `chapter_25.md`：打倒敵人得到的金錢只有 10000；15000 在友軍龍人身上，玩家得不到（C079）。
  - `chapter_28.md`：第 1 頁沒有任何地方顯示，第 2 頁由擊倒機甲隊長的事件顯示（C081）。
  - `chapter_29.md`：名單最後兩筆是盜賊（C007）；敵人表的機甲射手與機甲突擊兵互換了名稱。
- 結論：31 份文件都有核對紀錄（`rebuild_info/records/kb/chapters/`），點名全部通過。交接的 367 則逐則核對，處理結果在 [`kb46_handover.tsv`](../kb46_handover.tsv)；其中有幾則線索本身不對，結論欄寫了依據。
- 敵人與寶物段用 `python tools/kb_overhaul/gen_ch_section3.py --chapter N` 產生。
- 核對時補了正本：`program_info/known_bugs.md` 第 55～60 項是新增的，其他項目補了範圍。第 55、57 項有實測紀錄（`rebuild_info/records/runtime/R-20.md`、`R-21.md`）；第 56、58～60 項與第 23 項新增的格子只有 asm 與資料的依據，文中已標明，沒有實測。
- 有些事件函式的名稱字尾不精確，例如 `fd2_chapter_event_handler_42__ch28_dialog_only` 也會放置出場群組，`..._37__ch25_first_time` 可以重複觸發。註解與文件都正確，名稱沒有改。
- 專有名詞的錯誤寫法在章節文件已經沒有。`proper_nouns.md` 對照表剩下的 Dakuse 與祛麻出現在別的文件，由核對那些文件的票處理。
