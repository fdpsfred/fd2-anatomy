# 自我回歸測試的涵蓋對應

Type: task
Status: resolved
Blocked by: (none)

## Question

`run_all.py` 的每個 golden 場景與 `build_test.py` 的每個單元測試檔，各自涵蓋哪些遊戲函式？依改動的函式只跑相關的場景與測試檔時，平均要跑多少、省多少時間？

要回答的事：
- 用現有的 `-ep` 涵蓋率版跑一次每個 golden 場景，得到每個場景進入過的函式；單元測試依 `tests/where.py` 的檔案對應與測試實際呼叫的函式，得到每個測試檔測到的函式。
- 單獨跑一個場景、單獨編譯並跑一個測試檔的耗時；`build_test.py` 與 `run_all.py` 目前能不能只跑子集，不能的話要改什麼。
- 單元測試中，期望值來自重建版自己、沒有原版依據的比例，供決定這些測試在第 3 階段的地位。

## Comments

- 來自 [基本區塊層級的涵蓋：用既有工具能不能量](03-block-level-coverage.md)：整局差分有了區塊涵蓋率版（正式建置＋一個連結進去的 .obj，不加 `-ep`），它在函式層級的結果與 `-ep` 名單逐案例相同。golden 場景用的是另一支建置（replay harness），要用同樣的做法，就得從那支建置自己的 EXE 與 map 求區塊起點；要用 `-ep` 還是區塊涵蓋，由這張票依實際需要決定。

## Answer

量測環境：2026-11-08，主線 f5e4a905（src/ 未改動），8 核，各項依序單獨執行、沒有其他負載。逐場景的函式清單在量測當時的 scratchpad，不進 repo；重跑方法是 `build_replay.py --cov` 後逐一 `run_play.py --scenario <名稱>`，再用 `tools/src_ghidra_refine/proto_cov_map.py <run 目錄>` 對回函式名稱。

### golden 場景各自涵蓋的函式

用 `build_replay.py --cov`（`-ep` 涵蓋率版）逐一跑 5 個有 golden 的場景。涵蓋率版的每個擷取都與 golden 相同（`compare.py` 全過），所以涵蓋率版走的路徑就是正式 replay 建置走的路徑。遊戲函式共 633 個（replay 建置的 map，扣除 5 個 harness 函式）。

| 場景 | 進入的遊戲函式 | 只有這個場景進入 | 單獨執行（秒） |
| --- | --- | --- | --- |
| `boot` | 24 | 0 | 3.6 |
| `ch01_intro` | 99 | 17 | 7.2 |
| `continue_load` | 75 | 0 | 7.5 |
| `combat_move` | 78 | 0 | 7.9 |
| `combat_attack` | 148 | 51 | 7.8 |
| 聯集 | 166 | | 34.0 |

- 每個函式被幾個場景進入：0 個 467、1 個 68、2 個 22、3 個 16、4 個 36、5 個 24。
- **166 個全部已在整局差分的涵蓋名單內**：比對對象是 `tests/wgd/coverage/` 目前的 56 份名單的聯集（357 個函式），那份名單還缺 CH02～CH30 的 87 個戰場案例，補齊後只會更大。golden 場景在「哪些函式被執行過」這件事上沒有整局差分以外的貢獻。
- **golden 多出來的檢查是畫面**：整局差分只比對遊戲狀態（純量、runtime_char、roster、事件旗標、地圖事件表與地圖格），不比對畫面；golden 比對每個擷取點的 framebuffer（`--fb-tol` 預設 0，逐 byte 相同）與 `STnn` 狀態。另外 `combat_attack` 帶 `expect.py` 的傷害公式 oracle。golden 本身是重建版自己凍結的結果，比對的是「跟上一次的重建版相同」。
- **用 `-ep` 名單即可，不需要區塊涵蓋**：golden 場景只用來挑「這次要跑哪幾個場景」，函式層級的名單就夠；「改變的區塊有沒有被執行到」由整局差分的區塊涵蓋率版回答，而 golden 進入的函式整局差分都有涵蓋。replay 建置要做區塊涵蓋，得另外從 FD2RP 的 EXE 與 map 求區塊起點，沒有對應的收益。

### 單元測試各自涵蓋的函式

`build_test.py` 的 3 個測試檔共 29 個測試，直接呼叫 16 個遊戲函式。這 16 個函式在 src/ 中都不再呼叫其他遊戲函式（`fd2_save_compute_checksum`、`fd2_save_crypt_buffer` 呼叫的是 `#pragma aux` 內嵌組語，不是獨立函式），也都沒有被 `tests/testglob.c` 的同名 stub 蓋掉。

| 測試檔 | 受測函式 | 讀到的表 |
| --- | --- | --- |
| `battle/btlrng.c`（2 個測試） | `fd2_advance_rng_state` | `data_fd2_shared_rng_seed` |
| `save/savecsum.c`（9 個） | `fd2_save_compute_checksum`、`fd2_save_crypt_buffer` | 無 |
| `table/table.c`（18 個） | 13 個表存取函式（`fd2_get_item_effect_entry` 等） | 各自的一張表 |

- 16 個函式中 13 個已在整局差分名單內。`fd2_get_spell_learning_entry`（呼叫者 `fd2_process_xp_and_level_up_for_char`）與 `fd2_get_attack_anim_pattern_for_weapon`（呼叫者 `fd2_animate_attack_hit_sequence`）在原版有呼叫者，只是不在目前缺 87 個戰場案例的名單裡；`fd2_get_orphan_packed3_table_entry` 在原版沒有任何呼叫者，整局差分永遠執行不到，單元測試是它唯一的執行期檢查。
- **單元測試測的不是正式 EXE 的機器碼**：`tests/dosbox.conf` 的編譯旗標是 `-bt=dos4g -3s -ms -s -zp4`，正式建置（`build_fd2.py`）是 `-bt=dos4g -fp5 -fpi87 -3s -ms -zp4`：測試多了 `-s`（不產生堆疊檢查），少了 `-fp5 -fpi87`。所以 TEST.EXE 裡的函式與 FD2.EXE 不一定逐 byte 相同，也因此 `build_test.py` 不能直接重用正式建置的 .obj。

### 期望值的來源

29 個測試逐一對照原版 FD2.LE 的組語（Ghidra `disassemble_function`）：

| 來源 | 個數 | 測試 |
| --- | --- | --- |
| 寫出的數值，與原版組語一致 | 17 | 校驗和 5 個（原版 `ECX = len-4`，`LODSB`／`ADD EBX`／`LOOP` 逐 byte 加總）；加密 3 個（照原版 `DX=0xA5`、`ADD DX,0x9014`、`ROL DX,3`、`XOR AL,DL` 重算，金鑰串流 `CC 00 A1 AC`）；表存取 9 個（章節簡介 `(ch-1)*0x1F`、升階 `(x-0x20)*2`、學習魔法 `*0xC`、職業可裝備 `*7`、移動消耗 `*0x14`、orphan 表 `*3`，各與原版的乘數和偏移一致） |
| 與實作同一寫法，必然成立 | 9 | `&table[i]` 寫法 7 個（道具效果、魔法效果各 2、敵人、角色基礎、角色成長）：期望值與 src/ 的實作是同一個運算式，表的筆長改錯也照樣通過；指標表寫入後讀回 2 個（攻擊動畫、劇情腳本） |
| 只檢查性質 | 3 | 亂數 2 個（從 0 出發不為 0、連續兩次不同、同種子相同）；加密的「做兩次還原」1 個。原版都滿足（亂數照原版組語從 0 出發為 `0x80A4`、`0x85C0`），但不釘住任何數值 |

沒有原版依據的共 12／29（41%），其中 9 個（31%）不論實作怎麼改都會通過。沒有任何一個期望值與原版組語衝突。另外兩點：
- `test_checksum_u32_wrap` 的名稱與註解說會溢位繞回，實際總和 `0xFF03FC` 沒有超過 32 位元，不會繞回；數值本身正確。
- 攻擊動畫與劇情腳本兩張指標表（`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`、`data_fd2_chapter_cutscene_event_script_ptr_table_106`）在原版只有各自存取函式的一筆讀取，沒有寫入；src/ 只把指向的內容宣告成 const，表本身不是 const，而單元測試會寫入它們。

### 只跑相關子集：能不能、要改什麼、省多少

| 項目 | 現在 | 只跑子集 |
| --- | --- | --- |
| `build_replay.py` | 29.4 秒 | 只要跑任何一個場景就需要（另一支完整建置） |
| `run_all.py` 5 個場景 | 38.4 秒（每個場景比實際多 0～2 秒，因為 `run_play.py` 每 2 秒輪詢一次） | 實際 3.6～7.9 秒／場景；`compare.py`、`expect.py` 各 0.1 秒 |
| `build_test.py` | 32.2 秒 | `--only` 一個測試檔仍要 30.2～32.2 秒 |

- **`run_all.py`**：`--only` 是子字串過濾，一次只能給一個；要依函式挑場景，需要改成接受場景清單，並有一份「場景 → 進入過的函式」名單可查。
- **`build_test.py`**：`--only` 只改 `testmain.c` 呼叫哪些 runner，仍編譯整個 src/ 與全部測試檔，時間幾乎全花在編譯和連結，子集省不到時間。能省的做法是：改動不碰那 16 個函式與它們讀的表時，整個不跑。
- **平均每個函式**：633 個函式中 467 個（74%）沒有任何 golden 場景進入，不必跑；有進入的 166 個平均要跑 18.9 秒的場景，加上 replay 建置 29 秒。全部函式平均下來約 12.5 秒，現行是每次 29＋38 ≈ 67 秒。單元測試只有 16／633（2.5%）的函式需要跑，平均約 0.8 秒，現行每次 32 秒。
