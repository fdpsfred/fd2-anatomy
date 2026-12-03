# 35: 逐函式改寫試跑與測試策略試跑

Status: ready-for-agent
Blocked by: 34, 61, 62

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

- [ ] 六種單位各一個，在獨立的 git worktree 完成：找行為差異（有就獨立 commit 修正）、可讀性改寫與英文標頭、靜態 review 對照紀錄、依關卡驗證
- [ ] 排隊合併：合併前照關卡重跑建置與機器碼比對，主線同期改動有交集時重跑執行期測試；合併佇列寫入涵蓋名單、golden 函式名單與主線建置
- [ ] 合併後經 Ghidra 對齊佇列：腳本寫入簽章與 plate，改寫者處理區域變數、register 參數與 flow override，檢查 error bookmark 與呼叫慣例，存檔、匯出快照、commit
- [ ] 點名、Ghidra 對齊比對、英文檢查對這些函式零差異
- [ ] 一份詞彙補充請求走完提出、審核、改 header、轉錄、提出者續跑的流程
- [ ] 每個單位的 token、工作時間、各種等待時間與兩條佇列每一步的時間都有紀錄；等待多於工作時已依序砍到不再太慢
- [ ] 每個函式的區塊涵蓋回報都已檢查：改變的區塊有被執行到，或已列進「只做靜態 review」清單並附理由
- [ ] 三張全量票的推算（單位數、token、牆鐘、平行數）寫進 Comments，使用者已看過並同意開跑
- [ ] 流程中發現的問題已修正或寫成排定的議題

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
- 第二輪前半找到並修正的流程問題（各附測試；說明在 `tools/rewrite_run/_index.md`「改名紀錄」與 `rebuild_info/verification.md`）：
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
  - 編譯器：`fd2_walk_step_down` 與 `fd2_cycle_sprite_anim_with_bg_frames` 的改寫者各自回報原版的機器碼是 Watcom 9.5a 的 C++ 編譯器 WPP386 的輸出，不是建置用的 C 編譯器 WCC386。使用者要求先全面驗證、並檢查是否混用；驗證結果（主線 `abfc9d54` 的 src/，兩個編譯器都用建置的旗標 `-bt=dos4g -fp5 -fpi87 -3s -ms -zp4`，以主機版 `BINNT` 的編譯器逐檔編譯後與 FD2.LE 比對）：
    - 原版有 `PUSH n`／`CALL __CHK` 開頭的遊戲函式 540 個（另 101 個沒有這個開頭）。其中 186 個帶有只有 WPP386 會產生的特徵，沒有任何一個帶有只有 WCC386 會產生的特徵，其餘 354 個沒有能分辨兩者的寫法。
    - 特徵一，位元組與非零常數比較：WPP386 產生 `MOVZX r32, byte [mem]`／`CMP r32, imm`，WCC386 產生 `CMP byte [mem], imm`（原始碼不加轉型時）。原版有前者 190 處、後者 3 處，3 處都在沒有 `__CHK` 開頭的手寫組語函式（`fd2_update_palette_cycle_anim` 0x4DFE6、`fd2_pathfind_neighbor_step_with_tiebreak` 0x4E35B 與 0x4E385）。同一份 src/ 以 WCC386 編譯幾乎全是後者，以 WPP386 編譯逐檔的數目與原版相近（例：`input.c` 原版 17、WPP386 17、WCC386 0）。
    - 特徵二，for 迴圈的排列「`JMP` 到測試、遞增、測試、條件跳離、本體、`JMP` 回遞增」：原版 134 處，分布在 38 個有迴圈的檔；整份 src/ 以 WCC386 編譯是 0 處，以 WPP386 編譯在它編得過的檔是 87 處（同一批函式原版 93 處），逐檔數目多數相同（例：`btl_aitg.c` 11 對 11、`anisummn.c` 6 對 6、`chpost.c` 5 對 5）。WCC386 加上 `-od`、`-d1`～`-d3`、`-oa`、`-oc`、`-oe`、`-oi`、`-ol`、`-on`、`-oo`、`-or`、`-os`、`-ot`、`-ox`、`-s` 等選項都產生不出這個排列（以 `fd2_walk_path_animation_loop` 0x13488 實測，WPP386 不加選項時 34 條指令與原版逐條相同）。
    - 逐檔來看：有上述任一特徵的檔全部指向 WPP386；沒有特徵的檔是 `anidec.c`、`blitspr.c`、`pathfnd.c`（成員多為手寫組語）、`cursor.c`、`dpmi.c`、`noop.c`（兩個編譯器的輸出逐函式相同）、`table.c`、`spell.c`（沒有迴圈也沒有位元組比較）。沒有任何一個檔或函式顯示是 WCC386 編譯的，所以沒有混用的證據。
    - 先前「只有 WCC386 相同」的 4 個函式（`fd2_check_char_is_dead`、兩個章節事件、`fd2_chapter_29_post_action`）是原始碼寫法的差別：WPP386 對 `if (x)` 產生 `CMP byte [mem],0`、對 `if (x != 0)` 產生 `MOVZX`／`TEST`，原版兩種都有；`flags & 1` 以字面常數寫時 WPP386 的輸出就是原版的 `MOV AL`／`AND AL,1`／`MOVZX EAX,AL`。
    - WPP386 編譯這種不含 C++ 語法的原始碼，目的檔要求的預設程式庫與 WCC386 相同（`math387s`、`noemu387`），所以 `rebuild_info/crt/fid_match.md` 以「沒有連結 C++ 執行期程式庫」推論「純 C」並不排除 WPP386。
    - 還沒做：src/ 有 20 個檔不是合法的 C++（引數型別不符、少了宣告、語法錯誤），這些檔只比了原版與 WCC386；`#pragma aux` 的推論；改用 WPP386 的建置、baseline 與已合併單位的重新驗證。
  - 組語函式的宣告（改寫者的推論，未獨立驗證）：呼叫 `fd2_update_palette_cycle_anim`（0x4DFCC）、`fd2_rle_blit_sprite`（0x4E63D）的函式在原版不把 EBX 當作跨呼叫保留的暫存器，加上 `#pragma aux ... modify [eax ebx ecx edx]` 才得到原版的暫存器配置。
  - 快速通道的缺口：機器碼 `ALL SAME` 的時序敏感函式不要求逐次呼叫計數，已走快速通道合併的 `fd2_blit_rectangle`、`fd2_blit_money_digit_sprite` 沒有計數規格，計數是否等於原版沒有驗過。
  - `fd2_cycle_sprite_anim_with_bg_frames` 的 worktree 有一個還沒合併的工具改動：`tools/timing` 的規格新增取 DAT 單筆資源的步驟（附測試）。
  - `fd2_ai_score_item_use` 的改寫者回報一次沒有重現的建置失敗：同一個 worktree 有模擬差分在背景執行時 `build_fd2.py` 印出 FAIL，立刻重跑通過，組語逐條比對關卡花了 126 秒（平常約 1 秒），成因未確認。
