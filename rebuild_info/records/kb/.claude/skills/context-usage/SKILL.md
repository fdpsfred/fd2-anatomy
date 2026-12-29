# .claude/skills/context-usage/SKILL.md

判斷者：agent
commit：0ebf56284

## L1-5 5:de03040b19cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀 session 的 JSONL 紀錄，算出 context 用量 | repo .claude/skills/context-usage/check_usage.py | 保留 |  |
| 允許的指令是 `python` | run 執行正文的指令，用的是 `python` | 修改 | 原來寫 `python3`，和正文實際執行的指令不同 |

## L9-9 1:425cec2d6cf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與環境變數 | run 執行這個 skill，印出 total_context_tokens、max_context 1000000 與 used_percentage；repo .claude/skills/context-usage/check_usage.py:38-44 | 保留 |  |

## L11-15 4:037be34c58f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出包含總量、百分比與三項細目 | repo .claude/skills/context-usage/check_usage.py:56-69 | 保留 |  |

## L17-19 2:c858ad762a17

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 百分比以 `MAX` 為分母 | repo .claude/skills/context-usage/check_usage.py:44,68 | 修改 | 新增；`MAX` 是寫死的，和模型的 context window 沒有連動 |
| 只讀主 session 的最後一則回覆 | repo .claude/skills/context-usage/check_usage.py:27-34；run 在 subagent 中執行，印出的是主 session 的數字 | 修改 | 新增 |
