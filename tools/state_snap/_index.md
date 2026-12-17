# state_snap — 補拍狀態快照

`tools/timing`、`tools/emu`、`tools/func_io` 的起始快照有兩類：戰場的「待命」與「顯示移動範圍」（`tools/emu/battlesnap.py`），以及這裡依規格補拍的狀態快照。補拍規格由判斷者寫：從哪個存檔出發、送哪些鍵、在哪個檢查點拍、快照必須滿足哪些狀態檢查（依 asm 寫出的條件）。工具在兩邊各拍一張，檢查通過才寫出；三個工具每次使用前再檢查一次。原版那一張存進共用快取。另附涵蓋量測：戰場兩種快照實際會進入哪些時序敏感與計算類函式。

| 檔案 | 內容 |
| --- | --- |
| `state_snap.py` | 命令列與模組：`take` 依規格拍快照（原版取自共用快取，沒有或失效時才拍並存入），`check` 重做已拍快照的檢查；規格解析、狀態事實的讀取與檢查（`verify`，三個工具開快照時呼叫） |
| `frames.py` | 從快照 RAM 的堆疊還原呼叫鏈：哪些函式正在執行、每一層呼叫的堆疊參數 |
| `reach.py` | 涵蓋量測：在原版的戰場快照上實跑，列出每個時序敏感與計算類函式有沒有被進入；另以 `NoCallers.java` 標出原版到不了的函式 |
| `NoCallers.java` | Ghidra script（只讀）：依原版的參照圖判定一組函式中哪些從程式入口與資料中的指標都到不了，到不了的再在整個記憶體搜尋它的入口位址 |
| `test_state_snap.py` | 測試（見下） |

## 補拍規格

規格是 markdown 檔中的第一個 ` ```statesnap ` 區塊，放在 `tests/timing/snap/`（同一個情境的函式共用一份，清單見該資料夾的 `_index.md`）。快照名稱是 `ss_` 加規格在 repo 中的路徑（去掉 `.md`，`/` 寫成 `.`），例如 `ss_tests.timing.snap.battle_field_menu`，所以不同資料夾中同檔名的規格不會共用快照與快取鍵。每行一項，`#` 到行尾是註解：

| 寫法 | 意思 |
| --- | --- |
| `save 路徑` | 出發的存檔（相對 repo 根目錄），放進遊戲目錄當 `FD2.SAV` |
| `keys 排程...` | 按鍵排程，可寫多行、依序接起來；文法與整局差分相同（`tools/wgd/keyinj.py`：`gap=`、`rest=`、`+N`、鍵名、`NAME*K`、`sc_XX`） |
| `at K [unsettled]` | 在「已讀 K 個鍵」的檢查點拍，K 必須是排程的檢查點（下一鍵延遲至少 `rest`，或排程結尾）。預設要求檢查點穩定（`tools/wgd/decode.py` 的判定）；寫 `unsettled` 時不穩定的檢查點也接受，取下一鍵送出前的最後一張快照 |
| `stack 函式` | 這個函式必須在快照的呼叫鏈上；可寫多行 |
| `expect 名稱[+位移]:寬度 運算子 值` | 這個全域（寬度 1、2 或 4 byte，little-endian 無號）與值的比較成立；運算子 `==`、`!=`、`<`、`<=`、`>`、`>=`；可寫多行 |

至少要有一項 `stack` 或 `expect`。名稱依各邊自己的符號解析（原版取自 Ghidra，重建版取自 map）。

會抽亂數的等待（是／否確認框、對話、商店與教會的選單，見 `rebuild_info/verification.md`）每隔幾個 tick 就改變遊戲狀態，停在那裡的檢查點不會判定為穩定，要寫 `unsettled`；這時兩邊的亂數種子與隨 tick 推進的動畫相位可能不同，計數只比兩邊指紋相同的呼叫。不抽亂數、可以穩定的等待有戰場待命、顯示移動範圍、戰場指令選單、城鎮地點選單、出戰編成畫面與標題選單。

驅動呼叫在模擬器中執行，模擬不了的地方會停下：DOS 檔案 I/O（INT 21h，例如以 `fd2_load_dat_resource` 載入 BG.DAT、FIGANI.DAT 的過場）與以 INT 16h 讀鍵都停在那條指令（`swi`），BIOS tick 不前進，讀 tick 的忙等會一直空轉到步數上限。所以要計數的函式，快照要拍在它載入資源之後、驅動的範圍不含讀鍵與等 tick 的迴圈（等 tick 的函式可以列為 `marker`）。

## 拍攝與檢查

`state_snap.py take 規格.md... [--sides orig,rebuild]`

- 快照寫在 `workspace/state_snap/snap/<邊>/<名稱>.ram.gz` 與 `.json`，三個工具都從這裡讀。邊的準備與 `timing.py snap` 相同（`rebuild` 從目前的 src/ 建置，`c` 是 `-DFD2_PORTABLE_C` 版，或 `名稱=EXE,MAP`），EXE 與 map 放在同一個邊的目錄；換了 EXE 時舊快照整批刪除。
- 每邊以 `tools/wgd/dosrun.py`（固定 cycles、turbo、送鍵 TSR）執行排程，`tools/wgd/decode.py` 判定檢查點，取該檢查點的代表快照；以 `tools/emu/layout.py` 驗證重定位，讀出狀態事實並檢查。不符就失敗，不寫出。
- 狀態事實：已讀鍵數（必須等於 `at`）、BIOS tick、呼叫鏈上的函式（`frames.py`；以各函式的靜態入口位址記錄，不記名稱，檢查時才把規格中的名稱解析成入口，所以 Ghidra 改名後重讀的事實不變）、每個 `expect` 全域的值。`.json` 另記下規格區塊原文、EXE 的 SHA-1、物件配置與重定位檢查、檢查點的 tick 與判定（`settled` 或 `unsettled`）、`tools/wgd` 讀出的遊戲狀態。
- 使用前的檢查（`verify`；`timing.Snap`、`emu.Side` 開補拍快照時呼叫，`func_io` 經 `timing.Snap`）：快照是這個工具這一邊現在的 EXE 拍的（SHA-1 相同；所以工具自己建置的重建版必須與拍攝時的是同一支）、拍攝時的規格區塊與現在的相同、重讀的狀態事實與拍攝時記錄的完全相同、檢查全部通過。任一項不符就拒絕，訊息列出哪一項。

`state_snap.py check 規格.md... [--sides ...]` 只重做使用前的檢查。

## 呼叫鏈（`frames.py`）

快照只有 RAM、沒有暫存器，呼叫鏈從返回位址還原：堆疊 `[stack_low, stack_top)`（原版是 `data_crt_stk_check_stack_limit`、`data_crt_bootstrap_esp_at_entry`，重建版是 `_STACKLOW`、`_STACKTOP`）中指向 code 物件、而且前一條指令是 `CALL`（`E8 rel32` 或各種長度的 `FF /2`）的 dword 是候選。從最高的候選開始，下一層是更低的候選中、位在這次 `CALL` 的直接目標函式裡的最高一個；`CALL` 是間接呼叫（無法驗證目標）或下面沒有位在被呼叫函式裡的候選時，鏈就結束。所以鏈上每一層都是一個 `CALL`，其被呼叫者是下一層所在的函式，堆疊上殘留的其他返回位址進不了鏈。

快照沒有 ESP，不知道活著的框架在哪裡結束：已經返回、但堆疊格還沒被覆寫的框架，若位在被呼叫的函式裡也會連上（通常是正在執行的函式最近一次呼叫，或同一函式更深一層的呼叫）。從最外層到遊戲停著等待的迴圈都是活的，最深的幾層可能是這種殘留；規格的 `stack` 檢查寫遊戲停著的函式，不寫最深的幾層。

遊戲函式以堆疊傳參數（`rebuild_info/equivalence/watcom_abi.md`），一層的第 i 個參數是返回位址上方第 i 個 dword。計數規格以 `frame:函式:I` 取用（`tools/timing/_index.md`），值在執行前從快照讀出。驅動呼叫的 ESP 在堆疊上限下 0x100；呼叫鏈若深過這 0x100 bytes，指向鏈上框架的指標參數所指的內容可能被驅動呼叫的堆疊蓋過，規格要以實跑確認。

## 原版那一邊的共用快取

namespace `state_snap_original`，key 是快照名稱，內容是 `.ram.gz` 與 `.json`。指紋：

- 原版執行的輸入（`tools/wgd/origcache.py` 的 `inputs`）：原版 EXE、遊戲檔、存檔內容、排程（鍵流與 `rest=`）、送鍵 TSR 與工具鏈、`dosrun.py` 與 DOSBox-X、cycles 與 turbo、解碼程式與它從 src/ 取的符號配置。
- 規格區塊原文（區塊外的說明文字不算）。
- 拍攝與檢查快照的程式：`state_snap.py`（取執行的部分，去掉只負責快取與命令列的頂層定義 `NOT_RUN`）、`frames.py`、`tools/emu/layout.py` 與它用的 fixup 解析。
- 狀態事實讀的原版符號：堆疊上下限、每個 `expect` 全域與每個 `stack` 函式的位址、所有函式的入口位址（呼叫鏈以它們切分函式；只取位址、不取名稱，所以規格沒有點名的函式改名不會使保存的快照失效）、`__GETDS` 的位址。

規格、存檔、排程任一項改變，原本保存的快照就不再被取用，工具重拍並存入。拍到的快照要先通過檢查才存入；拍攝期間指紋輸入改變了就不存入；DOSBox-X 名額上限超過 4 時不拍（理由同整局差分的原版結果快取）。重拍不會逐 byte 相同（BIOS tick、堆疊、畫面緩衝不同），所以保存的是固定的一份。取自快取的另有 `cached_<名稱>.json` 記下出處。

## 涵蓋量測（`reach.py`）

`python tools/state_snap/reach.py [--chapters 1-30]`，輸出在 `workspace/state_snap/reach/`。用到的原版戰場快照（`--chapters` 與下面計數規格用到的章）由它自己以 `timing.py` 的拍法取得（共用快取有就直接取），不假設暫存區已有快照。

- 對象：判斷者紀錄（`rebuild_info/records/functions/`）中「時序敏感」或「計算類函式」第一項為「是」的函式，全部以 `track 函式 seq` 追蹤。
- 驅動：遊戲在兩種戰場快照中停在不同的迴圈（快照的呼叫鏈確認），驅動呼叫是該迴圈每個 tick 的工作，依原版 asm 寫在 `REACH`：
  - 待命停在 `fd2_game_main_loop > fd2_wait_for_input_with_idle`（0x11AA8）：每圈呼叫 `fd2_update_palette_cycle_anim`，tick 改變時呼叫 `fd2_composite_battle_frame(0)`；它拿 tick 和快照前一圈存下的全域比，直接呼叫這個迴圈通常不會重畫，所以改為依序驅動這兩個呼叫。
  - 顯示範圍停在 `fd2_player_action_menu_loop > fd2_wait_input_with_status_panel_repaint(char_idx)`（0x18B84）：它把上次的 tick 放在 ESI，驅動呼叫以 0 進入，所以第一圈完整重畫（圖塊、游標、角色、小狀態面板、地形面板、拷到畫面）；鍵盤檢查讀 BIOS 緩衝區（0x10620，不用 INT），緩衝區是空的，之後一直空轉到步數上限。`char_idx` 是快照中這次呼叫自己的參數。
  - 另把 `tests/timing/` 中只用戰場快照的計數規格也跑一次（加上全部追蹤）。
- 「進入」：CallCount 記到這個函式的一次呼叫（返回的 `C` 行，或驅動停下時還沒返回的 `O` 行），也就是 PC 到了它的入口。不用逐函式的指令計數：那是把每條指令算給入口在它之下最近的函式，Watcom 函式會跳進別的函式的共用 epilogue，被跳進的函式會被誤算為有執行。進入不代表它的每條路徑都走過。
- 原版到不了（`NoCallers.java`）：從根（程式入口點，以及入口被函式以外的位址引用的函式，即資料中的指標，例如呼叫表）沿著參照圖（函式本體內任何種類的參照到另一個函式的入口）走不到；Ghidra 不會為沒定義型別的資料建參照，所以到不了的函式再在整個載入的記憶體搜尋它的入口位址（4 byte little-endian），找得到就不算到不了。
- 輸出：`found.json`（來源 → 函式 → 進入它的快照）、`no_callers.tsv`、`reach.json` 與 `reach.tsv`（每個函式一列：種類、哪些來源進入它與幾張快照、是否原版到不了、呼叫者）。

## 測試

`python tools/state_snap/test_state_snap.py -k Unit`：不需要 DOSBox-X 與 Ghidra，約 15 秒。以手造的快照（code 物件中的 `CALL`、堆疊上活的與殘留的返回位址、全域、BIOS 資料區）與暫存的共用快取檢查：

- 呼叫鏈：殘留的返回位址與不在 `CALL` 之後的值被排除、間接呼叫結束鏈、各層參數、每種長度的 `FF /2`；殘留框架在被呼叫函式裡時會連上（上一節的限制）。
- 規格：`tests/timing/snap/` 的規格都能解析；名稱依路徑、不同資料夾同檔名不同名、repo 外的規格被拒絕；各種寫錯的規格被拒絕（沒有存檔、存檔不存在、`at` 不是檢查點、運算子或寬度錯、沒有檢查、排程錯等）；每條檢查規則與每個運算子。
- 使用前的檢查：別的 EXE、拍攝後改過的規格、RAM 與記錄不符、以不通過的狀態寫出的紀錄都被拒絕；函式改名後重讀的事實不變、檢查照樣通過，呼叫鏈顯示新名稱。
- 共用快取：第一次拍並存入、第二次取自快取不再拍、兩個目錄的檔案相同；規格區塊（檢查、檢查點、排程、按鍵）、存檔內容、`state_snap.py` 執行的部分、`frames.py`、檢查的全域位址、函式入口移動、規格點名的函式換成別的入口逐項改變都使保存的快照失效，區塊外的說明文字、註解、只負責快取的定義與規格沒有點名的函式改名不會；拍攝失敗不存入；名額上限超過 4 不拍。
- 三個工具：`frame:` 項的值與錯誤寫法、`timing`／`func_io`／`emu` 規格中的 `snapshot 規格.md`（emu 後一行 `snapshots` 仍取代前一行的章）、emu 的補拍快照路徑。
- 量測的簿記：追蹤的加入不重複既有的 `track`、`marker`、`stub`（沒有 `track` 行時也一樣）；`C`、`O` 行的讀取；表格的到不了判定（有裸指標就不算）；判斷者紀錄的讀取。

不加 `-k Unit` 另跑實跑（需要 DOSBox-X、Watcom、LLVM 與開著 FD2.LE 的 Ghidra），快照拍在測試自己的目錄、原版存進測試自己的 namespace：以 `tests/timing/snap/battle_field_menu.md` 拍原版（第一次拍並存入、第二次取自快取且逐 byte 相同），從目前的 src/ 建置並拍重建版；兩邊都通過檢查、檢查點穩定；兩邊 `frame:` 取到的第一個參數所指的 16 bytes 都等於原版的選單選項範本（位址取自 Ghidra 標籤 `data_fd2_ui_field_command_menu_options_template`；重建版沒有這個全域，這 16 bytes 是 `fd2_field_command_menu_loop` 區域陣列 sprite_groups 的初值）；兩邊各呼叫一次 `fd2_close_settings_dialog_with_slide` 都執行完並比到；原版的計數輸出取自快取時，報告（`original` 欄以外）與輸出（牆鐘毫秒欄以外）都和兩邊都跑時相同；`emu` 與 `func_io` 開得了這張快照；規格改過後使用被拒絕；檢查不通過的拍攝不寫出快照。
