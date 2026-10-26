# 城鎮到戰場流程的差分試做

Type: prototype
Status: open
Blocked by: 04

## Question

城鎮選單 → 出口 → 出戰編成 → 章節開場劇情 → 戰場這段流程，能否在原版與重建版之間做差分？重建版這段已能用
`tools/fd2_play/gen_battle_saves.py` 從 `tests/saves/town/` 自動走完，並留下完整按鍵序列
（`tests/saves/battle/chNN.keys.txt`，開場劇情長的章節有近百個 Enter）。原版只能用 autotype 開環送鍵。回答：

- 同一串按鍵以 autotype 餵原版，能否走到同一個戰場第 1 回合狀態？按鍵在原版的對話、淡入淡出、清鍵盤緩衝期間被吃掉或提早送出時怎麼辦（以「整局差分試做」對 autotype 同步的結論為基礎）。
- 檢查點選在哪裡（進戰場時、出戰編成後、城鎮選單內），比對哪些狀態。
- 若開環送鍵無法穩定同步，替代做法（例如原版那側改用「重建版產生的戰場存檔」逐段接續）是否足以涵蓋這段流程用到的函式。

## Comments

- 送鍵方式已由 [整局差分試做](04-whole-game-differential-prototype.md) 定案：原版與重建版都跑未修改的 `FD2.EXE`，吃同一份客體內送鍵 TSR 排程，以邏輯按鍵流送鍵（被讀走才送下一鍵、被清掉就重送），不再用 autotype；題目中「按鍵被吃掉或提早送出」的疑慮在此做法下已不存在，本票改以它為基礎試做。

