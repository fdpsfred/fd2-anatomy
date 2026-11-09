# 整局差分的檢查點能不能比對畫面

Type: prototype
Status: open
Blocked by: (none)

## Question

整局差分目前只比對遊戲狀態，畫面只有 golden 在檢查，而 golden 比對的是上一次凍結的 replay 建置，不是原版（見 [自我回歸測試在第 3 階段的地位](07-self-regression-role.md)）。`tools/wgd/snapshot.py` 已經讀得出快照中的 mode 13h 畫面。實際試跑後回答：

- 整局差分的檢查點上，原版自己在同一檢查點的多張快照之間，framebuffer 與調色盤是否穩定；不穩定的部分來自什麼（調色盤循環、頭像眨眼、打字機效果等依真實時間推進的動畫）。
- 原版與重建版在同一檢查點的畫面是否相同；不同的地方是時間相位造成的，還是行為不同。
- 如果可以比對，判準怎麼定（比哪些快照、是否只比 framebuffer 不比調色盤、要不要遮掉某些區域），以及加進整局差分要多花多少時間。
- 據此，golden 的畫面比對能不能由整局差分取代；取代後 golden 只剩 `combat_attack` 的傷害公式 oracle，要不要退場。

試做放 scratchpad 或 `workspace/phase3-test-efficiency/`，不進主線。

## Comments
