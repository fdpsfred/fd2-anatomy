# assets/text/endgame_text.md

判斷者：agent
commit：6fbbaa611

## L3-5 2:31268fecf3a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 31 筆是結局，第 32、33 筆是序章第二幕與第一幕 | src src/rsrc/rsrc.c:343-345 fd2_load_chapter_battle_data；ghidra 0x2C435-0x2C437 fd2_play_final_chapter_30_ending；ghidra 0x32326-0x32330, 0x3252E-0x32538 fd2_chapter_01_init；run 以自己的腳本解開三筆並讀完內容 | 保留 |  |
| 序章先播第 33 筆、再播第 32 筆，然後是第 1 筆 | ghidra 0x32326, 0x3252E, 0x327EB fd2_chapter_01_init | 保留 |  |
| 檔案格式、控制碼與載入時機在 `fdtxt.md` | repo resource_info/fdtxt.md | 改成連結 | 原來重述「載入時取 chapter_id + 1」與控制碼的寫法，正本在 fdtxt.md |

## L9-12 4:522f55119b04

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| offset 從該筆開頭算起，span 含 `[END]` | data FDTXT.DAT[31]+0x692-0x699 | 修改 | 原文沒有說明這兩個數字的意義；補上 |
| 方括號是說話者或控制碼，說話者依紀錄寫成人名 | repo rebuild_info/records/dialog_speakers/_index.md；repo tools/decoders/fdtxt_dialog_decoder.py:39-55 | 保留 |  |
| 文字行之後直接接文字或說話者就是 LINE_ADVANCE | src src/dialog/dialog.c:119-291 fd2_display_dialog_scene；run 改寫前統計三筆的 322 個 LINE_ADVANCE：都在文字行之後，接著是文字 244 處、說話者 78 處，沒有例外 | 修改 | 新增；原來每個換行都另寫一行 `[LINE_ADVANCE]` |
| 哈瓦那、賽可邦勒、賽可邦德、密蒂、亞奇梅吉是原版的不同用字 | run 以自己的腳本把第 0 筆的名稱頁與第 31 筆的第 12–43 頁逐頁並列；data FDTXT.DAT[31]+0x74A-0x1862 | 修改 | 原文沒有寫；補上，避免被當成抄錯 |
| 字模對照在 `glyph_table.md` | repo assets/text/glyph_table.md | 改成連結 | 原來重述數字與英文字母的字模編號，正本是對照表 |

## L16-25 9:84101d901dff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0–1 頁由 `fd2_chapter_30_end` 顯示 | ghidra 0x25855-0x25870, 0x25919-0x25921, 0x25960-0x25968 fd2_chapter_30_end；src src/field/chend2.c:1223-1251 fd2_chapter_30_end | 修改 | 原文沒有寫，讓人以為整筆都由最後的過場顯示；補上 |
| 第 2–9 頁由 `fd2_play_game_ending_cinematic` 顯示 | ghidra 0x2BE53-0x2BE87, 0x2BF43-0x2BF47, 0x2C0A7-0x2C0B7 fd2_play_game_ending_cinematic | 修改 | 原文沒有寫；補上 |
| 第 44 頁是道別的旁白，往上捲動，在角色介紹之前 | ghidra 0x2C469-0x2C543 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:769-789 fd2_play_final_chapter_30_ending；run 解開第 31 筆並讀完內容 | 修改 | 原寫「開場/收尾的旁白框」；它只在開場捲動一次，收尾是第 45 頁 |
| 第 10、11 頁是姓名與職業的標籤 | ghidra 0x2C850, 0x2C8A6 fd2_play_final_chapter_30_ending；src src/include/dialog.h:102-108 | 保留 |  |
| 第 12–43 頁的頁碼是 `char_id` + 12 | ghidra 0x2C8EF-0x2C8F2 fd2_play_final_chapter_30_ending；run 以自己的腳本把第 0 筆的名稱頁與第 31 筆的第 12–43 頁逐頁並列，32 頁都對到本人 | 保留 |  |
| 第 45 頁是最後一段 | ghidra 0x2C7CF-0x2C7DF, 0x2C8E7-0x2C8F7 fd2_play_final_chapter_30_ending | 修改 | 原寫「最後一名角色改用第 45 頁」；最後一名角色先顯示自己的那一頁，後半段才換成第 45 頁 |

## L27-29 3:345ce25e7a6b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 27 章沒有天空之鑰時也會進入結局，改用第 27 筆的第 17–23 頁，不顯示第 0–9 頁 | src src/field/chend2.c:926-988 fd2_chapter_27_end；ghidra 0x2545D fd2_chapter_27_end；ghidra 0x2BE44-0x2BE51, 0x2BF1C-0x2BF41, 0x2C080-0x2C0A5 fd2_play_game_ending_cinematic；data FDTXT.DAT[27] | 修改 | 原寫「第 30 章通關後的結局過場」，漏了第 27 章的結局；補上 |
| 從第 44 頁起兩種結局相同 | ghidra 0x2C18F fd2_play_game_ending_cinematic；ghidra 0x2C405-0x2C488 fd2_play_final_chapter_30_ending | 修改 | 原文沒有寫；補上 |
| 從隊伍最後一位往前，最後兩張對調，第 2 位最後 | ghidra 0x2C5D7-0x2C60C fd2_play_final_chapter_30_ending | 修改 | 原文只寫「逐一角色」；補上順序 |
| 第 2 位是悠妮，第 1 位是索爾 | src src/ui_menu/promote.c:793-796,815-821 fd2_run_recruitment_or_branch_screen；src src/util/misc.c:338-374 fd2_pin_required_char_to_party_slot1；src src/util/misc.c:271-302 fd2_reorder_party_by_selection；ghidra 0x327F5-0x32801 fd2_chapter_01_init；src src/field/chtrans.c:599-611 | 修改 | 原文沒有寫；補上，才看得懂第 45 頁的「她」是誰 |
| 悠妮的後續顯示到一半時換成第 45 頁 | ghidra 0x2C7DF, 0x2C8E7-0x2C8F7 fd2_play_final_chapter_30_ending；run 解開第 31 筆並讀完內容，第 21、45 頁相連 | 修改 | 原寫「最後一名角色改用第 45 頁」；她的 440 個 tick 中前 220 個仍顯示第 21 頁 |
| 姓名與職業取自第 0 筆的名稱表 | ghidra 0x2C879-0x2C885, 0x2C8CF-0x2C8DF fd2_play_final_chapter_30_ending；repo assets/text/global_text.md | 改成連結 | 原來寫出兩個名稱表的算式，正本在 global_text.md |

## L31-42 11:01abb14afe06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2–9 頁沒有說話者控制碼 | data FDTXT.DAT[31]+0x4EA-0x691；run 解開第 31 筆，這幾頁只有字模、換行與結束碼 | 修改 | 原文沒有寫；全文中這幾頁看不出是誰說的，補上 |
| 頭像由程式指定，各頁是誰 | ghidra 0x2BE53-0x2BE87, 0x2BF43-0x2BF47, 0x2C0A7-0x2C0B7 fd2_play_game_ending_cinematic；src src/anim/aniend.c:535-600 fd2_play_game_ending_cinematic；repo rebuild_info/records/dialog_speakers/characters.tsv | 修改 | 同上 |
| 第 5 頁是悠妮的聲音，頭像是空白的 | ghidra 0x2BE77-0x2BE7B fd2_play_game_ending_cinematic；src src/include/dialog.h:218；data FDTXT.DAT[31]+0x58E-0x5DB | 修改 | 同上；第 6 頁索爾說「是悠妮的聲音」 |

## L46-542 407:718c67e0986b

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 46 頁的文字、控制碼、offset 與 span 與遊戲檔相同 | compare 結局 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entries.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check assets/text/endgame_text.md`，相同 | 保留 |  |

## L546-548 2:199440794356

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容摘要 | run 解開第 32 筆並讀完內容 | 保留 |  |
| 在 chapter_id 0x1F 的地圖依序顯示第 0–9 頁 | ghidra 0x3252E-0x327AF fd2_chapter_01_init；src src/field/chinit.c:101-147 fd2_chapter_01_init | 保留 |  |
| 顯示的過程 | repo chapters/chapter_01.md | 改成連結 | 原來列出過場編號 0x5A–0x62，正本在 chapter_01.md；而且 0x62 是第 9 頁之後才播，不搭配對話 |
| 第 10 頁不會顯示，見 C036 | ghidra 0x3252E-0x327EB fd2_chapter_01_init；repo cut_content/story.md | 改成連結 | 原寫「第 10 頁接得上第 9 頁，但沒有任何程式會顯示它」；內容與查法的正本是 C036 |

## L552-742 171:cc3eb001dd1a

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 11 頁的文字、控制碼、offset 與 span 與遊戲檔相同 | compare 序章第二幕 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_32.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check assets/text/endgame_text.md`，相同 | 保留 |  |

## L746-748 2:9ba967fb14b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容摘要 | run 解開第 33 筆並讀完內容 | 保留 |  |
| 在 chapter_id 0x20 的地圖依序顯示全部 6 頁 | ghidra 0x32326-0x324FE fd2_chapter_01_init；src src/field/chinit.c:56-99 fd2_chapter_01_init | 保留 |  |
| 顯示的過程 | repo chapters/chapter_01.md | 改成連結 | 原來用「Phase A」「Phase B」描述，那是 chapter_01.md 自己的分段 |

## L752-958 197:d2b4a1511787

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 6 頁的文字、控制碼、offset 與 span 與遊戲檔相同 | compare 序章第一幕 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_33.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check assets/text/endgame_text.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三筆在檔案中的範圍、大小 | repo resource_info/fdtxt.md:60-62；run 以自己的腳本讀索引表，數字相符 | 刪除 | 原在三個小節的開頭；大小與頁數的正本在 fdtxt.md |
| `〈NNNN〉` 是沒有對照時的寫法 | compare 結局；run 全文中沒有這種寫法 | 刪除 | 原在「Notation」；這三筆用不到 |
| 第 1 張地圖是「王座廳」 | infer 對白只說索爾晉見父王，沒有說地點 | 刪除 | 原在第 33 筆的摘要；沒有直接證據 |

## 比對 結局

```toml
kind = "text"
basis = "fd2_play_final_chapter_30_ending 與 fd2_chapter_30_end 以 chapter_id 0x1E 載入 FDTXT 第 chapter_id + 1 筆"
file = "FDTXT.DAT"
entry = 31
heading = "Entry 31：結局"
block = 'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'
pages = "all"
```

## 比對 序章第二幕

```toml
kind = "text"
basis = "fd2_chapter_01_init 以 chapter_id 0x1F 載入 FDTXT 第 chapter_id + 1 筆"
file = "FDTXT.DAT"
entry = 32
heading = "Entry 32：序章第二幕"
block = 'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'
pages = "all"
```

## 比對 序章第一幕

```toml
kind = "text"
basis = "fd2_chapter_01_init 以 chapter_id 0x20 載入 FDTXT 第 chapter_id + 1 筆"
file = "FDTXT.DAT"
entry = 33
heading = "Entry 33：序章第一幕"
block = 'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'
pages = "all"
```
