# fd2_apply_heal_spell_to_target

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c8ed-0001c8f7 | src/battle/battle.c:140-142 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測；`PUSH EBX` 保存 EBX，本體沒有使用 EBX（痕跡候選）。區域變數 `spell` 只活在 EAX，不配置堆疊槽 |
| 0001c8f8-0001c901 | src/battle/battle.c:144 | 行為相同 | `PUSH dword ptr [ESP+0xc]`：PUSH EBX 後 ESP 為入口 −4，[ESP+0xc] 即第 2 個堆疊參數 `spell_id`（入口 +8），以 32 位元原樣推入；`CALL 0x4E516` 呼叫 fd2_get_spell_effect_entry（cdecl 堆疊參數，src/ 原型 `int spell_id`，`uint32` 轉 `int` 不改位元），`ADD ESP,0x4` 由呼叫者清除；回傳的表格該筆位址在 EAX，即 src/ 的 `spell` |
| 0001c904-0001c90c | src/battle/battle.c:145-148 | 行為相同 | `MOVSX EAX,word ptr [EAX]` 以有號 16 位元讀 `spell_effect` +0x00（`damage`）並有號擴展成 32 位元；src/ 以 `*(const int16 *)&spell->damage` 讀出、隱含轉成 `int base_heal`，同為有號擴展（欄位宣告是 `uint16`，這一處依原版保留有號讀取，見 `rebuild_info/records/data/spell_effect.md`）。`PUSH EAX` 推第 2 個參數 `base_heal`；PUSH EAX 後 ESP 為入口 −8，`PUSH dword ptr [ESP+0xc]` 推第 1 個堆疊參數 `target_idx`（入口 +4）作為第 1 個參數；`CALL 0x1C916` 呼叫 fd2_apply_hp_heal_and_award_xp，參數順序與 cdecl 由右而左推入相符 |
| 0001c911-0001c915 | src/battle/battle.c:147-149 | 行為相同 | `ADD ESP,0x8` 清除兩個參數，`POP EBX` 還原，`RET`；三條都不改 EAX，所以回傳值就是 fd2_apply_hp_heal_and_award_xp 的回傳值（未經 hp_max 截斷的治療量），src/ 的 `return fd2_apply_hp_heal_and_award_xp(...)` 相同。沒有全域寫入、I/O 或亂數抽取，副作用全在兩個 callee 內 |
