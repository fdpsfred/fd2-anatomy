# tests/emu/fd2_execute_special_attack_skill.md

判斷者：agent
commit：b9c357af3

## L3-3 1:553f146f7d28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `tools/emu/` 的驗收輸入，確認過場類的計算類函式能以替身在兩邊執行到返回並比對 | repo tools/emu/test_emu.py:567-589 | 保留 | |
| 輸入只取能跑通的最小集合，不能當這個函式的關卡規格；關卡用的規格輸入範圍較大，並依 asm 說明輸入怎麼取 | ghidra 0x276EC fd2_execute_special_attack_skill；repo rebuild_info/records/emulation/fd2_execute_special_attack_skill.md | 修改 | 原寫「替身的取捨也沒有逐一依 asm 論證，這個函式自己的單位改寫時要另寫」；關卡用的規格已經寫好，改成連到它 |

## L5-5 1:e5a0c99f66ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 戰場起點出發；施法者 0、1，劍技 0x1C、0x1D，目標只有單位 11，種子 0，共 4 次執行 | repo tests/emu/fd2_execute_special_attack_skill.md；ghidra 0x27700-0x27815,0x27A43-0x27A51,0x27B2D-0x27B3B fd2_execute_special_attack_skill；run 讀 `python tools/emu/test_emu.py` 先前一次執行產生的報告：4 個執行鍵是施法者 0、1 與劍技 0x1C、0x1D 的組合 | 保留 | |
| 0x1C 是淒煌斬，0x1D 是熾炎刀，都是劍技 | src src/include/common.h:634-635；repo assets/proper_nouns.md:434-435 | 修改 | 原本只寫編號，補上名稱 |
| 每次約 11 萬步 | run 讀 `python tools/emu/test_emu.py` 先前一次執行產生的報告：原版 112981～112992 步，重建版 112977～112988 步 | 保留 | |

## L7-7 1:9cb254638198

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 替身、堆積擁有者與指標欄位和關卡用的規格相同；每個替身的呼叫位址與理由見那一份 | repo rebuild_info/records/emulation/fd2_execute_special_attack_skill.md；run 自寫腳本比對兩份規格區塊：17 行 `stub`、7 行 `owner`、7 行 `pointer` 都相同 | 修改 | 原本沒有交代每個替身的呼叫位址與理由在哪裡；補上這一句，指向已有這些內容的規格 |

## L9-12 4:3052d50b0075

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `malloc` 由工具配置，`fd2_load_dat_resource` 由工具載入真實資源 | repo tools/emu/spec.md:31-36；repo tools/emu/emu.py:610-633 | 保留 | |
| 其餘替身直接返回：`free`、畫面、調色盤、音效、等待 BIOS tick | repo tools/emu/spec.md:31-36；ghidra 0x276EC-0x27FC8 fd2_execute_special_attack_skill | 保留 | |
| `fd2_load_figani_sfx_bank` 從 `FDOTHER.DAT` 載入音效庫 | ghidra 0x2BC9A-0x2BCE4 fd2_load_figani_sfx_bank；ghidra 0x51A4D | 修改 | 原本只歸在「音效」；它是讀檔的函式，單獨寫出 |
| `fd2_restore_map_sprite_cache_from_tmp` 從 `FD2.TMP` 讀回地圖小圖快取 | ghidra 0x29117-0x29163 fd2_restore_map_sprite_cache_from_tmp；ghidra 0x5023E；src src/rsrc/rsrc.c:651-659 fd2_restore_map_sprite_cache_from_tmp | 修改 | 原寫「讀 FDICON 的 callee」；這個函式開的檔是 `FD2.TMP`，不是 `FDICON.B24` |
| 照常執行的 callee：`fd2_apply_damage_and_award_xp` 計算傷害並改寫 HP，另外四個是讀地形、決定目標背景、推進目標姿勢與 `memset` | ghidra 0x1C81F-0x1C8E8 fd2_apply_damage_and_award_xp；ghidra 0x12E38 fd2_read_tile_attribute_at_pos；ghidra 0x2B5E1 fd2_resolve_terrain_for_aoe_targets；ghidra 0x2B9A1 fd2_step_figani_pose_animation；ghidra 0x27859,0x27874,0x27970,0x27BE2,0x27C35 fd2_execute_special_attack_skill | 保留 | |
| 堆積擁有者與指標欄位是函式本身和照常執行的 callee 會讀到的堆積指標全域 | ghidra 0x27755-0x27771,0x2780F,0x27F5D fd2_execute_special_attack_skill；ghidra 0x12E5C,0x12E86 fd2_read_tile_attribute_at_pos | 修改 | 原寫「函式讀到的」；`data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_table_ptr` 是由 callee 讀的 |

## L14-56 43:42d476e25aac

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：受測函式沒有回傳值，四個參數依序是施法者、法術編號、目標數與目標陣列的位址；`buf3` 就是第 4 個參數 | ghidra 0x27700,0x277B5,0x27A43,0x27A9A,0x27FB9-0x27FC8 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1004-1005 fd2_execute_special_attack_skill；repo tools/emu/spec.md | 保留 | |
| 17 個替身都是受測函式直接呼叫的 callee；沒有換掉的只有上面照常執行的五個與堆疊檢查 | ghidra 0x276EC-0x27FC8 fd2_execute_special_attack_skill | 保留 | |
| 七個堆積擁有者與指標欄位、步數上限 20000000 | ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x53A49 data_fd2_graphics_work_area_ptr；ghidra 0x53A51 data_fd2_battle_tile_map_ptr；ghidra 0x53A55 data_fd2_chapter_battle_setup_ptr；ghidra 0x53A5D data_fd2_battle_scene_tile_gfx_ptr；ghidra 0x53A61 data_fd2_map_sprite_cache；ghidra 0x53A69 data_fd2_tile_attribute_table_ptr；repo tools/emu/spec.md | 保留 | |
