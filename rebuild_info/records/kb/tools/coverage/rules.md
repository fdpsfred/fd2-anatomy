# tools/coverage/rules.md

判斷者：agent
commit：7658b2e1a

## L3-3 1:7d2324a474a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍 | repo tools/coverage/CoverageFacts.java；repo tools/coverage/coverage.py | 修改 | 新文件；內容從 _index.md 搬來 |

## L7-11 5:96f34e43c6e9

commit：38af413bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式是 `fd2_` 開頭的函式與 `main`，與 tools/universe/ 相同 | repo tools/coverage/coverage.py:60-61；repo tools/universe/EnumerateUniverse.java:82 | 保留 | |
| 程式碼物件由 .image 區塊中的 LE object table 的 0x0004 旗標決定 | repo tools/coverage/CoverageFacts.java:92-93,287-318；run Ghidra script 列出記憶體區塊，有 overlay 區塊 .image；run 以 Python 獨立解析 FD2.LE，三個 object 的旗標是 0x2045、0x2043、0x2043 | 保留 | |
| fixup 全是 type 7，否則拋例外；目標是該位址存的 dword | repo tools/coverage/CoverageFacts.java:194-203,246-260；run Ghidra script 統計 relocation 表，7944 筆都是 type 7 | 保留 | |
| 跨 page 的 fixup 記兩筆，只算一個 | repo tools/coverage/CoverageFacts.java:194-203；run Ghidra script 統計 relocation 表，7944 筆、7940 個位址，重複的 4 個位址都跨 page | 保留 | |
| 參考有 fixup 支持的條件 | repo tools/coverage/CoverageFacts.java:226-237 | 保留 | |
| 流程分成跳躍、呼叫與落入 | repo tools/coverage/CoverageFacts.java:165-191 | 修改 | 新增；後面各節用到這個詞 |
| 種類依 Ghidra 的流程型態，設成 `CALL_RETURN` 的 `JMP` 算呼叫 | repo tools/coverage/CoverageFacts.java:171-172；run Ghidra script 讀 0x10060 與 0x215F6：指令本身的型態是 UNCONDITIONAL_JUMP，override 是 CALL_RETURN，`getFlowType()` 是 CALL_TERMINATOR、`isCall()` 為 true；run `python tools/coverage/coverage.py --out DIR`，flows.tsv 中這類 `JMP` 的 kind 是 CALL | 修改 | 新增；只看指令會以為 `JMP` 都算跳躍 |

## L15-25 10:70eccee158f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七項都是封閉事實，失敗代表可能有遊戲程式碼不在函式內 | repo tools/coverage/coverage.py:13-24 | 保留 | |
| 第 1 項：有可執行 object，而且各自恰好是一個 Ghidra 區塊 | repo tools/coverage/coverage.py:142-151 | 保留 | |
| 第 2 項：程式碼物件以外沒有指令，函式本體都在其中 | repo tools/coverage/coverage.py:153-158 | 保留 | |
| 第 3 項：遊戲函式本體只有指令 | repo tools/coverage/coverage.py:160-165；repo tools/coverage/CoverageFacts.java:150-156 | 保留 | |
| 第 4 項：跳出與進入遊戲函式的流程都落在函式內的指令起點 | repo tools/coverage/coverage.py:167-177；repo tools/coverage/CoverageFacts.java:168-192 | 修改 | 原寫「從別處進入」；這一項只看來源在函式內的流程，來源不在函式內的由第 6 項檢查 |
| 第 5 項：遊戲函式的計算跳躍都有已知目標 | repo tools/coverage/coverage.py:170-174 | 保留 | |
| 第 6 項：不指向程式碼物件中、函式以外的指令或未定義 byte；從函式以外進入遊戲函式時要落在指令起點 | repo tools/coverage/coverage.py:57,179-190；repo tools/coverage/CoverageFacts.java:209-260 | 修改 | 補上「程式碼物件中」：事實檔只收目標在程式碼物件內的參考與 fixup，指向資料的不檢查。後半意思不變；原寫「只能進入遊戲函式的指令起點」，會讀成不准進入非遊戲函式 |
| 第 7 項：指向遊戲函式內的 fixup 都指向指令起點 | repo tools/coverage/coverage.py:191-194 | 保留 | |

## L29-38 9:a0cf3965e005

commit：38af413bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭是計數，結尾是流程與 fixup 的分類計數和檢查結果 | repo tools/coverage/coverage.py:203-219,293-316；run `python tools/coverage/coverage.py --out DIR`，報告的順序相同 | 修改 | 補上開頭的函式、指令與 code unit 計數 |
| 不屬於任何函式的每一段範圍與指向它的流程、參考、fixup | repo tools/coverage/coverage.py:221-239 | 保留 | |
| 非遊戲函式本體內的資料與未定義 byte，依函式計數 | repo tools/coverage/coverage.py:241-248 | 修改 | 補上只列計數 |
| 沒有已知目標的計算呼叫；指向程式碼物件中、函式以外的指令或未定義 byte 的 fixup | repo tools/coverage/coverage.py:250-261；repo tools/coverage/CoverageFacts.java:246-260 | 修改 | 補上「程式碼物件中」；fixups.tsv 只收這種目標 |
| 指向遊戲函式中段的非流程參考 | repo tools/coverage/coverage.py:263-268 | 保留 | |
| 遊戲函式中指向程式碼物件、沒有 fixup 支持的參考 | repo tools/coverage/coverage.py:270-277 | 修改 | 補上「指向程式碼物件」；refs.tsv 只收這種參考 |
| 遊戲函式進入非遊戲程式碼的流程，呼叫入口除外；指向遊戲函式中段的 fixup | repo tools/coverage/coverage.py:279-291 | 修改 | 原寫「跳進」；落入也包含在內 |
| 0x10060 與 0x215F6 的 `JMP` 進入 `exit`，算呼叫，不會列出 | ghidra 0x10060 fd2_load_save_and_init_engine；ghidra 0x215F6 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x36DE4 exit；repo tools/coverage/coverage.py:279-285；run `python tools/coverage/coverage.py --out DIR`，兩筆在 flows.tsv 是 CALL、目標是 exit 的入口，報告的這一節是空的，遊戲函式以 `JMP` 進入非遊戲程式碼的只有這兩筆 | 修改 | 新增；不說明的話，會以為報告證明了沒有這種 `JMP` |
