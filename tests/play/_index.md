# tests/play — FD2 playthrough 整合測試(guest 端 + scenario + golden)

決定論 replay/capture 系統的 guest 端程式碼與測試資料。只編進 replay build
(FD2RP.EXE，`-DFD2_REPLAY`)，**永不進生產 FD2.EXE**(所有 src/ hook 都在
`#ifdef FD2_REPLAY` 內;已 hash 驗證生產版 byte-identical)。

## Guest 模組(8.3 檔名、ASCII-only)

| 檔案 | 用途 |
| ---- | ---- |
| `playharn.h` | harness 共用宣告(`fd2_play_capture` / `fd2_play_heartbeat`)，包在 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END` 之間（要先 include `fd2.h`）：replay 建置不允許公開符號是 C++ 的名稱。 |
| `replay.c` | 讀 `SCRIPT.TXT`、把 scancode 注入 BIOS 鍵盤環驅動既有輸入路徑、處理 `CAP`/`SEED`/`INITCH`/`END`、寫 `DONE.TXT`。idle 迴圈因鍵已備妥而跑 0 圈 → 決定論。 |
| `capture.c` | 在檢查點 dump `FBnn.BIN`(0xA0000 framebuffer 64000B)+ `PALnn.BIN`(DAC 256 色,供 fb2png 還原)+ `STnn.BIN`(16 個 int32 關鍵全域 + `party_count × 0x50` runtime_char)。 |

src/ 端 gated hook:`life/main.c`(init + warmup pin)、`input/input.c`
(buffer-check pump)、`anim/aniend.c` 與 `save/save.c`(兩處非輪詢讀取前的 pump)。

## SCRIPT.TXT 命令

`SEED <hex16>` / `KEY <hexSc> [hexAsc]` / `CAP` / `INITCH <hexCh>` / `UNTILMAIN` / `TOEMPTY` /
`WAITTURN` / `DUMPMEM` / `END`(EOF 等同 END;`#` 為註解)。

- `UNTILMAIN`:持續注入 Enter,直到遊戲在戰場上等待指令(`data_fd2_ui_play_active_flag == 1` 且
  runtime_char 陣列已配置;兩個章節進入點都在章節 init 前清旗標、回主迴圈前才設回)。用來跳過任意長度的
  開場劇情、確認對話與出戰編成。
- `TOEMPTY`:在戰場上用方向鍵把游標移到沒有單位的格子(撞到地圖邊就轉向),之後 Enter 會開系統選單。
- `WAITTURN`:每次輪詢注入 `G`(0x22,戰場等待指令時無作用、在任何對話都能翻頁),直到回合數改變且回到戰場等待指令。用在「結束回合」之後,讓 NPC/敵方回合中的劇情對話與訊息自動推進。
- `DUMPMEM`:把戰鬥載入所還原的堆積區塊寫成 `MEM.BIN`(每塊 8-byte 名稱 + u32 長度 + 資料):`TILEEVT`
  0x8A3、`ROSTER` 0xA00、`RUNCHAR` 單位數×0x50、`CONSUMED` 0x20、`TILEMAP` 4 + 寬×高×4。供原版差分逐 byte 比對。
- 多鍵命令每注入一鍵都更新 `HB.TXT`,上限 400 鍵,超過即寫 `FAIL.TXT` 結束。

harness 另外寫兩個紀錄檔:`KEYLOG.TXT` 是實際注入的每個按鍵(`KEY <sc> <asc>`,可原樣當腳本重播),
`PARAM.TXT` 是 `data_fd2_dialog_last_action_text_id_param`(下一頁對話代入的數值)的每次變化。覆蓋率版(`build_replay.py --cov`,`-ep -DFD2_COV -DFD2_PORTABLE_C`)結束時另寫 `COV.BIN`:`fd2_advance_rng_state` 的執行時位址 + 函式入口位元圖。
`INITCH` 以 dispatcher 同表達式 `data_fd2_chapter_init_handler_table[ch]()` 直呼章節 init handler,
繞過脆弱的選單導覽(引擎在首次 pump 前已就緒、`fd2_load_chapter_battle_data` 自 FDFIELD 重建
runtime_char,handler 自足);handler 內的對話迴圈 re-entrant 消耗後續 `KEY` 行,回傳即擷取並結束。

## 目錄

| 路徑 | 內容 |
| ---- | ---- |
| `scenarios/*.json` | scenario 定義(`script` 行清單 + 選擇性 `sav` 起始存檔)。 |
| `golden/<scenario>/` | 凍結的 `FBnn/STnn` golden。 |
| `functions/<scenario>.txt` | 每個 golden 場景進入過的遊戲函式(涵蓋率版跑出),依改動挑場景用;只由合併佇列以 `tools/fd2_play/golden_cov.py merge` 寫入。格式與規則見 `tools/fd2_play/_index.md`「golden 函式名單」。 |

## Scenario

| 名稱 | golden | 用途 |
| ---- | ------ | ---- |
| `boot` | 有 | 開機到標題畫面(首個輸入等待)擷取一次。 |
| `ch01_intro` | 有 | NEW GAME -> 第一章 prologue(map 0x20,party 21):送 4 個 Enter(`1C 0D`)穿過開場+選單 START,擷取 prologue 開場 3 拍。 |
| `continue_load` | 有 | CONTINUE 載入內建存檔(第一章主戰場,turn 6,23 單位)。 |
| `combat_move` | 有 | 戰場游標移動 + Space 開動作選單(游標座標斷言)。 |
| `combat_attack` | 有 + oracle | 玩家 idx0 攻擊敵人 idx14:固定 seed 0x1234,擷取攻擊前/後。帶 `oracle` 區塊,`expect.py` 用 LFSR + 公式預算傷害(此 seed 觸發爆擊 = 12)並斷言 idx14 hp_current 減少量。 |
| `bootdown` | 無 | 鑑別力探針:按下後再擷取,畫面應與 `boot` golden 不同(驗證比對器會變紅)。 |
| `atk_probe` | 無 | 探測 scenario:逐步擷取玩家攻擊 UI 流程(選單位->移動->動作選單->選攻擊->目標選取),供編寫/除錯。 |
`run_all.py` 只跑「有 golden」者。新增章節 scenario 的範式即 `ch01_intro`:用 `KEY` 行驅動、`CAP` 在穩定輸入等待點擷取,`fb2png.py` 看畫面確認後 `compare.py --bless` 凍結。

## 跳章存檔的限制

`gen_scenario.py --chapter N`(N 為 chapter_id)的跳章存檔只改 live-state 的章節 byte,地形事件表、單位、視窗位置仍是
內建存檔(第 1 章)的資料。戰鬥載入 `fd2_load_save_and_init_engine` 以章節 byte 載入該章地圖,卻以地形事件表第 0 個
byte(`scene_id`)選圖塊集,於是該章地圖配上第 1 章的圖塊集(288 個圖塊)。第 8、23 章在內建存檔的視窗位置
(0,11) 起 13×8 格內分別有 39、2 格的圖塊編號 ≥ 288,`fd2_composite_battle_tile_map` 以越界編號讀 sprite
位移表、拿非 sprite 起點的位移去解 RLE,卡在畫面合成裡不返回(以臨時心跳點二分定位於此函式)。第 18、29 章地圖
也有越界圖塊但不在該視窗內,所以能載入。這是跳章存檔本身不一致所致,不是載入程式的問題:同一批跳章存檔餵給原版,第 7 章進到戰場(圖塊錯亂)、
第 8、23 章停在淡入前的黑畫面,與重建版相同;遊戲流程產生的這兩章戰場存檔(`tests/saves/battle/ch08.sav`、`ch23.sav`)
在原版與重建版都正常載入且狀態一致。需要一致的逐章起點時用 `tests/saves/`。

## 進度(各 phase 機制驗證狀態)

引擎與各核心機制已驗證並 commit;其餘為依既有範式擴充的內容編寫工作。

| Phase 機制 | 狀態 | 證據 |
| ---------- | ---- | ---- |
| P0 引擎(注入/擷取/比對/決定論/生產純度) | ✅ 驗證 | boot;雙跑 byte-identical;鑑別力;FD2.EXE byte-identical |
| P1 NEW GAME -> 章節 | ✅ 驗證 | `ch01_intro`(ch1 prologue,blessed) |
| P2 任意章節 init/render(save-jump) | ✅ 機制驗證 | `ch05_jump`;sweep 28/30 章 headless 乾淨(第 8、23 章的跳章存檔不可用,見下方說明);各章一致的戰場起點存檔見 `tests/saves/battle/` |
| P3 戰鬥操作(游標/選取/動作選單) | ✅ 機制驗證 | `combat_move`(游標座標斷言,blessed) |
| P4 存檔載入(CONTINUE) | ✅ 驗證 | `continue_load`(blessed) |
| P3-E 傷害數值斷言(host LFSR 預算) | ✅ 機制驗證 | `combat_attack`(物理攻擊傷害 oracle,固定 seed 預算定值斷言,blessed) |
| P3-E 其餘(12 class AI / 三路 score / 命中/狀態) | ⬜ 待做 | 依 `combat_attack` 範式擴充:更多攻擊者/武器/法術傷害/AI 行為 |
| P4 招募/兌換/結局/商店/options | ⬜ 待做 | 需到達對應章節點(`tests/saves/` 的城鎮/戰場存檔)+ 狀態斷言 |
| P5 cinematic golden + 原版差分背書 | ⬜ 待做 | dialog/FIGANI/spell/ending golden;diff_original.py |
| P6 舊 spy 測試退役 + 文件 | ⬜ 待做 | 見計畫第三部分判準 |

**待續重點**:(1) 依 `combat_attack` 範式擴充戰鬥 oracle(法術傷害、12 class AI、命中/狀態、不同武器/地形);(2) 以 `tests/saves/` 的各章城鎮/戰場存檔當逐章起點;(3) 逐章/逐動作 scenario 依既有範式擴充並 bless。
