# tools/worklist/rules.md

判斷者：agent
commit：c4349225f

## L3-3 1:1f77da1dfcb1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的內容範圍 | repo tools/worklist/worklist.py:228-248,291-362,445-541 | 修改 | 新文件；內容原在 _index.md 的「處理單位」「處理順序」「檢查」三節 |

## L7-17 9:d02bbb4a9ac9

commit：c77d60c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先併強制的組，再合併成環的單位；單位名稱是入口位址最低的成員 | repo tools/worklist/worklist.py:291-329；run `python tools/worklist/worklist.py --out DIR`，每個單位的名稱都是入口最低的成員 | 保留 | |
| fragment：片段與走到它入口的函式 | repo tools/worklist/worklist.py:228-232；repo tools/frame/frame.py:223-243；repo tools/frame/rules.md:41-49 | 修改 | 意思不變；片段的定義搬到 tools/frame/rules.md，連結跟著改 |
| ani：分派函式把游標放在 ESI，每個處理函式都讀取並推進 ESI | ghidra 0x36CAF-0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x36AE7 fd2_ani_decoder_chunk_palette_fill_byte；ghidra 0x36B07-0x36B0C fd2_ani_decoder_chunk_palette_load_literal；ghidra 0x36B27 fd2_ani_decoder_chunk_palette_load_rle；ghidra 0x36B51 fd2_ani_decoder_chunk_palette_load_run_pairs；ghidra 0x36B8A fd2_ani_decoder_chunk_pixels_fill_byte；ghidra 0x36BC4 fd2_ani_decoder_chunk_pixels_copy_literal；ghidra 0x36BE9 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36C13 fd2_ani_decoder_chunk_sparse_set_byte；ghidra 0x36C2C fd2_ani_decoder_chunk_sparse_set_run_byte；ghidra 0x36C56 fd2_ani_decoder_chunk_sparse_copy_literal | 修改 | 意思不變；去掉規劃票的編號 |
| group、self-call | repo tools/worklist/worklist.py:242-243,317,327 | 保留 | |
| cycle：成環的例子 | repo tools/worklist/worklist.py:309-326；ghidra 0x1AC1A fd2_process_battle_drop_entries；ghidra 0x34F96 fd2_chapter_event_handler_27__ch15_light_eye_drop；ghidra 0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop；ghidra 0x352BC fd2_chapter_event_handler_33__ch22_teleport_staff_drop；ghidra 0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 原寫環「只由 indirect 的保守候選構成」；回來的那條邊是直接 CALL，所以改成要靠 indirect 候選才成立，並寫明是四個處理函式 |
| 只跳進中段的函式不會自動併組，例如 0x10B46 | repo tools/worklist/worklist.py:228-248；ghidra 0x10B46 fd2_noop_stub_b43；run `python tools/worklist/worklist.py --out DIR`，報告列出多個函式跳到 0x10B46，它們不在 fd2_noop_stub_b43 的單位內 | 保留 | |

## L21-33 10:6461c858ea7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五種邊的定義 | repo tools/worklist/worklist.py:172-225 | 修改 | 意思不變；「走訪」等內部用語改成白話 |
| 候選是整段 fixup，相鄰的表互為候選 | repo tools/worklist/worklist.py:178-186；ghidra 0x1AC1A fd2_process_battle_drop_entries；run `python tools/worklist/worklist.py --out DIR`，0x1AC1A 的表是 0x51B91，候選段是 0x51B19-0x51CF5，與使用表 0x51B19 的呼叫相同 | 保留 | |
| fd2_show_dialog_page_3 經尾段 0x34C15 呼叫 fd2_display_dialog_scene | ghidra 0x3491F fd2_show_dialog_page_3；ghidra 0x34C15 fd2_spawn_group_1_and_show_dialog_page_1 | 保留 | |
| 跳進中段的邊不排序，否則互不相干的函式連成大環；其中的 CALL 仍算跳進去的函式的呼叫 | repo tools/worklist/worklist.py:189-225；run 把這類邊當成排序邊加入後重算強連通分量，最大的一環含 209 個函式（原本最大的單位是 12 個） | 修改 | 原寫會串起 134 個函式，現在重算不是這個數字，而且數字會隨函式增減改變，所以不寫 |
| 層級、編號與派工順序 | repo tools/worklist/worklist.py:336-360 | 保留 | |

## L37-44 8:8bb810a481f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/worklist/worklist.py:103-121 | 保留 | |
| 檢查 2 | repo tools/worklist/worklist.py:519-531 | 保留 | |
| 檢查 3 | repo tools/worklist/worklist.py:368-430 | 保留 | |
| 檢查 4 | repo tools/worklist/worklist.py:445-452 | 保留 | |
| 檢查 5 | repo tools/worklist/worklist.py:228-248,453-494 | 修改 | 補上 `--group` 的名稱必須是遊戲函式，原來沒有寫；「強連通」的演算法說明改成白話 |
| 檢查 6 | repo tools/worklist/worklist.py:497-516,538 | 修改 | 補上 `--func` 不影響這項檢查 |
