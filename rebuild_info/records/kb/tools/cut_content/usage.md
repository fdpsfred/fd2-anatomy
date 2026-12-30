# tools/cut_content/usage.md

判斷者：agent
commit：f76f56e0c

## L3-3 1:6fda746b76cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 的指令；passed-over 不需要；只讀取 | repo tools/cut_content/clue_list.py:305-312；repo tools/cut_content/program.py:46-54；repo tools/kb_rollcall/facts.py:55-66 | 修改 | 新檔，內容由 _index.md 搬來，以下「原寫」指搬移前的文字。原寫「不改 Ghidra 與知識庫」只適用於 survey.py，而且沒有寫 passed-over 不需要 Ghidra |
| media.py 不需要 Ghidra | repo tools/cut_content/media.py:30-48,65-66,158-164,183-196；run `python tools/cut_content/media.py check`，exit 0 | 保留 | |
| 參數寫錯時結束碼 2 | repo tools/cut_content/survey.py:365-366；repo tools/cut_content/entries.py:165-166；repo tools/cut_content/media.py:242-243；run 四支各給一個不存在的名稱或指令，都是 exit 2 | 修改 | 原來沒有寫 |

## L7-14 6:435e986ea748

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個指令與輸出位置（第 7～12 行） | repo tools/cut_content/survey.py:25,348-370；run survey.py 的 clues、refs 道具、refs（程式不變，只把輸出導到暫存資料夾），都是 exit 0，clues 的結果與進版控的 cut_content_clues.tsv 逐 byte 相同 | 修改 | 補上 totals.tsv 的內容 |
| refs 名稱寫錯時列出可用名稱 | run survey.py refs xx，印出全部名稱，exit 2 | 修改 | 原來沒有寫 |
| 清單的格式與合併 | repo tools/cut_content/survey.py:303-308,340-345 | 保留 | |

## L16-23 8:0db37916fcf5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源固定是同一個字串 | repo tools/cut_content/survey.py:26,336 | 修改 | 補上這個字串的意思 |
| 函式或資料欄 | repo tools/cut_content/survey.py:321-337；repo .scratch/src-ghidra-refine-run/cut_content_clues.tsv | 修改 | 原寫「資料物件（Ghidra 名稱）或遊戲檔」；有些列寫的是種類，例如「FD2.LE 的資料物件」「單位形態（角色、敵兵、友軍）」 |
| 位址、原文、資源種類、狀態欄 | repo tools/cut_content/survey.py:294-300,321-337；repo tools/cut_content/kinds.py:21-22 | 保留 | |

## L25-33 9:7ef28cb6759a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 零引用、內容沒有被使用、兩種空內容、判斷不出來的意思 | repo tools/cut_content/kinds.py:6-12,36-50；repo tools/cut_content/rules_units.py:276-286,308-314 | 保留 | |
| 只被走不到的程式引用，原文寫函式名與指令位址，最多三處 | repo tools/cut_content/kinds.py:36-61；repo tools/cut_content/survey.py:321-333 | 修改 | 原寫「原文裡寫有引用它的函式名與位址，可以和同一函式的程式面線索放在一起」；引用者也可能是資料，程式只寫前三處，放在一起是判斷流程的提示，刪掉 |
| 玩家接觸不到：只有道具與法術兩種情形 | repo tools/cut_content/rules_units.py:67-100 | 修改 | 原寫「只有電腦操作的單位使用，玩家拿不到、學不到，也沒有交給玩家操作的單位帶著」；規則只用在道具與法術，照兩種情形分開寫 |

## L37-45 8:35ea0b54ce34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個指令與輸出 | repo tools/cut_content/clue_list.py:264-289,300-331；run clue_list.py 的 clues、passed-over、batches（程式不變，只把輸出導到暫存資料夾），都是 exit 0 | 修改 | 補上 passed-over 與 batches 的輸出位置，以及 batches 先刪舊工作單 |
| check、entries 有問題就 exit 1，而且 entries 不填 | repo tools/cut_content/clue_list.py:326-331；run clue_list.py check 與 entries，各列出 2 個問題、exit 1，沒有寫檔，在記憶體中換掉一個過期的線索編號後兩者 exit 0，填出的檔與進版控的 cut_content_candidates.tsv 相同 | 修改 | 補上結束碼 |
| 分桶與編號見 clue_rules.md | repo tools/cut_content/clue_rules.md:3-7 | 保留 | |

## L47-54 6:c1dab88c2027

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 線索的七個來源 | repo tools/cut_content/clue_list.py:21-22,57-124 | 修改 | 改成清單並寫出資料夾；設計紀錄只收字面上像線索的，原來沒有寫 |
| 來源的文字一改編號就變，check 同時列出舊編號與新編號 | repo tools/cut_content/clue_list.py:50-54,127-142；run clue_list.py check，改過一則「痕跡候選」後列出舊編號 d080e1e8 沒有這則線索、新編號 966def9a 沒有結論 | 修改 | 原寫「check 會列出要重判的線索」；補上會看到的兩種訊息與處理方法 |

## L56-63 7:c680afddc60e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種檔的欄 | repo tools/cut_content/clue_list.py:36-37,104-108,127-154；repo .scratch/src-ghidra-refine-run/cut_content_judged/01.tsv:1；repo .scratch/src-ghidra-refine-run/cut_content_added_clues.tsv:1；repo .scratch/src-ghidra-refine-run/cut_content_candidates.tsv:1；repo .scratch/src-ghidra-refine-run/cut_content_fdps.tsv:1 | 保留 | |
| 一則線索可以有幾列初判 | repo tools/cut_content/clue_rules.md:17；repo tools/cut_content/clue_list.py:127-142 | 修改 | 原來在這裡只寫「一則線索的初判」；檢查允許同一編號有好幾列 |
| cut_content_fdps.tsv 只當檢查表，沒有工具讀它 | run `grep -rl cut_content_fdps tools`，只有本說明；repo .scratch/src-ghidra-refine-run/cut_content_fdps.tsv | 修改 | 補上沒有工具讀它 |

## L67-79 10:f4a4c0048dc0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的位置與格式 | repo tools/cut_content/entries.py:17,67-83；repo rebuild_info/records/_index.md:399-451 | 保留 | |
| 兩個指令、輸出與結束碼 | repo tools/cut_content/entries.py:158-182；run entries.py 的 dossier C001、dossier、check C001、check（程式不變，只把 dossier 輸出導到暫存資料夾），都是 exit 0，全部 104 條、0 個問題 | 修改 | 補上輸出檔名與結束碼 |
| 編號不接受 C001a；指定編號時只檢查那幾份紀錄 | repo tools/cut_content/entries.py:163-166,176-179；run `python tools/cut_content/entries.py check C999`，exit 2 | 修改 | 原寫「省略編號就是全部，並核對候選清單與 cut_content/」；補上編號的限制 |
| 主題檔標題與分類行的核對 | repo tools/cut_content/entries.py:86-117 | 修改 | 原寫「成立的條目」；結論是「判斷不出來」的條目也要寫在主題檔 |
| 總表與排除清單的核對 | repo tools/cut_content/entries.py:120-133 | 保留 | |

## L83-92 7:2f5c750ad97e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| make 只寫清單上的檔、不刪多出來的檔；--root | repo tools/cut_content/media.py:233-249；run 在 cut_content 的副本以 --root 執行 make：一個檔與全部 66 個檔都 exit 0，產生的檔與進版控的逐 byte 相同，多放的檔仍在 | 修改 | 補上 --root |
| 清單的一列是一個檔與 convert.py 的參數 | repo tools/cut_content/media.py:30-48；repo cut_content/media/_index.md | 保留 | |
| check 核對三者，不一致就 exit 1 | repo tools/cut_content/media.py:183-230,250-253；run `python tools/cut_content/media.py check`，exit 0，在副本刪一個檔、多放一個檔後列出兩者，exit 1 | 保留 | |
| 要由人核對的事項；文字只確認那一頁的字出現在條目或連到的文件 | repo tools/cut_content/media.py:158-175,198-224 | 保留 | |

## L96-103 7:e8841292ca65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四支測試的指令與需不需要 Ghidra；-k | repo tools/cut_content/test_cut_content.py:1-4,21；repo tools/cut_content/test_clue_list.py:1-5,78-83；repo tools/cut_content/test_entries.py:1-5,16；repo tools/cut_content/test_media.py:1-5 | 修改 | 原來分在各節，沒有寫哪幾支需要 Ghidra |
| test_cut_content.py 要求線索清單是最新的 | repo tools/cut_content/test_cut_content.py:249-251 | 修改 | 原來沒有寫；改了規則或 Ghidra 的名稱之後要重新產生清單 |
| 四支測試都能照寫的指令執行 | run `python tools/cut_content/test_cut_content.py`，27 項 OK、exit 0；run `python tools/cut_content/test_clue_list.py`，18 項 OK、exit 0；run `python tools/cut_content/test_entries.py`，14 項 OK、exit 0；run `python tools/cut_content/test_media.py`，24 項 OK、exit 0 | 保留 | |
