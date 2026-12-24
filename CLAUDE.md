這是繁體中文版 DOS 遊戲「炎龍騎士團二代」的逆向工程專案。知識庫的 folder 用途與閱讀起點見 README.md「專案結構與知識庫」段，各 folder 的檔案清單見其 _index.md。

基本原則:

- 重建版必須與原版執行檔行為一致（定義見 `GLOSSARY.md`），不追求 byte-identical。
- 解析遊戲資訊時以 src/ 的程式碼為主要資訊來源，Ghidra 的 assembly 為輔助。
- 每次改動 src/ 後都要 build，並依改動性質通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」列出的關卡；改變了 FD2.EXE 內容的改動，過關後要更新 baseline。
- `legacy/` 的內容全部過時，工作時絕對不能閱讀和參考，新文件也不能引用它。
- `workspace/` 是暫存區，其中的東西都是暫時的，隨時可能消失。寫知識庫文件（含 _index.md）時不能假設它們會永久存在；tool script 可以在執行時寫入並讀回自己剛產生的暫存資料，但不能引用其中的程式，也不能假設其中已有任何資料。

要遵守的工作步驟:

- 在開始規劃或執行每個 plan 之前，先確認下述的可用工具都能使用；DOSBox-X 或 Watcom 不能用就立刻停下來等我檢查
- 工作過程中產生的 deferred / backlog 項目都要有明確去處：當下工作流程內解決，或寫成工作流程中排定的議題（`.scratch/<feature>/issues/`）；真的無法處理才問我，我確認無法解決才寫進 open_issues.md。工作結束時，每個項目都必須已解決或已寫進上述其中一處。
- Scripts 規範:
  -- 新增的 scripts 必須放在 tools/{工作名稱} subfolder 下面
  -- Scripts 的 pipeline intermediate / output 一律寫到 workspace/{工作名稱} 下面
- 新增/修改知識庫的寫作規範:
  -- 在工作過程中得到的確定結論都要整合進知識庫內並且確定內容沒有重複
  -- 只寫「最後的結論」；改完重讀一遍，刪掉「在某個時間解出、以前原本是甚麼、phase」這類流水帳
  -- 任何文件和 scripts 的更新都要反映到相對應的 _index.md 內
  -- `_index.md` 只寫檔案用途與指引，不寫測試內容與內部步驟；細節寫在同資料夾的其他文件

命名規範:

- src/ 與 Ghidra 的識別字用英文；遊戲專有名詞依 `GLOSSARY.md` 的規則與 `assets/proper_nouns.md` 對照表命名。
- 遊戲 function 一律 `fd2_` 開頭，C 進入點 `main` 是唯一例外。
- 遊戲 global data 一律 `data_fd2_` 開頭，戰鬥核心表用 `data_fd2_battle_`；Ghidra 與 src/ 同名。vendor / CRT / AIL 不適用。
- 其他識別字、struct、enum、常數、全域型別與 header 的寫法依 `rebuild_info/src_conventions.md`。

可用的工具:

- Ghidra: 透過 Ghidra MCP 存取，`get_current_program_info` 應回報已載入 FD2.LE。呼叫 timeout 代表 Ghidra 卡死，自動重啟: 找出命令列含 `ghidra` 的那個 javaw.exe 並結束它（不要結束其他 javaw）→ 帶著環境變數 `GHIDRA_MAXMEM=1G` 啟動 `%USERPROFILE%\Documents\ghidra_12.1.2_PUBLIC\ghidraRun.bat`（heap 上限 1 GB；使用者環境變數已設同值，但設定前就開著的 shell 不會繼承，所以啟動時要明確帶上）→ 等 127.0.0.1:8089 可連線 → `open_program('/FD2.LE')`。重啟失敗才停下來等我。
- DOSBox-X 要使用 silent mode 執行 (-silent command-line option)，以達成全自動化開發
- Watcom C/C++ 9.5a 的執行檔路徑: %USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a\BIN(可用 %WATCOM% 環境變數覆寫)，要在 DOSBox-X 裡面執行
- Python package: 需要而本機沒有的可以自己用 pip 安裝，不必先問

Ghidra 操作規範:

- 呼叫不熟的 Ghidra MCP function 前先讀 `ghidra-usage` skill（例如 `emulate_function` 參數格式錯會讓 Ghidra 卡死）
- 如果有對 FD2.LE 進行修改，例如新建 function、重新 decompile，在修改結束後要:
  -- 檢查有沒有產生 error bookmark，若有就要全部修復
  -- 對照 `rebuild_info/equivalence/watcom_abi.md` 檢查發生變更的 function 的 calling convention，若有錯誤就要全部修復
- Ghidra 搜尋 error bookmark 的指令是 list_bookmarks(category="Bad Instruction")
- Error bookmark 在問題修正後不會自己消失，要手動移除
- 如果有對 FD2.LE 修改過，在工作完成後要儲存變更，存檔後用 `tools/ghidra_snapshot/` 重新匯出 `ghidra_snapshot/` 的文字快照，快照的 diff 與造成它的改動放在同一個 commit（做法見 `tools/ghidra_snapshot/_index.md`）

## Agent skills

### Issue tracker

議題以本地 Markdown 檔存放在 `.scratch/<feature>/`。See `docs/agents/issue-tracker.md`.

### Triage labels

使用預設的五個 triage 角色標籤（needs-triage / needs-info / ready-for-agent / ready-for-human / wontfix）。See `docs/agents/triage-labels.md`.

### Domain docs

Single-context：根目錄一份 `GLOSSARY.md` 加上 `docs/adr/`。See `docs/agents/domain.md`.
