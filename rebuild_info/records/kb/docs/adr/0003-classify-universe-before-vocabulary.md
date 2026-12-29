# docs/adr/0003-classify-universe-before-vocabulary.md

判斷者：agent
commit：0ebf56284

## L3-3 1:74716008081f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先歸類全集、再設計詞彙、轉錄、最後改寫 | repo .scratch/src-ghidra-refine-run/spec.md:45,91-121；repo rebuild_info/records/_index.md；repo tools/universe/_index.md | 保留 | 決定仍成立，工作照這個順序完成 |
| 全集包含記憶體、堆疊、立即數、`LEA` 位移，封閉事實除外 | repo tools/universe/rules.md；repo GLOSSARY.md | 保留 |  |
| 中性寫法 | repo GLOSSARY.md；repo rebuild_info/records/_index.md | 保留 |  |

## L7-8 2:fb25fc26d440

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 暫定詞彙的成本與風險 | repo .scratch/src-ghidra-refine/issues/10-execution-orchestration.md | 保留 | 當時的取捨 |
| 以堆疊框架大小排除已證實不可行 | repo .scratch/src-ghidra-refine/issues/15-stack-instances-in-universe.md；repo .scratch/src-ghidra-refine/issues/10-execution-orchestration.md:24 | 保留 |  |

## L12-15 4:80f600816577

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀兩遍，成本估計多約 200～300 萬 token | repo .scratch/src-ghidra-refine/issues/10-execution-orchestration.md:131；repo .scratch/src-ghidra-refine/issues/02-runtime-char-enumeration-prototype.md:76-77 | 保留 | 決定當時的估計，不是量測結果。議題檔只有全部歸類的總量估計（600～700 萬），沒有這個差額的算式；歷史不改 |
| 歸類階段只讀 Ghidra，callee 先完成 | repo .scratch/src-ghidra-refine-run/spec.md:91-103 | 保留 |  |
| 改寫階段不重新歸類，詞彙走補充請求 | repo rebuild_info/records/_index.md；repo rebuild_info/src_conventions.md | 保留 |  |
| +0x3C、+0x4E 在詞彙設計時裁決 | src src/include/common.h:689,699；repo .scratch/src-ghidra-refine/issues/17-runtime-char-field-verdict.md | 保留 | 已裁決為 `exp` 與 `evade` |
