# assets/names.md

判斷者：agent
commit：86ea927e8

## L3-3 1:fb137720834e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色名用名稱表的寫法，規則見 GLOSSARY.md | repo GLOSSARY.md | 改成連結 | 原來在本檔重述正名的規則與寫作時的四條處理原則；規則的正本是 GLOSSARY.md 的「名稱表正名」 |
| 本檔列出寫法不同的角色 | data FDTXT.DAT[0]；data FDTXT.DAT[31] | 修改 | 原寫「四名角色」，其中達克塞在遊戲中沒有異寫，卻沒有把蜜蒂算進去；改成不寫總數 |

## L5-5 1:1f38d7ded865

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱表是第 0 筆第 1–32 頁，頁碼是 `char_id` + 1 | ghidra 0x181CE-0x181DA fd2_render_full_char_stat_panel；data FDTXT.DAT[0]；src src/include/common.h:413-444 | 修改 | 原寫以 `char.identity + 1` 索引，那是舊的欄位名稱；補上頁碼範圍 |
| 狀態畫面、隊伍名單、結局的角色介紹都從這裡取得名字 | ghidra 0x181CE-0x181DA fd2_render_full_char_stat_panel；src src/gfx/rndmenu.c:459 fd2_render_party_roster_grid；ghidra 0x2C879-0x2C885 fd2_play_final_chapter_30_ending | 修改 | 原寫「權威表」，改成說明在哪些畫面使用；完整的函式清單在 global_text.md |
| 對白與結局的後續文字把名字直接寫在句子裡 | data FDTXT.DAT[13]；data FDTXT.DAT[31]；ghidra 0x2C8EF-0x2C91C fd2_play_final_chapter_30_ending | 修改 | 原寫「遊戲自身的內部不一致，屬 byte-faithful 原文」，改成說明為什麼會不同 |

## L9-9 1:829fdae66ae5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1–30 筆是同號章節的對白，第 31 筆是結局 | src src/rsrc/rsrc.c:351-353 fd2_load_chapter_battle_data；data FDTXT.DAT[31] | 修改 | 原文混用 ch13、epilogue、Page 27 等寫法，統一成筆號與頁碼 |

## L11-18 8:e102a1ba062f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哈瓦特又寫成哈瓦那，在第 13 筆第 1、9 頁與第 31 筆第 13、15 頁 | data FDTXT.DAT[13]；data FDTXT.DAT[31]；run 以腳本解開 FDTXT.DAT 全部 34 筆，去掉換行與空白後搜尋每一種寫法 | 修改 | 原文只寫「ch13 對白、結局」，補上頁碼 |
| 塞可邦勒又寫成賽可邦勒，在第 15 筆第 0 頁與第 31 筆第 24 頁 | data FDTXT.DAT[15]；data FDTXT.DAT[31]；run 同上，全部 34 筆的搜尋結果 | 修改 | 補上頁碼 |
| 塞可邦勒又寫成賽可邦德，在第 16 筆第 0、2 頁、第 17 筆第 7 頁與第 31 筆第 27 頁 | data FDTXT.DAT[16]；data FDTXT.DAT[17]；data FDTXT.DAT[31]；run 同上，全部 34 筆的搜尋結果 | 修改 | 補上頁碼 |
| 蜜蒂又寫成密蒂，出現在失敗條件、第 16、17、23 筆的對白與結局 | data FDTXT.DAT[0]；data FDTXT.DAT[16]；data FDTXT.DAT[17]；data FDTXT.DAT[23]；data FDTXT.DAT[31]；run 同上，全部 34 筆的搜尋結果 | 修改 | 原寫只有失敗條件的頁寫成「密」，也沒有放進對照表；其實對白與結局全部寫成密蒂 |
| 第 628 頁是第 16 章的失敗條件 | ghidra 0x1B578-0x1B5E5 fd2_render_party_status_overview_content；data FDTXT.DAT[0] | 修改 | 原寫「死亡條件頁」，沒有寫哪一章；頁碼是 chapter_id × 2 + 0x256 |
| 達克塞在遊戲中沒有其他寫法 | data FDTXT.DAT[0]；data FDTXT.DAT[20]；data FDTXT.DAT[31]；run 同上，全部 34 筆的搜尋結果 | 保留 | |
| 亞齊梅吉又寫成亞奇梅吉，在第 25 筆第 7 頁、第 26 筆第 8、9、11 頁與第 31 筆第 41 頁 | data FDTXT.DAT[25]；data FDTXT.DAT[26]；data FDTXT.DAT[31]；run 同上，全部 34 筆的搜尋結果 | 修改 | 原文漏了第 25 章的對白 |
| 字模確實是不同的字：塞 0x40／賽 0x387、蜜 0x48／密 0x223、齊 0x58／奇 0x375、特 0x2A／那 0x97 | data FDOTHER.DAT[4]；run 把這些字模畫成圖，逐字看過 | 保留 | |
| 攻略本的寫法 | repo .claude/skills/fd2-knowledge/data/chapters/chapter_01.md；repo .claude/skills/fd2-knowledge/data/chapters/chapter_13.md；repo .claude/skills/fd2-knowledge/data/chapters/chapter_20.md；repo .claude/skills/fd2-knowledge/data/characters_growth.md；repo .claude/skills/fd2-knowledge/data/portraits.md | 修改 | 原文只列哈瓦諾一處，其他角色寫「—」；其實攻略本一律寫賽可邦勒與亞奇梅吉，達克塞有三種寫法 |

## L20-23 4:b368b5697872

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其餘 27 名角色只有名稱表的寫法 | run 以腳本列出全部 34 筆文字中與每個名字只差一兩個字的字串，逐一看過 | 修改 | 原文沒有交代其他角色，補上 |
| 塞可邦勒、亞齊梅吉在失敗條件寫法與名稱表相同；亞齊梅吉、達克塞在結局第 40 頁也相同 | data FDTXT.DAT[0]；data FDTXT.DAT[31]；data FDTXT.DAT[20]；ghidra 0x1B578-0x1B5E5 fd2_render_party_status_overview_content | 修改 | 原文把結局全部歸為異寫；同是結局，第 40 頁寫亞齊梅吉、第 41 頁寫亞奇梅吉 |
| 哈瓦特、蜜蒂的寫法只出現在名稱表 | data FDTXT.DAT[0]；run 全部 34 筆的搜尋結果，兩者都只有名稱表一處 | 修改 | 原文沒有寫，補上 |
| 結局的後續文字頁碼是 `char_id` + 12，可確認是同一人 | ghidra 0x2C8EF-0x2C91C fd2_play_final_chapter_30_ending；src src/anim/aniend.c:902 fd2_play_final_chapter_30_ending；data FDTXT.DAT[31] | 修改 | 原文只說賽可邦德是「同角色結局頁」，補上依據並擴及四名角色 |
| 哈瓦諾、達可塞、達可賽、達克賽在 FDTXT.DAT 中都找不到，只有攻略本這樣寫 | run 全部 34 筆的搜尋結果都是 0 筆；repo .claude/skills/fd2-knowledge/data/chapters/chapter_13.md；repo .claude/skills/fd2-knowledge/data/chapters/chapter_20.md；repo .claude/skills/fd2-knowledge/data/spell_learning.md；repo .claude/skills/fd2-knowledge/data/portraits.md | 修改 | 原寫達克塞的三種寫法是「純 KB 錯字」，其實都出自攻略本 |

## L27-27 1:a084e9a5a1da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話與結局全文照原文抄錄；說話者標記用名稱表的寫法 | repo tools/decoders/fdtxt_dialog_decoder.py；repo rebuild_info/records/dialog_speakers/characters.tsv | 修改 | 原寫「維持 byte-faithful 原文，不得竄改」，改成白話並補上說話者標記 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「須避免的誤用」欄：角色列表誤用對白的寫法、達克塞的三種錯字 | repo GLOSSARY.md | 刪除 | 原在對照表；這是整理文件時的待辦，現在的規則在 GLOSSARY.md |
| 各譯名的使用場合與段落對照見 `chapters/_index.md` | repo chapters/_index.md | 刪除 | 原在文末；那裡只有一段簡短說明，並且反過來指向本檔，沒有這份對照 |
