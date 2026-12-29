# docs/agents/domain.md

判斷者：agent
commit：0ebf56284

## L3-3 1:059d8b9380d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 說明 skill 怎麼使用本 repo 的領域文件 | ext mattpocock-skills 1.3.1 的 skills/engineering/setup-matt-pocock-skills/domain.md | 保留 |  |

## L7-10 3:33d11d4b27ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單一 context：一份詞彙表、一組決定 | repo CLAUDE.md；repo GLOSSARY.md；run 搜尋 repo 根目錄，沒有 `GLOSSARY-MAP.md` | 修改 | 原來是範本，同時說明單一與多 context 兩種結構、檔案不存在時怎麼辦；本 repo 兩者都有，只留適用的 |
| 動手前讀相關的 ADR，連同加註 | repo docs/adr/0002-enum-names-fixed-width-storage.md；repo docs/adr/0004-ghidra-state-as-versioned-text.md | 修改 | 補上加註會限定內文 |

## L12-12 1:82948f2ae132

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工作規則在 CLAUDE.md，資料夾對照在 README.md | repo CLAUDE.md；repo README.md | 修改 | 新增 |

## L16-18 2:ae59b2e8a1ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用 GLOSSARY 的用詞，避開列為 `_Avoid_` 的寫法；缺詞時交給 `/domain-modeling` | repo GLOSSARY.md；ext mattpocock-skills 1.3.1 的 skills/engineering/domain-modeling/SKILL.md | 保留 |  |

## L22-24 2:320c3727d74c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與 ADR 衝突時明說 | repo docs/adr/0002-enum-names-fixed-width-storage.md | 修改 | 範例原用不存在的 ADR-0007，改成本 repo 的 ADR-0002 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多 context 的資料夾結構與範例 ADR 檔名 | repo CLAUDE.md | 刪除 | 原在「File structure」；本 repo 是單一 context，範例檔名也不存在 |
