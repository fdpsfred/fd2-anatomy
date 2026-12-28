# tests/play/_index.md

判斷者：agent
commit：392888303

## L3-5 3:434df66b3b36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容編進 replay 建置 `FD2RP.EXE`，以腳本按鍵驅動、在檢查點擷取 | repo tests/play/replay.c；repo tests/play/capture.c；repo tools/fd2_play/build_replay.py:77-100 | 保留 | |
| 工具、指令與這個關卡能證明什麼 | repo tools/fd2_play/_index.md；repo rebuild_info/verification.md | 改成連結 | 原在本文說明決定論與 `run_all.py`、`compare.py` 等用法，正本在工具的文件與驗證文件 |

## L7-15 9:7f61cd8729e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個程式檔的用途 | repo tests/play/playharn.h；repo tests/play/replay.c；repo tests/play/capture.c | 修改 | 原把各檔的內部步驟與輸出格式寫在索引裡，移到 harness.md |
| 場景檔的欄位 `script`、`sav`、`jump_chapter`、`oracle` | repo tools/fd2_play/run_play.py:46-88；repo tools/fd2_play/run_all.py:72-84 | 修改 | 原只列 `script` 與 `sav` |
| golden 只有畫面與狀態兩種檔 | run 列出 tests/play/golden/ 的全部檔案；repo tools/fd2_play/compare.py:39 | 保留 | |
| 函式名單由工具寫入，時機與規則在 usage.md | repo tools/fd2_play/usage.md；repo tools/fd2_play/golden_cov.py；run 比對 5 份名單的 sha256 與場景現在的內容，全部相同 | 修改 | 原寫只由合併佇列寫入；里程碑跑完全部場景後也會寫，函式改名時由 `golden_cov.py rename` 改寫 |

## L17-17 1:de0eed2fbfcf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個程式檔不進正式的 `FD2.EXE` | repo tools/fd2_build/build_fd2.py:4-9；run 在正式建置的 link map 搜尋 replay 與 play_capture，沒有符號 | 修改 | 原另寫「已 hash 驗證生產版 byte-identical」，那是某一次的檢查，刪除 |

## L21-29 8:5d50b49264bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `run_all.py` 只跑有 golden 的場景 | repo tools/fd2_play/run_all.py:106-135；run `python tools/fd2_play/run_all.py --cov --build`，5/5 通過 | 保留 | |
| `boot` 擷取的是片頭動畫 | repo tests/play/scenarios/boot.json；src src/anim/aniend.c:60-120 fd2_title_attract_and_main_menu；run `python tools/fd2_play/fb2png.py --dir <boot 的擷取>`，畫面是片頭的黑色人影，沒有選單 | 修改 | 原寫「開機到標題畫面」；第一次檢查鍵盤時還在片頭 |
| `ch01_intro` 擷取序章開場三個畫面 | repo tests/play/scenarios/ch01_intro.json；run 以 `fb2png.py` 看三張畫面，並解出狀態檔的 chapter_id 是 0x20、單位 21 | 修改 | 原在索引列出按鍵、地圖編號與單位數，刪去這些內部細節 |
| `continue_load` 擷取選單三個選項、戰場與系統選單 | repo tests/play/scenarios/continue_load.json；run 以 `fb2png.py` 看五張畫面 | 修改 | 原只寫載入內建存檔，補上前三張與最後一張的內容 |
| `combat_move` 在空地上開系統選單 | repo tests/play/scenarios/combat_move.json；src src/ui_menu/menu.c:246-262 fd2_game_main_loop；run 以 `fb2png.py` 看五張畫面，最後一張是有 END 的系統選單 | 修改 | 原寫「開動作選單」；游標所在的格子沒有單位，開的是系統選單 |
| `combat_attack` 攻擊前後，固定種子並比對公式 | repo tests/play/scenarios/combat_attack.json；run `python tools/fd2_play/expect.py --scenario combat_attack`，預算與實際都是 12 | 修改 | 原在索引列出種子、單位編號與傷害，這些寫在場景檔內 |

## L30-32 3:df96f4d8fb32

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `bootdown` 的畫面與 `boot` 的 golden 不同 | repo tests/play/scenarios/bootdown.json；run `python tools/fd2_play/run_play.py --scenario bootdown` 後 `python tools/fd2_play/compare.py --scenario bootdown --against tests/play/golden/boot`，結束碼 1，畫面有 41335 個像素不同 | 保留 | |
| `atk_probe` 擷取選單位到選目標的畫面 | repo tests/play/scenarios/atk_probe.json；run `python tools/fd2_play/run_play.py --scenario atk_probe`，看過擷取的畫面：游標移到單位、移動後的動作選單、游標在敵人上 | 保留 | |
| `ch05_jump` 載入第 5 章的戰場 | repo tests/play/scenarios/ch05_jump.json；run `python tools/fd2_play/run_play.py --scenario ch05_jump`，狀態檔的 chapter_id 是 4，畫面是戰場與系統選單 | 修改 | 原來的場景表漏了這一個 |

## L34-34 1:c32f1147c741

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 新增場景的做法 | repo tests/play/scenarios/ch01_intro.json；repo tools/fd2_play/compare.py:69-78；repo tools/fd2_play/fb2png.py | 修改 | 原寫「在穩定輸入等待點擷取」；`CAP` 是在下一次檢查鍵盤時擷取，時機寫在 harness.md |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「進度」表與「待續重點」 | repo open_issues.md:8-13 | 刪除 | 是各階段的流水帳；還沒做的項目已列在 open_issues.md |
| 跳章掃描「28/30 章 headless 乾淨」 | commit 86815a277 | 刪除 | 某一次掃描的統計；有用的結論（哪兩章不能用、原因）寫在 harness.md |
| 「以臨時心跳點二分定位」 | commit b87093165 | 刪除 | 是找原因的經過，不是結論 |
