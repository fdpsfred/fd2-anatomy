# 未解問題

目前沒有未解的問題。

這裡只列查過之後仍然無法解決、而且使用者已經確認的問題，每一筆寫明現況、為什麼解不開，以及要解開還需要什麼。還可以處理的工作不寫在這裡，
寫成 `.scratch/<feature>/issues/` 的議題，做法見 [`issue-tracker.md`](docs/agents/issue-tracker.md)。

不算未解問題、但容易被當成問題的兩件事：

- **整局差分沒有走到的函式**：有些遊戲函式沒有任何整局差分案例走到，例如各章的結尾函式與結局。它們以靜態 review 驗證，屬於計算類、手寫組語或時序敏感的
  函式另有函式級的測試，原版執行不到的除外。使用者已接受這個範圍，不另外補案例。名單是
  [`static_only.tsv`](rebuild_info/records/review/static_only.tsv)，各種驗證手段的分工見 [`verification.md`](rebuild_info/verification.md)。
- **原版遊戲自己的 bug**：重建版必須與原版行為一致，所以照樣保留，見 [`known_bugs.md`](program_info/known_bugs.md)。
