# tests/ — FD2 測試架構

兩層測試，各自獨立建置與執行：

## 一、決定論 playthrough 整合測試（主力）

用腳本 scancode 驅動重建版遊戲在 DOSBox-X silent 全自動跑真實內容，在邏輯檢查點擷取
framebuffer + 遊戲狀態，對照 golden 與 KB 推導的期望值。這是行為等同原版的主要驗證手段。

- 程式：`tests/play/`（`replay.c` / `capture.c` / `playharn.h`，只進 replay build）。詳見
  `tests/play/_index.md`。
- 工具：`tools/fd2_play/`（`build_replay.py` / `run_play.py` / `compare.py` / `expect.py` /
  `run_all.py` …）。詳見 `tools/fd2_play/_index.md`。
- 執行：

  ```
  python tools/fd2_play/build_replay.py          # 編 FD2RP.EXE（src + -DFD2_REPLAY + tests/play）
  python tools/fd2_play/run_play.py --scenario <name>
  python tools/fd2_play/run_all.py               # 跑整個 regression 套件
  ```

- 每個改動只跑進入受影響函式的場景（`run_all.py --changes compare.json`），依據是 `tests/play/functions/` 的
  golden 函式名單；整套只在里程碑跑。名單、挑選規則與寫入流程見 `tools/fd2_play/_index.md`「golden 函式名單」。

### 測試存檔

`tests/saves/`：使用者的各章城鎮存檔（`town/`）與由它產生、經原版與重建版雙邊載入驗證的 30 章戰場起點存檔
（`battle/`），是整局差分的起點。詳見 `tests/saves/_index.md`。整局差分（`tools/wgd/`）長期留存的按鍵排程在
`tests/wgd/`，詳見 `tests/wgd/_index.md`。函式級模擬差分（`tools/emu/`）的驗收規格在 `tests/emu/`，詳見
`tests/emu/_index.md`。逐次呼叫計數（`tools/timing/`）的驗收規格在 `tests/timing/`，詳見
`tests/timing/_index.md`。手寫組語 C 版的輸入輸出差分（`tools/func_io/`）的驗收規格在 `tests/func_io/`，詳見 `tests/func_io/_index.md`。組語逐條比對關卡（`tools/asm_align/`）的判斷者紀錄（函式名單與版面差異例外紀錄）在
`tests/asm_align/`，詳見 `tests/asm_align/_index.md`。

## 二、凍結 logic regression net（純計算地基）

只保留 callee ≤2、純函數、無 spy、不碰 `0xA0000`/AIL/BIOS 的 leaf 測試，當 determinism /
存檔加解密 / 查表這三類基礎的回歸防線。不再隨新 function 擴充。

| 測試檔 | 受測 src | 內容 |
|---|---|---|
| `battle/btlrng.c` | `src/battle/battle.c` | `fd2_advance_rng_state`（亂數遞推的決定論，replay 系統的時序基礎） |
| `save/savecsum.c` | `src/save/save.c` | `fd2_save_compute_checksum` + `fd2_save_crypt_buffer`（byte-sum 與 involution 串流加密，FD2.SAV round-trip 基礎） |
| `table/table.c` | `src/table/table.c` | item/spell/enemy/char/job/movement 等表查詢 accessor（含越界邊界） |

- 執行：`python tools/code_emit/build_test.py`（末行應為 `Results: N passed, 0 failed`）。
- 只在相關時跑：`build_test.py` 不論 `--only` 都要編譯整個 src/，所以單元測試整個跑或整個不跑。`python tools/code_emit/unit_scope.py check compare.json [--run]` 依機器碼比對結果與原始碼的改動判斷：改動碰到受測函式或它們讀的表、或改了 `src/include/` 或測試建置的輸入才跑，規則見 `tools/code_emit/_index.md`。
- 編譯器與編譯旗標與正式建置相同：每個 src 檔用正式建置給它的編譯器（`tools/fd2_build/build_fd2.py` 的 `file_cc()`），測試檔用正式建置的預設編譯器；`build_test.py` 把 `build_fd2.py` 給每支編譯器的旗標（`CC_CF`）填進 `dosbox.conf` 中該編譯器那一行的 `@PRODUCTION_CF@`（經 `WCC386`、`WPP386` 環境變數傳給編譯器），測試測到的是正式建置的機器碼。src/ 仍由測試建置自己編譯，不重用正式建置的 .obj：測試建置要以 `-Dmain=fd2_main` 編 `life/main.c`，而且 `testglob.c` 的 stub 要與 src/ 的 .obj 一起連結。
- 期望值是照原版組語寫出的數值，每個都註明所依據的原版 asm 位址：表查詢以原版的乘數寫出位移（例如道具效果表第 100 筆是表的起點加 `100 * 0x17`），不寫成 `&table[i]`（那樣筆長在 src/ 改錯時測試會跟著錯）；道具效果表另外檢查存取函式對第 0 筆回傳的就是表的起點（`&table[0]`），且第 0 筆的 `type`、`ap`、`ht`、`price` 等於原版 0x602AD 起的 byte（`01`、`0A 00`、`5F 00` 與 0x602C0 的 `32 00`），表的起點或欄位位移改錯時會在這裡失敗；兩張指標表直接讀原版表中的一筆，比對它指向的位置與內容，不寫入表；亂數釘住從種子 0 出發的 `0x80A4`、`0x85C0`；加解密釘住金鑰串流。`fd2_get_orphan_packed3_table_entry` 在原版沒有呼叫者，它的三個測試是唯一的執行期檢查，不算關卡的必要條件；其中一個檢查第 99 筆是原版 0x602AA 的 `35 19 0B`、表長是 300 byte（`0x602AD - 0x60181`）。

## 退役：舊 per-function spy 單元測試

繪圖 / 走位 / 音效 / 戰鬥分派計數 / 各章 init·end / dialog 等高層 orchestrator 的 per-function
spy 單元測試已退役到 `legacy/tests_unit_spy/`（保留可追溯）。它們靠 link-time spy —— 在共享的
`testglob.c` 內以同名 stub 覆蓋真函數來觀察呼叫；當對應 function 全部正式 emit 後，stub 與真
body 形成 Watcom W1027 redefinition、且跨套件互相堆疊而集體失效（即舊 open_issues #32/#33 的
coordinated-landing，其 Phase 3「斷言重寫」隨退役一併作廢）。這些 domain 的覆蓋改由第一層的整合
scenario 承擔。新文件不引用 `legacy/`。

## 基礎建設（兩層共用或第二層用）

| 路徑 | 用途 |
|---|---|
| `include/testharn.h` | 測試框架巨集（`ASSERT_EQ` / `ASSERT_NE` / `ASSERT_MEM_EQ` / `RUN_TEST` / `SUITE_BEGIN` / `SUITE_END`） |
| `testmain.c` | 唯一 `main()` 與計分全域，依序呼叫各 logic-net runner（呼叫清單由 `genbuild.py` 自動維護） |
| `testglob.c` | logic-net 連結所需的共用 fake 全域與 stub（仍含退役套件用的 stub，無害；redefinition 為 W1027 警告，不影響 leaf 測試解析到真函數） |
| `genbuild.py` / `naming.py` / `where.py` | 掃 `src/` 與 `tests/` 重生 `build.bat` / `test.lnk` / `testmain.c`，以及 `dosbox.conf` 中每支編譯器一行的 `set <編譯器>=@PRODUCTION_CF@ -i=E:\include`（嚴禁手改這些生成的內容）；正式建置給個別 src 檔的編譯器與另加的編譯旗標（`tools/fd2_build/build_fd2.py` 的 `FILE_CC`／`DEFAULT_CC`、`FILE_CF`）由 `genbuild.py` 寫進該檔的編譯行 |
| `dosbox.conf` | DOSBox-X 設定的模板：autoexec 只 mount + 設環境，再呼叫 `build.bat`；每支編譯器一行 `set <編譯器>=@PRODUCTION_CF@ …`（由 `genbuild.py` 產生），標記由 `build_test.py` 換成正式建置給該編譯器的旗標，不能直接拿來執行 |
| `dosbox_dbg.conf` | 前者的可視 debug 變體（`output=surface` 非 silent）：mount 後直接跑已建好的 `out/TEST.EXE` 供人工觀察，未被自動化工具引用 |

新建或移除 logic-net 測試檔後，跑 `python tests/genbuild.py --apply` 重接 build，再 `build_test.py` 過 gate。
