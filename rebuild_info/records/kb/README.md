# README.md

判斷者：agent
commit：491263cb0

## L3-23 11:9d465e9629da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從執行檔還原出 C 原始碼，用當年的開發環境重新編譯，在 DOS 下取代原檔遊玩 | repo rebuild_info/original_compiler.md；repo rebuild_info/verification.md；repo tools/fd2_build/build_fd2.py | 保留 | 其餘是作者的動機與感想，不含可查證的說法 |
| 行為與原版相同 | repo GLOSSARY.md；repo rebuild_info/records/review/static_only.tsv | 保留 | 「行為一致」的定義在 GLOSSARY；整局差分沒有走到的函式以靜態 review 確認 |

## L27-27 1:a6c034ba6f06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版行為一致，但檔案的位元組不會完全相同 | repo rebuild_info/verification.md；data FD2.EXE+0x0；run 原版 `FD2.EXE` 是 357,074 bytes，重建版 354,631 bytes | 修改 | 原寫「一模一樣」，容易誤會成檔案相同 |

## L31-36 6:d095be435f2b

commit：3d4bebe19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Watcom 的版本要是 9.5a，位置與環境變數 `WATCOM` | repo rebuild_info/crt/fid_match.md；repo tools/fd2_build/build_fd2.py | 保留 |  |
| DOSBox-X 執行 DOS 版的 Watcom | repo tools/dosbox_slots/dosbox_slots.py | 保留 | 固定位置 `C:\DOSBox-X\dosbox-x.exe` 也找得到，寫在 quickstart.md |
| 需要 Python 3.12 以上 | repo rebuild_info/quickstart.md；repo tools/asm_align/asm_align.py | 修改 | 原寫「Python 3」，沒有提到 capstone |
| `FD2.LE` 與 Ghidra 只有組語逐條比對需要，`--no-gate` 可略過 | repo tools/fd2_build/build_fd2.py:447-450；repo tools/asm_align/asm_align.py | 修改 | 原來沒有提 |
| `capstone` 只有組語逐條比對需要 | repo tools/fd2_build/build_fd2.py:425-431；repo tools/asm_align/asm_align.py:85 | 修改 | 原寫執行建置腳本一律要安裝；建置腳本只在做這項檢查時才載入用到它的模組 |

## L40-51 9:fb96c96fc8e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置的指令與產出的位置 | repo tools/fd2_build/build_fd2.py；run `python tools/fd2_build/build_fd2.py`，exit 0，產出 `workspace/fd2_build/exe/out/FD2.EXE` | 修改 | 補上 `--no-gate` |

## L53-61 5:1e24ec18ff2e

commit：0c816007c4c1b596fb9b735d87bc1c545e928cb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在遊戲資料夾的複本中取代 `FD2.EXE` 就能遊玩，編譯不需要遊戲資料檔 | repo rebuild_info/build_test/workflow.md；repo tools/fd2_build/build_fd2.py；repo rebuild_info/quickstart.md | 修改 | 原寫覆蓋原檔；差分測試以原檔為正解，不能取代。補上完整步驟的連結 |
| 95 版的 `FD2.EXE` 內含 DOS/4GW，98 版分成兩個檔 | ext 95 初版的 FD2.EXE，509,158 bytes，含 DOS/4G 的字串；data FD2.EXE+0x0；data DOS4GW.EXE+0x0 | 保留 | 98 版是 357,074 bytes |
| 以 98 版為對象還原；95 版的資料夾沒有 `dos4gw.exe` 時要複製過去 | repo rebuild_info/link/wlink_settings.md；repo rebuild_info/original_compiler.md | 修改 | 補上「那裡沒有」的條件 |
| repo 不含遊戲檔 | repo .gitignore | 保留 |  |

## L65-73 5:6b5a49f44cc9

commit：3d4bebe19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 成長數值網頁的連結、預覽圖與產生它的工具 | repo tools/growth_table/_index.md；repo docs/character-stat-comparison/fd2_growth_tables.html；repo docs/character-stat-comparison/growth_table_preview.png | 保留 |  |
| 網頁有三個分頁，列出每級成長最小與最大時的數值，可以選擇轉職的等級 | repo tools/growth_table/page.md:6-11；run 以 1512×850、深色主題重拍，與 `growth_table_preview.png` 逐像素相同 | 修改 | 補上網頁現在的內容 |

## L79-83 3:3177946f23e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1～6 章各有一頁不會顯示的索爾台詞，內容只有兩句 | repo cut_content/story.md；data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[3]；data FDTXT.DAT[4]；data FDTXT.DAT[5]；data FDTXT.DAT[6] | 修改 | 原寫「兩句輪流出現」；第 1、2、6 章是一句，第 3、4、5 章是另一句 |

## L87-98 8:6a577024c9b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩版只有三個資源檔不同；五個法術改名 | repo resource_info/version_diff.md | 保留 |  |
| 字模編號順延是法術改名的連帶結果，文字檔約兩成的位元組不同 | repo resource_info/version_diff.md:36-42 | 修改 | 原來沒有寫原因，看起來像另一項獨立的改動 |
| 索爾英雄職的台座拿掉 | repo resource_info/version_diff.md:63-81；repo resource_info/img/verdiff_figani_sol_hero_frame_a.png | 保留 |  |
| 哈諾魔戰士的待機圖補上 3 個像素 | repo resource_info/version_diff.md:83-99 | 修改 | 原來漏寫 |

## L102-117 10:b51a7b0c8269

commit：3d4bebe19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵人升級的四個原因：發給被打的一方、殘留的經驗、經驗值從 255 起、沒有成長資料 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2D6-0x1E2F2 fd2_process_xp_and_level_up_for_char；ghidra 0x10FDD fd2_init_runtime_char_for_battle | 保留 |  |
| 說明在 known_bugs 第 13 項 | repo program_info/known_bugs.md | 修改 | 連結改成直接指到該項 |

## L121-133 13:cde9a4047979

commit：3d4bebe19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/` 有 63 個 `.c` | run `ls src/*/*.c`，63 個檔 | 修改 | 刪去「正確」二字；`src/crt/crt.c` 已移除，64 改成 63 |
| 各資料夾的用途 | repo program_info/_index.md；repo resource_info/_index.md；repo rebuild_info/_index.md；repo libs/ailv3/ailv3.lib；repo tests/_index.md；repo chapters/_index.md；repo assets/_index.md；repo cut_content/_index.md；repo tools/_index.md；repo ghidra_snapshot/_index.md | 修改 | `resource_info/` 不含 FD2.LE 的結構；`rebuild_info/`、`tests/`、`assets/`、`tools/` 依現況重寫，刪去會過時的數量 |
| 11 個 LLLLLL 格式的 DAT | repo resource_info/overview.md:5-26 | 保留 |  |
| 改過 Ghidra 的 commit 帶重新匯出的快照 | repo docs/adr/0004-ghidra-state-as-versioned-text.md | 保留 |  |
| `ailv3.lib` 是從原版執行檔抽出並重建的 | repo tools/ail_extract/_index.md；repo rebuild_info/ail/_index.md | 修改 | 原寫「第三方 vendor lib」，看不出它的來源 |

## L137-143 7:9256108e093e

commit：3d4bebe19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `open_issues.md` 只列無法解決的問題，目前沒有 | repo open_issues.md | 修改 | 原寫「分 5 類列出」 |
| GLOSSARY、`docs/`、`docs/agents/` 與 ADR 的用途 | repo GLOSSARY.md；repo docs/README.md；repo docs/agents/issue-tracker.md；repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 修改 | 補上 `docs/agents/` |
| `workspace/` 是暫存區，`legacy/` 過時不引用 | repo CLAUDE.md:8-9 | 保留 |  |
| `.scratch/` 放規格與議題；`workspace/` 是工具的中間檔與輸出；兩個不進版控的資料夾 | repo docs/agents/issue-tracker.md；repo tools/_index.md；repo .gitignore | 修改 | 原寫 `workspace/` 只放 POC 與一次性測試，與建置產物的位置矛盾；沒有提到 `.scratch/`，也沒有說 `legacy/` 不在 repo 中 |

## L147-160 14:1f8139aec685

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各主題的閱讀起點 | repo program_info/overview.md；repo rebuild_info/quickstart.md；repo resource_info/save_format.md；repo rebuild_info/equivalence/_index.md；repo rebuild_info/build_test/playtest_bugs.md；repo rebuild_info/build_test/workflow.md；repo rebuild_info/src_conventions.md | 修改 | 編譯改連到 quickstart.md；實跑的兩件事分別連到各自的正本；「等價鐵則」改成「等價規則」 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| fd2_game_files | 遊戲檔的資料夾名稱，不是識別字 |
