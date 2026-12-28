# tests/timing/animate_attack_hit_sequence.md

判斷者：agent
commit：9101ac46b

## L3-3 1:6dec45fef464

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址；直接在畫面上畫命中精靈，`delay(80)` 之後還原 | ghidra 0x1EA61-0x1EAA5 fd2_animate_attack_hit_sequence；src src/anim/anicombt.c:961-1011 fd2_animate_attack_hit_sequence | 保留 | |
| 時序敏感的一般 C 函式 | ghidra 0x1E98C-0x1E99A, 0x1EA28-0x1EA41 fd2_animate_attack_hit_sequence；repo rebuild_info/records/functions/fd2_animate_attack_hit_sequence.md | 保留 | |
| 路徑取決於武器種類選的腳本與命中旗標 | ghidra 0x1E9C5-0x1E9D6, 0x1EAA9-0x1EACC, 0x1EA32, 0x1EADA fd2_animate_attack_hit_sequence | 保留 | |

## L5-5 1:6fb10a6163bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0 號單位在戰場視窗內；攻擊者的武器種類 | run 讀原版第 12 章待命計時快照：0 號在 (15, 44)，視窗原點 (9, 42)、13×8 格，攻擊者 0、2、4、5、11、9、3 的已裝備武器種類依序是 1、3、4、5、6、7、8 | 保留 | |
| 七種是多件武器共用的種類，另有 12 種各只有一件；全部使用同樣六筆腳本 | run 讀原版第 12 章待命計時快照：道具資料表 215 筆的 `type`，9～20 各一件，指標表 0～20 都指向 +0、+13、+26、+39、+56、+73；src src/table/btltab3.c:462-475 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；src src/table/btltab3.c:485-507 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 | 修改 | 原寫七種「正好是遊戲中武器有的全部七種」，不正確：光束劍、狙擊槍、拳頭等 12 件武器各有自己的種類（9～20）。它們用的腳本相同，所以涵蓋的路徑不變 |
| 先命中再沒有命中各一輪 | repo tests/timing/animate_attack_hit_sequence.md | 保留 | |

## L7-15 9:42a65a7a5926

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各種類的腳本位移、步數、有音效的步 | src src/table/btltab3.c:462-475 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；src src/table/btltab3.c:485-507 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；run 讀原版第 12 章待命計時快照：依指標表與腳本池的 bytes 重算，逐列相同 | 修改 | 數值不變，表頭補上步是從 0 起算 |

## L17-17 1:4d4aa9baa2b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命中時第 0 步剪影、第 1 步原色，其餘各步不畫 | ghidra 0x1EA28-0x1EA59, 0x1EADA-0x1EB00 fd2_animate_attack_hit_sequence | 保留 | |
| 沒有命中時改播音效 4，不畫剪影與原色 | ghidra 0x1EA16-0x1EA20, 0x1EAC5-0x1EACC fd2_animate_attack_hit_sequence；run 以 Unicorn 對原版與重建版的第 12 章待命快照執行規格的 14 個驅動呼叫：沒有命中的一輪只有腳本中有音效的步播放 4 號 | 修改 | 補上只有「有音效的步」才改播，原句讀起來像每一步都播 |
| 每條指令與每個條件跳躍的兩個方向都走到 | run 以 Unicorn 對原版與重建版的第 12 章待命快照執行規格的 14 個驅動呼叫：原版 0x1E98C-0x1EB04 沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 原寫「所有分支都走到」，查證成立，寫得更明確 |

## L19-27 8:6c01c4b0f832

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 忙等 | ghidra 0x375B2 delay；ghidra 0x3DCFB-0x3DD02；repo tools/timing/spec.md | 保留 | |
| `malloc` 在 0x15F4C 配置；為什麼換掉、為什麼可以共用緩衝區 | ghidra 0x15F4C, 0x15F7F fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x3D2A5-0x3D2C0；ghidra 0x1EA81-0x1EAA0 fd2_animate_attack_hit_sequence；run 讀原版第 12 章待命計時快照 的 heap：14 個空閒區塊大於命中精靈備份的最大需要量 0x2A3 bytes，不會走到要記憶體的 INT 31h | 修改 | 原寫的理由是「快照的 heap 不夠時 CRT 以 INT 31h 要記憶體」，但這張快照的 heap 夠用；改成 CRT 的搜尋次數隨 heap 狀態而變，與本函式無關 |
| `free` 釋放備份 | ghidra 0x15E94 fd2_cleanup_dialog_sprite_buffer；repo tools/timing/spec.md | 修改 | 補上不執行的理由：替身回傳的測試緩衝區不是 heap 的區塊 |
| `fd2_play_sfx_with_handle`：AIL、快照沒有音效庫、沒有回傳值 | src src/audio/audio.c:181-207 fd2_play_sfx_with_handle；ghidra 0x25AA4-0x25AD5 fd2_play_sfx_with_handle；run 讀原版第 12 章待命計時快照：0x53EF1 是 0，0x53B0F 是 0 | 修改 | 原寫直接「進入 AIL」；這張快照沒有音效驅動，函式在第一個檢查就返回，所以改成有驅動時才進入 |
| `fd2_paint_char_sprite_at_world_with_mode` 有自己的規格，沒有回傳值 | repo tests/timing/paint_char_sprite_at_world_with_mode.md；src src/gfx/rndscene.c:613-687 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x1EA59-0x1EA61 fd2_animate_attack_hit_sequence | 保留 | |

## L29-29 1:e15933231b1e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個查詢函式、配置繪製與還原兩個函式照常執行 | ghidra 0x1E9A7, 0x1E9B4, 0x1E9BD, 0x1E9C9, 0x1EA81, 0x1EAA0 fd2_animate_attack_hit_sequence；run 以 Unicorn 對原版與重建版的第 12 章待命快照執行規格的 14 個驅動呼叫：都有執行到 | 保留 | |
| 精靈表在遊戲啟動時載入 | ghidra 0x25D2E main；data FDOTHER.DAT[6]；run 讀原版第 12 章待命計時快照：指標指向的內容與 FDOTHER.DAT 第 6 筆相同 | 保留 | |
| 0x15F7F 多一條 `JMP` | ghidra 0x15F4C, 0x15F7F fd2_alloc_and_blit_indexed_sprite_chunk；repo tests/timing/shared_epilogue.tsv；run 反組譯重建版快照中的同一個函式：`ADD ESP,0xC` 之後直接是 `MOV EAX,EDI` 與一條 `JMP` | 保留 | |
| 兩邊都以 `JGE` 進入別的函式的結尾，條數相同 | ghidra 0x1EAAD fd2_animate_attack_hit_sequence；ghidra 0x1317D；run 反組譯重建版快照：`JGE` 的目標是本函式入口之前 8 bytes，連結 map 上緊接在前的函式是 `fd2_animate_combat_hit_with_hp_drain`；src src/anim/anicombt.c:872-925 fd2_animate_combat_hit_with_hp_drain | 修改 | 原寫重建版跳到「自己的結尾」，不正確：編譯器把它與前一個函式的相同結尾合併了 |

## L31-34 4:7fd21f544f76

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數與旗標影響什麼 | ghidra 0x1E9A3-0x1E9D3, 0x1E9DA-0x1EA0C, 0x1EA32, 0x1EAC5, 0x1EADA fd2_animate_attack_hit_sequence | 保留 | |
| 單位資料兩邊相同 | run 比較原版與重建版第 12 章待命快照：25 個單位的 0x7D0 bytes 完全相同 | 保留 | |
| 查表函式以參數的值當指紋，用來列出武器種類 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 保留 | |

## L36-64 29:bb92ecfc60bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、旗標與 14 個驅動呼叫 | repo tools/timing/spec.md；src src/battle/battle.c:28-31 data_fd2_battle_last_hit_or_miss_flag；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析，得到 14 個驅動呼叫 | 保留 | 0 是命中、1 是沒有命中；與正文的表相同 |
| 替身、追蹤與 `epilogue` | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv；run 以 Unicorn 對原版與重建版的第 12 章待命快照執行規格的 14 個驅動呼叫：每個替身都被呼叫到 | 保留 | 與正文的兩張表相同 |
