# tools/rollcall/checks.md

判斷者：agent
commit：ba4f583b5

## L3-3 1:bb045f4276de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍 | repo tools/rollcall/rollcall.py:14-50 | 修改 | 內容從 `_index.md` 搬來，索引只留用途與指引 |

## L7-18 12:c5b02444ac0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/rollcall/rollcall.py:185-197,526-557 | 保留 | |
| 檢查 2 | repo tools/rollcall/rollcall.py:217-236 | 修改 | 原寫「每個 key 的封閉事實都能判定」，實際只有直接位址 key 可能失敗；改成只說直接位址 |
| 檢查 3 | repo tools/rollcall/rollcall.py:82-86,309-359,644-698 | 保留 | |
| 檢查 4 | repo tools/rollcall/rollcall.py:91-94,243-306,696-710 | 修改 | 原寫「C 語言的關鍵字與 `offsetof` 除外」，實際只放行型別關鍵字、`sizeof` 與 `offsetof` |
| 檢查 5 | repo tools/rollcall/rollcall.py:97,712-745 | 保留 | |
| 檢查 6 | repo tools/rollcall/rollcall.py:747-751 | 保留 | |
| 檢查 7 | repo tools/rollcall/rollcall.py:87-88,369-424 | 修改 | 意思不變，寫出三個是／否節的名稱 |
| 檢查 8 | repo tools/rollcall/rollcall.py:760-778 | 保留 | |
| 檢查 9 | repo tools/rollcall/rollcall.py:427-495 | 修改 | 補上判斷者不能是 `script` |
| 檢查 10 | repo tools/rollcall/rollcall.py:786-797 | 保留 | |

## L22-27 5:81ec82db3853

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 封閉事實即時算出，只出現在工具的輸出，不寫進紀錄 | repo tools/rollcall/rollcall.py:217-237,873-878；repo tools/evidence/evidence.py:183 | 修改 | 原寫「只出現在點名的輸出」，但 `tools/evidence/` 的 `imm.tsv` 也有 `fact` 欄 |
| 立即數的四種封閉事實取自 imm.tsv 的 fact 欄，條件見 fields.md | repo tools/evidence/fields.md | 改成連結 | 原來指向 `tools/evidence/_index.md`；條件已移到同資料夾的 fields.md |
| 直接位址封閉事實只看 via 是 direct 的 M: key | repo tools/rollcall/rollcall.py:225-236 | 保留 | |

## L29-35 5:654a44fd1049

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個條件逐筆存取判定 | repo tools/rollcall/rollcall.py:102-103,205-214 | 保留 | 改成條列 |
| 動態符號也算標籤與其他符號 | repo tools/rollcall/rollcall.py:210-212 | 保留 | |
| 判定不一致時檢查 2 失敗 | repo tools/rollcall/rollcall.py:229-234 | 保留 | |

## L39-45 5:78b14a1d7a42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重疊的 key 可以保留紀錄，target 要以反引號寫出對象 | repo tools/rollcall/rollcall.py:616-618,672-681 | 保留 | |
| 對象的三個來源 | repo tools/rollcall/rollcall.py:600-613 | 保留 | 改成條列 |
| 立即數的封閉事實仍不能寫進紀錄 | repo tools/rollcall/rollcall.py:672-683 | 保留 | |
| 報告列出重疊數與寫出對象的筆數 | repo tools/rollcall/rollcall.py:834-836 | 保留 | |
| 資料點名固定使用這個規則 | repo tools/data_rollcall/data_rollcall.py:532 | 保留 | |

## L49-51 2:aea4257ba5d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整筆是一段反引號內的 src/ 寫法 | repo tools/rollcall/rollcall.py:104-105,704-710；run 以 WHOLE_WRITING 比對八種不合格與三種合格的寫法，結果與文件相同 | 修改 | 意思不變；原來的標題與內文寫成「轉錄之後」的階段，去掉 |
| 報告列出受檢查與符合的筆數 | repo tools/rollcall/rollcall.py:837-839 | 保留 | |
| transcribed 參數可以給一組 key | repo tools/rollcall/rollcall.py:621-632,704；repo tools/data_design/transcribe.py:228 | 保留 | |

## L55-63 6:7e2890a63290

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出把堆疊位址寫進 ESP 以外一般暫存器的指令，只看 raw p-code | repo tools/rollcall/RollcallFacts.java:22-31,46-47,150-176；run 讀 stack_copies.tsv，有 `MOV EAX,ESP`（0x116E6） | 保留 | |
| 讀出的值與永遠是 0 的結果不算 | repo tools/rollcall/RollcallFacts.java:154-171；run 遊戲函式中有 36 條 `XOR EBP,EBP`，一條也沒有列出 | 保留 | |
| 堆疊位址含 ESP 與 EBP 的部分暫存器 | repo tools/rollcall/RollcallFacts.java:132-136,160-172；run 讀 stack_copies.tsv，有 `MOV CX,BP`（0x4E878） | 修改 | 原文只說 ESP 含部分暫存器，EBP 也一樣 |
| EBP 框架函式的定義與 tools/universe/ 相同，MOV EBP,ESP 也列出 | repo tools/rollcall/RollcallFacts.java:138-148；repo tools/universe/EnumerateUniverse.java:14-19,84-91；run 讀 stack_copies.tsv，有 `MOV EBP,ESP`（0x36C7E） | 修改 | 原文把 `MOV EBP,ESP` 列出的原因說成框架的定義；實際是因為它把 ESP 寫進 EBP |
| 有些繪圖函式建立框架後把 BP 換成別的值，之後的運算也列出 | ghidra 0x4E63E, 0x4E775, 0x4E78C fd2_rle_blit_sprite；run 讀 stack_copies.tsv，0x4E78C `SUB BP,CX` 等列出 | 修改 | 原寫「少數手寫風格的 blit 函式」，沒有例子也沒有依據；改成舉出可查證的函式與位址 |
| 引用的定義，範圍不算 | repo tools/rollcall/rollcall.py:760-778 | 修改 | 意思不變；原來舉一個範圍的位址當例子，改成一般說法 |

## L67-69 2:fba7bacbfcf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用尾段的定義與清單內容 | repo tools/rollcall/rollcall.py:565-597；run 讀 shared_tails.tsv，0x10B46（在 `fd2_noop_stub_b43`）與 0x1317D（在 `fd2_walk_step_left`）都在清單 | 保留 | |
| only_closed_facts 的意義，為 no 時可以用 --group 併成一個單位 | repo tools/rollcall/rollcall.py:490-493,592-596；repo tools/worklist/worklist.py:680 | 修改 | 原寫「編排者併組」是當時的分工，改成一般說法。原寫為 yes 時「不需要任何判斷者紀錄」，但靜態 review 仍要涵蓋這些指令；改成沒有需要逐筆歸類的 key |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這個定義算出的範圍就是使用者同意的封閉事實清單 | repo GLOSSARY.md | 刪除 | 是決定的經過；「清單是封閉的，擴充要經使用者同意」已寫在 GLOSSARY.md |
| 目前沒有判定不一致的 key | run `python tools/rollcall/rollcall.py --overlap --transcribed --complete classify,functions --complete review --out workspace/kb47_rollcall/a`，failures 0 | 刪除 | 是會漂移的現況，有的話點名會失敗 |
