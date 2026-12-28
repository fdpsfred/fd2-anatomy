# tools/fd2_play/usage.md

判斷者：agent
commit：10bb091b7

## L3-3 1:ceb01a905cd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清單與指令在 `_index.md` | repo tools/fd2_play/_index.md | 保留 | |

## L7-9 3:1ed089f7a9ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器、旗標、`-DFD2_REPLAY`、連入 `tests/play/*.c`、輸出位置 | repo tools/fd2_play/build_replay.py:41-62,85-119,122-134；repo tools/fd2_build/build_fd2.py:96-118；run `python tools/fd2_play/build_replay.py`，編譯 64 個 src 與 2 個 play | 保留 | |
| 與正式建置的差別見 `verification.md` | repo rebuild_info/verification.md | 改成連結 | 原寫 ABI 旗標與正式版一致；完整的差別在該文件 |

## L11-14 4:864d15659119

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--cov`、`--timeout` | repo tools/fd2_play/build_replay.py:184-224,256-265；repo tests/play/replay.c:130-149 | 保留 | |

## L16-17 2:664629039cab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼與失敗的條件 | repo tools/fd2_play/build_replay.py:226-253；commit f4a34c684 | 保留 | |

## L18-18 1:00077283a327

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 公開函式的宣告位置 | repo tests/play/playharn.h:14-37；repo tools/fd2_build/build_fd2.py:315-325 | 保留 | |

## L19-21 3:acf3dd588d82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `-ep`、`__PRO` 與 `FD2_PORTABLE_C` | repo tools/fd2_play/build_replay.py:175-181；repo tools/fd2_diff/make_pro_obj.py:5-10,52-65 | 保留 | |
| 組語版會讀錯參數的原因 | src src/save/save.c:231-234 fd2_save_crypt_buffer；ghidra 0x4DBD8 fd2_save_crypt_buffer | 修改 | 原句同時說外殼「沒有 frame」又舉單次實跑為證；改寫成因果，刪掉實跑經過 |
| 不跑組語關卡 | repo tools/fd2_play/build_replay.py:249-253 | 修改 | 原來的理由只寫入口多一個 `CALL`；涵蓋率版根本沒有編進組語版 |

## L22-22 1:35eebf968fbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種版本寫到同一個位置 | repo tools/fd2_play/build_replay.py:41-43,204-211；run `run_all.py --cov --build` 之後 FD2RP.EXE 是 371467 bytes，先前的一般版是 364803 bytes | 修改 | 原文沒有提醒 |

## L23-24 2:ccd049a84c63

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `build()` 的參數與模組變數 | repo tools/fd2_play/build_replay.py:36-43,184-188,249-252；repo tools/asm_align/test_asm_align.py:147-158 | 修改 | 補上 `gate` 的意思 |

## L28-29 2:9efb9e8e41fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 放進哪些檔、寫出 `run.json` | repo tools/fd2_play/run_play.py:49-88,247-262 | 保留 | |
| 執行前清掉上一次的輸出並換回存檔 | repo tools/fd2_play/run_play.py:59-84,91-111 | 保留 | |

## L31-37 7:13eef1cfe125

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各旗標與預設值 | repo tools/fd2_play/run_play.py:137-162 | 修改 | 補上 `--hang-stall`、`--poll` 與預設值 |

## L39-48 9:cfeccfc434f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結束碼 | repo tools/fd2_play/run_play.py | 修改 | 補上 1：找不到執行檔或場景檔時在執行之前就停止 |
| `failure_mode` 的各個值 | repo tools/fd2_play/run_play.py:180-207,221-258 | 修改 | 原文只列 `script_fail` |

## L52-60 8:c093c27aa4c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 預設比對 golden、清單也要相同、結束碼 | repo tools/fd2_play/compare.py:81-118；run 在隔離的資料夾比對 boot，全部 pass，exit 0 | 修改 | 補上檔案清單必須相同與結束碼 |
| 各旗標 | repo tools/fd2_play/compare.py:56-79,92-108 | 修改 | 補上 `--out`、`--fb-tol`，以及 `--bless` 不刪舊檔 |

## L62-67 5:10f3c0bba31b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 公式與亂數 | ghidra 0x29F72-0x2A288 fd2_calculate_combat_hit_outcome；ghidra 0x4E893 fd2_advance_rng_state；src src/anim/anicine.c:846-860 fd2_execute_combat_hit_cinematic；repo tools/fd2_play/expect.py:173-253 | 保留 | |
| 數值與種子取自擷取，特效、爆擊率、地形修正表取自 FD2.LE | repo tools/fd2_play/expect.py:182-189,225-226,269-280 | 保留 | |
| 結束碼與旗標 | repo tools/fd2_play/expect.py:256-307；run `expect.py --scenario combat_attack --golden`，exit 0，兩邊都是 12 | 保留 | |
| 地形修正不為 0 就判定失敗 | repo tools/fd2_play/expect.py:166-170,230-233,286-291 | 修改 | 原文沒有寫這個限制 |
| 攻擊者裝備特效 3 的武器時拒絕預測 | src src/anim/anicine.c:855-858 fd2_execute_combat_hit_cinematic；ghidra 0x2A13B-0x2A146 fd2_calculate_combat_hit_outcome；commit 087471f37；run 以 FD2.LE 的 0x47 號武器呼叫 `calc_hit_outcome`，拒絕並說明，0 號武器照常算出傷害 | 修改 | 工具原本少算一擊而不說明，已改成拒絕 |

## L71-78 7:00cf03499cb4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個場景的步驟 | repo tools/fd2_play/run_all.py:43-84；run `run_all.py --cov --build`，5/5 passed | 保留 | |
| 四種寫法 | repo tools/fd2_play/run_all.py:101-128 | 保留 | |

## L80-83 4:d1471b9744e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--build`、`--cov`、`--timeout` | repo tools/fd2_play/run_all.py:80-84,94-98,130-157 | 修改 | 補上現有的 EXE 可能是涵蓋率版 |
| 沒有場景要跑 | run `run_all.py --for fd2_no_such_function --build --cov`，沒有建置，exit 0 | 保留 | |
| 結束碼 | repo tools/fd2_play/run_all.py:102-144,161-161；run `run_all.py nosuch`，exit 2 | 保留 | |

## L87-88 2:93c60f1d066c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名單的內容與用途 | repo tools/fd2_play/golden_cov.py:1-9,132-136 | 保留 | |
| 區塊由整局差分的區塊涵蓋率版回答 | repo tools/wgd/blockcov.md；run 算出 5 份名單聯集的 159 個函式都在 `tests/wgd/blocks/` 的名單中 | 保留 | |

## L90-97 7:c7899aec4faf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `map` | repo tools/fd2_play/golden_cov.py:92-98,331-338；run `golden_cov.py map workspace/fd2_play/run/boot`，17 個函式 | 保留 | |
| `select` | repo tools/fd2_play/golden_cov.py:270-282,319-346；run 對多份 compare.json 執行 `select --changes`，exit 0 | 保留 | |
| `merge` | repo tools/fd2_play/golden_cov.py:196-221,324-325,352-354；run 在複本上合併 5 份結果，結果目錄清空 | 保留 | |
| `rename` | repo tools/fd2_play/golden_cov.py:285-297,347-351；run 在複本上改名，只改到 combat_attack | 保留 | |
| 結束碼 2 | repo tools/fd2_play/golden_cov.py:355-357；run `golden_cov.py select --changes nope.json`，exit 2 | 修改 | 原文沒有寫 |

## L99-100 2:9003e66dd77e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 格式、sha256 的來源、不明的場景、退役的場景 | repo tools/fd2_play/golden_cov.py:79-87,147-187,241-247 | 保留 | |

## L102-104 3:9058c9170578

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `COV.BIN` 的格式與對回函式 | repo tests/play/replay.c:130-149；repo tools/fd2_diff/make_pro_obj.py:27-45；repo tools/fd2_play/golden_cov.py:101-136 | 保留 | |

## L106-111 5:e735aae06cb8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出全部場景、沒有進入的不必跑、不明的一律跑 | repo tools/fd2_play/golden_cov.py:226-253 | 保留 | |
| `--changes` 取哪些函式 | repo tools/code_compare/code_compare.py:1194-1199；repo tools/fd2_play/golden_cov.py:260-267 | 保留 | |
| 只碰 harness 時跑全部 | repo tools/fd2_build/build_fd2.py:180-186；src src/input/input.c:29-31 fd2_check_keyboard_buffer_nonempty | 保留 | |

## L113-119 6:47a6a02eeab6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 誰寫入名單 | repo tools/rewrite_run/merge_queue.py:696-719；repo rebuild_info/verification.md:474-476,505-523 | 修改 | 原寫「只有合併佇列寫入名單」；里程碑與改名也會寫 |
| `merge` 的檢查 | repo tools/fd2_play/golden_cov.py:196-221 | 保留 | |
| `rename` | repo tools/fd2_play/golden_cov.py:285-297；repo tools/rewrite_run/rename.py:158 | 修改 | 補上 `tools/rewrite_run/rename.py` 會代為執行 |

## L121-121 1:c732b452bd90

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令在下面 | repo tools/fd2_play/test_golden_cov.py:1-16 | 保留 | |

## L123-125 3:65aa2f92477c

commit：3d005be57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令與四個類別 | repo tools/fd2_play/test_golden_cov.py；run `python tools/fd2_play/test_golden_cov.py`，20 項全部通過，exit 0 | 保留 | |

## L127-127 1:927e06166586

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哪幾組需要 DOSBox-X | repo tools/fd2_play/test_golden_cov.py:41-47,59-209,213-216,250-257,276-315 | 修改 | 補上會蓋掉現有的 FD2RP.EXE；「以 WMI 開獨立的 process 執行」是工作方式，不是這支測試的條件，刪除 |

## L131-134 4:877c0a95ae03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fb2png.py` | repo tools/fd2_play/fb2png.py:59-88；run `fb2png.py --scenario combat_attack`，寫出 2 張 | 保留 | |
| golden 沒有調色盤 | repo tools/fd2_play/compare.py:35；run 列出 golden/boot，只有 FB00.BIN 與 ST00.BIN | 修改 | 原文沒有提醒 |
| `st_dump.py` 的欄位 | repo tools/fd2_play/st_dump.py:46-81；src src/include/common.h:664-700 runtime_char；repo tests/play/capture.c:54-85 | 保留 | |

## L138-143 5:f472d47ac2a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這裡用 chapter_id | repo tools/fd2_play/gen_scenario.py:94-95；repo tools/fd2_play/sweep_chapters.py:43-55 | 保留 | |
| `gen_scenario.py` 的旗標 | repo tools/fd2_play/gen_scenario.py:91-122；repo tools/fd2_play/run_play.py:77-84；run `--validate` 與 `--chapter 4 --sav-out`，都是 exit 0 | 保留 | |
| 檢查碼與加解密 | ghidra 0x4DBD8 fd2_save_crypt_buffer；ghidra 0x4DBB9 fd2_save_compute_checksum；repo tools/fd2_play/gen_scenario.py:49-76 | 保留 | |
| `sweep_chapters.py` 檢查什麼、不執行 init handler、結束碼 | repo tools/fd2_play/sweep_chapters.py:26-27,41-83；ghidra 0x10010 fd2_load_save_and_init_engine；src src/life/main.c:192-218 fd2_main_menu_dispatcher | 修改 | 原寫「章節 init」；CONTINUE 直接還原戰場，不執行 init handler |

## L144-145 2:514ba440c49a

commit：3d005be57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 8、23 章載入時停住，跑全部章節的結束碼是 1 | run `python tools/fd2_play/sweep_chapters.py`，28/30，只有 chapter_id 7、22 是 hang，exit 1 | 修改 | 原文沒有說明，看到失敗會以為是新的錯誤 |
| 原版也一樣 | run `python tools/fd2_diff/run_original.py` 載入第 8、23 章的跳章存檔，載入之後的快照到最後一張都是全黑 | 修改 | 同上 |
| 原因在 `harness.md` | repo tests/play/harness.md | 修改 | 原因的正本在該文件，這裡只放連結 |

## L146-146 1:0b13d7e7fd80

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 暫時的場景檔 | repo tools/fd2_play/sweep_chapters.py:22,49-50,76-77 | 修改 | 原文沒有提醒 |

## L150-152 3:2bfd56d2924a

commit：3d005be57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與旗標 | repo tools/fd2_play/gen_battle_saves.py；run `python tools/fd2_play/gen_battle_saves.py --build`，30/30 ok，exit 0 | 保留 | |

## L154-155 2:7503e3cb19c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章從新遊戲，其餘讀城鎮存檔 | repo tools/fd2_play/gen_battle_saves.py；run 讀出 `tests/saves/town/` 的欄位，第 2～30 章各有一個 | 保留 | |
| 沒有城鎮的章是第 23～25、28～30 章，先出現存檔提示 | ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:372-400 | 修改 | 原稱「劇情／戰鬥章分類」；這張表記的是該章有沒有城鎮 |

## L157-161 5:63238cf1e8b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標、最多 3 次、輸出、結束碼 | repo tools/fd2_play/gen_battle_saves.py | 修改 | 補上 `--build`、`--timeout`；原寫每章最多 3 輪 |
| 輸出不會動到 `tests/saves/battle/` | repo tools/fd2_play/gen_battle_saves.py | 修改 | 原寫「經驗證後放進 tests/saves/battle/」，看起來像程式自己放 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| tests/play/scenarios/_sweep.json | `sweep_chapters.py` 執行期間才寫入、結束時刪除的檔案 |
