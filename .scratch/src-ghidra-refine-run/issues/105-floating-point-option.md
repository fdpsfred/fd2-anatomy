# 105: 原版的浮點編譯選項

Status: ready-for-agent
Blocked by: 104

## What to build

原版連結了 387 模擬器（`__init_387_emulator` 等），重建版沒有。小型編譯實驗（9.5a）中 `-fpi` 與 `-fpi87` 的程式碼逐 byte 相同，只有 `-fpi` 會引用 `__init_387_emulator` 並要求 `emu387`，由此推論原版至少有一個含浮點運算的目的檔用 `-fpi` 編譯；沒有逐檔確認，有浮點硬體時的影響也沒有查。`rebuild_info/link/wlink_settings.md` 把「連入 emu387」當成 `-fpi87` 的證據，方向相反。依據見[第 47 張](47-kb-rebuild-tools-tests.md) Comments 的「第 42 張交接」。

這張票先查清楚，再決定要不要改建置選項；與[第 104 張](104-main-takes-arguments.md)分開做，驗證出現差異時才分得清成因。

## Acceptance criteria

- [ ] 列出原版含浮點運算的每一個目的檔（遊戲、AIL、CRT 分開），逐檔寫明能不能判斷它用哪個選項與依據；判斷不出來的照實寫
- [ ] 查明有浮點硬體時，模擬器有沒有連入對遊戲狀態、畫面、記憶體排列的影響，附 asm 或 runtime 證據
- [ ] 結論與建議（改或不改建置選項、代價、要過哪些關卡）寫在 Comments。證據足夠而且改了更接近原版時，直接改並過 `rebuild_info/verification.md` 的關卡、更新 baseline；證據不足以決定時交使用者決定
- [ ] `rebuild_info/link/wlink_settings.md` 與其他推論方向相反的說明已更正；不改建置選項時，記為已知差異

依據：[spec](../spec.md)。

## Comments
