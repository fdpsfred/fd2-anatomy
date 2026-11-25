# base_composite_area
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一組列舉常數 `enum composite_area_geometry`，放在 `src/include/gfx.h`（src/gfx/ 子系統；Ghidra 型別放 `/fd2/gfx`），緊接在 `enum battle_view_geometry` 之後。這是基礎詞彙：過場演出（戰鬥演出、法術演出、轉職、結局）用的 640 寬合成區。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| COMPOSITE_AREA_PITCH | 2 × SCREEN_WIDTH（0x280） | 合成區的列距：相鄰兩列起點相隔 640 byte，一列並排兩個 320 寬的畫面。用在繪製函式的列距引數，以及「往上、往下 n 列」的乘法 |
| COMPOSITE_AREA_SIZE | COMPOSITE_AREA_PITCH × SCREEN_HEIGHT（0x1F400） | 640 × 200 合成區的總 byte 數。用在配置合成區與整塊清除 |

合成區是過場函式自己以 malloc 配置的離屏緩衝區，不是全域：例如 0x2A355 `PUSH 0x1f400` 後 malloc、回傳值放在 EDI（0x2A362），之後每個畫格以 0x2A45D `PUSH 0x1f400` 的 memset 清成 0，把背景、人物畫到 EDI 上（列距引數 0x2A3EF、0x2A40A 的 0x280），再以 `fd2_blit_rectangle` 把其中 320 × 200 的範圍複製到畫面（0x2A423-0x2A43D：列數 0xC8、每列 0x140 byte、來源列距 0x280、來源 EDI、目的列距 0x140、目的 0xA0000）。一列 640 byte 裝得下兩個畫面：左半邊從基底起、右半邊從基底加 0x140 起（0x29D92 `LEA EDX,[EDI+0x140]`），滑入滑出的畫格把來源起點逐格平移 0x20 byte（0x29CE0-0x29CE7：計數左移 5 加基底），於是畫面上看到兩個畫面之間的水平捲動。列數是 200：兩個半邊都只畫 0xC8 列，0x280 × 0xC8 正好是配置與清除用的 0x1F400。

兩個常數值寫成由畫面幾何組成的運算式（base_screen_dimensions 的 SCREEN_WIDTH、SCREEN_HEIGHT），值與原本的字面值相同。名稱用 COMPOSITE_AREA_ 而不是 WORK_AREA_：後者已是戰場畫面工作區（列距 0x1C8）的名稱（base_work_area_geometry）。只取列距一個名稱、不另取「寬」：程式中 0x280 只出現在列距的位置（繪製函式的列距引數），沒有任何一處把 640 當成每列複製的 byte 數或欄數上限。

每一組的寫法依「這個位置在被呼叫函式中的角色」決定：

- `fd2_blit_rectangle`（0x11EB0）第 2 個引數（目的列距）與第 4 個引數（來源列距）、`fd2_blit_indexed_sprite`（0x2935B）第 4 個引數、`fd2_rle_blit_sprite`（0x4E63D）第 5 個引數、`fd2_step_figani_pose_animation`（0x2B9A1）第 4 個引數、經 0x523B9 的處理函式表間接呼叫的法術演出階段處理函式的第 4 個引數：都是「與這個呼叫同時推入的緩衝區位址」的列距，那個位址是合成區基底或基底加一個位移，寫 COMPOSITE_AREA_PITCH。第 1 階段的說明有「目的緩衝區列距」「來源列距」「目的地列距」「第 4 個參數」等寫法，差別只在合成區是來源還是目的、以及說明的詳略，全部同義。
- malloc（0x36D16）的大小與 memset（0x375C0）的長度 0x1F400：COMPOSITE_AREA_SIZE。

裁決的幾處：

- `fd2_play_spell_cast_sequence` 的合成區比 0x1F400 大：0x2A95F `PUSH 0x2a300` 後 malloc，回傳值放在 ESI（0x2A96C）。0x2A300 = 0x280 × 270，仍是列距 0x280 的版面，只是多 70 列；這個函式把繪製目的放在基底加 0x4BA0（0x2AC4A 存進 [ESP+0x128]，0x2AC5E-0x2AC65 加上 ESI），再以「震動列數 × 0x280」上下移動（0x2AE28-0x2AE40 以移位算出 ×0x280），所以需要上下的餘裕。`fd2_animate_spell_hit_cinematic` 收到同一個緩衝區（0x2B03F `PUSH ESI`），把目的放在基底加 0x49C0（0x2BA4F），閃爍時往上一列（0x2BB74-0x2BB85 以移位算出旗標 × 0x280）。這兩個函式的 0x280（31 筆與 14 筆）都是這個較高合成區的列距，寫 COMPOSITE_AREA_PITCH；COMPOSITE_AREA_SIZE 只是 640 × 200 那一種合成區的大小，0x2A300 不屬於本單位（見「交出的事項」）。
- 0x1F400 的緩衝區不只以列距 0x280 使用。`fd2_execute_combat_hit_cinematic` 在命中的震動畫格把同一個緩衝區（第 5 個參數）當成列距 0x190 的版面：0x29A78 `PUSH 0x190`、0x29A7D-0x29A84 目的是緩衝區加 0x3EA8，0x2985E `PUSH 0x190` 當 `fd2_blit_rectangle` 的來源列距；`fd2_play_figani_char_intro_animation`（0x28910 `PUSH 0x140`、0x28915 `PUSH EBP`）、`fd2_play_game_ending_cinematic`（0x2C03A-0x2C03F）、`fd2_play_final_chapter_30_ending`（0x2C6A5-0x2C6AA）在演出的後段把它當成 320 寬的緩衝區，只用前 0xFA00 byte。這三個函式都先以 0x1F400 配置（0x287F4、0x2BD44、0x2C551），並把緩衝區交給以列距 0x280 使用它的 `fd2_play_char_intro_zoom_anim`（0x288E4、0x2C66B 的第 5 個引數）或自己以 0x280 使用（0x2BF74、0x2BFAF），所以配置大小的意義仍是 640 × 200 合成區，寫 COMPOSITE_AREA_SIZE。`fd2_execute_summon_spell_cast` 是第四個：合成區在 ESI（0x28097 `PUSH 0x1f400` 後 malloc、0x280A4 `MOV ESI,EAX`），滑入與滑出兩個迴圈以列距 0x280 使用它（0x281AF、0x281BF、0x281E2 與 0x28221、0x28231、0x28251：先把 EBP 的 320 寬快照複製到 ESI、目的列距 0x280，再以列距 0x280 把圖畫到 ESI 加位移，最後以來源列距 0x280 複製到畫面，0x281B5、0x281D0、0x281F2、0x28227、0x2823F、0x28261 是這些呼叫）；之後的畫格迴圈改以 0x282DB-0x282E2 `PUSH 0xfa00`、`PUSH EBP`、`PUSH ESI` 的 memcpy 把 64000 byte 的快照複製進 ESI，再以列距 0x140 繪製（0x282EC-0x282F4）並以來源列距 0x140 複製到畫面（0x28306-0x28316），結尾的閃爍迴圈相同（0x2838E-0x283D6）。它的配置大小同樣寫 COMPOSITE_AREA_SIZE，滑入滑出階段的 0x280 寫 COMPOSITE_AREA_PITCH。0x190 與 0x3EA8 不是本單位的值（見「交出的事項」）。
- `fd2_open_tactical_overview_zoom` 0x2002A `MOV dword ptr [ESP+0x20],0x280` 不是列距：這個區域變數在 0x2014E-0x20161 乘畫格序號、除以 7、加 0x80 後在 0x20166 `PUSH EAX` 推入，是 0x1F558 的第 3 個引數（縮放步長，定點數；這個呼叫共 4 個引數，0x201A7 `ADD ESP,0x10`：0x2014A 推第 4 個，0x20184、0x201A1 推第 2、第 1 個；第二個呼叫點 0x20309-0x20363 相同，步長在 0x20325 推入），地圖高超過 0x28 格時改成 0x380（0x20055-0x20063）。它與 0x380 是一對縮放係數，退回 rest_ui_menu_menufld。

src/ 中以乘法寫出的 `* 0x280`（`src/anim/anicine.c` 第 1363、1385 行、`src/anim/anispell.c` 第 697、717 行）在 asm 是移位與加法（0x2BB74-0x2BB85、0x2BC84-0x2BC95、0x2AD85-0x2AD96、0x2AE28-0x2AE40：×5 再左移 7），沒有立即數，所以不是候選紀錄；它們的意義是「n 列 × 合成區列距」，與必要候選是同一個字面值、同一個意義，套用清單一併換成常數名。

## 型別、長度、邊界與依據

- 兩個常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這個 enum，所以沒有 `/* enum composite_area_geometry */` 註記，也不影響任何版面。Watcom 9.5a 把 enum 常數當立即數，與原本的字面值產生相同的指令，FD2.EXE 不變。
- 本單位的常數沒有用在比較：105 筆 0x280 都是 `PUSH 0x280`（呼叫引數），15 筆 0x1F400 都是 `PUSH 0x1f400`（malloc 與 memset 的引數），所以沒有「enum 常數用在有號比較時要轉型」的地方。四處 `* 0x280` 乘法的另一個運算元是旗標（0 或 1）或 −3～0 的列數，乘積取低 32 位元，號性不影響產生的指令（原版是移位與加法）。
- 列距 0x280：0x29D4D-0x29D66 把 320 × 200 的畫面快照複製到合成區（列數 0xC8、每列 0x140 byte、來源列距 0x140、目的列距 0x280、目的 EDI）；0x29DBB-0x29DDC 把合成區中 320 × 200 的範圍複製到畫面（來源列距 0x280、來源是 EDI 加計數 × 0x20）；0x29D8D-0x29D98 以列距 0x280 把背景畫到 EDI 加 0x140（右半邊）。0x280 = 2 × 0x140。
- 總 byte 數 0x1F400：0x27954、0x28097、0x287F4、0x28B32、0x2A355、0x2BD44、0x2C551 `PUSH 0x1f400` 後 malloc；0x27B41、0x2951C、0x29B73、0x29CFF、0x29E64、0x2A45D、0x2A4CB、0x2A60C `PUSH 0x1f400` 後 memset，目標是合成區基底、填 0。0x1F400 = 0x280 × 0xC8。
- 邊界：左半邊的畫面佔每列第 0～319 byte，右半邊佔第 320～639 byte（基底加 0x140 起，0x27B70-0x27B7C、0x29562-0x29569）；滑動畫格的來源起點是基底加計數 × 0x20，計數 0～10（0x29CA1、0x29E5F），最右的來源範圍是第 320～639 欄，不超出一列。兩個半邊都畫 0xC8 列，最後一個 byte 是 0x280 × 0xC8 − 1。

## 後續事項

followups.tsv 沒有分派給本單位的事項。其他紀錄「交出的事項」中交給本單位的：

1. base_screen_dimensions：合成工作區的列距 0x280 等於 2 × SCREEN_WIDTH、總 byte 數 0x1F400 等於 0x280 × SCREEN_HEIGHT（0x27B41、0x27B6B）；右半邊的起點已由該單位寫成 SCREEN_WIDTH。結論：確認。0x27B41 `PUSH 0x1f400` 是 memset 的長度，目標是 0x27B48 推入的 [ESP+0xB0]（0x27961 存入的 malloc(0x1F400) 回傳值）；0x27B57-0x27B7D 的 `fd2_blit_rectangle` 以目的列距 0x280（0x27B6B）把 0xC8 列、每列 0x140 byte 的畫面複製到合成區加 0x140（0x27B70-0x27B7C），也就是右半邊。一列裝兩個 0x140 寬的畫面、共 0xC8 列，所以兩個常數寫成 `2 * SCREEN_WIDTH` 與 `COMPOSITE_AREA_PITCH * SCREEN_HEIGHT`。

## 重大翻案

無

## 交出的事項

- rest_ui_menu_menufld：`fd2_open_tactical_overview_zoom` 0x2002A 的 0x280（I:0002002a:1）是戰場總覽縮放動畫的步長係數，不是合成區列距，已在本紀錄退回；它與 0x20063 的 0x380 是一對（0x20055-0x20063），建議一起決定。
- 持有 `fd2_play_spell_cast_sequence` 紀錄的單位（rest_anim_anispell 或 param_malloc）：0x2A95F `PUSH 0x2a300` 的 malloc 大小等於 `COMPOSITE_AREA_PITCH * 270`（列距 0x280 的合成區、270 列；`src/anim/anispell.c` 第 593 行）。「270 列 = 200 列加上下震動的餘裕」是推論，只有算術依據。
- 持有 `fd2_play_spell_cast_sequence` 與 `fd2_animate_spell_hit_cinematic` 紀錄的單位（rest_anim_anispell、rest_anim_anicine）：繪製目的在較高合成區中的位移 0x4BA0（0x2AC4A，`src/anim/anispell.c` 第 664 行等 20 餘處）= `30 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH / 2`（第 30 列第 160 欄），0x49C0（0x2BA4F，`src/anim/anicine.c` 第 1351 行）= `29 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH`（第 29 列第 320 欄）。拆法是算術上的恆等式，列與欄的意義是推論。
- 持有 `fd2_play_game_ending_cinematic` 紀錄的單位（rest_anim_aniend）：0x2BF79、0x2BFB4 `LEA ECX,[ESI+0xa0]` 的 0xA0 是合成區中第 0 列第 160 欄（`SCREEN_WIDTH / 2`），作為 320 × 200 範圍的左上角（`src/anim/aniend.c` 第 593 行）；兩個人物從左右兩側往這個範圍移動（0x2BFCA-0x2BFCE、0x2BFF5-0x2BFF9 的位移每畫格加減 2，0x2C009-0x2C01C）。欄的意義是推論。
- 持有 `fd2_execute_combat_hit_cinematic` 紀錄的單位（rest_anim_anicine、param_fd2_blit_rectangle、param_fd2_blit_indexed_sprite）：命中震動畫格把 0x1F400 的合成區當成列距 0x190（400 byte）的版面，繪製目的是基底加 0x3EA8（0x297DD、0x297F7、0x29803、0x29841、0x2985E-0x2986A、0x29A78-0x29A84、0x29AB1、0x29ACB-0x29AD7、0x29B19；`src/anim/anicine.c` 第 935-969 行）。0x3EA8 = 40 × 0x190 + 40（第 40 列第 40 欄），0x1F400 = 0x190 × 320；這個版面四周各留 40 的邊界供震動位移（0x2980F-0x2981E 加上位移表與「列數 × 0x190」）。0x190 與 0x3EA8 不是本單位的值，由持有紀錄的單位決定名稱；「邊界 40」是推論。
- 逐函式改寫（第 36 張）：`src/spell/spellcin.c` 第 1412 行的區域變數 `pWorkbuf_64k` 屬於 `fd2_execute_summon_spell_cast`：以 0x1F400 配置（0x28097、0x280A4 放在 ESI），前段（滑入滑出，0x281AF-0x28261）以列距 0x280 當合成區，後段（0x282DB-0x282E2 的 memcpy 長度 0xFA00，0x282EC-0x282F4、0x28306-0x28316、0x2838E-0x283D6 的列距 0x140）只用前 0xFA00 byte 當 320 寬緩衝區，所以名稱只反映後段用途；改名時應同時涵蓋兩種用途。`src/anim/anispell.c` 第 123、192、372 行註解的「128K (0x1F400) work buffer」可改稱 composite area。
- 知識庫翻新：`program_info/gfx.md` 第 5 行「工作 buffer 多用 0x140 (320)、0x1C8 (456) 或 0x280 (640) 寬度」可改用 SCREEN_PITCH、WORK_AREA_PITCH、COMPOSITE_AREA_PITCH 三個名稱，並說明 0x280 是過場演出的合成區（兩個畫面並排）。

## 套用

src/ 修改只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；第 2 項不增減行數。

1. `src/include/gfx.h`：在 `enum battle_view_geometry { ... };` 的結尾 `};` 之後、`/* VGA DAC palette: 256 entries, ...` 那段註解之前加入（前後各空一行）：

```c
/* Cinematic composite area. The battle, spell, promotion and ending
 * cinematics compose their frames in an off-screen buffer whose rows are
 * COMPOSITE_AREA_PITCH bytes apart: two 320-wide screens side by side, the
 * right one starting SCREEN_WIDTH bytes into each row. Copying a 320x200
 * window out of it at a moving start column slides one screen into the
 * other. COMPOSITE_AREA_SIZE is the byte count of the 640x200 buffer. */
enum composite_area_geometry {
    COMPOSITE_AREA_PITCH = 2 * SCREEN_WIDTH,                    /* 0x280 = 640 bytes: row stride of the composite area */
    COMPOSITE_AREA_SIZE  = COMPOSITE_AREA_PITCH * SCREEN_HEIGHT /* 0x1F400 = 128000 bytes (200 rows) */
};
```

2. 字面值換成常數名（規則式，不需判斷）：在下表四個檔的程式碼中（不含註解），
   - 每個正好是 `0x280` 的 token 換成 `COMPOSITE_AREA_PITCH`；
   - 每個正好是 `0x1f400` 或 `0x1F400` 的 token 換成 `COMPOSITE_AREA_SIZE`。

   本紀錄寫成時符合的 token 共 106 個（COMPOSITE_AREA_PITCH）與 15 個（COMPOSITE_AREA_SIZE）；每一個都由判斷者依所在的運算式核對過：0x280 都是繪製函式或處理函式表的列距引數，另有 4 個是列數的乘數（`src/anim/anicine.c` 第 1363、1385 行的 `(uint32)flicker_toggle * 0x280`、`src/anim/anispell.c` 第 697 行的 `swap_toggle * 0x280` 與第 717 行的 `shake_y_row_offsets[shake_idx] * 0x280`）；0x1F400 都是 malloc 的大小或 memset 的長度。

| 檔案 | COMPOSITE_AREA_PITCH | COMPOSITE_AREA_SIZE |
| --- | --- | --- |
| `src/anim/anicine.c` | 38 | 4（第 233、383、843、1026 行） |
| `src/anim/aniend.c` | 4 | 2（第 523、808 行） |
| `src/anim/anispell.c` | 53 | 6（第 149、226、303、319、339、405 行） |
| `src/spell/spellcin.c` | 11 | 3（第 1146、1184、1412 行） |

3. 不改的地方：`src/ui_menu/menufld.c` 第 475 行 `scroll_origin = 0x280;`（縮放步長係數，屬於 rest_ui_menu_menufld）；`src/table/btltab3.c` 第 199 行資料列中的 `640`；註解中的 0x280、0x1F400；`src/anim/anispell.c` 第 593 行的 `malloc(0x2a300)`、各處的 `0x4ba0`、`src/anim/anicine.c` 的 `0x49C0`、`0x3EA8`、`0x190`、`400`（見「交出的事項」）。
4. 四個檔都 include `fd2.h`（`src/anim/anicine.c` 第 5 行、`src/anim/aniend.c` 第 11 行、`src/anim/anispell.c` 第 12 行、`src/spell/spellcin.c` 第 20 行），由它帶入 `gfx.h`（`src/include/fd2.h` 第 13 行），不需新增 include。
5. tests/ 沒有因本設計改名的識別字，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `composite_area_geometry`（`/fd2/gfx`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_indexed_sprite#3 | 0x280 | 31 | COMPOSITE_AREA_PITCH | 00029d70, 0002a40a, 0002baa5 | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| param:fd2_blit_rectangle#1 | 0x280 | 24 | COMPOSITE_AREA_PITCH | 00029d60, 00027b6b, 0002bb44 | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| param:fd2_blit_rectangle#3 | 0x280 | 23 | COMPOSITE_AREA_PITCH | 00029cdb, 0002a42d, 0002bf74 | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| param:?ind#3 | 0x280 | 11 | COMPOSITE_AREA_PITCH | 0002ac7a, 0002ba8b | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| param:fd2_rle_blit_sprite#4 | 0x280 | 9 | COMPOSITE_AREA_PITCH | 00029caa, 00029d8d, 0002a3ef | 第 5 個引數：目的列距 |
| param:memset#2 | 0x1f400 | 8 | COMPOSITE_AREA_SIZE | 00029cff, 00027b41, 0002a45d | 第 3 個引數：長度，把整個合成區清成 0 |
| param:fd2_step_figani_pose_animation#3 | 0x280 | 7 | COMPOSITE_AREA_PITCH | 00027dbf, 0002ac36, 0002ae42 | 第 4 個引數：目的列距 |
| param:malloc#0 | 0x1f400 | 7 | COMPOSITE_AREA_SIZE | 00027954, 0002a355, 000287f4 | 配置 640 × 200 的合成區 |
| local:fd2_open_tactical_overview_zoom:iVar6 | 0x280 | 1 | - | 0002002a, 0002014e-00020161, 00020055-00020063 | → rest_ui_menu_menufld 戰場總覽縮放動畫的步長係數（乘畫格序號、除以 7、加 0x80 後當縮放步長），與 0x20063 的 0x380 是一對，不是合成區列距 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002002a:1 | - | → rest_ui_menu_menufld 戰場總覽縮放動畫的步長係數（乘畫格序號、除以 7、加 0x80 後當縮放步長），與 0x20063 的 0x380 是一對，不是合成區列距 |
| I:00027954:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:00027b41:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:00027b6b:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00027da4:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00027dbf:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:00027df5:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00027e1b:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00028097:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:000281af:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:000281bf:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:000281e2:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00028221:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00028231:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00028251:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:000287f4:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:00028b32:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:00028f47:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00028f57:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:00028f75:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00028f8b:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00028fa9:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:000291a0:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:000291c3:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:000291e1:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029224:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002923f:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:000292b7:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029304:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002931a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029342:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002951c:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:0002955d:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002957d:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002959a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002963d:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00029653:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029673:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029b73:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:00029bab:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00029bc1:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029c24:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00029c41:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029caa:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:00029cdb:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029cff:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:00029d60:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00029d70:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029d8d:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:00029dc5:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029e08:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:00029e39:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:00029e64:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:00029ee6:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:00029ef6:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:00029f13:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:00029f47:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002a355:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:0002a3ef:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:0002a40a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002a42d:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002a45d:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:0002a4cb:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:0002a4dd:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:0002a4f7:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002a51a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002a60c:0 | COMPOSITE_AREA_SIZE | 第 3 個引數：長度，把整個合成區清成 0 |
| I:0002a636:0 | COMPOSITE_AREA_PITCH | 第 5 個引數：目的列距 |
| I:0002a654:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002a671:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002ab5a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002ab7e:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002abb2:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002abcd:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002ac36:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002ac59:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002ac7a:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002aca2:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002ace4:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002acff:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002ad28:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002ad77:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002ada5:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002add3:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002ae42:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002ae99:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002af61:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002af79:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002afa1:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002b007:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002b0c9:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002b17a:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距 |
| I:0002b1a2:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002b1ca:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002b20c:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002b227:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002b250:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002b29a:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002b2b0:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002b2d0:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002b2ee:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002ba8b:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002baa5:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002babd:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002badd:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002baff:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002bb44:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002bb6f:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002bb98:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002bbb2:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002bbca:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002bbea:0 | COMPOSITE_AREA_PITCH | 法術演出階段處理函式（經 0x523B9 的表間接呼叫）的第 4 個引數：目的列距，目的是合成區加 0x4BA0（0x2AC5E-0x2AC65）或加 0x49C0（0x2BA4F） |
| I:0002bc0c:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002bc54:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002bc7f:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002bd44:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
| I:0002bf74:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：來源列距，把合成區中 320 × 200 的範圍複製到畫面 |
| I:0002bfaf:0 | COMPOSITE_AREA_PITCH | 第 2 個引數：目的列距，把 320 × 200 的畫面複製進合成區 |
| I:0002bfc5:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002bff0:0 | COMPOSITE_AREA_PITCH | 第 4 個引數：目的列距，目的是合成區或合成區加位移 |
| I:0002c551:0 | COMPOSITE_AREA_SIZE | 配置 640 × 200 的合成區 |
