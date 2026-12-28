# tests/timing/_index.md

判斷者：agent
commit：c82ff1d69

## L3-3 1:f978d7cf876d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `timing.py count` 的輸入，比對原版與重建版相同輸入的每次呼叫 | repo tools/timing/timing.py:2-10 | 修改 | 原寫比較某張規劃票試做的 17 個函式，未改寫的以試做組語版比對；現在 `tests/asm_align/functions.tsv` 的 68 個手寫組語函式全是 `asm`，也另有一般 C 函式的規格，試做的說法已過時 |
| 何時要跑見驗證關卡 | repo rebuild_info/verification.md | 改成連結 | 原寫關卡的項次，改成連結 |
| 語法與結果的讀法 | repo tools/timing/spec.md；repo tools/timing/output.md | 改成連結 | 原是反引號路徑 |

## L5-5 1:282b801b9223

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動、替身、指紋與路徑寫在各規格的正文 | run 逐份讀出全部規格的正文與 timing 區塊 | 修改 | 原來每一列都抄一段驅動細節；索引只留用途，細節在各規格 |
| 沒有列進表中時測試失敗 | repo tools/timing/test_timing.py:281-289 | 修改 | 原來只寫新增的規格加進下表，補上不加的後果 |
| 兩種起始快照各由哪個工具拍 | repo tools/timing/timing.py:12-22；repo tools/state_snap/state_snap.py:19-21 | 修改 | 新的「起始快照」欄的說明 |

## L7-118 112:8487de4336a0

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表列恰好是資料夾中的全部規格 | run 以 `timing.parse_spec` 逐份解析 110 份規格並與表比對，檔名集合相同 | 修改 | 補上原來沒有的 `blit_scaled_tile_map_view.md`：CH02 待命、追蹤 `fd2_blit_scaled_tile_map_view` |
| 每一份的起始快照 | run 由每份規格的 `snapshots`、`snapshot` 行逐份讀出後寫入這一欄 | 修改 | 原是「驅動」欄的長敘述，只留執行前必須知道的章與狀態 |
| 每一份追蹤的函式 | run 每份規格的 `track` 行與表中的函式名稱逐份比對，只有 `ani_decode.md` 以文字代替 6 個名稱 | 保留 | |
| `ani_decode.md` 追蹤會被執行到的 6 個區塊處理函式 | data ANI.DAT[0]；repo tests/timing/ani_decode.md；run 自寫腳本走完 9 段 289 格的區塊串流，每格剛好用完，只出現 1、4、6、7、8、9 六種 | 保留 | |
| `spell_selection_menu_main.md` 的起始快照是 CH20 待命 | repo tests/timing/spell_selection_menu_main.md | 修改 | 規格改從 CH20 出發，施法者的距離內才有目標 |
| `render_town_menu_panels.md` 追蹤 `fd2_render_town_menu_panels` | repo tests/timing/render_town_menu_panels.md；ghidra 0x2D9FE fd2_render_town_menu_panels | 修改 | 檔名改成與函式名稱一致，原是 `chapter_intro_dialog_panels.md` |

## L120-126 6:5d29a6149eb5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap/` 的內容 | repo tests/timing/snap/_index.md | 改成連結 | 原是反引號路徑 |
| `shared_epilogue.tsv` 的內容與 `epilogue` | repo tests/timing/shared_epilogue.tsv；repo tools/timing/exceptions.md:12-19 | 修改 | 原來重述整套判準，只留一句用途；`jmp` 列是原版多一條 `JMP`，`fall` 列是重建版多一條，兩種都說到 |
| `register_move.tsv` 的內容與 `allocation` | repo tests/timing/register_move.tsv；repo tools/timing/exceptions.md:21-27 | 修改 | 原來重述條件，只留一句用途 |

## L128-128 1:76bef45485d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的格式、條件、核對與尾段合併 | repo tools/timing/exceptions.md | 改成連結 | 原來三段各重述一次，正本在 `exceptions.md` |

## L130-137 7:d1615bcf5d64

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用補拍快照的規格也要先 `snap` | repo tools/timing/timing.py:142-149；repo rebuild_info/verification.md | 修改 | 原來沒寫這個前提 |
| `snap` 拍得到 CH01 的快照 | run `python tools/timing/timing.py snap --chapters 1,2`，exit 0，CH01、CH02 兩邊的兩種狀態都拍成（多拍了 CH02，其餘與文件的指令相同） | 保留 | |
| `count` 計時快照的規格 | run `python tools/timing/timing.py count tests/timing/save_crypt_buffer.md --sides orig,rebuild`，exit 0、OK，60 個共同指紋全部相等 | 保留 | |
| `take` 補拍快照 | run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，exit 0，再以同一工具的 `check` 核對，兩邊 ok | 保留 | |
| `count` 補拍快照的規格 | run `python tools/timing/timing.py count tests/timing/close_cross_menu_with_slide.md --sides orig,rebuild`，exit 0、OK，兩個函式共 6 個指紋全部相等 | 保留 | |
| 四行指令的語法、旗標與規格檔 | repo tools/timing/timing.py:1168-1181；repo tools/state_snap/state_snap.py:405-416；repo tests/timing/save_crypt_buffer.md；repo tests/timing/close_cross_menu_with_slide.md | 修改 | 第一行原來沒有 `--chapters`，會拍全部 30 章；這個例子只需要 CH01 |

## L141-141 1:de7f770d201c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個手寫組語函式都有組語版，以正式建置計數 | repo tests/asm_align/functions.tsv；repo tools/timing/timing.py:102-118 | 保留 | |
| 每個單位一份規格，全部成員都不能追蹤的沒有 | run 比對 functions.tsv 與全部 `track` 行：68 個中 8 個沒有被追蹤；ghidra 0x4E915 fd2_noop_ret_pad | 修改 | 原寫每個單位都有一份；`fd2_noop_ret_pad` 等原版沒有任何引用的單位沒有規格 |

## L143-143 1:9214c85f0977

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個成員一行 `track`；走不到的不追蹤並寫引用鏈 | repo tools/timing/spec.md；repo tests/timing/ani_decode.md | 保留 | |
| 4 個區塊處理函式沒有任何畫格用到 | data ANI.DAT[0]；ghidra 0x36CBC fd2_ani_decoder_decode_frame_bytes；run 自寫腳本走完 289 格，區塊種類 0、2、3、5 都沒有出現 | 保留 | |
| 送件時列為只做靜態 review | repo tools/rewrite_run/merge_queue.py:337-342；repo rebuild_info/records/review/static_only.tsv | 保留 | |

## L144-145 2:1010aaa2a4c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入的來源與快照的選法 | run 逐份讀出全部規格的快照與驅動 | 修改 | 原寫計時快照呼叫不到的一律從補拍快照出發；實際上多數（例如法術演出）是從待命快照以真實資料直接呼叫 |
| 每一條路徑都要涵蓋，走不到的寫明 | repo tests/timing/tile_blit_24x24_remap.md；repo tests/timing/blit_animated_tile_at_pos.md | 保留 | |

## L146-150 5:cea67d9e34c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋的各種寫法 | repo tools/timing/timing.py:194-195；repo tools/timing/spec.md | 保留 | |

## L151-151 1:6b2af97366a2

commit：7eeffd694

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `bda`、`set` 的兩種用途 | repo tests/timing/palette_cycle_anim.md；repo tests/timing/animate_money_increment.md；repo tests/timing/paint_cursor_overlay_pattern.md | 修改 | 原寫只用在兩邊快照不會相同的狀態；金額、游標模式等許多規格也用 `set` 寫入別的值來走到其他路徑 |
| 刻意取遊戲不會出現的值時要寫明 | repo tests/timing/paint_status_panel_layer_right.md；repo tests/timing/slide_panel_step_bottom_small.md | 修改 | 原來沒寫；現有規格對遊戲不會傳的邊界值都有說明 |
| 寫入的全域以 `mem:` 或 `drv` 指認，BIOS 資料區只能用 `drv` | repo tools/timing/timing.py:194-195；run 逐份比對寫入的全域與指紋：`composite_battle_tile_map.md` 等以 `drv` 區分，寫 `bda` 的規格全部有 `drv`；repo tests/timing/blit_24x24_at_window_relative_pos.md；repo tests/timing/render_town_menu_panels.md | 修改 | 原寫寫入的全域一律以 `mem:` 放進指紋；只影響驅動函式（游標模式）或只用來算位址（候選陣列指標）的全域不必列入，改成只要求會決定路徑的 |

## L152-152 1:ddfd4bd6e171

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 何時加 `tailmerge`，沒執行到時不通過 | repo tools/timing/timing.py:1095-1105；repo tests/asm_align/flow_exceptions.tsv | 修改 | 原寫每次呼叫都差一條；精確地說是每執行一次那條 `JMP` 差一條 |

## L154-175 15:0f3dcf7817c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 樣板的語法 | repo tools/timing/spec.md；repo tools/timing/timing.py:318-420 | 保留 | |
| 五個實例各屬哪一種 | repo tests/timing/save_compute_checksum.md；repo tests/timing/composite_battle_frame.md；repo tests/timing/dialog_pixel_blits.md；repo tests/timing/movement_range_floodfill.md；repo tests/timing/palette_cycle_anim.md | 修改 | 補上以 `bda`、`set` 寫入狀態的實例 |

## L177-177 1:fa6356e745cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一般 C 函式的規格由判斷者寫在這裡並附 asm 理由 | repo rebuild_info/verification.md:373-375 | 修改 | 原在開頭只寫「也寫在這裡」 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一列的驅動敘述 | run 逐列對照規格的 timing 區塊 | 刪除 | 索引不寫測試內容，各規格正文都有。對照時發現三處不符：`dialog_yes_no_prompt_loop.md` 沒有把 `fd2_blit_sprite_with_stride_setup` 設為 `stub`；`blit_rectangle.md` 的每列 bytes 是 0、1、2、3、5、7，不是 0～7 全部；`play_spell_cast_sequence_miss.md` 的目標數與轉交法術和命中的規格不同 |
| 試做組語版與規劃票的連結 | repo tests/asm_align/functions.tsv | 刪除 | 正式建置已全部是組語版 |
