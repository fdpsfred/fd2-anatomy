# tools/data_evidence/fields.md

判斷者：agent
commit：093b98526

## L3-3 1:fad73a6a2f5d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出檔與欄名在 _index.md，這份說明欄位意義 | repo tools/data_evidence/_index.md:26-85 | 修改 | 新檔。內容由 _index.md 的「存取的來源」「檢查」「事實檔」各節搬來，因為索引只寫用途與指引；以下「原寫」指搬移前的文字 |

## L7-17 10:178c3a96d0e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| direct 的來源與 key | repo tools/data_evidence/data_evidence.py:266-285 | 保留 |  |
| register 的條件；addr 是靜態位址，索引與常數位移在 form | repo tools/data_evidence/data_evidence.py:287-303；ghidra 0x12169；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，0x12169 的 MOVZX EAX,[EAX+0x51A97] 列在 00051a97，form 帶 G 項 | 修改 | 條件不變，補上 addr 不是實際存取的位址 |
| lea 的條件；目前沒有這種 LEA | repo tools/data_evidence/data_evidence.py:289-300；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，326 筆 DISP 的形式都沒有 A 項，lea 0 列 | 修改 | 補上目前沒有 |
| imm 的條件 | repo tools/data_evidence/data_evidence.py:305-313；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，371 筆 fact_fixup 立即數都是 imm 列 | 保留 |  |
| ref 是遊戲函式以外的指令的非流程引用 | repo tools/data_evidence/data_evidence.py:315-323；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，2945 列，其中 571 筆沒有 fixup 支持 | 修改 | 補上不論有沒有 fixup 支持都列 |
| ref-unsupported | repo tools/data_evidence/data_evidence.py:315-323；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，331 列 | 保留 |  |
| ptr 是資料中的 fixup，from 是 fixup 的位置 | repo tools/data_evidence/data_evidence.py:325-329；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，164 列 | 保留 |  |

## L19-21 3:3db59c989e92

commit：8544f2d5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| ref 只列目標在預設空間而且不是指令起點的；引用種類 | repo tools/data_evidence/data_evidence.py:317-324；repo tools/data_evidence/DataFacts.java:128-133；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，dir 有 READ、WRITE、READ_WRITE、DATA、PARAM | 修改 | 原來沒寫目標不是指令起點，也沒列引用種類 |
| 目標可以在 BIOS 資料區 | run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，58 列目標是 0x41A、0x41C、0x46C，位置都是 unmapped | 修改 | 新增；看到不在區塊內的位址時需要知道原因 |
| AIL_internal_set_USE16_ISR_inner 寫入指令中段 | ghidra 0x3EC9A, 0x3ECA2, 0x3ECAB, 0x3EAAD；run 唯讀 Ghidra 腳本查 0x3EAAF，在 0x3EAAD 的 MOV AX,0x9999 中段 | 修改 | 新增；說明為什麼 items.tsv 有指令中段的位址 |
| 沒有靜態位址項的形式不在 register 列 | repo tools/data_evidence/data_evidence.py:288-298；repo tools/evidence/evidence.py:129-146；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，LOAD／STORE 2985 筆中 558 筆 TOP、302 筆有 A 項 | 修改 | 新增；避免把沒有 register 列當成沒有經指標的存取 |

## L23-23 1:c7acde893e7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一條指令的一次讀取可能有好幾列 R，要以 key 去重複 | ghidra 0x1AD6C；run 唯讀 Ghidra 腳本印出 0x1AD6C 的 p-code，INT_CARRY、INT_SCARRY、INT_ADD 各讀 0x51A0C 一次；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，direct 5129 列只有 4230 個 key | 修改 | 原寫「一筆存取一列，讀改寫指令有讀、寫兩列」，會讓人以為列數就是存取次數；INC 有五列 R、一列 W |

## L27-31 5:826a28679e82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| item、ioff 與空白的情形 | repo tools/data_evidence/data_evidence.py:258-264；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47` 後以事實檔另外重算，每列都相同 | 保留 |  |
| undefined 單元不是已定義資料，tools/evidence/ 的寫法 | repo tools/data_evidence/DataFacts.java:92；repo tools/data_evidence/data_evidence.py:273-278 | 保留 |  |
| size 只有 direct 與 register 才有 | repo tools/data_evidence/data_evidence.py:285,300,303,313,323,329；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，其他來源的 size 全部空白 | 修改 | 原寫「只有讀寫才有」；引用種類是 READ、WRITE 的列也沒有大小 |
| items.tsv 的兩段；標籤在指令上的不列 | repo tools/data_evidence/data_evidence.py:344-373 | 修改 | 原寫「有標籤的每個位址」都列；程式略過指令上的標籤 |
| labels 的寫法、計數欄、funcs | repo tools/data_evidence/data_evidence.py:353-365 | 修改 | 補上位移是十進位（ioff 是十六進位），計數改寫成「列數」 |

## L35-35 1:ece6f1cfd1c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| .image 是原始檔案映像，在 overlay 空間 | ghidra 0x10034；run 從 Ghidra 讀 .image 全部 346650 bytes 與 fd2_game_files/FD2.LE 比較，完全相同 | 保留 |  |
| 指向 .image 的引用從指令中段的 fixup 出發，不列入存取 | repo tools/data_evidence/data_evidence.py:317-319,331-335；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，6240 筆的來源都是指令中段的 fixup 位置 | 保留 |  |

## L39-46 8:df0051a4e3db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置欄的五種值 | repo tools/data_evidence/DataFacts.java:184-193 | 修改 | 原來 to_where、twhere 的值沒有明說，合成一條 |
| items.tsv 的 name、func | repo tools/data_evidence/DataFacts.java:92-97 | 保留 |  |
| labels.tsv 的 fixup；動態名稱不列 | repo tools/data_evidence/DataFacts.java:102-112,195-200 | 修改 | 補上動態名稱不列 |
| refs.tsv 的 from_unit、from_site、fixup、to_symbol、to_dynamic；規則與 tools/coverage/ 相同 | repo tools/data_evidence/DataFacts.java:121-141,202-214；repo tools/coverage/CoverageFacts.java:226-237 | 修改 | 說法不變，連結改到寫有這項規則的一節 |
| fixups.tsv 的欄 | repo tools/data_evidence/DataFacts.java:147-164；run 以 tools/coverage/test_coverage.py 的 parse_le 解 fd2_game_files/FD2.LE，fixup 的位置與值和 fixups.tsv 完全相同 | 保留 |  |

## L50-55 6:849560ae0fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/data_evidence/data_evidence.py:248 | 保留 |  |
| 檢查 2；不檢查 code、insn、undef 的區別與 twhere | repo tools/data_evidence/data_evidence.py:207-235 | 修改 | 補上沒有檢查的部分：程式只看位址在不在項目與區塊內，這三種值用同一個條件；fixup 只核對 site 的位置 |
| 檢查 3 | repo tools/data_evidence/data_evidence.py:266-283 | 修改 | 標籤原寫成兩邊一致；程式只要求 DataFacts.java 的標籤 tools/evidence/ 都有（後者還會列函式名稱） |
| 檢查 4 | repo tools/data_evidence/data_evidence.py:331-335 | 保留 |  |
