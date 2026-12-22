# 35: 逐函式改寫試跑與測試策略試跑

Status: resolved
Blocked by: 34, 61, 62, 79, 80

## What to build

全量開跑前，拿幾個單位完整走過第 3 階段的每一步，確認流程與工具都可用，並量出每個單位實際要花多少 token 與時間，作為放行[第 36 張](36-phase3-rewrite-all-functions.md)、[第 63 張](63-phase3-handwritten-asm.md)、[第 64 張](64-phase3-timing-sensitive-c.md)的依據（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[第 3 階段的有效率測試策略](../../phase3-test-efficiency/map.md)、[測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)「總時間與太慢時的砍法」）。派工、worktree 與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具。

- **試跑的單位**：六種各一個，都照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」走完：
  1. 純改名或只換寫法、機器碼不變的函式（走快速通道）；
  2. 機器碼有變的一般函式；
  3. 計算類函式（第 2 層）；
  4. 時序敏感、現有快照呼叫得到的函式（逐次呼叫計數）；
  5. 時序敏感、現有快照呼叫不到的函式（以[第 62 張](62-state-snapshot-capture.md)的工具補拍）；
  6. 還沒有內嵌組語版的手寫組語函式（新寫組語版、C 版差分、計數）。
  能找到就挑葉函式；至少四個在各自的 worktree 同時進行，讓合併佇列、Ghidra 對齊佇列與 DOSBox-X 名額真的有人排隊。至少一個單位要提出一份詞彙補充請求（沒有自然出現時，以一個不進主線的實驗請求走完流程）。
- **量什麼**：每個單位的 token、工作時間與等待時間分開量。等待包括等合併佇列、等 Ghidra 對齊佇列、等 DOSBox-X 名額（實作票 58 的等待紀錄）、等補充請求；兩條佇列中的每一步都量，包括腳本寫入 Ghidra、改寫者命名區域變數、匯出快照。並確認每個單位的測試確實涵蓋到改動（區塊涵蓋的回報）。
- **太慢的判準與砍法**：等待多於工作就算太慢，依序砍，每砍一步就重量一次，直到不再太慢；都不放寬第 3 階段的完成條件：
  1. 合併佇列裡的 `rollcall.py` 與 `proper_noun_occurrences.py`（每次都查整個程式）改成只查改動的函式，整個程式的版本在里程碑跑；
  2. 各工具重複的建置合併成一次（整局差分、`emu`／`timing` 快照、`func_io` 的 C 版、replay 建置各自從 src/ 再建置）；
  3. 完整案例集改成每合併 200 個單位跑一次，開始與結束兩次照跑。
  需要改工具的砍法，在本票內改並附測試，同步 `verification.md` 與工具 `_index.md`。
- **推算與放行**：依實測推算三張全量票各自的總 token、牆鐘與最合適的平行數，寫進本票 Comments 並交使用者看過；使用者同意後才開始全量。

前置票：[34：完整案例集起點](34-phase3-baseline-full-cases.md)、[61：第 3 階段的派工、worktree 與兩條佇列](61-phase3-dispatch-and-queues.md)、[62：模擬類工具的狀態快照補拍](62-state-snapshot-capture.md)

## Acceptance criteria

- [x] 六種單位各一個，在獨立的 git worktree 完成：找行為差異（有就獨立 commit 修正）、可讀性改寫與英文標頭、靜態 review 對照紀錄、依關卡驗證
- [x] 排隊合併：合併前照關卡重跑建置與機器碼比對，主線同期改動有交集時重跑執行期測試；合併佇列寫入涵蓋名單、golden 函式名單與主線建置
- [x] 合併後經 Ghidra 對齊佇列：腳本寫入簽章與 plate，改寫者處理區域變數、register 參數與 flow override，檢查 error bookmark 與呼叫慣例，存檔、匯出快照、commit
- [x] 點名、Ghidra 對齊比對、英文檢查對這些函式零差異
- [x] 一份詞彙補充請求走完提出、審核、改 header、轉錄、提出者續跑的流程
- [x] 每個單位的 token、工作時間、各種等待時間與兩條佇列每一步的時間都有紀錄；等待多於工作時已依序砍到不再太慢
- [x] 每個函式的區塊涵蓋回報都已檢查：改變的區塊有被執行到，或已列進「只做靜態 review」清單並附理由
- [x] 三張全量票的推算（單位數、token、牆鐘、平行數）寫進 Comments，使用者已看過並同意開跑
- [x] 流程中發現的問題已修正或寫成排定的議題

依據：[spec](../spec.md)。

## Comments

- 現有的實測值（測試策略票 01、06）：建置 27 秒、機器碼比對 5.5 秒、四支 Ghidra 檢查 77 秒、整局差分每個函式 50～207 秒；合併佇列量過的部分每個單位約 2 分鐘。改寫一個函式的 token、改寫者的工作時間、Ghidra 對齊佇列的時間都沒有實測值，是本票要量的。第 1 階段的吞吐供參考：517 個單位約 11 小時（6 個 agent、唯讀、不建置不合併）。

- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果。「英文檢查對這個函式零差異」需要依函式篩選：src/ 取該函式定義（含標頭註解）所在的檔案行，Ghidra 取函式本體位址上的註解、函式符號、參數與區域變數；這個選項由第 61 張建立，本票與第 36、63、64 張沿用。
- 第 24 張交接：處理每個函式時，跑 `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，從 `workspace/proper_noun_occurrences/occurrences.tsv` 篩出 `side` 為 src 而位置在該函式內、或 `side` 為 ghidra 而 where 是該函式入口、本體內位址或其變數的列，逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 列是對照表的正確識別字）。header 與資料的部分由第 2 階段處理。
- 第 61 張交接：派工以 `python tools/rewrite_run/plan.py`（約 8 分鐘）後執行 `tools/rewrite_run/rewrite.wf.js`（參數 `plan`、`tickets`、`only` 指定試跑的單位、`concurrency`、`milestone`）；單位清單 517 個（第 36 張 395 個，其中 22 個有計算類成員；第 63 張 58 個；第 64 張 64 個）。每個單位的工作包在 `workspace/rewrite_run/plan/packages/`。兩條佇列每一步與鎖的等待在 `python tools/rewrite_run/merge_queue.py times --by unit|step`，agent 的工作與等待、等佇列與等審核的時間在 workflow 結果的 `times`，DOSBox-X 名額的等待在 `tools/dosbox_slots/`。詞彙補充請求的實驗以 `rename.py` 轉錄（審核者在 Ghidra 對齊佇列的時段內執行）。
- 第一輪試跑（6 個單位，workflow `wf_74fc5b45-656`）：`fd2_mark_char_as_dead`（類別 1）、`fd2_read_tile_attribute_at_pos`（2）、`fd2_calc_magic_damage`（3）、`fd2_blit_rectangle`（4）、`fd2_blit_money_digit_sprite`（5）、`fd2_decode_dialog_pixel_byte`（6）都已合併並完成 Ghidra 對齊。實測：18 個 agent、牆鐘 1694 秒；每單位工作 534～1081 秒、等待 37～448 秒，沒有單位等待多於工作，不需要砍；token 未快取輸入＋寫快取＋輸出合計約 121 萬、快取讀取約 2700 萬（workflow 通知自報的 `subagent_tokens` 1,531,209 無法從 transcript 重現，報告分種類列）。改寫者自報的 `work_seconds` 不可靠（自報 1500 秒、實測 531 秒），推算一律用 `run_report.py`。佇列每步：送件建置 60～80 秒、合併重建 55～90 秒、主線建置進快取 57～90 秒、Ghidra 檢查 9～13 秒。
- 第一輪沒有驗到的：5 個完成改寫的單位中 4 個 `ALL SAME` 走快速通道，只有 `fd2_read_tile_attribute_at_pos` 走完整路徑，所以類別 3～5 的專屬關卡（模擬差分、逐次呼叫計數、狀態快照補拍）沒有實際跑到；類別 6 的組語版被單位分法擋住（[第 78 張](78-asm-register-shared-groups.md)），`fd2_decode_dialog_pixel_byte` 只合併了英文標頭；詞彙補充請求沒有自然出現；多成員單位、`conflict`／`rerun`／`full_path`、對齊的 `LEFT`、里程碑、中斷續跑都沒有走到。
- 使用者決定（第二輪試跑與機制，全部算本票）：全量之前再試跑一輪 16～20 個單位，依走到的路徑挑；正式跑要能在當下停下來修問題，修正後能回頭重看受影響的單位；第二輪與正式跑的前兩批用 `halt: strict`，之後放寬成 `repeat`；正式跑分批放量（`limit` 25、50、100）。順序：普查與機制（已完成）→ 第 78 張（另開 session）→ 第二輪試跑。
- 已完成的機制（`tools/rewrite_run/_index.md`、`rebuild_info/verification.md`「流程問題與重看」）：`census.py` 全量普查；`problems.py` 的回報、問題帳本、`affected`、`revisit`、`verified`、`check`；workflow 的問題回報欄位、停止派工（`halt`）、`stopped` 狀態、重看與「重看確認」；合併 commit 的 `Rewrite-Base`、`Rewrite-Path`；「已合併／已對齊」改由 `rewrite_common.unit_states` 判定。過程中修掉三個缺陷：翻案重看的單位因為已有 trailer 而無法再合併、再對齊；翻案時已送件還在佇列中的單位會把重看要求誤判成已處理；`ghidra_sync.py apply` 遇到 Ghidra 拒絕寫入的成員時整個單位都不寫（改成該成員列 `LEFT`、其餘照寫）。
- 普查結果（511 個尚未對齊的單位、635 個成員；`python tools/rewrite_run/census.py` 重產）：對齊腳本被拒 6 個單位（`fd2_flood_fill_neighbor_step`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_blit_sprite_with_stride_loop`、`fd2_blit_sprite_with_stride_setup` 屬第 63 張，`fd2_cycle_sprite_anim_with_bg_frames` 屬第 64 張；src/ 的參數名稱已是 Ghidra 函式內區域變數的名稱，這些函式在 Ghidra 沒有參數而以暫存器區域變數表示）；104 個單位的成員完全沒有被整局差分案例進入（第 36 張 93 個、第 64 張 6 個、第 63 張 5 個；成員計 150 個），機器碼有變時只能列「只做靜態 review」；27 個成員沒有 src/ 標頭（12 個單位，法術處理函式為主）、8 個成員沒有 src/ 定義；5 個成員以上的單位有 `fd2_load_save_and_init_engine`（32 個成員，工作包 85 KB）、`fd2_chapter_03_init`（12）、`fd2_ani_decoder_chunk_palette_fill_byte`（11）、`fd2_apply_attack_spell_damage`（7）、`fd2_chapter_06_init`（7）、另三個各 5 個。
- 第二輪試跑的單位（啟動前重跑 `plan.py`；`halt: strict`、`milestone` 設小讓里程碑真的跑一次、中途刻意停下再續跑一次）與各自要走到的路徑。第 36 張 Comments 已記載「改寫必定改變機器碼」的函式用來保證走完整路徑：
  - 計算類而且機器碼會變（模擬差分）：`fd2_ai_score_item_use`（範圍代碼的有號比較）、`fd2_score_spell_candidate`（有號除法與比較）；多成員：`fd2_init_runtime_char_for_battle`（3 個成員，`CMP 0xFF` 的讀法，含沒有 src/ 定義的成員）。
  - 計算類而戰場快照到不了（狀態快照補拍）：`fd2_compute_equipped_stats_with_item_preview`；原版到不了（`nocaller`）：`fd2_scatter_sprite_around_origin_with_random_offset`。
  - 時序敏感而且機器碼會變（逐次呼叫計數）：`fd2_blit_animated_tile_at_pos`；時序敏感多成員：`fd2_walk_step_down`（4 個成員）；時序敏感而函式名要改（自然出現的詞彙補充請求）：`fd2_text_dialog_typewriter_loop`。
  - 同一檔相鄰（`conflict`／`rerun`）：`fd2_cursor_move_up`、`fd2_cursor_move_down`；行為修正的候選：`fd2_wait_for_input_with_idle`（第 36 張 Comments 記載多讀一次 tick，依 asm 核對）。
  - 改全域型別而連動其他函式（詞彙補充請求、`full_path`、翻案重看）：`fd2_chapter_transition_menu`（0x53BF7）；被 17 個呼叫者使用而名稱待核對：`fd2_check_char_status_immunity`。
  - 多成員葉單位：`fd2_dpmi_lock_region`（2 個成員）；可能不是遊戲函式：`fd2_ail_set_alloc_fnptr`。
  - 大單位（`partial` 續做、工作包大小）：`fd2_chapter_03_init`（12 個成員）、`fd2_load_save_and_init_engine`（32 個成員；先確認一位改寫者中途停止最多 7 次的上限夠不夠）。
  - 沒有案例進入（機器碼有變時只做靜態 review）：`fd2_cast_spell_17_teleport`；沒有 src/ 標頭：`fd2_cast_spell_11_ap_boost`；對齊腳本被拒：`fd2_cycle_sprite_anim_with_bg_frames`。
  - 類別 6：第 78 張完成後，併組的那個單位。
- 還沒做：第 78 張；第二輪試跑；類別 3～5 關卡的實測成本；詞彙補充請求；點名、Ghidra 對齊比對、英文檢查對試跑函式零差異的確認；區塊涵蓋回報的檢查；三張全量票的推算與使用者同意；收尾的 code review。
- 待使用者決定：合併佇列與 Ghidra 對齊佇列自動產生的 commit 署名寫死在 `tools/classify_run/unit.py` 的 `ATTRIBUTION`（舊的模型名稱與 session 連結，`rewrite_common.ATTRIBUTION` 沿用），要不要改成由執行的 session 設定。
- 第 78 張完成：單位改為 504 個（第 36 張 395、第 63 張 45、第 64 張 64）；第二輪試跑類別 6 的單位是 `fd2_blit_sprite_with_decoded_pixels`（4 個成員，含第一輪只合併英文標頭的 `fd2_decode_dialog_pixel_byte`）。普查的數字是併組前的，第二輪啟動前重跑 `census.py`。
- 署名已決定並修正：工具自己寫的 commit（合併、Ghidra 對齊、問題帳本）的署名由啟動 workflow 的 session 以 `merge_queue.py attribution set` 設定，沒有設定時在改動任何東西之前拒絕。第 1、2 階段工具的 `ATTRIBUTION` 常數沒有動。改寫者中途交接（`partial`）的上限改成 6 次或成員數取大的。
- 第二輪試跑前半（workflow `wf_4b1d6d60-29c`，21 個單位、`concurrency` 4、`halt: strict`、`milestone` 12）：因 agent 回報流程問題而停止派工，牆鐘 23090 秒、14 個 agent。完成兩條佇列的 4 個單位：`fd2_ail_set_alloc_fnptr`（行為修正：拿掉原版沒有的堆疊探測）、`fd2_blit_animated_tile_at_pos`（時序敏感，完整路徑）、`fd2_dpmi_lock_region`（2 個成員，行為修正）、`fd2_blit_sprite_with_decoded_pixels`（類別 6，4 個成員改成組語版與可攜 C 版，行為修正）；`fd2_check_char_status_immunity` 提出詞彙補充請求 1（函式改名 `fd2_check_char_is_flying`，審核通過並轉錄）後停在 `stopped`；其餘 16 個沒有派出。問題帳本第 1 則（請求 1 翻案）要求 `fd2_calc_magic_damage` 重看。
- 第二輪前半的實測（`run_report.py`，token 含快取讀取）：`fd2_ail_set_alloc_fnptr` 512 萬 token、工作 2928 秒、等待 1186 秒；`fd2_dpmi_lock_region` 723 萬、20825 秒、1061 秒；`fd2_blit_sprite_with_decoded_pixels` 3822 萬、21990 秒、1098 秒；`fd2_blit_animated_tile_at_pos` 1631 萬、4308 秒、5553 秒（等待多於工作）；請求 1 的審核 759 萬 token、897 秒。兩個約 6 小時的單位都是行為修正改到每個案例開機時都會進入的函式，照當時的規則各跑完整的 143 個案例並占滿 4 個 DOSBox-X 名額，`fd2_blit_animated_tile_at_pos` 的等待就是在等這些名額。
- 使用者決定（行為修正的整局差分）：送件前除了最短集合，對每個被修正的函式另跑進入它的最短 12 個案例；進入它的全部案例由下一個里程碑的完整案例集負責。已改 `cases.py select`（`--every` 換成 `--fixed`）、`verification.md` 與改寫者提示。
- 第二輪前半找到並修正的流程問題（各附測試；說明在 `tools/rewrite_run/problems.md`「改名紀錄」與 `rebuild_info/verification.md`）：
  - 函式被請求改名之後，workflow 的成員名單仍是舊名，`plan.py`（第 1 階段計畫的檢查）也因為已 commit 的單位名稱對不上而停下。現在 `rename.py` 把每次改名記進 `.scratch/src-ghidra-refine-run/phase3_renames.tsv`；單位沿用改名之前的名稱，成員是今天的名稱；審核者回傳 `renames`，workflow 更新之後派工用的成員名單。
  - 點名讀的是執行中的 Ghidra，主線改名後還沒接上的 worktree 會多出與自己無關的失敗。現在點名在這種 worktree 中先把收集到的名稱依改名紀錄換回這個 checkout 的寫法（以改名之前的 commit 實跑：失敗 2 個變 0 個）。
  - worktree 在改名之前跑出的區塊涵蓋結果、golden 結果與「只做靜態 review」的函式名，合併時先依改名紀錄換成新名再寫進主線。
  - 每個單位各加一列的四份清單（`tests/asm_align/functions.tsv`、`tests/timing/_index.md`、`tests/timing/snap/_index.md`、`tests/func_io/_index.md`）在 rebase 時必然衝突：`.gitattributes` 設成兩邊新增的列都保留。
  - review 紀錄的「已在某 commit 修正」寫雜湊，rebase 後會失效：格式改成以行為修正 commit 的訊息標題指認；`fd2_dpmi_lock_region`、`fd2_dpmi_unlock_region` 兩份紀錄已改。
  - 只用補拍快照的計數與輸入輸出差分規格仍要先 `snap` 一次：寫進 `verification.md` 與 `tools/timing/_index.md`。
  - `run_report.py` 把同一個 checkout 平行工作互等 DOSBox-X 名額的時間重複算成等待（等待比牆鐘還長）：改成重疊只算一次、自己占著名額時不算等待。
  - `test_merge_queue.py`、`test_plan.py`、`tools/classify_run/test_plan.py` 各有一處假設在有單位合併或改名之後不成立，已改。
- 第二輪前半觀察到、沒有改動的事實：`fd2_portrait_blink_animation_step`（隨 tick 的眨眼動畫）在 21 個案例中「有沒有進入」與主線名單不同，區塊涵蓋率版的時間差會改變這類函式的進入與否，名單以最新一次執行為準；`fd2_dpmi_lock_region`、`fd2_dpmi_unlock_region` 跑了全部案例而改變的區塊仍沒有被執行到，列在「只做靜態 review」。
- 第二輪續跑（workflow `wf_7ba354e0-05f`、`wf_a61062d7-cf4`、`wf_024340a6-df2`，`concurrency` 3）：再完成 6 個單位的兩條佇列（`fd2_check_char_status_immunity`、`fd2_score_spell_candidate`、`fd2_scatter_sprite_around_origin_with_random_offset`、`fd2_compute_equipped_stats_with_item_preview`、`fd2_calc_magic_damage` 的重看、`fd2_ai_score_item_use`），共 14 個單位已合併且已對齊；`fd2_walk_step_down`、`fd2_cycle_sprite_anim_with_bg_frames` 停在 `stopped`（worktree 保留），其餘 11 個沒有派出。里程碑還沒有跑到。
- 續跑中找到並修正的流程問題（問題帳本第 9～11 則）：worktree 把改名紀錄簽出成 CRLF 而讓點名當掉（`rename_log.py` 容許 CRLF、`.gitattributes` 指定 LF）；模擬差分的規格不能為以位址接收輸入陣列的參數提供內容（`emu.py` 的 `patch bufN+位移=HEX`）；Ghidra 中回傳 double 的 CRT 數學函式帶著不存在的回傳指標參數（15 個函式依 asm 改成回傳 EDX:EAX，`rebuild_info/equivalence/watcom_abi.md`「CRT 數學函式的 double 回傳」）。
- 續跑中回報、尚未解決的問題（等使用者決定方向）：
  - 編譯器（已由[第 79 張](79-original-compiler-verification.md)驗證，結論在 `rebuild_info/original_compiler.md`）：`fd2_walk_step_down` 與 `fd2_cycle_sprite_anim_with_bg_frames` 的改寫者回報的現象屬實。原版帶堆疊探測的遊戲函式是 Watcom C++ 編譯器 WPP386 的輸出（原始碼是 C 風格），沒有混用 WCC386 的跡象；建置用的是 WCC386，所以同一種寫法在重建版與原版會有系統性的指令差別（位元組比較的寬窄、`for` 迴圈的排列、enum 常數的寬度、重複字串的份數），對照表在該文件「兩個編譯器的差別」。WPP386 不接受 src/ 的 17 個檔，每一處要改的宣告記在 `tools/compiler_id/data/cpp_fixes.json`。
  - 組語函式的宣告（已由第 79 張驗證）：`fd2_update_palette_cycle_anim`、`fd2_rle_blit_sprite` 在 C 這一邊宣告成 `cdecl`（與 `#pragma aux … modify [eax ebx ecx edx]` 等效）時，34 個呼叫者中 29 個更接近原版、2 個變成完全相同；其餘手寫組語函式沒有逐一驗證。
  - 快速通道的缺口：機器碼 `ALL SAME` 的時序敏感函式不要求逐次呼叫計數，已走快速通道合併的 `fd2_blit_rectangle`、`fd2_blit_money_digit_sprite` 沒有計數規格，計數是否等於原版沒有驗過。
  - `fd2_cycle_sprite_anim_with_bg_frames` 的 worktree 有一個還沒合併的工具改動：`tools/timing` 的規格新增取 DAT 單筆資源的步驟（附測試）。
  - `fd2_ai_score_item_use` 的改寫者回報一次沒有重現的建置失敗：同一個 worktree 有模擬差分在背景執行時 `build_fd2.py` 印出 FAIL，立刻重跑通過，組語逐條比對關卡花了 126 秒（平常約 1 秒），成因未確認。
- 第 79 張已完成驗證（結論見上面「編譯器」一項）。使用者決定建置改用 WPP386（[第 80 張](80-build-with-wpp386.md)先規劃再實作），本票在第 80 張完成前維持暫停；手寫組語函式的誤判檢查與宣告由[第 81 張](81-handwritten-asm-recheck.md)處理；`fd2_walk_step_down`、`fd2_cycle_sprite_anim_with_bg_frames` 的 worktree 與分支仍保留。
- 續跑的起點（[第 80 張](80-build-with-wpp386.md)完成後）：建置已改用 WPP386、flat 記憶體模型，與原版相同；本票的試跑從頭重做，上面兩輪的實測值與「還沒做」的清單都是 WCC386 建置下的，只當參考。
  - 已合併並對齊的 15 個單位不必再試跑：它們已在 WPP386 建置下逐一重新驗證（[第 95 張](95-wpp386-revisit-merged-units.md)）。
  - 試跑的單位照「第二輪試跑的單位」的選法重新挑（扣掉已完成的），啟動前重跑 `plan.py` 與 `census.py`；`fd2_walk_step_down`、`fd2_cycle_sprite_anim_with_bg_frames` 保留的 worktree 是 WCC386 建置下的改寫，接回主線後依原版 asm 重看，不直接送件。
  - 改寫者的提示已指向 `rebuild_info/original_compiler.md`「原版的指令對應的寫法」與 `src_conventions.md` 的 enum 規定：指令與原版不同的地方來自寫法，不再有「兩個編譯器的差別」可以歸因。「續跑中回報、尚未解決的問題」的「編譯器」與「組語函式的宣告」兩項已由第 79～81、86～97 張解決；「快速通道的缺口」、`fd2_cycle_sprite_anim_with_bg_frames` worktree 中未合併的工具改動、`fd2_ai_score_item_use` 那次沒有重現的建置失敗仍待本票處理。
  - 手寫組語單位（類別 6）用到的內嵌組譯器限制已在 WPP386 下重測，見 ADR 0001。
- 第三輪試跑（WPP386 建置下從頭重做；workflow `wf_c90a56e2-6fc`、`wf_c02b7dc5-acd`、`wf_e35c2289-80d`、`wf_8eb9b19e-9c3`、`wf_9e77940d-efe`、`wf_ab5c9bcc-3b1`，`halt: strict`、`milestone` 9）：14 個單位全部完成兩條佇列，累計 25 個單位已合併並對齊（另 3 個已退出）。走到的路徑：重看並補計數規格（`fd2_blit_rectangle`）、時序敏感接續保留的 worktree（`fd2_cycle_sprite_anim_with_bg_frames`、`fd2_walk_step_down` 4 個成員）、補拍快照加 stub 效果的計數（`fd2_text_dialog_typewriter_loop`，經請求改名 `fd2_dialog_yes_no_prompt_loop`）、計算類多成員與模擬差分（`fd2_init_runtime_char_for_battle`）、手寫組語新寫組語版與可攜 C 版（`fd2_init_movement_range_floodfill` 3 個成員）、行為修正（`fd2_wait_for_input_with_idle` 等 6 個單位）、同檔相鄰（`fd2_cursor_move_up`、`fd2_cursor_move_down`）、只做靜態 review（`fd2_cast_spell_17_teleport`）、沒有 src/ 標頭（`fd2_cast_spell_11_ap_boost`）、12 個成員（`fd2_chapter_03_init`）、全域表改區域陣列的請求（`fd2_chapter_transition_menu`）、32 個成員並經 3 位改寫者交接（`fd2_load_save_and_init_engine`）。詞彙補充請求 4 則通過（`rebuild_info/records/requests/` 的第 2～5 則：新增 struct、函式改名、全域表改區域陣列、參數型別與區域表）。同時改寫的單位數各次執行依序是 4、4、3、2、1、1。里程碑在合併 21 個單位時實跑一次，全部通過。因問題停止派工後修正再續跑共 5 次。沒有走到的：合併佇列的 `conflict`、`rerun`、`full_path`（相鄰的兩個單位合併時沒有交集）、審核翻案。
- 第三輪的實測（`run_report.py`；token 含快取讀取，括號內是不含快取讀取）：14 個單位共 3.64 億 token（1,796 萬）、agent 工作 53,225 秒、另一次里程碑 14,469 秒與 450 萬 token。每個單位：單一成員、沒有行為修正也沒有請求的一般函式 210～380 萬 token、工作 513～1,593 秒（5 個）；有行為修正或請求的單一成員 810～3,210 萬、3,551～7,136 秒；12 個成員的章節初始化 1,020 萬、1,144 秒；3 個成員的計算類 4,580 萬、4,732 秒；時序敏感 240～2,360 萬、671～5,833 秒；手寫組語一組 3 個成員 3,670 萬、7,027 秒；32 個成員的單位 1.68 億、14,346 秒。各角色：改寫 3.10 億、合併 150 萬、Ghidra 對齊 3,310 萬、審核請求 1,560 萬（加上里程碑的 450 萬是 3.64 億）。等待合計 10,656 秒（工作的 20%）：等 Ghidra 對齊佇列 4,890 秒（幾乎都排在兩次各約 20 分鐘的請求審核後面）、DOSBox-X 名額 3,246 秒、Ghidra 腳本名額 1,086 秒、等審核 1,223 秒、合併佇列 211 秒。等待多於工作的只有 `fd2_cursor_move_up`（工作 928 秒、等待 1,801 秒，等的是請求審核占住的 Ghidra 對齊佇列）；本票列出的三種砍法（點名範圍、重複建置、完整案例集的頻率）都不是它的成因，所以沒有砍，這一個單位仍是等待多於工作。這與驗收條件「已依序砍到不再太慢」不同，待使用者確認。佇列每一步（`merge_queue.py times`，平均）：送件建置 95 秒、送件比對 7 秒、合併重建 82 秒、合併比對 90 秒、主線建置進快取 104 秒、Ghidra 腳本 13 秒、Ghidra 檢查 14 秒、存檔匯出 3 秒。
- 第三輪找到並修正的流程問題（問題帳本第 13～26 則，逐則寫明成因、修正的 commit 與已合併單位要不要重看；`problems.py check` 結束碼 0）：
  - 關卡：快速通道不要求時序敏感函式的計數（改成時序關卡不分路徑，送件檢查單位自己改寫的函式；`fd2_blit_rectangle` 重看補上規格）；送件沒有英文檢查（加上）。
  - 工具：Ghidra 一次只跑一支腳本，別的工作的長時間模擬讓建置關卡逾時（新增 `tools/ghidra_slot/`，先前沒有重現的那次建置失敗就是它）；計數工具驅動不了只能靠讀鍵離開的函式（stub 的效果）；合併與請求審核同時動主工作目錄（輪流）；成員簽章改變連帶改變已對齊呼叫者的反編譯結果（`finish` 回頭再比）；不經合併佇列改已對齊函式的標頭時 Ghidra 沒有跟上（重新寫入，並寫進關卡文件）。
  - 寫法規定：32 位元無號值與 enum 常數比大小要轉型才是無號跳躍（`tools/compiler_id/signedness.py` 掃描全遊戲 7 個函式 8 處，都不在已合併的單位）；`x > N` 與 `x >= N+1` 指令不同；對照紀錄的行號以合併當時為準。
- 使用者決定（時序關卡容許的兩種差別，都要判斷者逐處記錄、工具核對後只排除那一條指令，其餘仍須完全相等）：
  - 與別的函式共用的結尾：原版的遊戲 C 程式是一個編譯單位（`rebuild_info/original_compiler.md`「編譯單位」，235 個函式共用結尾、其中 35 個時序敏感），合併對象在 src/ 不在同一個檔時每次呼叫差一條 `JMP`。不改建置，以 `tests/timing/shared_epilogue.tsv` 與規格的 `epilogue` 排除。
  - 暫存器配置造成的一條 `MOV`：同一句 C 兩種編法，約 360 次編譯找不到自然的寫法重現原版，成因只有推論（`original_compiler.md`「暫存器配置造成的一條搬移」）。以 `tests/timing/register_move.tsv` 與規格的 `allocation` 排除，只有 `MOV` 可以記，而且要先試過寫法。目前記了 3 處：調查涵蓋的兩處，以及改寫者另記的 `fd2_animate_spell_impact_per_target` `0x1C5C1`（`MOV EAX,EDX`，不在那次調查的範圍，依據是改寫者試過的寫法）。
- 驗收的確認：全部 77 個已改寫函式的點名（`failures 0`）、`ghidra_align.py --only`（差異 0）、`english_check.py --only`（兩邊各 42 段、待處理 0）都是零差異。區塊涵蓋回報：每個單位送件時由改寫者檢查，改變的區塊沒有被執行到的函式都在 `rebuild_info/records/review/static_only.tsv`（目前 51 列，各有理由；其中 32 列來自 `fd2_chapter_transition_menu`：它把全域表改成區域陣列初值後資料區位移，連帶受影響而這次選中的案例沒有執行到的函式）。這項檢查由各單位的改寫者在送件時做，沒有另外複核。合併佇列的 `rerun`、`full_path` 在試跑中沒有發生，只由 `test_merge_queue.py` 的 `Queue` 測試驗證。
- 交給三張全量票的事項（不擋開跑）：
  - 計數規格的 stub 效果是固定值，回傳值隨引數改變的 callee 只能給同一個值；正式建置中還是可攜 C 的手寫組語函式（圖塊繪製等）在別的時序敏感函式的規格中要設成 stub，等第 63 張把它們改成組語版後可以拿掉。
  - 回傳 `uint8` 而呼叫端讀整個 `EAX` 的函式（`fd2_pathfind_to_destination`、`fd2_get_inventory_slot_item_id`、`fd2_check_keyboard_buffer_nonempty`）：它們的單位改寬回傳型別時，`finish` 會要求一併處理已對齊的呼叫者。
  - `fd2_animate_dialog_page_advance_collapse` 等 6 個還沒改寫的函式有條件跳躍號性與原版不同的地方（`python tools/compiler_id/signedness.py` 列出），改寫時改正。
- 三張全量票的推算（剩 471 個單位；試跑刻意挑難的單位，所以以種類分別估，token 含快取讀取，不含快取讀取的約占 5%）：
  - 第 36 張 371 個單位、437 個成員（31 個多成員、16 個有計算類成員）：多數是單一成員的一般函式，每個 200～400 萬；有行為修正、請求或多成員的 1,000～4,500 萬。以平均 800 萬估，約 30 億 token（範圍 15～45 億），agent 工作約 260 小時。
  - 第 64 張 57 個單位：每個 240 萬～2,400 萬，多數要補拍快照與寫計數規格。以平均 1,500 萬估，約 8.5 億（5～13 億），工作約 80 小時。
  - 第 63 張 43 個單位、61 個成員：每個要新寫組語版、可攜 C 版、計數與輸入輸出差分；兩次實測是 3,670 萬（3 個成員）與第二輪的 3,820 萬（4 個成員），單一成員的沒有實測。以平均 2,500 萬估，約 11 億（6～16 億），工作約 85 小時。
  - 合計約 50 億 token（26～74 億；不含快取讀取約 2.5 億）。牆鐘：`concurrency` 4 時改寫約 425 小時 ÷ 4、加兩成等待，約 130 小時；里程碑每合併 100 個單位一次，連結束共 5 次、每次約 4 小時；合計約 150 小時（6～7 天連續執行），不含因問題停下來修正的時間。這一輪 14 個單位停了 5 次，每次修正 0.5～3 小時；頭兩批（`limit` 25、50）預期仍會頻繁停下。
  - 平行數建議 4：DOSBox-X 名額上限是 4，等名額約占工作的 6%；Ghidra 只有一份，對齊佇列一次一個（每個單位 1～15 分鐘），再提高改寫的平行數只會讓單位排在佇列裡。
  - 開跑方式照先前的決定：`limit` 依序 25、50、100，前兩批 `halt: strict`，之後 `repeat`；每一批結束都看過回報再放下一批。超過推算 2 倍時停下（每單位平均：第 36 張 1,600 萬、第 64 張 3,000 萬、第 63 張 5,000 萬）。
- 第三輪每個單位的實測（票別／成員數／agent 數／token 含快取讀取／不含快取讀取／工作秒／等待秒）：`fd2_cast_spell_11_ap_boost` 36／1／3／210 萬／18 萬／513／0；`fd2_cursor_move_up` 36／1／3／220 萬／16 萬／928／1,801；`fd2_blit_rectangle` 64／1／3／240 萬／19 萬／671／0；`fd2_cycle_sprite_anim_with_bg_frames` 64／1／3／260 萬／17 萬／1,074／0；`fd2_cast_spell_17_teleport` 36／1／3／360 萬／19 萬／1,322／55；`fd2_cursor_move_down` 36／1／3／380 萬／32 萬／1,593／697；`fd2_wait_for_input_with_idle` 36／1／5／810 萬／63 萬／3,551／804；`fd2_chapter_03_init` 36／12／3／1,020 萬／43 萬／1,144／64；`fd2_walk_step_down` 64／4／3／1,880 萬／101 萬／3,354／2,611；`fd2_text_dialog_typewriter_loop` 64／1／5／2,360 萬／154 萬／5,833／2,340；`fd2_chapter_transition_menu` 36／1／6／3,210 萬／178 萬／7,136／637；`fd2_init_movement_range_floodfill` 63／3／5／3,670 萬／207 萬／7,027／607；`fd2_init_runtime_char_for_battle` 36／3／3／4,580 萬／138 萬／4,732／971；`fd2_load_save_and_init_engine` 64／32／6／1.68 億／543 萬／14,346／69。
- 使用者決定（2026-12-11）：（1）同意三張全量票的推算，第 36、63、64 張可以依「三張全量票的推算」的開跑方式開始；（2）`fd2_cursor_move_up` 等待多於工作的情形不另外處理——成因是請求審核與 Ghidra 對齊共用同一個佇列，不是本票列出的三種砍法能解決的，全量頭兩批的實測顯示等待仍然明顯時，再考慮把審核中讀 asm 的部分移出佇列。
