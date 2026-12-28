# tools/universe/rules.md

判斷者：agent
commit：7658b2e1a

## L3-3 1:f1abf9eec125

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的內容範圍 | repo tools/universe/EnumerateUniverse.java:108-229；repo tools/universe/universe.py:120-260 | 修改 | 新文件；內容原在 _index.md 的「key」「檢查」兩節 |

## L7-17 9:29b536de25f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則依 p-code 與運算元物件，不比對助記符 | repo tools/universe/EnumerateUniverse.java:108-318 | 保留 | |
| M: 的條件，流程目標除外 | repo tools/universe/EnumerateUniverse.java:122-154,288-294；repo tools/universe/universe.py:120-124 | 修改 | 意思不變；改用淺白的說法 |
| S: 的條件 | repo tools/universe/EnumerateUniverse.java:175-203；repo tools/universe/universe.py:125-126 | 保留 | |
| I: 的條件，包含位址沒有用到暫存器的 LEA | repo tools/universe/EnumerateUniverse.java:159-173；ghidra 0x4DB92 fd2_get_password_answer_entry；run 統計列舉的輸出，`LEA` 有 532 條，其中 17 條的位址沒有用到暫存器，key 都是 `I:` | 修改 | 補上這種 `LEA`；Ghidra 給它的運算元型態是 scalar 而不是 dynamic |
| D: 的條件，本程式中只有 LEA | repo tools/universe/EnumerateUniverse.java:154,175-199；run 統計列舉的輸出，DISP 列 515 筆全部是 LEA | 保留 | |
| 堆疊基底與 EBP 框架函式 | repo tools/universe/EnumerateUniverse.java:155-157,272-286,296-298；run 統計列舉的輸出，42 筆 FRAME 列全部是 MOV EBP,ESP，在 42 個函式 | 修改 | 意思不變，拆開長句 |
| 運算元擁有存取的判定 | repo tools/universe/EnumerateUniverse.java:231-270 | 保留 | |
| INC [ESP] 讀同一位址數次而只有一個讀的 key | ghidra 0x12189 fd2_composite_battle_tile_map；run 統計列舉的輸出，這條指令有 5 筆 LOAD、1 筆 STORE | 保留 | |

## L21-23 3:479c4d20c22b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 隱含的堆疊存取沒有 key | run `python tools/universe/universe.py --out DIR`，報告列出 PUSH、CALL、POP、RET、PUSHAD、POPAD | 修改 | 原來漏了 PUSHAD 與 POPAD；原寫理由是都用指令更新過的 ESP，POP 與 RET 的讀取發生在更新之前，改成不屬於任何運算元 |
| PUSH [ESP] 的讀取屬於運算元，寫入不屬於 | ghidra 0x1036A fd2_load_save_and_init_engine；run 查列舉的輸出，這條指令的 LOAD 屬於運算元 0，STORE 的 owner 是 -1 | 修改 | 新增；說明最容易誤會的情形 |
| 不屬於運算元的非堆疊存取只有字串指令 | run `python tools/universe/universe.py --out DIR`，報告只列出 MOVS、STOS、LODS 各種大小 | 保留 | |
| 隱含常數不在全集 | repo tools/universe/EnumerateUniverse.java:159-173 | 保留 | |

## L27-34 8:1d42b9acda31

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/universe/universe.py:135-148 | 保留 | |
| 檢查 2 | repo tools/universe/universe.py:173-202；run 統計列舉的輸出，型態含 CODE 的運算元在 CALL、JMP、條件跳躍與 LOOP | 修改 | 拆開長句；流程目標原來只列 CALL、JMP、Jcc，漏了 LOOP |
| 檢查 3 | repo tools/universe/universe.py:204-233 | 保留 | |
| 檢查 4 | repo tools/universe/universe.py:204-237 | 保留 | |
| 檢查 5 | repo tools/universe/universe.py:251-259 | 保留 | |
| 檢查 6 | repo tools/universe/universe.py:239-249 | 保留 | |

## L36-36 1:5777529ebf7d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 報告另外列出的內容 | repo tools/universe/universe.py:272-296 | 修改 | 合併原來寫在各項檢查裡的說明，補上筆數與對照 |
