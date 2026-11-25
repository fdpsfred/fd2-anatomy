# 49: 共用快取的位置、有效判斷與主線建置

Status: ready-for-agent
Blocked by: (none)

## What to build

第 3 階段有些結果要在 repo 外保存、讓所有 worktree 共用：原版那一邊的結果（整局差分與 `emu`／`timing`／`func_io`，由實作票 52、55 使用），以及主線每個 commit 的建置（機器碼比對的「改寫前的建置」，由實作票 50 使用）。這張票建立共用的存取模組，讓各工具用同一套規則找到快取、判斷保存的結果還能不能用。

做法依 [測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md) 與 [測試策略票 04](../../phase3-test-efficiency/issues/04-original-result-cache.md)「保存什麼、怎麼失效」：

- **位置**：預設 `%USERPROFILE%\Documents\fd2-anatomy-cache\`；設了環境變數 `FD2_CACHE` 就用它的值。由 Python 解出絕對路徑後才交給 DOSBox-X，因為 DOSBox-X 不展開 `%USERPROFILE%`。
- **有效判斷**：每份保存的結果都附上它的輸入與工具版本的指紋（各工具要列哪些輸入由實作票 52、55 決定），讀取時重算指紋，不同或缺少就當作沒有，由呼叫的工具重新產生。工具不能假設快取已經存在。
- **主線建置**：以 commit 編號為鍵，保存該 commit 的 `FD2.EXE` 與 `fd2.map`。取用時快取中有就直接用，沒有就從那個 commit 匯出建置的全部輸入自己建置一次再存入：`src/`、`libs/` 與 `tools/fd2_build/`（編譯旗標寫在 `build_fd2.py`，隨 commit 變動）。`build_fd2.py` 的 `SRC` 是模組層級的固定路徑，要改成可以指定來源目錄。同一個 commit 的 `FD2.EXE` 逐 byte 相同；`FD2.MAP` 第 3 行有建立時間，不要求相同。
- **清理**：只保留主線最新的那份，以及還有 worktree 接在上面的那幾份，其他刪除。這裡提供清理的指令，由合併佇列（[第 61 張](61-phase3-dispatch-and-queues.md)）每合併一個單位後呼叫。
- **worktree 找得到遊戲檔**：`fd2_game_files/` 不進版控，git worktree 裡沒有它。`tools/wgd/dosrun.py` 與 `tools/wgd/endturn.py` 以 `REPO/fd2_game_files` 找遊戲檔，在 worktree 裡找不到；只有 `build_test.py` 與 `run_play.py` 會退回主 repo。把「遊戲檔在哪裡」做成同一個模組的函式（worktree 中解到主工作目錄的 `fd2_game_files/`，由 `git worktree list` 取得主工作目錄），所有讀遊戲檔的工具改用它。第 3 階段每個單位都在 worktree 跑整局差分，這一項不做就全部跑不起來。

## Acceptance criteria

- [ ] 各工具用同一個模組解出快取位置；`FD2_CACHE` 有設與沒設兩種情況都有測試
- [ ] 指紋涵蓋呼叫者給的每一項輸入，任何一項改變都使結果失效；有測試逐項改變輸入並確認失效
- [ ] 寫入中途失敗（例如程序被中止）不會留下被當成有效的半份結果
- [ ] 多個 worktree 同時讀寫同一份結果不會互相破壞
- [ ] 取主線建置：快取有時直接取用，沒有時建置並存入；建置出的 `FD2.EXE` 與在該 commit 上直接執行 `build_fd2.py` 的結果逐 byte 相同
- [ ] 清理只留主線最新與仍有 worktree 接著的建置；以 `git worktree list` 判斷哪些 commit 還有 worktree 接著
- [ ] 在一個暫存的 git worktree 中，`rg` 找出的每個讀 `fd2_game_files/` 的工具都找得到遊戲檔；至少實跑一個整局差分案例、一次 `build_test.py`、一個 golden 場景，結果與在主工作目錄跑的相同
- [ ] 工具放在 `tools/<工作名稱>/`，`_index.md` 寫明位置規則、指紋規則與清理規則

依據：[spec](../spec.md)。

## Comments
