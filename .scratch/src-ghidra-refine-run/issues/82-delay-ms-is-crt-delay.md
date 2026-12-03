# 82: `fd2_delay_ms` 是 CRT 的 `delay`：移除 src/ 的包裝

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 81 張](81-handwritten-asm-recheck.md)判定原版 `0x375B2` 的 `fd2_delay_ms` 不是遊戲函式，而是 CRT 程式庫的 `delay` 進入點：只有一條 `JMP` 到 `__delay`（`0x3DCCD`），位在 CRT 的 `fwrite`（`0x3744B`）與 `memset`（`0x375C0`）之間（`tools/compiler_id/data/no_probe.tsv`、`rebuild_info/records/functions/fd2_delay_ms.md`）。原版的 184 個呼叫點直接呼叫它。

src/ 現在把它寫成 `src/util/misc.c` 中一個呼叫 `delay(ms)` 的遊戲函式，重建版因此多一層帶堆疊探測的包裝，CRT 的 `delay` 另外連結進來。使用者決定移除包裝：

1. src/ 的每個 `fd2_delay_ms(...)` 呼叫改成直接呼叫 CRT 的 `delay(...)`，刪掉 `misc.c` 的定義與 `util.h` 的原型；確認呼叫點編出的指令與原版相同（`PUSH`、`CALL`、`ADD ESP,4`）。
2. Ghidra 的 `0x375B2` 改名為 `delay`（名稱依 CRT 的命名，不用 `fd2_` 開頭），簽章與 plate 同步；檢查 error bookmark 與呼叫慣例，存檔後重新匯出 `ghidra_snapshot/`。
3. 知識庫同步：`rebuild_info/crt/symbol_inventory.md`、`rebuild_info/crt/` 的對照表、`rebuild_info/records/functions/fd2_delay_ms.md`（函式層級判斷的去留依 `records/_index.md` 的規則）、`tools/compiler_id/data/no_probe.tsv` 與 `rebuild_info/original_compiler.md` 中提到它的地方、以名稱引用它的測試與名單（`tests/wgd/blocks/`、`tests/play/functions/` 等）。
4. `fd2_delay_400ms`（`0x353CC`）是編譯器合併結尾留下的片段，不在本票範圍；它在 src/ 的寫法只需跟著第 1 點改呼叫的對象。

## Acceptance criteria

- [ ] src/ 沒有 `fd2_delay_ms` 的定義與原型，呼叫點直接呼叫 `delay`；重建版的 map 中沒有 `fd2_delay_ms`
- [ ] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新
- [ ] Ghidra、src/、知識庫三邊的名稱一致，快照已重新匯出，沒有 error bookmark
- [ ] 以名稱引用它的名單、紀錄與工具都已同步，各自的點名與測試通過

依據：[第 81 張](81-handwritten-asm-recheck.md) Comments 的使用者決定。與[第 80 張](80-build-with-wpp386.md)沒有先後限制；後做的一張要以另一張完成後的建置為基準。
